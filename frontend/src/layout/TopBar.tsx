import { useState } from "react";
import { Icon } from "../components/Icon";
import { LLMSettingsDialog } from "../components/LLMSettingsDialog";
import { PROJECT } from "../data/mock";
import { hasApiKey } from "../lib/llmConfig";
import type { ConnectionStatus, LLMConfig, WorkspaceStage } from "../types";

interface TopBarProps {
  connection: ConnectionStatus;
  live: boolean;
  stage: WorkspaceStage;
  doneCount: number;
  totalSteps: number;
  loading: boolean;
  exporting: boolean;
  llm: LLMConfig;
  /** 操作后的轻提示（已保存 / 已导出 …），3 秒后自动消失 */
  notice: string | null;
  onApprove: () => void;
  onStop: () => void;
  onAgain: () => void;
  onExport: () => void;
  onSaveLLM: (config: LLMConfig) => void;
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

const STAGE_HINT: Record<WorkspaceStage, string> = {
  idle: "先在下方输入综述需求，自动生成 5 步计划",
  planning: "正在请求 POST /plan 生成计划…",
  planned: "计划已就绪，点此审批并启动真实编排",
  running: "运行中：POST /run/start 已派发子智能体",
  done: "本次运行已结束，点此清空并重新输入需求",
};

/**
 * 顶部栏：项目 / 连接状态 / 模型配置徽标 / 导出综述 / 状态机主按钮（等待需求 → 规划中 →
 * 计划审批 → 停止运行 → 再次运行）/ 分支恢复。
 */
export function TopBar({
  connection,
  live,
  stage,
  doneCount,
  totalSteps,
  loading,
  exporting,
  llm,
  notice,
  onApprove,
  onStop,
  onAgain,
  onExport,
  onSaveLLM,
  onRestoreBranch,
  onResetLayout,
}: TopBarProps) {
  const [settingsOpen, setSettingsOpen] = useState(false);
  const keyed = hasApiKey(llm);

  return (
    <header className="relative flex h-14 shrink-0 items-center gap-3 border-b border-slate-800 bg-rail-900 px-4 text-slate-100">
      <div className="flex shrink-0 items-center gap-2.5">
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
          className="mono hidden items-center gap-1 rounded-md px-2 py-1 text-[10px] text-slate-400 hover:bg-slate-800 hover:text-slate-200 2xl:inline-flex"
          title="恢复三栏默认宽度"
        >
          <Icon name="layers" className="h-3 w-3" />
          布局复位
        </button>

        <span
          className="mono hidden items-center gap-1.5 rounded-md border border-slate-700 bg-slate-800/60 px-2 py-1 text-[10px] text-slate-300 2xl:flex"
          title={`${CONNECTION_TEXT[connection]}（/ws/timeline）`}
        >
          <span className={`h-1.5 w-1.5 rounded-full ${CONNECTION_DOT[connection]}`} />
          {CONNECTION_TEXT[connection]}
        </span>

        <span
          className={`mono hidden items-center gap-1.5 rounded-md border px-2 py-1 text-[10px] lg:flex ${
            live
              ? "border-emerald-800 bg-emerald-950/40 text-emerald-300"
              : "border-amber-800 bg-amber-950/40 text-amber-300"
          }`}
          title={live ? "数据来自后端接口" : "后端未连接，显示 mock 兜底数据"}
        >
          {live ? "live 数据" : "mock 兜底"}
        </span>

        {/* 模型配置徽标：有 Key → LLM · <model>（绿点）；无 Key → 模板模式（灰点） */}
        <span
          className={`mono flex items-center gap-1.5 rounded-md border px-2 py-1 text-[10px] ${
            keyed
              ? "border-emerald-800 bg-emerald-950/40 text-emerald-300"
              : "border-slate-700 bg-slate-800/60 text-slate-400"
          }`}
          title={
            keyed
              ? `当前用 LLM 生成计划（${llm.model}）· 点「模型设置」可改`
              : "未配置 API Key 时后端用规则模板生成计划（点「模型设置」配置）"
          }
        >
          <span className={`h-1.5 w-1.5 rounded-full ${keyed ? "bg-emerald-400" : "bg-slate-500"}`} />
          {keyed ? `LLM · ${llm.model}` : "模板模式"}
        </span>

        <button
          type="button"
          onClick={() => setSettingsOpen(true)}
          className="btn btn-dark"
          title="配置 API Base / API Key / 模型（只存本机 localStorage）"
        >
          <Icon name="settings" className="h-3.5 w-3.5" />
          <span className="hidden md:inline">模型设置</span>
        </button>

        <button
          type="button"
          onClick={onExport}
          disabled={exporting}
          className="btn btn-dark"
          title={
            stage === "running"
              ? "运行中也可导出（后端打包当前 run 的产物）"
              : "GET /export 下载综述 zip（无当前 run 时后端取最近一次）"
          }
        >
          <Icon name="download" className={`h-3.5 w-3.5 ${exporting ? "animate-pulse" : ""}`} />
          <span className="hidden sm:inline">{exporting ? "导出中…" : "导出综述"}</span>
        </button>

        {/* 主按钮：由状态机驱动，不再用 runId 猜"是否跑过" */}
        {stage === "running" ? (
          <button
            type="button"
            onClick={onStop}
            className="btn bg-rose-500 text-white hover:bg-rose-400"
            title="停止当前运行（POST /run/stop，已写入账本的事件保留）"
          >
            <Icon name="spinner" className="h-3.5 w-3.5 animate-spin" />
            停止运行
            <span className="mono ml-0.5 rounded bg-black/20 px-1 text-[10px]">
              {doneCount}/{totalSteps}
            </span>
          </button>
        ) : stage === "planned" ? (
          <button
            type="button"
            onClick={onApprove}
            className="btn bg-blue-600 text-white hover:bg-blue-500"
            title="审批计划并启动真实编排（POST /run/start → PlanningMasterAgent 派发子智能体）"
          >
            <Icon name="check" className="h-3.5 w-3.5" />
            计划审批
            <span className="ml-0.5 rounded-full bg-amber-400 px-1.5 text-[10px] font-bold text-slate-900">1</span>
          </button>
        ) : stage === "planning" ? (
          <button type="button" disabled className="btn bg-slate-700 text-slate-200" title={STAGE_HINT.planning}>
            <Icon name="spinner" className="h-3.5 w-3.5 animate-spin" />
            规划中…
          </button>
        ) : stage === "done" ? (
          <button type="button" onClick={onAgain} className="btn bg-blue-600 text-white hover:bg-blue-500" title={STAGE_HINT.done}>
            <Icon name="play" className="h-3.5 w-3.5" />
            再次运行
            <span className="mono ml-0.5 rounded bg-black/20 px-1 text-[10px]">
              {doneCount}/{totalSteps}
            </span>
          </button>
        ) : (
          <button type="button" disabled className="btn bg-slate-700 text-slate-300" title={STAGE_HINT.idle}>
            <Icon name="circle" className="h-3.5 w-3.5" />
            等待需求
          </button>
        )}

        <button
          type="button"
          onClick={onRestoreBranch}
          className="btn btn-dark hidden 2xl:inline-flex"
          title="从历史分支恢复工作区（mock）"
        >
          <Icon name="branch" className="h-3.5 w-3.5" />
          分支恢复
        </button>
      </div>

      {/* 轻提示：顶栏浮动 toast（保存配置 / 导出完成），3.2 秒后自动消失 */}
      {notice && (
        <div
          role="status"
          aria-live="polite"
          className="animate-fade-up absolute right-4 top-[52px] z-40 flex items-center gap-1.5 rounded-lg border border-emerald-200 bg-emerald-50 px-2.5 py-1 text-[11px] font-medium text-emerald-800 shadow-card"
        >
          <Icon name="check" className="h-3 w-3" />
          {notice}
        </div>
      )}

      {loading && (
        <span className="mono absolute right-4 top-[52px] z-30 rounded bg-slate-800/90 px-2 py-0.5 text-[10px] text-slate-300">
          初始化中…
        </span>
      )}

      <LLMSettingsDialog open={settingsOpen} config={llm} onClose={() => setSettingsOpen(false)} onSave={onSaveLLM} />
    </header>
  );
}
