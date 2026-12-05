import { Icon } from "../components/Icon";
import { MODELS, PROJECT, type ModelId } from "../data/mock";

interface TopBarProps {
  model: ModelId;
  onModelChange: (model: ModelId) => void;
  approvalPending: boolean;
  onApprove: () => void;
  onRestoreBranch: () => void;
  onResetLayout: () => void;
}

/** 顶部栏：项目标识 + 模型选择 + 计划审批 + 分支恢复。全部为本地交互，不请求后端。 */
export function TopBar({ model, onModelChange, approvalPending, onApprove, onRestoreBranch, onResetLayout }: TopBarProps) {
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

        <span className="mono flex items-center gap-1.5 rounded-md border border-slate-700 bg-slate-800/60 px-2 py-1 text-[10px] text-slate-400">
          <span className="h-1.5 w-1.5 rounded-full bg-amber-400" />
          mock 数据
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

        <button
          type="button"
          onClick={onApprove}
          disabled={!approvalPending}
          className={[
            "btn",
            approvalPending
              ? "bg-blue-600 text-white hover:bg-blue-500"
              : "cursor-default border border-slate-700 bg-slate-800 text-slate-400",
          ].join(" ")}
          title="审批当前执行计划（Plan-First 闸门）"
        >
          <Icon name={approvalPending ? "check" : "shield"} className="h-3.5 w-3.5" />
          {approvalPending ? "计划审批" : "已审批"}
          {approvalPending && (
            <span className="ml-0.5 rounded-full bg-amber-400 px-1.5 text-[10px] font-bold text-slate-900">1</span>
          )}
        </button>

        <button type="button" onClick={onRestoreBranch} className="btn btn-dark" title="从历史分支恢复工作区（mock）">
          <Icon name="branch" className="h-3.5 w-3.5" />
          分支恢复
        </button>
      </div>
    </header>
  );
}
