import { Icon } from "../components/Icon";
import { MODELS, PROJECT, type ModelId } from "../data/mock";
import type { ConnectionStatus } from "../types";

interface TopBarProps {
  model: ModelId;
  onModelChange: (model: ModelId) => void;
  connection: ConnectionStatus;
  live: boolean;
  running: boolean;
  started: boolean;
  doneCount: number;
  totalSteps: number;
  loading: boolean;
  onRun: () => void;
  onStop: () => void;
  onRestoreBranch: () => void;
  onResetLayout: () => void;
}

const CONNECTION_TEXT: Record<ConnectionStatus, string> = {
  open: "事件流已连接",
  connecting: "事件流连接中",
  closed: "事件流已断开",
};

const CONNECTION_DOT: Record<ConnectionStatus, string> = {
  open: "bg-emerald-400",
  connecting: "bg-amber-400 animate-pulse",
  closed: "bg-rose-400",
};

/** 顶部栏：模型选择 + 计划审批（真实触发 /run/start）+ 分支恢复 + 连接状态。 */
export function TopBar({
  model,
  onModelChange,
  connection,
  live,
  running,
  started,
  doneCount,
  totalSteps,
  loading,
  onRun,
  onStop,
  onRestoreBranch,
  onResetLayout,
}: TopBarProps) {
  return (
    <header className="flex h-14 shrink-0 items-center gap-3 border-b border-slate-800 bg-rail-900 px-4 text-slate-100">
      <div className="flex items-center gap-2.5">
        <span className="flex h-8 w-8 items-center justify-center rounded-lg bg-gradient-to-br from-blue-500 to-indigo-600 shadow-lg shadow-blue-900/40">
          <Icon name="sparkles" className="h-4 w-4 text-white" />
        </span>
        <div className="leading-tight">
          <div className="text-[13px] font-semibold tracking-tight">AI4S Workbench</div>
          <div className="mono text-[10px] text-slate-500">survey · plan-first</div>
        </div>
      </div>

      <span className="mx-1 h-6 w-px bg-slate-800" />

      <div className="flex min-w-0 items-center gap-2">
        <span className="truncate text-[13px] font-medium text-slate-200">{PROJECT.name}</span>
        <span className="chip bg-slate-800/80 text-slate-300 ring-slate-700">
          <Icon name="branch" className="h-3 w-3" />
          {PROJECT.branch}
        </span>
      </div>

      <div className="ml-auto flex items-center gap-2">
        <button
          type="button"
          onClick={onResetLayout}
          className="mono hidden items-center gap-1 rounded-md px-2 py-1 text-[10px] text-slate-400 hover:bg-slate-800 hover:text-slate-200 md:inline-flex"
          title="恢复三栏默认宽度"
        >
          <Icon name="layers" className="h-3 w-3" />
          布局复位
        </button>

        <span
          className="mono flex items-center gap-1.5 rounded-md border border-slate-700 bg-slate-800/60 px-2 py-1 text-[10px] text-slate-300"
          title={`${CONNECTION_TEXT[connection]}（/ws/timeline）`}
        >
          <span className={`h-1.5 w-1.5 rounded-full ${CONNECTION_DOT[connection]}`} />
          {CONNECTION_TEXT[connection]}
        </span>

        <span
          className={`mono hidden items-center gap-1.5 rounded-md border px-2 py-1 text-[10px] sm:flex ${
            live
              ? "border-emerald-800 bg-emerald-950/40 text-emerald-300"
              : "border-amber-800 bg-amber-950/40 text-amber-300"
          }`}
          title={live ? "数据来自后端接口" : "后端未连接，显示 mock 兜底数据"}
        >
          {live ? "live 数据" : "mock 兜底"}
        </span>

        <label className="relative flex items-center">
          <span className="sr-only">选择模型</span>
          <select
            value={model}
            onChange={(event) => onModelChange(event.target.value as ModelId)}
            className="appearance-none rounded-lg border border-slate-700 bg-slate-800 py-1.5 pl-2.5 pr-7 text-xs text-slate-200 hover:border-slate-600 focus:border-blue-500 focus:outline-none"
          >
            {MODELS.map((item) => (
              <option key={item.id} value={item.id}>
                {item.label} · {item.note}
              </option>
            ))}
          </select>
          <Icon name="chevron" className="pointer-events-none absolute right-2 h-3 w-3 text-slate-400" />
        </label>

        {running ? (
          <button
            type="button"
            onClick={onStop}
            className="btn bg-rose-500 text-white hover:bg-rose-400"
            title="停止演示运行（POST /run/stop）"
          >
            <Icon name="spinner" className="h-3.5 w-3.5 animate-spin" />
            停止运行
            <span className="mono ml-0.5 rounded bg-black/20 px-1 text-[10px]">
              {doneCount}/{totalSteps}
            </span>
          </button>
        ) : (
          <button
            type="button"
            onClick={onRun}
            disabled={loading}
            className="btn bg-blue-600 text-white hover:bg-blue-500"
            title="审批计划并启动演示运行（POST /run/start）"
          >
            <Icon name={started ? "play" : "check"} className="h-3.5 w-3.5" />
            {started ? "再次运行" : "计划审批"}
            {!started && <span className="ml-0.5 rounded-full bg-amber-400 px-1.5 text-[10px] font-bold text-slate-900">1</span>}
            {started && (
              <span className="mono ml-0.5 rounded bg-black/20 px-1 text-[10px]">
                {doneCount}/{totalSteps}
              </span>
            )}
          </button>
        )}

        <button type="button" onClick={onRestoreBranch} className="btn btn-dark" title="从历史分支恢复工作区（mock）">
          <Icon name="branch" className="h-3.5 w-3.5" />
          分支恢复
        </button>
      </div>
    </header>
  );
}
