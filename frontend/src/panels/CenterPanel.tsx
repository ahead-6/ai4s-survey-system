import { useMemo, useRef, useState } from "react";
import { Badge } from "../components/Badge";
import { Icon, StatusIcon } from "../components/Icon";
import { AGENT_LABELS, MESSAGES, MODELS, PLAN_STEPS, PROJECT, type ModelId } from "../data/mock";
import type { ChatMessage, PlanStep, StepStatus } from "../types";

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

function formatDuration(ms?: number): string {
  if (!ms) return "";
  if (ms < 1000) return `${ms}ms`;
  if (ms < 60_000) return `${(ms / 1000).toFixed(1)}s`;
  const minutes = Math.floor(ms / 60_000);
  const seconds = Math.round((ms % 60_000) / 1000);
  return `${minutes}m${seconds.toString().padStart(2, "0")}s`;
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

function PlanCard({ step, index }: { step: PlanStep; index: number }) {
  const isActive = step.status === "running";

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
          <span className="text-[12.5px] font-semibold text-slate-800">{step.title}</span>
          <span className="mono truncate text-[10px] text-slate-400">{step.agentName}</span>
          <span className={`mono ml-auto shrink-0 text-[10px] font-medium ${STATUS_TONE[step.status]}`}>
            {STATUS_TEXT[step.status]}
            {step.durationMs ? ` · ${formatDuration(step.durationMs)}` : ""}
          </span>
        </div>

        <p className="mt-1 text-[11.5px] leading-relaxed text-slate-600">{step.description}</p>

        <div className="mt-1.5 flex flex-wrap items-center gap-1.5">
          <span className="chip bg-slate-50 text-slate-600 ring-slate-200">
            <Icon name="layers" className="h-2.5 w-2.5" />
            {step.artifactKind}
          </span>
          {step.dependsOn.length > 0 ? (
            <span className="mono text-[10px] text-slate-400">依赖 {step.dependsOn.join(", ")}</span>
          ) : (
            <span className="mono text-[10px] text-slate-400">无依赖</span>
          )}
          <span className="mono ml-auto text-[10px] text-slate-400">{step.stepId}</span>
        </div>
      </div>
    </div>
  );
}

interface CenterPanelProps {
  model: ModelId;
}

/** 中栏：上方对话区（消息流 + 输入框），下方 Plan-First 执行计划卡片列表。 */
export function CenterPanel({ model }: CenterPanelProps) {
  const [messages, setMessages] = useState<ChatMessage[]>(MESSAGES);
  const [draft, setDraft] = useState("");
  const listRef = useRef<HTMLDivElement>(null);

  const progress = useMemo(() => {
    const done = PLAN_STEPS.filter((step) => step.status === "done").length;
    return { done, total: PLAN_STEPS.length, percent: Math.round((done / PLAN_STEPS.length) * 100) };
  }, []);

  const modelLabel = MODELS.find((item) => item.id === model)?.label ?? model;

  const send = (text: string) => {
    const content = text.trim();
    if (!content) return;
    const at = new Date().toLocaleTimeString("zh-CN", { hour: "2-digit", minute: "2-digit" });
    const userMessage: ChatMessage = { id: `m-${Date.now()}`, role: "user", content, at };
    setMessages((prev) => [...prev, userMessage]);
    setDraft("");

    // 本地 mock 回执：不请求后端，仅演示消息流形态。
    window.setTimeout(() => {
      setMessages((prev) => [
        ...prev,
        {
          id: `m-${Date.now()}-ack`,
          role: "agent",
          agentName: "planning_master",
          content:
            "已收到（mock 回执）。这一步只验证 UI 与消息流；P4 接入 WebSocket 后，这里会显示真实的 agent.started / artifact.created 事件。",
          at: new Date().toLocaleTimeString("zh-CN", { hour: "2-digit", minute: "2-digit" }),
        },
      ]);
      listRef.current?.scrollTo({ top: listRef.current.scrollHeight, behavior: "smooth" });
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
              <Badge tone="amber" dot>
                运行中
              </Badge>
            </div>
            <div className="mono truncate text-[10px] text-slate-400">
              {PROJECT.runId} · plan-first v1 · 9 篇种子
            </div>
          </div>
        </div>

        <div className="flex items-center gap-2">
          <div className="hidden items-center gap-1.5 sm:flex">
            <div className="h-1.5 w-20 overflow-hidden rounded-full bg-slate-100">
              <div className="h-full rounded-full bg-blue-500 transition-all" style={{ width: `${progress.percent}%` }} />
            </div>
            <span className="mono text-[10px] text-slate-500">
              {progress.done}/{progress.total}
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
            <button
              type="button"
              onClick={() => send(draft)}
              disabled={!draft.trim()}
              className="btn btn-primary !px-3 !py-1"
            >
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
            <span className="mono text-[10px] text-slate-400">{progress.total} 步 · 1 步待审批</span>
          </div>
          <span className="mono text-[10px] text-slate-400">按拓扑序派发</span>
        </div>
        <div className="max-h-[34vh] space-y-2 overflow-y-auto px-3 pb-3">
          {PLAN_STEPS.map((step, index) => (
            <PlanCard key={step.stepId} step={step} index={index} />
          ))}
        </div>
      </section>
    </main>
  );
}
