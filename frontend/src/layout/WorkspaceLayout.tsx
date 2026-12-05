import { useCallback, useEffect, useState } from "react";
import { Resizer } from "../components/Resizer";
import { CenterPanel } from "../panels/CenterPanel";
import { LeftPanel } from "../panels/LeftPanel";
import { RightPanel } from "../panels/RightPanel";
import type { ModelId } from "../data/mock";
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
 * 三栏工作台骨架。
 *
 * 宽度用 CSS Grid 内联列宽控制：`左栏 固定 | 手柄 8px | 中栏 1fr | 手柄 8px | 右栏 固定`。
 * 拖拽只改左右两栏的 px 值，中栏始终吃掉剩余空间，因此窗口缩放时不会挤压内容。
 * 宽度写入 localStorage，刷新后保持；顶部「布局复位」或双击手柄回默认。
 */
export function WorkspaceLayout() {
  const [{ left, right }, setWidths] = useState(readWidths);
  const [model, setModel] = useState<ModelId>("deepseek-chat");
  const [approvalPending, setApprovalPending] = useState(true);

  useEffect(() => {
    try {
      window.localStorage.setItem(STORAGE_KEY, JSON.stringify({ left, right }));
    } catch {
      /* 忽略配额/隐私模式错误 */
    }
  }, [left, right]);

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

  // step 3 的全部交互都是本地状态：审批按钮只切换显示，不调用 /plan 或账本接口。
  const handleApprove = useCallback(() => setApprovalPending(false), []);
  const handleRestoreBranch = useCallback(() => {
    window.alert("分支恢复（mock）：P4 接入后将从账本重放 plan/v1 的 8 条事件，重建成当前工作区状态。");
  }, []);

  return (
    <div className="flex h-full flex-col bg-slate-100">
      <TopBar
        model={model}
        onModelChange={setModel}
        approvalPending={approvalPending}
        onApprove={handleApprove}
        onRestoreBranch={handleRestoreBranch}
        onResetLayout={resetLayout}
      />

      <div className="min-h-0 flex-1 overflow-x-auto">
        <div
          className="grid h-full min-w-[900px]"
          style={{ gridTemplateColumns: `${left}px 8px minmax(${MIN_CENTER}px, 1fr) 8px ${right}px` }}
        >
          <LeftPanel />
          <Resizer label="调整左栏宽度" onResize={resizeLeft} onReset={resetLayout} />
          <CenterPanel model={model} />
          <Resizer label="调整右栏宽度" onResize={resizeRight} onReset={resetLayout} />
          <RightPanel />
        </div>
      </div>
    </div>
  );
}
