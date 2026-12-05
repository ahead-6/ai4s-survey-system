import { useMemo, useRef, useState } from "react";
import { Badge } from "../components/Badge";
import { Icon, StatusIcon } from "../components/Icon";
import { AGENT_LABELS, MESSAGES, MODELS, PROJECT, type ModelId } from "../data/mock";
import type { Agent, ChatMessage, PlanResponse, PlanStep, StepStatus } from "../types";

const AGENT_TONE: Record<string, string> = {
  planning_master: "bg-indigo-500",
  literature_search: "bg-blue-500",
  method_design: "bg-emerald-500",
  data_analysis: "bg-slate-400",
  survey_writing: "bg-amber-500",
  citation_validation: "bg-rose-500",
};

const STATUS_TEXT: Record<StepStatus, string> = {
  done: "完成",
  running: "执行中",
  pending: "等待",
  failed: "失败",
  blocked: "阻塞",
};

const STATUS_TONE: Record<StepStatus, string> = {
  done: "text-emerald-600",
  running: "text-blue-600",
  pending: "text-slate-400",
  failed: "text-rose-600",
  blocked: "text-amber-600",
};

const QUICK_PROMPTS = ["补检隐式压缩文献", "把提纲第 3 节拆细", "先出一版 500 字摘要"];

function nowHm(): string {
  return new Date().toLocaleTimeString("zh-CN", { hour: "2-digit", minute: "2-digit" });
}

function MessageBubble({ message }: { message: ChatMessage }) {
  if (message.role === "system") {
    return (
      <div className="flex justify-center">
        <span className="mono flex items-center gap-1.5 rounded-full bg-slate-100 px-2.5 py-1 text-[10px] text-slate-500">
          <Icon name="shield" className="h-3 w-3 text-slate-400" />
          {message.content}
        </span>
      </div>
    );
  }

  if (message.role === "user") {
    return (
      <div className="flex justify-end">
        <div className="max-w-[85%] animate-fade-up rounded-2xl rounded-br-sm bg-blue-600 px-3.5 py-2 text-[12.5px] leading-relaxed text-white shadow-sm">
          {message.content}
          <div className="mono mt-1 text-right text-[10px] text-blue-200">{message.at}</div>
        </div>
      </div>
    );
  }

  const agent = message.agentName ?? "planning_master";
  return (
    <div className="flex gap-2 animate-fade-up">
      <span
        className={`mt-0.5 flex h-7 w-7 shrink-0 items-center justify-center rounded-full text-[11px] font-semibold text-white ${
          AGENT_TONE[agent] ?? "bg-slate-400"
        }`}
        title={agent}
      >
        {(AGENT_LABELS[agent] ?? agent).slice(0, 1)}
      </span>
      <div className="min-w-0 flex-1">
        <div className="flex items-baseline gap-2">
          <span className="text-[12px] font-semibold text-slate-800">{AGENT_LABELS[agent] ?? agent}</span>
          <span className="mono text-[10px] text-slate-400">{agent}</span>
          <span className="mono ml-auto text-[10px] text-slate-400">{message.at}</span>
        </div>
        <div className="mt-1 whitespace-pre-wrap rounded-2xl rounded-tl-sm border border-slate-200 bg-white px-3.5 py-2 text-[12.5px] leading-relaxed text-slate-700 shadow-card">
          {message.content}
        </div>
      </div>
    </div>
  );
}

/** 后端 `description` 形如「文献检索：围绕…」，拆成标题 + 正文两段显示。 */
function splitDescription(description: string): { title: string; detail: string } {
  const index = description.indexOf("：");
  if (index <= 0) return { title: description, detail: "" };
  return { title: description.slice(0, index), detail: description.slice(index + 1) };
}

function PlanCard({ step, index, agent }: { step: PlanStep; index: number; agent?: Agent }) {
  const isActive = step.status === "running";
  const { title, detail } = splitDescription(step.description);
  const placeholder = agent?.status === "placeholder";

  return (
    <div
      className={`card flex gap-2.5 p-2.5 ${isActive ? "border-blue-300 ring-1 ring-blue-100" : ""} ${
        step.status === "pending" ? "opacity-80" : ""
      }`}
    >
      <div className="mono w-5 shrink-0 pt-0.5 text-[11px] font-semibold text-slate-400">
        {String(index + 1).padStart(2, "0")}
      </div>

      <div className="min-w-0 flex-1">
        <div className="flex items-center gap-1.5">
          <StatusIcon status={step.status} className="h-3.5 w-3.5 shrink-0" />
          <span className="text-[12.5px] font-semibold text-slate-800">{title}</span>
          <span className="mono truncate text-[10px] text-slate-400">{step.agent_name}</span>
          {placeholder && (
            <Badge tone="amber" dot className="shrink-0">
              占位
            </Badge>
          )}
          <span className={`mono ml-auto shrink-0 text-[10px] font-medium ${STATUS_TONE[step.status]}`}>
            {STATUS_TEXT[step.status]}
          </span>
        </div>

        {detail && <p className="mt-1 text-[11.5px] leading-relaxed text-slate-600">{detail}</p>}

        <div className="mt-1.5 flex flex-wrap items-center gap-1.5">
          {step.depends_on.length > 0 ? (
            <span className="chip bg-slate-50 text-slate-600 ring-slate-200">
              <Icon name="workflow" className="h-2.5 w-2.5" />
              依赖 {step.depends_on.join(", ")}
            </span>
          ) : (
            <span className="chip bg-slate-50 text-slate-500 ring-slate-200">
              <Icon name="workflow" className="h-2.5 w-2.5" />
              无依赖（入口）
            </span>
          )}
          <span className="mono ml-auto text-[10px] text-slate-400">{step.step_id}</span>
        </div>
      </div>
    </div>
  );
}

interface CenterPanelProps {
  model: ModelId;
  steps: PlanStep[];
  agents: Agent[];
  plan: PlanResponse | null;
  runId: string;
  doneCount: number;
  running: boolean;
  live: boolean;
}

/** 中栏：上方对话区（消息流 + 输入框），下方 Plan-First 执行计划卡片（状态由 WS 事件驱动）。 */
export function CenterPanel({ model, steps, agents, plan, runId, doneCount, running, live }: CenterPanelProps) {
  const [messages, setMessages] = useState<ChatMessage[]>(MESSAGES);
  const [draft, setDraft] = useState("");
  const listRef = useRef<HTMLDivElement>(null);

  const agentByName = useMemo(() => new Map(agents.map((agent) => [agent.name, agent])), [agents]);
  const total = steps.length;
  const percent = total > 0 ? Math.round((doneCount / total) * 100) : 0;
  const modelLabel = MODELS.find((item) => item.id === model)?.label ?? model;
  const allDone = total > 0 && doneCount === total;

  const scrollToBottom = () => {
    // 等一帧，保证新气泡已进入 DOM 再滚动
    window.requestAnimationFrame(() => {
      listRef.current?.scrollTo({ top: listRef.current.scrollHeight, behavior: "smooth" });
    });
  };

  const send = (text: string) => {
    const content = text.trim();
    if (!content) return;
    setMessages((prev) => [...prev, { id: `m-${Date.now()}`, role: "user", content, at: nowHm() }]);
    setDraft("");
    scrollToBottom();

    // 无对话后端（P5 才接 LLM），这里只演示消息流形态，回执说明真实数据在哪一侧
    window.setTimeout(() => {
      setMessages((prev) => [
        ...prev,
        {
          id: `m-${Date.now()}-ack`,
          role: "agent",
          agentName: "planning_master",
          content:
            "已收到。对话尚无后端（P5 接 LLM），但右侧 Timeline 正在接收 /ws/timeline 的实时事件，" +
            "点顶栏「计划审批」可触发一次真实的调度事件流。",
          at: nowHm(),
        },
      ]);
      scrollToBottom();
    }, 600);
  };

  return (
    <main className="panel bg-panel-center">
      <div className="panel-head border-slate-200">
        <div className="flex min-w-0 items-center gap-2">
          <span className="flex h-6 w-6 items-center justify-center rounded-md bg-blue-50 text-blue-600">
            <Icon name="workflow" className="h-3.5 w-3.5" />
          </span>
          <div className="min-w-0">
            <div className="flex items-center gap-1.5">
              <span className="truncate text-[12.5px] font-semibold text-slate-800">{PROJECT.name}</span>
              {running ? (
                <Badge tone="amber" dot>
                  运行中
                </Badge>
              ) : allDone ? (
                <Badge tone="emerald" dot>
                  已完成
                </Badge>
              ) : (
                <Badge tone="slate" dot>
                  待审批
                </Badge>
              )}
            </div>
            <div className="mono truncate text-[10px] text-slate-400">
              {plan ? plan.plan_id : "plan 未加载"} · {runId || "未启动运行"} ·{" "}
              {live ? `${agents.length} agents` : "mock 兜底"}
            </div>
          </div>
        </div>

        <div className="flex items-center gap-2">
          <div className="hidden items-center gap-1.5 sm:flex">
            <div className="h-1.5 w-20 overflow-hidden rounded-full bg-slate-100">
              <div className="h-full rounded-full bg-blue-500 transition-all" style={{ width: `${percent}%` }} />
            </div>
            <span className="mono text-[10px] text-slate-500">
              {doneCount}/{total}
            </span>
          </div>
        </div>
      </div>

      {/* 消息流 */}
      <div ref={listRef} className="min-h-0 flex-1 space-y-3 overflow-y-auto px-4 py-4">
        {messages.map((message) => (
          <MessageBubble key={message.id} message={message} />
        ))}
      </div>

      {/* 输入区 */}
      <div className="shrink-0 border-t border-slate-200 bg-white px-3 py-2.5">
        <div className="mb-1.5 flex flex-wrap gap-1.5">
          {QUICK_PROMPTS.map((prompt) => (
            <button
              key={prompt}
              type="button"
              onClick={() => setDraft(prompt)}
              className="chip bg-slate-50 text-slate-500 ring-slate-200 hover:bg-slate-100 hover:text-slate-700"
            >
              <Icon name="plus" className="h-2.5 w-2.5" />
              {prompt}
            </button>
          ))}
        </div>

        <div className="rounded-xl border border-slate-200 bg-white p-1.5 shadow-card focus-within:border-blue-400 focus-within:ring-2 focus-within:ring-blue-100">
          <textarea
            value={draft}
            onChange={(event) => setDraft(event.target.value)}
            onKeyDown={(event) => {
              if (event.key === "Enter" && !event.shiftKey) {
                event.preventDefault();
                send(draft);
              }
            }}
            rows={2}
            placeholder="描述你的需求，例如「补检隐式压缩方向的文献，再重排第 3 节」…"
            className="w-full resize-none bg-transparent px-2 py-1 text-[12.5px] leading-relaxed text-slate-800 placeholder:text-slate-400 focus:outline-none"
          />
          <div className="flex items-center justify-between px-1 pb-0.5">
            <div className="mono flex items-center gap-2 text-[10px] text-slate-400">
              <span className="flex items-center gap-1">
                <Icon name="sparkles" className="h-3 w-3" />
                {modelLabel}
              </span>
              <span className="hidden sm:inline">Enter 发送 / Shift+Enter 换行</span>
            </div>
            <button type="button" onClick={() => send(draft)} disabled={!draft.trim()} className="btn btn-primary !px-3 !py-1">
              <Icon name="send" className="h-3.5 w-3.5" />
              发送
            </button>
          </div>
        </div>
      </div>

      {/* 执行计划：Plan-First 的可见载体，位于对话区下方，先于正文生成 */}
      <section className="shrink-0 border-t border-slate-200 bg-slate-50/70">
        <div className="flex items-center justify-between px-3 pb-1 pt-2">
          <div className="flex items-center gap-1.5">
            <Icon name="layers" className="h-3.5 w-3.5 text-slate-500" />
            <span className="section-label text-slate-500">Plan-First 执行计划</span>
            <span className="mono text-[10px] text-slate-400">
              {total} 步 · {allDone ? "全部完成" : running ? "运行中" : "待审批"}
            </span>
          </div>
          <span className="mono text-[10px] text-slate-400">按拓扑序派发</span>
        </div>
        <div className="max-h-[34vh] space-y-2 overflow-y-auto px-3 pb-3">
          {steps.map((step, index) => (
            <PlanCard key={step.step_id} step={step} index={index} agent={agentByName.get(step.agent_name)} />
          ))}
        </div>
      </section>
    </main>
  );
}
