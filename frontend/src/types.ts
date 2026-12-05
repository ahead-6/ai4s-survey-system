/**
 * 前端类型定义（step 3 只服务静态 mock）。
 *
 * 与后端契约的对齐关系：
 * - `Agent` 对应 `GET /agents` 的四字段（name/type/status/description）
 * - `Paper` 对应 `POST /search` 的 `papers[]`
 * - `PlanStep` 对应 `POST /plan` 的 `steps[]`（step 3 多了 durationMs 等展示字段）
 * - `Artifact` / `TimelineEvent` 对应 P4 的产物与账本接口（尚未实现）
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
  refNo: number;
  title: string;
  authors: string[];
  year: number;
  /** 空串表示暂无 DOI（ACL/EMNLP 两篇待补，P3 反查），UI 显示「DOI 待补」 */
  doi: string;
  sourceType: SourceType;
  venue: string;
  category: Category;
  abstract: string;
}

export type StepStatus = "pending" | "running" | "done" | "failed" | "blocked";

export interface PlanStep {
  stepId: string;
  agentName: string;
  title: string;
  description: string;
  status: StepStatus;
  dependsOn: string[];
  durationMs?: number;
  artifactKind?: string;
}

export type MessageRole = "user" | "agent" | "system";

export interface ChatMessage {
  id: string;
  role: MessageRole;
  agentName?: string;
  content: string;
  at: string;
}

export type ArtifactStatus = "draft" | "review" | "final";

export interface Artifact {
  id: string;
  kind: string;
  title: string;
  version: number;
  agentName: string;
  updatedAt: string;
  size: string;
  status: ArtifactStatus;
}

export type EventLevel = "info" | "success" | "warn" | "error";

export interface TimelineEvent {
  id: string;
  at: string;
  actor: string;
  eventType: string;
  summary: string;
  level: EventLevel;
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
