import type { ReactNode } from "react";

/** 内联 SVG 图标集（无外部字体/图标包依赖，离线可用）。 */
export type IconName =
  | "check"
  | "spinner"
  | "circle"
  | "alert"
  | "shield"
  | "send"
  | "chevron"
  | "folder"
  | "file"
  | "workflow"
  | "book"
  | "sparkles"
  | "search"
  | "code"
  | "branch"
  | "play"
  | "layers"
  | "plus"
  | "clock";

const PATHS: Record<IconName, ReactNode> = {
  check: <path d="M20 6 9 17l-5-5" />,
  spinner: <path d="M21 12a9 9 0 1 1-6.2-8.56" />,
  circle: <circle cx="12" cy="12" r="8" />,
  alert: (
    <>
      <circle cx="12" cy="12" r="9" />
      <path d="M12 8v4" />
      <path d="M12 16h.01" />
    </>
  ),
  shield: <path d="M12 3.5 19 6v5.5c0 4.3-3 7.4-7 9-4-1.6-7-4.7-7-9V6l7-2.5Z" />,
  send: (
    <>
      <path d="M22 2 11 13" />
      <path d="M22 2l-7 20-4-9-9-4 20-7Z" />
    </>
  ),
  chevron: <path d="m6 9 6 6 6-6" />,
  folder: <path d="M3 7a2 2 0 0 1 2-2h4l2 2h8a2 2 0 0 1 2 2v8a2 2 0 0 1-2 2H5a2 2 0 0 1-2-2V7Z" />,
  file: (
    <>
      <path d="M14 3v5h5" />
      <path d="M19 21H5a2 2 0 0 1-2-2V5a2 2 0 0 1 2-2h9l5 5v11a2 2 0 0 1-2 2Z" />
    </>
  ),
  workflow: (
    <>
      <rect x="3" y="4" width="6" height="5" rx="1.5" />
      <rect x="15" y="15" width="6" height="5" rx="1.5" />
      <path d="M6 9v4a2 2 0 0 0 2 2h7" />
    </>
  ),
  book: (
    <>
      <path d="M4 5a2 2 0 0 1 2-2h13v18H6a2 2 0 0 1-2-2V5Z" />
      <path d="M8 3v18" />
    </>
  ),
  sparkles: (
    <>
      <path d="M12 4l1.7 4.3L18 10l-4.3 1.7L12 16l-1.7-4.3L6 10l4.3-1.7L12 4Z" />
      <path d="M18.5 15.5l.8 2 2 .8-2 .8-.8 2-.8-2-2-.8 2-.8.8-2Z" />
    </>
  ),
  search: (
    <>
      <circle cx="11" cy="11" r="7" />
      <path d="m20 20-3.6-3.6" />
    </>
  ),
  code: <path d="m9 8-4 4 4 4M15 8l4 4-4 4" />,
  branch: (
    <>
      <circle cx="6.5" cy="6" r="2.5" />
      <circle cx="6.5" cy="18" r="2.5" />
      <circle cx="17.5" cy="8" r="2.5" />
      <path d="M6.5 8.5v7M17.5 10.5c0 3.5-5 3.5-8.5 5" />
    </>
  ),
  play: <path d="m8 5 11 7-11 7V5Z" />,
  layers: (
    <>
      <path d="m12 3 9 5-9 5-9-5 9-5Z" />
      <path d="m3 13 9 5 9-5" />
    </>
  ),
  plus: <path d="M12 5v14M5 12h14" />,
  clock: (
    <>
      <circle cx="12" cy="12" r="8.5" />
      <path d="M12 7.5V12l3 2" />
    </>
  ),
};

interface IconProps {
  name: IconName;
  className?: string;
}

export function Icon({ name, className = "h-4 w-4" }: IconProps) {
  return (
    <svg
      viewBox="0 0 24 24"
      fill="none"
      stroke="currentColor"
      strokeWidth={1.7}
      strokeLinecap="round"
      strokeLinejoin="round"
      className={className}
      aria-hidden="true"
      focusable="false"
    >
      {PATHS[name]}
    </svg>
  );
}

/** 状态图标：把 PlanStep/EventLevel 映射到「图标 + 颜色 + 文案」。 */
export function StatusIcon({ status, className = "h-4 w-4" }: { status: string; className?: string }) {
  switch (status) {
    case "done":
    case "success":
      return <Icon name="check" className={`${className} text-emerald-600`} />;
    case "running":
      return <Icon name="spinner" className={`${className} animate-spin text-blue-600`} />;
    case "failed":
    case "error":
      return <Icon name="alert" className={`${className} text-rose-600`} />;
    case "blocked":
    case "warn":
      return <Icon name="shield" className={`${className} text-amber-600`} />;
    default:
      return <Icon name="circle" className={`${className} text-slate-300`} />;
  }
}
