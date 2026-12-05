import { useCallback, useEffect, useMemo, useState } from "react";
import {
  connectTimeline,
  createPlan,
  getAgents,
  getTimeline,
  searchPapers,
  startRun,
  stopRun,
} from "../api/client";
import { MOCK_EVENTS, MOCK_PAPERS, MOCK_STEPS, PROJECT } from "../data/mock";
import type {
  Agent,
  ConnectionStatus,
  Paper,
  PlanResponse,
  PlanStep,
  SearchMeta,
  StepStatus,
  TimelineEvent,
} from "../types";

const MAX_EVENTS = 200;

export interface DataSource {
  agents: boolean;
  plan: boolean;
  search: boolean;
  timeline: boolean;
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

function messageOf(error: unknown): string {
  return error instanceof Error ? error.message : String(error);
}

/**
 * 工作台数据源：`/agents`、`/plan`、`/search` 拉一次，`/ws/timeline` 常连。
 *
 * 设计取舍：任一端点失败都不抛给 UI，而是回落到 `data/mock.ts` 并把 `source` 置 false，
 * 顶栏据此显示「mock 兜底」。这样即使只起前端也能演示，不会白屏。
 */
export function useWorkspace() {
  const [agents, setAgents] = useState<Agent[]>([]);
  const [plan, setPlan] = useState<PlanResponse | null>(null);
  const [steps, setSteps] = useState<PlanStep[]>(MOCK_STEPS);
  const [papers, setPapers] = useState<Paper[]>(MOCK_PAPERS);
  const [meta, setMeta] = useState<SearchMeta | null>(null);
  const [events, setEvents] = useState<TimelineEvent[]>(MOCK_EVENTS);
  const [source, setSource] = useState<DataSource>(NO_SOURCE);
  const [connection, setConnection] = useState<ConnectionStatus>("connecting");
  const [loading, setLoading] = useState(true);
  const [searching, setSearching] = useState(false);
  const [runId, setRunId] = useState<string>("");
  const [error, setError] = useState<string | null>(null);

  // ---------------------------------------------------------------- 初次加载
  useEffect(() => {
    let cancelled = false;

    (async () => {
      const [agentsResult, planResult, searchResult, timelineResult] = await Promise.allSettled([
        getAgents(),
        createPlan(PROJECT.topic),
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

      if (planResult.status === "fulfilled") {
        setPlan(planResult.value);
        setSteps(planResult.value.steps.map((step) => ({ ...step, status: "pending" as StepStatus })));
        next.plan = true;
      } else {
        failures.push(`/plan：${messageOf(planResult.reason)}`);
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
        setEvents((previous) => mergeEvents(previous, timelineResult.value.events));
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
        if (snapshot.length > 0) setSource((prev) => ({ ...prev, timeline: true }));
      },
      onEvent: (event) => {
        setEvents((previous) => mergeEvents(previous, [event]));
        setSteps((previous) => reduceSteps(previous, event));
        setSource((prev) => ({ ...prev, timeline: true }));
        if (event.event_type === "run.started") setRunId(event.run_id);
      },
    });
    return disconnect;
  }, []);

  // ---------------------------------------------------------------- 动作
  const run = useCallback(async () => {
    try {
      const response = await startRun(PROJECT.topic, 450);
      setRunId(response.run_id);
      setError(null);
      return response;
    } catch (cause) {
      setError(`启动运行失败：${messageOf(cause)}`);
      return null;
    }
  }, []);

  const halt = useCallback(async () => {
    try {
      await stopRun();
    } catch (cause) {
      setError(`停止失败：${messageOf(cause)}`);
    }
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

  const resetPlan = useCallback(async () => {
    try {
      const response = await createPlan(PROJECT.topic);
      setPlan(response);
      setSteps(response.steps.map((step) => ({ ...step, status: "pending" as StepStatus })));
      setSource((prev) => ({ ...prev, plan: true }));
    } catch (cause) {
      setError(`重建计划失败：${messageOf(cause)}`);
    }
  }, []);

  // ---------------------------------------------------------------- 派生
  const doneCount = useMemo(() => steps.filter((step) => step.status === "done").length, [steps]);
  const running = useMemo(() => steps.some((step) => step.status === "running"), [steps]);
  const live = useMemo(() => Object.values(source).some(Boolean), [source]);

  return {
    agents,
    plan,
    steps,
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
    doneCount,
    running,
    run,
    halt,
    search,
    resetPlan,
  };
}

export type WorkspaceState = ReturnType<typeof useWorkspace>;
