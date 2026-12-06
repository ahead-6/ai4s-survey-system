import { useEffect, useState } from "react";
import { DEFAULT_LLM_CONFIG, LLM_MODEL_OPTIONS } from "../lib/llmConfig";
import type { LLMConfig } from "../types";
import { Icon } from "./Icon";
import { Modal } from "./Modal";

interface LLMSettingsDialogProps {
  open: boolean;
  /** 当前生效配置（打开时用它回填，避免上次未保存的草稿残留） */
  config: LLMConfig;
  onClose: () => void;
  onSave: (config: LLMConfig) => void;
}

const INPUT_CLASS =
  "w-full rounded-lg border border-slate-200 bg-white px-2.5 py-1.5 font-mono text-[11.5px] text-slate-800 " +
  "placeholder:text-slate-400 focus:border-blue-400 focus:outline-none focus:ring-2 focus:ring-blue-100";

const LABEL_CLASS = "mb-1 flex items-baseline gap-1.5 text-[11px] font-semibold text-slate-600";

/**
 * 模型设置弹窗（step 7）。
 *
 * 只把配置写进 `localStorage["ai4s.llm.config"]`，由 `useWorkspace` 随 `/plan`、`/run/start`
 * 的 `llm` 字段发给本机后端。Key 为空时后端走规则模板。
 */
export function LLMSettingsDialog({ open, config, onClose, onSave }: LLMSettingsDialogProps) {
  const [draft, setDraft] = useState<LLMConfig>(config);
  const [showKey, setShowKey] = useState(false);

  useEffect(() => {
    if (!open) return;
    setDraft(config);
    setShowKey(false);
  }, [open, config]);

  const hasKey = draft.api_key.trim().length > 0;

  const submit = () => {
    onSave({
      api_base: draft.api_base.trim() || DEFAULT_LLM_CONFIG.api_base,
      api_key: draft.api_key.trim(),
      model: draft.model.trim() || DEFAULT_LLM_CONFIG.model,
    });
    onClose();
  };

  return (
    <Modal
      open={open}
      title="⚙️ 模型设置"
      subtitle="只存本机 localStorage · 随请求头发给本机后端"
      onClose={onClose}
      footer={
        <>
          <button
            type="button"
            onClick={() => {
              onSave({ ...draft, api_base: draft.api_base.trim() || DEFAULT_LLM_CONFIG.api_base, api_key: "" });
              onClose();
            }}
            className="btn btn-ghost"
            title="清空 API Key 并保存：后端改走规则模板（不调用 LLM）"
          >
            清除 Key
          </button>
          <button type="button" onClick={onClose} className="btn btn-ghost">
            取消
          </button>
          <button type="button" onClick={submit} className="btn btn-primary !px-3">
            <Icon name="check" className="h-3.5 w-3.5" />
            保存
          </button>
        </>
      }
    >
      <form
        className="space-y-3"
        onSubmit={(event) => {
          event.preventDefault();
          submit();
        }}
      >
        <label className="block">
          <span className={LABEL_CLASS}>
            API Base URL
            <span className="mono font-normal text-[10px] text-slate-400">兼容 OpenAI 协议</span>
          </span>
          <input
            type="url"
            value={draft.api_base}
            onChange={(event) => setDraft((prev) => ({ ...prev, api_base: event.target.value }))}
            placeholder={DEFAULT_LLM_CONFIG.api_base}
            spellCheck={false}
            autoComplete="off"
            autoFocus
            className={INPUT_CLASS}
          />
        </label>

        <label className="block">
          <span className={LABEL_CLASS}>
            API Key
            <span className="mono font-normal text-[10px] text-slate-400">{hasKey ? "已配置" : "空 = 规则模板"}</span>
          </span>
          <span className="relative flex items-center">
            <input
              type={showKey ? "text" : "password"}
              value={draft.api_key}
              onChange={(event) => setDraft((prev) => ({ ...prev, api_key: event.target.value }))}
              placeholder="sk-…（留空则后端用规则模板生成计划）"
              spellCheck={false}
              autoComplete="off"
              className={`${INPUT_CLASS} pr-12`}
            />
            <button
              type="button"
              onClick={() => setShowKey((value) => !value)}
              className="mono absolute right-1.5 rounded px-1.5 py-0.5 text-[10px] text-slate-500 hover:bg-slate-100 hover:text-slate-700"
              aria-label={showKey ? "隐藏 API Key" : "显示 API Key"}
            >
              {showKey ? "隐藏" : "显示"}
            </button>
          </span>
        </label>

        <label className="block">
          <span className={LABEL_CLASS}>
            模型
            <span className="mono font-normal text-[10px] text-slate-400">可从下拉选，也可手填</span>
          </span>
          <input
            list="ai4s-llm-models"
            value={draft.model}
            onChange={(event) => setDraft((prev) => ({ ...prev, model: event.target.value }))}
            placeholder={DEFAULT_LLM_CONFIG.model}
            spellCheck={false}
            autoComplete="off"
            className={INPUT_CLASS}
          />
          <datalist id="ai4s-llm-models">
            {LLM_MODEL_OPTIONS.map((model) => (
              <option key={model} value={model} />
            ))}
          </datalist>
        </label>

        <div
          className={`mono rounded-lg border px-2.5 py-1.5 text-[10px] leading-relaxed ${
            hasKey ? "border-emerald-200 bg-emerald-50 text-emerald-700" : "border-slate-200 bg-slate-50 text-slate-500"
          }`}
        >
          {hasKey ? (
            <span className="flex items-center gap-1.5">
              <span className="h-1.5 w-1.5 rounded-full bg-emerald-500" />
              当前模式：LLM 生成计划（{draft.model.trim() || DEFAULT_LLM_CONFIG.model}）
            </span>
          ) : (
            <span className="flex items-center gap-1.5">
              <span className="h-1.5 w-1.5 rounded-full bg-slate-400" />
              当前模式：模板模式 —— 未配置 API Key 时后端用规则模板生成
            </span>
          )}
        </div>

        <p className="flex items-start gap-1.5 text-[10px] leading-relaxed text-slate-400">
          <Icon name="shield" className="mt-[1px] h-3 w-3 shrink-0 text-slate-400" />
          Key 只存在本机 localStorage，随请求头发给本机后端，不写入账本/日志
        </p>

        {/* 回车即保存；按钮在 footer 里，type=button，不会重复提交 */}
        <button type="submit" className="hidden" aria-hidden="true" tabIndex={-1} />
      </form>
    </Modal>
  );
}
