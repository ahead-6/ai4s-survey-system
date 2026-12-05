/**
 * 后端 API 客户端（step 4）。
 *
 * - REST 用原生 `fetch`，WebSocket 用原生 `WebSocket`，**不新增任何 npm 依赖**。
 * - 基址默认 `http://127.0.0.1:8000`，可用环境变量 `VITE_API_BASE` 覆盖（部署到别的机器时）。
 * - 所有失败都抛 `Error`，由 `useWorkspace` 统一转成"mock 兜底 + 顶部提示"，页面不会白屏。
 */

import type {
  Agent,
  ConnectionStatus,
  PlanResponse,
  RunStartResponse,
  SearchMeta,
  Paper,
  TimelineEvent,
  TimelineResponse,
} from "../types";

export const API_BASE = (import.meta.env.VITE_API_BASE as string | undefined) ?? "http://127.0.0.1:8000";
const WS_BASE = API_BASE.replace(/^http/, "ws");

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

export const createPlan = (topic: string) =>
  request<PlanResponse>("/plan", { method: "POST", body: JSON.stringify({ topic }) });

export const searchPapers = (keyword: string[], limit = 200) =>
  request<SearchResult>("/search", {
    method: "POST",
    body: JSON.stringify({ keywords: keyword, limit }),
  });

export const getTimeline = (limit = 80) => request<TimelineResponse>(`/timeline?limit=${limit}`);

export const startRun = (topic: string, intervalMs = 450) =>
  request<RunStartResponse>("/run/start", {
    method: "POST",
    body: JSON.stringify({ topic, interval_ms: intervalMs }),
  });

export const stopRun = () => request<{ stopped: boolean; run_id: string }>("/run/stop", { method: "POST" });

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
    socket = new WebSocket(`${WS_BASE}/ws/timeline`);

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
