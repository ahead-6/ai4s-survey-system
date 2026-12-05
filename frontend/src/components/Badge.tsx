import type { ReactNode } from "react";
import type { Category, SourceType } from "../types";

export type Tone = "blue" | "violet" | "emerald" | "amber" | "slate" | "rose";

const TONE_LIGHT: Record<Tone, string> = {
  blue: "bg-blue-50 text-blue-700 ring-blue-200",
  violet: "bg-violet-50 text-violet-700 ring-violet-200",
  emerald: "bg-emerald-50 text-emerald-700 ring-emerald-200",
  amber: "bg-amber-50 text-amber-700 ring-amber-200",
  slate: "bg-slate-100 text-slate-600 ring-slate-200",
  rose: "bg-rose-50 text-rose-700 ring-rose-200",
};

const TONE_DARK = "bg-white/[0.07] text-slate-200 ring-white/10";

const DOT: Record<Tone, string> = {
  blue: "bg-blue-400",
  violet: "bg-violet-400",
  emerald: "bg-emerald-400",
  amber: "bg-amber-400",
  slate: "bg-slate-400",
  rose: "bg-rose-400",
};

export const CATEGORY_TONE: Record<Category, Tone> = {
  显式压缩: "blue",
  隐式压缩: "violet",
  智能体场景特化: "amber",
  评估基准: "emerald",
};

export const SOURCE_TONE: Record<SourceType, Tone> = {
  期刊会议: "blue",
  预印本: "violet",
  综述: "emerald",
  中文核心: "amber",
  标准: "slate",
  白皮书: "slate",
  专著: "rose",
};

/** 线上数据是自由字符串（DB 里可能新增枚举值），查不到时统一回落 slate，避免出现 `undefined` 类名。 */
export function categoryTone(category: string): Tone {
  return CATEGORY_TONE[category as Category] ?? "slate";
}

export function sourceTone(sourceType: string): Tone {
  return SOURCE_TONE[sourceType as SourceType] ?? "slate";
}

interface BadgeProps {
  tone?: Tone;
  /** 深色左栏用 true：半透明底 + 彩色圆点，避免亮色块刺眼 */
  dark?: boolean;
  dot?: boolean;
  className?: string;
  children: ReactNode;
}

export function Badge({ tone = "slate", dark = false, dot = false, className = "", children }: BadgeProps) {
  return (
    <span className={`chip ${dark ? TONE_DARK : TONE_LIGHT[tone]} ${className}`}>
      {dot && <span className={`h-1.5 w-1.5 shrink-0 rounded-full ${DOT[tone]}`} />}
      {children}
    </span>
  );
}
