import { useEffect, type ReactNode } from "react";
import { Icon } from "./Icon";

interface ModalProps {
  open: boolean;
  title: string;
  subtitle?: string;
  onClose: () => void;
  children: ReactNode;
  footer?: ReactNode;
  /** 面板最大宽度，默认 520px；表单类弹窗可放宽 */
  widthClass?: string;
}

/**
 * 居中弹窗（无依赖，纯 Tailwind）。
 *
 * 关闭方式三选一：右上角 ✕ / 点遮罩 / ESC。遮罩用 `onMouseDown` + `target === currentTarget`
 * 判断，避免在输入框里按下鼠标、拖到遮罩上松开时被误关。
 */
export function Modal({ open, title, subtitle, onClose, children, footer, widthClass = "max-w-[520px]" }: ModalProps) {
  useEffect(() => {
    if (!open) return;
    const onKeyDown = (event: KeyboardEvent) => {
      if (event.key === "Escape") {
        event.stopPropagation();
        onClose();
      }
    };
    window.addEventListener("keydown", onKeyDown);
    return () => window.removeEventListener("keydown", onKeyDown);
  }, [open, onClose]);

  if (!open) return null;

  return (
    <div
      role="presentation"
      className="fixed inset-0 z-50 flex items-center justify-center bg-slate-900/50 p-4 backdrop-blur-[2px]"
      onMouseDown={(event) => {
        if (event.target === event.currentTarget) onClose();
      }}
    >
      <div
        role="dialog"
        aria-modal="true"
        aria-label={title}
        className={`w-full ${widthClass} animate-fade-up overflow-hidden rounded-2xl border border-slate-200 bg-white shadow-2xl`}
      >
        <div className="flex items-start gap-2 border-b border-slate-200 px-4 py-3">
          <div className="min-w-0 flex-1">
            <h2 className="text-[13px] font-semibold text-slate-800">{title}</h2>
            {subtitle && <p className="mono mt-0.5 truncate text-[10px] text-slate-400">{subtitle}</p>}
          </div>
          <button
            type="button"
            onClick={onClose}
            aria-label="关闭"
            title="关闭（ESC）"
            className="rounded-md p-1 text-slate-400 hover:bg-slate-100 hover:text-slate-700"
          >
            <Icon name="close" className="h-4 w-4" />
          </button>
        </div>

        <div className="px-4 py-3">{children}</div>

        {footer && (
          <div className="flex items-center justify-end gap-2 border-t border-slate-200 bg-slate-50 px-4 py-2.5">{footer}</div>
        )}
      </div>
    </div>
  );
}
