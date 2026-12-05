import { useRef, useState } from "react";

interface ResizerProps {
  /** 拖拽增量（px），正值 = 向右 */
  onResize: (deltaX: number) => void;
  /** 无障碍名称，如「调整左栏宽度」 */
  label: string;
  /** 双击复位 */
  onReset?: () => void;
}

/**
 * 三栏之间的拖拽分隔条。
 *
 * 用 Pointer Events + `setPointerCapture`：鼠标拖出 8px 热区也不会丢事件，
 * 触屏/触控板同样可用；键盘 ←/→ 每次微调 16px，便于无鼠标验收。
 */
export function Resizer({ onResize, label, onReset }: ResizerProps) {
  const lastX = useRef(0);
  const [active, setActive] = useState(false);

  return (
    <div
      role="separator"
      aria-orientation="vertical"
      aria-label={label}
      tabIndex={0}
      title={`${label}（拖拽调整，双击复位，←/→ 微调）`}
      onPointerDown={(event) => {
        event.currentTarget.setPointerCapture(event.pointerId);
        lastX.current = event.clientX;
        setActive(true);
      }}
      onPointerMove={(event) => {
        if (!active) return;
        const delta = event.clientX - lastX.current;
        if (delta === 0) return;
        lastX.current = event.clientX;
        onResize(delta);
      }}
      onPointerUp={(event) => {
        setActive(false);
        if (event.currentTarget.hasPointerCapture(event.pointerId)) {
          event.currentTarget.releasePointerCapture(event.pointerId);
        }
      }}
      onPointerCancel={() => setActive(false)}
      onDoubleClick={() => onReset?.()}
      onKeyDown={(event) => {
        if (event.key === "ArrowLeft") {
          event.preventDefault();
          onResize(-16);
        } else if (event.key === "ArrowRight") {
          event.preventDefault();
          onResize(16);
        }
      }}
      className={[
        "group relative flex w-2 shrink-0 cursor-col-resize touch-none select-none items-center justify-center",
        "focus:outline-none focus-visible:ring-2 focus-visible:ring-blue-500",
        active ? "bg-blue-100" : "bg-transparent hover:bg-slate-200/70",
      ].join(" ")}
    >
      <span
        className={[
          "h-10 w-px rounded-full transition-all",
          active ? "bg-blue-500" : "bg-slate-300 group-hover:bg-slate-400",
        ].join(" ")}
      />
    </div>
  );
}
