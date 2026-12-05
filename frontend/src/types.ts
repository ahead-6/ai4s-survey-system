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
