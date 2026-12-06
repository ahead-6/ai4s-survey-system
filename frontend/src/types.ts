/**
 * 前后端共享类型（step 4）。
 *
 * 命名规则：**线上结构一律用后端的 snake_case**（`source_type` / `step_id` / `event_type`），
 * 只有纯 UI 字段用 camelCase。这样前端不需要做一层字段转换，少一类"改名改漏"的 bug。
 *
 * 对应关系：
 * - `Agent`          ← GET /agents
 * - `PlanResponse`   ← POST /plan
 * - `Paper`          ← POST /search 的 papers[]
 * - `TimelineEvent`  ← GET /timeline 与 WS /ws/timeline
 */

export type AgentType = "master" | "sub";
export type AgentStatus = "core" | "placeholder";

export interface Agent {
  name: string;
  type: AgentType;
  status: AgentStatus;
  description: string;
}

export type SourceType = "期刊会议" | "综述" | "标准" | "中文核心" | "白皮书" | "专著" | "预印本";
export type Category = "显式压缩" | "隐式压缩" | "智能体场景特化" | "评估基准";

export interface Paper {
  id: string;
  ref_no: number;
  title: string;
  authors: string[];
  year: number | null;
  /** 空串表示暂无 DOI（ACL/EMNLP 两篇待补），UI 显示「DOI 待补」 */
  doi: string;
  source_type: SourceType;
  venue?: string | null;
  category: Category;
  abstract?: string;
  citekey?: string | null;
}

export interface SearchMeta {
  count: number;
  total_matched: number;
  limit: number;
  modes: string[];
  note: string;
}

export type StepStatus = "pending" | "running" | "done" | "failed" | "blocked";

export interface PlanStep {
  step_id: string;
  agent_name: string;
  status: StepStatus;
  description: string;
  depends_on: string[];
  /** UI 附加：该步的智能体是占位实现（来自 /agents） */
  degraded?: boolean;
}

export interface PlanResponse {
  plan_id: string;
  topic: string;
  created_at: string;
  steps: PlanStep[];
  /** 计划来源：LLM 生成 / 规则模板（后端未返回时前端按 template 处理） */
  generator?: "llm" | "template";
  /** 实际使用的模型名；generator=template 时为 null */
  model?: string | null;
  /** 给用户看的说明（例如"未配置 API Key，已使用规则模板"） */
  note?: string;
}

/**
 * 模型配置：只存本机 `localStorage["ai4s.llm.config"]`，
 * 随 `/plan`、`/run/start` 的请求体 `llm` 字段发给本机后端，不写账本/日志。
 */
export interface LLMConfig {
  api_base: string;
  api_key: string;
  model: string;
}

/**
 * 工作台状态机（step 7）：`idle` 等需求 → `planning` 调 /plan → `planned` 待审批 →
 * `running` 已派发 → `done` 运行结束。只有 `done`（或 `planned`）允许点主按钮。
 */
export type WorkspaceStage = "idle" | "planning" | "planned" | "running" | "done";

/** `planFromTopic` 的结果：面板据此决定在聊天里插"已生成计划"还是"降级说明"。 */
export interface PlanOutcome {
  ok: boolean;
  topic: string;
  steps: number;
  generator: "llm" | "template";
  model: string | null;
  note?: string;
  /** 失败原因（ok=false 时有值） */
  failure?: string;
}

export type EventLevel = "info" | "success" | "warn" | "error";

export interface TimelineEvent {
  seq: number;
  at: string;
  ts: string;
  run_id: string;
  actor: string;
  event_type: string;
  level: EventLevel;
  summary: string;
  payload: Record<string, unknown>;
}

export interface TimelineResponse {
  events: TimelineEvent[];
  count: number;
  subscribers: number;
  note: string;
}

export interface RunStartResponse {
  run_id: string;
  topic: string;
  steps: number;
  interval_ms: number;
  note: string;
}

export interface ArtifactView {
  id: string;
  kind: string;
  version: number;
  /** 同一 kind 的全部版本（升序），用于显示 v1→v2 的版本历史 */
  versions?: number[];
  agentName: string;
  at: string;
  title: string;
}

export type MessageRole = "user" | "agent" | "system";

export interface ChatMessage {
  id: string;
  role: MessageRole;
  agentName?: string;
  content: string;
  at: string;
}

export interface Skill {
  id: string;
  name: string;
  provider: string;
  description: string;
  toolCount: number;
  enabled: boolean;
}

export type TreeNodeKind = "project" | "workflow" | "folder" | "file" | "library";

export interface TreeNode {
  id: string;
  label: string;
  kind: TreeNodeKind;
  meta?: string;
  children?: TreeNode[];
}

export type ConnectionStatus = "connecting" | "open" | "closed";
