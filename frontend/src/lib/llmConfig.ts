/**
 * 模型配置（step 7）。
 *
 * 只落在**本机 localStorage**，键名固定 `ai4s.llm.config`：
 * 随 `/plan`、`/run/start` 请求体的 `llm: { api_base, api_key, model }` 发给本机后端，
 * 不写账本、不进日志、不出本机。`api_key` 为空串时后端走规则模板（不调 LLM）。
 */

import type { LLMConfig } from "../types";

export const LLM_STORAGE_KEY = "ai4s.llm.config";

export const DEFAULT_LLM_CONFIG: LLMConfig = {
  api_base: "https://api.deepseek.com",
  api_key: "",
  model: "deepseek-chat",
};

/** 下拉候选（`<input list>` + `<datalist>`，也允许手填别的模型名）。 */
export const LLM_MODEL_OPTIONS = ["deepseek-chat", "deepseek-reasoner"] as const;

function asString(value: unknown): string {
  return typeof value === "string" ? value : "";
}

/**
 * 读取配置：localStorage 不可用（隐私模式/配额满）或内容损坏时静默回落默认值，
 * 保证设置弹窗与请求永远不会因为坏数据而炸掉。
 */
export function readLLMConfig(): LLMConfig {
  try {
    const raw = window.localStorage.getItem(LLM_STORAGE_KEY);
    if (!raw) return { ...DEFAULT_LLM_CONFIG };
    const parsed: unknown = JSON.parse(raw);
    if (typeof parsed !== "object" || parsed === null) return { ...DEFAULT_LLM_CONFIG };
    const record = parsed as Record<string, unknown>;
    return {
      api_base: asString(record.api_base).trim() || DEFAULT_LLM_CONFIG.api_base,
      api_key: asString(record.api_key).trim(),
      model: asString(record.model).trim() || DEFAULT_LLM_CONFIG.model,
    };
  } catch {
    return { ...DEFAULT_LLM_CONFIG };
  }
}

export function writeLLMConfig(config: LLMConfig): void {
  try {
    window.localStorage.setItem(
      LLM_STORAGE_KEY,
      JSON.stringify({
        api_base: config.api_base.trim() || DEFAULT_LLM_CONFIG.api_base,
        api_key: config.api_key.trim(),
        model: config.model.trim() || DEFAULT_LLM_CONFIG.model,
      }),
    );
  } catch {
    /* 隐私模式/配额满：只影响"记住配置"，本次会话内的内存配置仍可用 */
  }
}

/** 是否配置了 Key：决定顶栏徽标显示 `LLM · <model>` 还是「模板模式」。 */
export function hasApiKey(config: LLMConfig): boolean {
  return config.api_key.trim().length > 0;
}
