import { useCallback, useEffect, useState } from "react";
import { Icon } from "../components/Icon";
import { Resizer } from "../components/Resizer";
import { CenterPanel } from "../panels/CenterPanel";
import { LeftPanel } from "../panels/LeftPanel";
import { RightPanel } from "../panels/RightPanel";
import { useWorkspace } from "../hooks/useWorkspace";
import { hasApiKey } from "../lib/llmConfig";
import { TopBar } from "./TopBar";

const DEFAULT_LEFT = 300;
const DEFAULT_RIGHT = 404;
const LEFT_RANGE = [248, 460] as const;
const RIGHT_RANGE = [320, 560] as const;
const MIN_CENTER = 420;
const STORAGE_KEY = "ai4s.workspace.widths";

const clamp = (value: number, min: number, max: number) => Math.min(Math.max(value, min), max);

function readWidths(): { left: number; right: number } {
  try {
    const raw = window.localStorage.getItem(STORAGE_KEY);
    if (raw) {
      const parsed = JSON.parse(raw) as { left?: number; right?: number };
      return {
        left: clamp(Number(parsed.left) || DEFAULT_LEFT, LEFT_RANGE[0], LEFT_RANGE[1]),
        right: clamp(Number(parsed.right) || DEFAULT_RIGHT, RIGHT_RANGE[0], RIGHT_RANGE[1]),
      };
    }
  } catch {
    /* localStorage 不可用（隐私模式）时静默降级为默认宽度 */
  }
  return { left: DEFAULT_LEFT, right: DEFAULT_RIGHT };
}

/**
 * 三栏工作台（step 4 接后端，step 7 状态机 + 模型配置 + 导出）。
 *
 * 布局：CSS Grid 内联列宽 —— `左栏 固定 | 手柄 8px | 中栏 1fr | 手柄 8px | 右栏 固定`。
 * 拖拽只改左右两栏 px，中栏吃掉剩余空间，窗口缩放不会挤扁内容；宽度写 localStorage。
 *
 * 数据：`useWorkspace` 统一管 `/agents`、`/search`、`/timeline`（拉一次）、`/ws/timeline`（常连）
 * 与状态机（`/plan`、`/run/start`、`/run/stop`、`/export`），任一步失败都回落 mock 并给出提示条。
 */
export function WorkspaceLayout() {
  const [{ left, right }, setWidths] = useState(readWidths);
  const [errorVisible, setErrorVisible] = useState(true);
  const workspace = useWorkspace();

  useEffect(() => {
    try {
      window.localStorage.setItem(STORAGE_KEY, JSON.stringify({ left, right }));
    } catch {
      /* 忽略配额/隐私模式错误 */
    }
  }, [left, right]);

  useEffect(() => {
    if (workspace.error) setErrorVisible(true);
  }, [workspace.error]);

  useEffect(() => {
    const onWindowResize = () => {
      const total = window.innerWidth;
      setWidths((prev) => ({
        left: clamp(prev.left, LEFT_RANGE[0], Math.min(LEFT_RANGE[1], total - MIN_CENTER - RIGHT_RANGE[0])),
        right: clamp(prev.right, RIGHT_RANGE[0], Math.min(RIGHT_RANGE[1], total - MIN_CENTER - LEFT_RANGE[0])),
      }));
    };
    window.addEventListener("resize", onWindowResize);
    return () => window.removeEventListener("resize", onWindowResize);
  }, []);

  const resizeLeft = useCallback((delta: number) => {
    setWidths((prev) => ({ ...prev, left: clamp(prev.left + delta, LEFT_RANGE[0], LEFT_RANGE[1]) }));
  }, []);

  const resizeRight = useCallback((delta: number) => {
    setWidths((prev) => ({ ...prev, right: clamp(prev.right - delta, RIGHT_RANGE[0], RIGHT_RANGE[1]) }));
  }, []);

  const resetLayout = useCallback(() => setWidths({ left: DEFAULT_LEFT, right: DEFAULT_RIGHT }), []);

  const { planFromTopic, approve, halt, again, search, exportArchive, saveLLM } = workspace;

  const handleSearch = useCallback(
    (keyword: string) => {
      void search(keyword);
    },
    [search],
  );
  const handleApprove = useCallback(() => {
    void approve();
  }, [approve]);
  const handleStop = useCallback(() => {
    void halt();
  }, [halt]);
  const handleExport = useCallback(() => {
    void exportArchive();
  }, [exportArchive]);
  const handleRestoreBranch = useCallback(() => {
    window.alert(
      "分支恢复（mock）：P6 接入后将从账本按 seq 重放 plan/v1 的事件，重建当前工作区状态（产物、待办、消息）。",
    );
  }, []);

  const llmLabel = hasApiKey(workspace.llm) ? `LLM · ${workspace.llm.model}` : "模板模式";

  return (
    <div className="flex h-full flex-col bg-slate-100">
      <TopBar
        connection={workspace.connection}
        live={workspace.live}
        stage={workspace.stage}
        doneCount={workspace.doneCount}
        totalSteps={workspace.steps.length}
        loading={workspace.loading}
        exporting={workspace.exporting}
        llm={workspace.llm}
        notice={workspace.notice}
        onApprove={handleApprove}
        onStop={handleStop}
        onAgain={again}
        onExport={handleExport}
        onSaveLLM={saveLLM}
        onRestoreBranch={handleRestoreBranch}
        onResetLayout={resetLayout}
      />

      {workspace.error && errorVisible && (
        <div className="flex shrink-0 items-start gap-2 border-b border-amber-200 bg-amber-50 px-4 py-1.5 text-[11px] text-amber-800">
          <Icon name="alert" className="mt-[1px] h-3.5 w-3.5 shrink-0" />
          <span className="min-w-0 flex-1 break-words">{workspace.error}</span>
          <button
            type="button"
            onClick={() => setErrorVisible(false)}
            className="mono shrink-0 text-[10px] text-amber-600 hover:underline"
          >
            隐藏
          </button>
        </div>
      )}

      <div className="min-h-0 flex-1 overflow-x-auto">
        <div
          className="grid h-full min-w-[900px]"
          style={{ gridTemplateColumns: `${left}px 8px minmax(${MIN_CENTER}px, 1fr) 8px ${right}px` }}
        >
          <LeftPanel
            papers={workspace.papers}
            meta={workspace.meta}
            searching={workspace.searching}
            live={workspace.live}
            onSearch={handleSearch}
          />
          <Resizer label="调整左栏宽度" onResize={resizeLeft} onReset={resetLayout} />
          <CenterPanel
            steps={workspace.steps}
            agents={workspace.agents}
            plan={workspace.plan}
            stage={workspace.stage}
            runId={workspace.runId}
            doneCount={workspace.doneCount}
            live={workspace.live}
            llmLabel={llmLabel}
            onPlan={planFromTopic}
          />
          <Resizer label="调整右栏宽度" onResize={resizeRight} onReset={resetLayout} />
          <RightPanel
            events={workspace.events}
            connection={workspace.connection}
            live={workspace.live}
            runId={workspace.runId}
            papers={workspace.papers}
          />
        </div>
      </div>
    </div>
  );
}
