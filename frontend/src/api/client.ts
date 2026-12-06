/**
 * 后端 API 客户端（step 4）。
 *
 * - REST 用原生 `fetch`，WebSocket 用原生 `WebSocket`，**不新增任何 npm 依赖**。
 * - 基址默认 `http://127.0.0.1:8000`，可用环境变量 `VITE_API_BASE` 覆盖（部署到别的机器时）。
 * - 所有失败都抛 `Error`，由 `useWorkspace` 统一转成"mock 兜底 + 顶部提示"，页面不会白屏。
 * - step 7：`/plan`、`/run/start` 支持随请求体带 `llm` 配置；新增 `GET /export` 二进制下载。
 */

import type {
  Agent,
  ConnectionStatus,
  LLMConfig,
  PlanResponse,
  RunStartResponse,
  SearchMeta,
  Paper,
  TimelineEvent,
  TimelineResponse,
} from "../types";

export const API_BASE = resolveApiBase();

function resolveApiBase(): string {
  // 1) 运行时注入（Docker/nginx 在 index.html 里写 window.__AI4S_API_BASE__ = "/api"）
  if (typeof window !== "undefined") {
    const injected = window.__AI4S_API_BASE__;
    if (typeof injected === "string" && injected.trim()) return stripTrailingSlash(injected.trim());
  }
  // 2) 构建期环境变量（本地 dev 用）
  const fromEnv = import.meta.env.VITE_API_BASE;
  if (typeof fromEnv === "string" && fromEnv.trim()) return stripTrailingSlash(fromEnv.trim());
  // 3) 本地默认
  return "http://127.0.0.1:8000";
}

function stripTrailingSlash(value: string): string {
  return value.replace(/\/+$/, "");
}

/**
 * WebSocket 绝对地址。
 *
 * `new WebSocket("/ws/timeline")` 在浏览器里会直接抛 SyntaxError，所以 API_BASE 是相对路径
 * （nginx 反代成 `/api`）时，必须按当前页面协议/主机拼成 `ws(s)://host/api/ws/timeline`。
 */
const IS_ABSOLUTE_BASE = /^https?:\/\//i.test(API_BASE);
const WS_URL = IS_ABSOLUTE_BASE
  ? `${API_BASE.replace(/^http/, "ws")}/ws/timeline`
  : `${window.location.protocol === "https:" ? "wss" : "ws"}://${window.location.host}${API_BASE}/ws/timeline`;

declare global {
  interface Window {
    /** index.html（或容器启动脚本）注入的后端基址；空串表示回落默认值 */
    __AI4S_API_BASE__?: string;
  }
}

async function request<T>(path: string, init?: RequestInit): Promise<T> {
  const response = await fetch(`${API_BASE}${path}`, {
    headers: { "Content-Type": "application/json" },
    ...init,
  });
  if (!response.ok) {
    const body = await response.text().catch(() => "");
    throw new Error(`${response.status} ${response.statusText}${body ? ` · ${body.slice(0, 160)}` : ""}`);
  }
  return (await response.json()) as T;
}

export interface SearchResult extends SearchMeta {
  papers: Paper[];
}

export const getAgents = () => request<Agent[]>("/agents");

/**
 * 生成/更新计划。
 *
 * `llm` 只在调用方给出时带上（字段名固定 `llm: { api_base, api_key, model }`）：
 * - `api_key` 非空 → 后端调真实 LLM；
 * - `api_key` 空串 → 后端走规则模板（响应里 `generator="template"`、`model=null`）。
 */
export const createPlan = (topic: string, llm?: LLMConfig) =>
  request<PlanResponse>("/plan", {
    method: "POST",
    body: JSON.stringify(llm ? { topic, llm } : { topic }),
  });

export const searchPapers = (keyword: string[], limit = 200) =>
  request<SearchResult>("/search", {
    method: "POST",
    body: JSON.stringify({ keywords: keyword, limit }),
  });

export const getTimeline = (limit = 80) => request<TimelineResponse>(`/timeline?limit=${limit}`);

/** 启动一次运行；`interval_ms` 必须 >= 150（后端约束），前端固定 700 便于肉眼观察。 */
export const startRun = (topic: string, intervalMs = 700, llm?: LLMConfig) =>
  request<RunStartResponse>("/run/start", {
    method: "POST",
    body: JSON.stringify(llm ? { topic, interval_ms: intervalMs, llm } : { topic, interval_ms: intervalMs }),
  });

export const stopRun = () => request<{ stopped: boolean; run_id: string }>("/run/stop", { method: "POST" });

export const DEFAULT_EXPORT_FILENAME = "ai4s-survey.zip";

/** 从 `Content-Disposition` 解析文件名（兼容 RFC 5987 的 `filename*=UTF-8''…`）。 */
function parseFilename(header: string | null): string | null {
  if (!header) return null;

  const encoded = /filename\*=\s*([^;]+)/i.exec(header);
  if (encoded) {
    const raw = encoded[1].trim().replace(/^["']|["']$/g, "");
    const utf8 = /^utf-8''(.+)$/i.exec(raw);
    if (utf8) {
      try {
        return sanitizeFilename(decodeURIComponent(utf8[1]));
      } catch {
        return sanitizeFilename(utf8[1]);
      }
    }
  }

  const plain = /filename\s*=\s*"([^"]+)"|filename\s*=\s*([^;]+)/i.exec(header);
  const value = plain ? (plain[1] ?? plain[2]) : "";
  return value ? sanitizeFilename(value.trim()) : null;
}

function sanitizeFilename(name: string): string {
  const cleaned = name.replace(/[\\/:*?"<>|]/g, "_").trim();
  return cleaned || DEFAULT_EXPORT_FILENAME;
}

export interface ExportResult {
  blob: Blob;
  filename: string;
}

/**
 * `GET /export?run_id=<可选>` → zip 二进制。
 *
 * 不传 `run_id` 时由后端取最近一次 run；文件名优先取响应头 `Content-Disposition`，
 * 否则回落 `ai4s-survey.zip`。
 */
export async function exportSurvey(runId?: string): Promise<ExportResult> {
  const query = runId ? `?run_id=${encodeURIComponent(runId)}` : "";
  const response = await fetch(`${API_BASE}/export${query}`, {
    method: "GET",
    headers: { Accept: "application/zip, application/octet-stream" },
  });

  if (!response.ok) {
    const body = await response.text().catch(() => "");
    throw new Error(`${response.status} ${response.statusText}${body ? ` · ${body.slice(0, 160)}` : ""}`);
  }

  const blob = await response.blob();
  if (blob.size === 0) throw new Error("导出内容为空（后端未产出 zip）");

  return { blob, filename: parseFilename(response.headers.get("Content-Disposition")) ?? DEFAULT_EXPORT_FILENAME };
}

/** 用一次性的 `<a download>` 触发浏览器下载（不新增依赖，也不打开新窗口）。 */
export function downloadBlob(blob: Blob, filename: string): void {
  const url = URL.createObjectURL(blob);
  const anchor = document.createElement("a");
  anchor.href = url;
  anchor.download = filename;
  anchor.rel = "noopener";
  document.body.appendChild(anchor);
  anchor.click();
  anchor.remove();
  window.setTimeout(() => URL.revokeObjectURL(url), 2000);
}

type TimelineMessage =
  | { type: "snapshot"; events: TimelineEvent[]; count: number }
  | { type: "event"; event: TimelineEvent }
  | { type: "ping"; at: string };

export interface TimelineHandlers {
  onSnapshot?: (events: TimelineEvent[]) => void;
  onEvent?: (event: TimelineEvent) => void;
  onStatus?: (status: ConnectionStatus) => void;
}

/**
 * 连接 `/ws/timeline` 并自动重连（0.5s→1s→2s→4s→8s 封顶）。
 * 返回一个幂等的 `disconnect`，组件卸载时必须调用，否则 StrictMode 下会残留两条连接。
 */
export function connectTimeline(handlers: TimelineHandlers): () => void {
  let socket: WebSocket | null = null;
  let timer: number | undefined;
  let attempt = 0;
  let closed = false;

  const open = () => {
    if (closed) return;
    handlers.onStatus?.("connecting");
    socket = new WebSocket(WS_URL);

    socket.onopen = () => {
      attempt = 0;
      handlers.onStatus?.("open");
    };

    socket.onmessage = (event) => {
      let message: TimelineMessage;
      try {
        message = JSON.parse(String(event.data)) as TimelineMessage;
      } catch {
        return; // 非 JSON 帧直接忽略
      }
      if (message.type === "snapshot") handlers.onSnapshot?.(message.events);
      else if (message.type === "event") handlers.onEvent?.(message.event);
    };

    socket.onclose = () => {
      handlers.onStatus?.("closed");
      if (closed) return;
      attempt += 1;
      timer = window.setTimeout(open, Math.min(8000, 500 * 2 ** attempt));
    };

    socket.onerror = () => socket?.close();
  };

  open();

  return () => {
    closed = true;
    if (timer) window.clearTimeout(timer);
    socket?.close();
  };
}
