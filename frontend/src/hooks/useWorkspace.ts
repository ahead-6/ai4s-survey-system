import { useCallback, useEffect, useMemo, useState } from "react";
import {
  connectTimeline,
  createPlan,
  downloadBlob,
  exportSurvey,
  getAgents,
  getTimeline,
  searchPapers,
  startRun,
  stopRun,
} from "../api/client";
import { MOCK_EVENTS, MOCK_PAPERS, MOCK_STEPS } from "../data/mock";
import { readLLMConfig, writeLLMConfig } from "../lib/llmConfig";
import type {
  Agent,
  ConnectionStatus,
  LLMConfig,
  Paper,
  PlanOutcome,
  PlanResponse,
  PlanStep,
  SearchMeta,
  StepStatus,
  TimelineEvent,
  WorkspaceStage,
} from "../types";

const MAX_EVENTS = 200;
/** 700ms/步：一次真实运行约 5–6 秒，肉眼能看清每一步在做什么（只影响节奏，不影响结果）。 */
const RUN_INTERVAL_MS = 700;

export interface DataSource {
  agents: boolean;
  plan: boolean;
  search: boolean;
  timeline: boolean;
}

interface Notice {
  id: number;
  text: string;
}

const NO_SOURCE: DataSource = { agents: false, plan: false, search: false, timeline: false };

/** 按 seq 去重合并（快照与增量可能重叠），只保留最近 MAX_EVENTS 条。 */
function mergeEvents(previous: TimelineEvent[], incoming: TimelineEvent[]): TimelineEvent[] {
  const bySeq = new Map<number, TimelineEvent>();
  for (const event of previous) bySeq.set(event.seq, event);
  for (const event of incoming) bySeq.set(event.seq, event);
  return [...bySeq.values()].sort((a, b) => a.seq - b.seq).slice(-MAX_EVENTS);
}

/** 把事件映射回计划步骤状态：scheduled → running，finished → done。 */
function reduceSteps(steps: PlanStep[], event: TimelineEvent): PlanStep[] {
  if (event.event_type === "run.started") {
    return steps.map((step) => ({ ...step, status: "pending" as StepStatus }));
  }

  const stepId = typeof event.payload?.step_id === "string" ? event.payload.step_id : "";
  if (!stepId) return steps;

  return steps.map((step) => {
    if (step.step_id !== stepId) return step;
    switch (event.event_type) {
      case "plan.step.scheduled":
        return { ...step, status: "running" as StepStatus };
      case "agent.finished":
        return { ...step, status: "done" as StepStatus };
      case "agent.failed":
        return { ...step, status: "failed" as StepStatus };
      default:
        return step;
    }
  });
}

/** 把一段事件折叠回步骤状态（刷新后用账本历史还原上一次运行）。 */
function foldSteps(steps: PlanStep[], events: TimelineEvent[]): PlanStep[] {
  return events.reduce(reduceSteps, steps);
}

/** 步骤是否已经跑完（含失败/阻塞：都算终态，不再等事件）。 */
function isSettled(steps: PlanStep[]): boolean {
  return steps.length > 0 && steps.every((step) => step.status === "done" || step.status === "failed");
}

function asPending(steps: PlanStep[]): PlanStep[] {
  return steps.map((step) => ({ ...step, status: "pending" as StepStatus }));
}

function messageOf(error: unknown): string {
  return error instanceof Error ? error.message : String(error);
}

/**
 * 本地兜底计划：`/plan` 不可用（后端未启动 / LLM 报错）时保证"计划卡片 + 审批 + 运行"这条主链还能走。
 * 步骤沿用 `data/mock.ts` 的 5 步模板，主题改成用户这次输入的需求。
 */
function templatePlan(topic: string, note: string): PlanResponse {
  return {
    plan_id: `plan-local-${Date.now().toString(36)}`,
    topic,
    created_at: new Date().toISOString(),
    steps: MOCK_STEPS.map((step) => ({ ...step, status: "pending" as StepStatus })),
    generator: "template",
    model: null,
    note,
  };
}

/**
 * 工作台数据源 + 状态机（step 7）。
 *
 * 状态机：`idle`（等需求，**不再自动 /plan**）→ `planning`（POST /plan 中）→ `planned`（待审批）
 * → `running`（POST /run/start 后按 WS 事件推进）→ `done`（run.finished 或步骤全完成）。
 *
 * 设计取舍：任一端点失败都不抛给 UI，而是回落到 `data/mock.ts` 并把 `source` 置 false，
 * 顶栏据此显示「mock 兜底」。这样即使只起前端也能演示，不会白屏。
 */
export function useWorkspace() {
  const [agents, setAgents] = useState<Agent[]>([]);
  const [plan, setPlan] = useState<PlanResponse | null>(null);
  /** 初始为空：未提交需求前计划区显示引导文案，而不是先给一份"待审批"的假计划 */
  const [steps, setSteps] = useState<PlanStep[]>([]);
  const [stage, setStage] = useState<WorkspaceStage>("idle");
  const [papers, setPapers] = useState<Paper[]>(MOCK_PAPERS);
  const [meta, setMeta] = useState<SearchMeta | null>(null);
  const [events, setEvents] = useState<TimelineEvent[]>(MOCK_EVENTS);
  const [source, setSource] = useState<DataSource>(NO_SOURCE);
  const [connection, setConnection] = useState<ConnectionStatus>("connecting");
  const [loading, setLoading] = useState(true);
  const [searching, setSearching] = useState(false);
  const [runId, setRunId] = useState<string>("");
  const [error, setError] = useState<string | null>(null);
  const [llm, setLLM] = useState<LLMConfig>(readLLMConfig);
  const [exporting, setExporting] = useState(false);
  const [notice, setNotice] = useState<Notice | null>(null);

  const notify = useCallback((text: string) => setNotice({ id: Date.now(), text }), []);

  // 轻提示 3.2 秒后自动消失（不阻塞任何操作）
  useEffect(() => {
    if (!notice) return;
    const timer = window.setTimeout(() => setNotice(null), 3200);
    return () => window.clearTimeout(timer);
  }, [notice]);

  // ---------------------------------------------------------------- 初次加载
  useEffect(() => {
    let cancelled = false;

    (async () => {
      const [agentsResult, searchResult, timelineResult] = await Promise.allSettled([
        getAgents(),
        searchPapers([], 200),
        getTimeline(80),
      ]);
      if (cancelled) return;

      const next: DataSource = { ...NO_SOURCE };
      const failures: string[] = [];

      if (agentsResult.status === "fulfilled") {
        setAgents(agentsResult.value);
        next.agents = true;
      } else {
        failures.push(`/agents：${messageOf(agentsResult.reason)}`);
      }

      if (searchResult.status === "fulfilled") {
        const { papers: list, ...rest } = searchResult.value;
        setPapers(list);
        setMeta(rest);
        next.search = true;
      } else {
        failures.push(`/search：${messageOf(searchResult.reason)}`);
      }

      if (timelineResult.status === "fulfilled") {
        const history = timelineResult.value.events;
        setEvents((previous) => mergeEvents(previous, history));
        // 刷新后仍按账本历史折叠步骤状态：此时若还没有本次计划，步骤为空，折叠不会凭空造状态；
        // WS 重连快照走同一条 foldSteps 路径（见下面的 onSnapshot）。
        setSteps((previous) => (previous.length > 0 ? foldSteps(previous, history) : previous));
        // run_id 只用于「导出」选目标 run 与右栏页脚提示，**不**用来推断运行阶段
        const lastStart = [...history].reverse().find((event) => event.event_type === "run.started");
        if (lastStart) setRunId(lastStart.run_id);
        next.timeline = true;
      } else {
        failures.push(`/timeline：${messageOf(timelineResult.reason)}`);
      }

      setSource(next);
      setError(failures.length ? `后端接口部分不可用，已回落 mock：${failures.join("；")}` : null);
      setLoading(false);
    })();

    return () => {
      cancelled = true;
    };
  }, []);

  // ---------------------------------------------------------------- 实时事件流
  useEffect(() => {
    const disconnect = connectTimeline({
      onStatus: setConnection,
      onSnapshot: (snapshot) => {
        setEvents((previous) => mergeEvents(previous, snapshot));
        setSteps((previous) => foldSteps(previous, snapshot));
        if (snapshot.length > 0) setSource((prev) => ({ ...prev, timeline: true }));
      },
      onEvent: (event) => {
        setEvents((previous) => mergeEvents(previous, [event]));
        setSteps((previous) => reduceSteps(previous, event));
        setSource((prev) => ({ ...prev, timeline: true }));
        if (event.event_type === "run.started") setRunId(event.run_id);
        // 只有"本次正在跑"的时候才推进状态机：账本回放/其它窗口的事件不得把 idle 直接变 done
        if (event.event_type === "run.finished") {
          setStage((previous) => (previous === "running" ? "done" : previous));
        }
      },
    });
    return disconnect;
  }, []);

  // 步骤全部终态 → 视为运行结束（WS 的 run.finished 丢了也能收尾）
  useEffect(() => {
    if (stage !== "running") return;
    if (isSettled(steps)) setStage("done");
  }, [stage, steps]);

  // ---------------------------------------------------------------- 动作
  /** 用户发需求 → POST /plan（带 llm）。失败回落规则模板，但计划仍可用（保证主链不断）。 */
  const planFromTopic = useCallback(
    async (topic: string): Promise<PlanOutcome> => {
      const clean = topic.trim();
      setStage("planning");
      setError(null);

      try {
        const response = await createPlan(clean, llm);
        const nextSteps = asPending(response.steps);
        setPlan(response);
        setSteps(nextSteps);
        setSource((prev) => ({ ...prev, plan: true }));
        setStage("planned");
        return {
          ok: true,
          topic: response.topic,
          steps: nextSteps.length,
          generator: response.generator ?? "template",
          model: response.model ?? null,
          note: response.note,
        };
      } catch (cause) {
        const failure = messageOf(cause);
        const fallback = templatePlan(clean, "后端 /plan 不可用，已改用本地规则模板（5 步）");
        setPlan(fallback);
        setSteps(asPending(fallback.steps));
        setSource((prev) => ({ ...prev, plan: false }));
        setStage("planned");
        setError(`生成计划失败，已回落规则模板：${failure}`);
        return {
          ok: false,
          topic: clean,
          steps: fallback.steps.length,
          generator: "template",
          model: null,
          note: fallback.note,
          failure,
        };
      }
    },
    [llm],
  );

  /** 审批计划 → POST /run/start（topic 用本次计划的主题，间隔固定 700ms）。 */
  const approve = useCallback(async () => {
    const topic = plan?.topic ?? "";
    if (!topic) return null;

    setStage("running"); // 先切状态，按钮立刻变「停止运行」，不用等网络往返
    try {
      const response = await startRun(topic, RUN_INTERVAL_MS, llm);
      setRunId(response.run_id);
      setError(null);
      return response;
    } catch (cause) {
      setError(`启动运行失败：${messageOf(cause)}`);
      setStage("planned"); // 回退，用户可再点一次审批
      return null;
    }
  }, [plan, llm]);

  const halt = useCallback(async () => {
    try {
      await stopRun();
      // 停止后不再有事件推进，直接进入"可再次运行"的终态，避免按钮永远停在「停止运行」
      setStage("done");
    } catch (cause) {
      setError(`停止失败：${messageOf(cause)}`);
    }
  }, []);

  /**
   * 「再次运行」：清空本次规划（plan / steps / runId / 进度），回到 `idle` 等新需求。
   * Timeline 事件与产物面板属于账本历史，**不清空**。
   */
  const again = useCallback(() => {
    setPlan(null);
    setSteps([]);
    setRunId("");
    setStage("idle");
    setError(null);
  }, []);

  const search = useCallback(async (keyword: string) => {
    setSearching(true);
    try {
      const words = keyword
        .split(/[\s,，;；]+/)
        .map((word) => word.trim())
        .filter(Boolean);
      const response = await searchPapers(words, 200);
      const { papers: list, ...rest } = response;
      setPapers(list);
      setMeta(rest);
      setSource((prev) => ({ ...prev, search: true }));
      setError(null);
    } catch (cause) {
      setError(`检索失败：${messageOf(cause)}`);
    } finally {
      setSearching(false);
    }
  }, []);

  /** 保存模型配置：写 localStorage + 立即生效（后续 /plan、/run/start 直接用新配置）。 */
  const saveLLM = useCallback(
    (next: LLMConfig) => {
      writeLLMConfig(next);
      setLLM(next);
      notify(next.api_key.trim() ? `模型设置已保存 · ${next.model}` : "已切换为模板模式（未配置 API Key）");
    },
    [notify],
  );

  /** 导出综述 zip：有 runId 用当前 run，否则由后端取最近一次 run。 */
  const exportArchive = useCallback(async () => {
    setExporting(true);
    try {
      const { blob, filename } = await exportSurvey(runId || undefined);
      downloadBlob(blob, filename);
      setError(null);
      notify(`已导出 ${filename}`);
    } catch (cause) {
      setError(`导出综述失败：${messageOf(cause)}`);
    } finally {
      setExporting(false);
    }
  }, [runId, notify]);

  // ---------------------------------------------------------------- 派生
  const doneCount = useMemo(() => steps.filter((step) => step.status === "done").length, [steps]);
  const running = useMemo(() => steps.some((step) => step.status === "running"), [steps]);
  const live = useMemo(() => Object.values(source).some(Boolean), [source]);

  return {
    agents,
    plan,
    steps,
    stage,
    papers,
    meta,
    events,
    source,
    live,
    connection,
    loading,
    searching,
    runId,
    error,
    notice: notice?.text ?? null,
    doneCount,
    running,
    llm,
    exporting,
    planFromTopic,
    approve,
    halt,
    again,
    search,
    saveLLM,
    exportArchive,
  };
}

export type WorkspaceState = ReturnType<typeof useWorkspace>;
