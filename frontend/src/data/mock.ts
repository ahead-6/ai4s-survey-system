/**
 * 静态 mock 数据（step 3）。
 *
 * 文献 9 条来自 `data/seed_papers.json`（从 PDF 抽取的真实元数据），
 * 未编造标题/作者/年份；两篇 ACL/EMNLP 论文的 DOI 暂缺，`doi` 留空由 UI 显示「DOI 待补」，
 * 不使用假 DOI，避免后续被误抄进综述参考文献表。
 *
 * TODO(step 4): 换成 `POST /search` 与 `GET /agents` 的真实响应；
 * TODO(step 5): 计划/Artifact/Timeline 换成账本事件流（WebSocket）。
 */

import type {
  Agent,
  Artifact,
  ChatMessage,
  Paper,
  PlanStep,
  Skill,
  TimelineEvent,
  TreeNode,
} from "../types";

export const PROJECT = {
  id: "proj-cot-compression",
  name: "智能体思维链压缩综述",
  branch: "plan/v1",
  runId: "run-20261205-01",
  owner: "本地工作区",
} as const;

export const MODELS = [
  { id: "deepseek-chat", label: "DeepSeek-Chat", note: "默认" },
  { id: "deepseek-reasoner", label: "DeepSeek-Reasoner", note: "长思考" },
  { id: "gpt-4o", label: "GPT-4o", note: "多模态" },
  { id: "qwen-max", label: "Qwen-Max", note: "中文" },
] as const;

export type ModelId = (typeof MODELS)[number]["id"];

/** 与后端 `GET /agents` 同构（step 2 实测返回） */
export const AGENTS: Agent[] = [
  {
    name: "planning_master",
    type: "master",
    status: "core",
    description: "将自然语言研究请求转化为带依赖关系的执行计划，并调度 5 个子智能体协同完成综述。",
  },
  {
    name: "literature_search",
    type: "sub",
    status: "core",
    description: "构造检索式，跨源检索并筛选文献，输出满足 200 篇与来源配额的候选集合。",
  },
  {
    name: "method_design",
    type: "sub",
    status: "core",
    description: "从筛选后的文献中归纳分类学、生成三级提纲与章节文献预算，并输出方法对比矩阵。",
  },
  {
    name: "data_analysis",
    type: "sub",
    status: "placeholder",
    description: "统计文献来源与年份分布、聚类主题、生成综述所需图表（占位，P5 实现）。",
  },
  {
    name: "survey_writing",
    type: "sub",
    status: "core",
    description: "按提纲分节撰写综述，逐段绑定引用证据，消费校验报告完成修订并导出终稿。",
  },
  {
    name: "citation_validation",
    type: "sub",
    status: "core",
    description: "校验每条引用的真实性与格式一致性，并判定论断是否被原文支持，输出可执行的修订报告。",
  },
];

export const AGENT_LABELS: Record<string, string> = {
  planning_master: "规划主智能体",
  literature_search: "文献检索智能体",
  method_design: "方法设计智能体",
  data_analysis: "数据分析智能体",
  survey_writing: "综述写作智能体",
  citation_validation: "引用校验智能体",
};

export const PAPERS: Paper[] = [
  {
    id: "P0001",
    refNo: 1,
    title: "Making Slow Thinking Faster: Compressing LLM Chain-of-Thought via Step Entropy",
    authors: ["Zeju Li", "Jianyuan Zhong", "Ziyang Zheng", "Xiangyu Wen", "Zhijian Xu", "Yingying Cheng", "Fan Zhang", "Qiang Xu"],
    year: 2026,
    doi: "10.48550/arXiv.2508.03346",
    sourceType: "期刊会议",
    venue: "ICLR 2026",
    category: "显式压缩",
    abstract: "LLMs using CoT prompting excel at complex reasoning but generate verbose thought processes with considerable redundancy.",
  },
  {
    id: "P0002",
    refNo: 2,
    title: "CoT-Valve: Length-Compressible Chain-of-Thought Tuning",
    authors: ["Xinyin Ma", "Guangnian Wan", "Runpeng Yu", "Gongfan Fang", "Xinchao Wang"],
    year: 2025,
    doi: "",
    sourceType: "期刊会议",
    venue: "ACL 2025",
    category: "显式压缩",
    abstract: "Reasoning paths compress easily on easy tasks but struggle on hard ones; we explore length-controllable tuning.",
  },
  {
    id: "P0003",
    refNo: 3,
    title: "L1: Controlling How Long A Reasoning Model Thinks With Reinforcement Learning",
    authors: ["Pranjal Aggarwal", "Sean Welleck"],
    year: 2025,
    doi: "10.48550/arXiv.2503.04697",
    sourceType: "期刊会议",
    venue: "COLM 2025",
    category: "显式压缩",
    abstract: "Reasoning LMs improve at test time by thinking longer, but the length is not controllable; we make it a learned budget.",
  },
  {
    id: "P0004",
    refNo: 4,
    title: "SmartThinker: Progressive Chain-of-Thought Length Calibration for Efficient Large Language Model Reasoning",
    authors: ["Chenzhi Hu", "Qinzhe Hu", "Yuhang Xu", "Junyi Chen", "Ruijie Wang", "Shengzhong Liu", "Jianxin Li", "Fan Wu", "Guihai Chen"],
    year: 2026,
    doi: "10.48550/arXiv.2603.08000",
    sourceType: "预印本",
    venue: "arXiv",
    category: "显式压缩",
    abstract: "Progressive length calibration via GRPO to curb redundancy and overthinking in large reasoning models.",
  },
  {
    id: "P0005",
    refNo: 5,
    title: "Think Less, Locally: Local Preference Learning for Reasoning Compression",
    authors: ["Muyao Yuan", "Liyan Xu", "Weizhan Zhang", "Muyan Jiao", "Jiangnan Li", "Jinchao Zhang", "Jie Zhou"],
    year: 2026,
    doi: "10.48550/arXiv.2611.04814",
    sourceType: "预印本",
    venue: "arXiv",
    category: "显式压缩",
    abstract: "Local preference learning compresses reasoning trajectories that keep deliberating after sufficient information.",
  },
  {
    id: "P0006",
    refNo: 6,
    title: "ThinkPrune: Pruning Long Chain-of-Thought of LLMs via Reinforcement Learning",
    authors: ["Bairu Hou", "Yang Zhang", "Jiabao Ji", "Yujian Liu", "Kaizhi Qian", "Jacob Andreas", "Shiyu Chang"],
    year: 2025,
    doi: "10.48550/arXiv.2504.01296",
    sourceType: "预印本",
    venue: "arXiv (under review)",
    category: "显式压缩",
    abstract: "A simple RL recipe for pruning thinking length instead of forcing early exit.",
  },
  {
    id: "P0007",
    refNo: 7,
    title: "TokenSkip: Controllable Chain-of-Thought Compression in LLMs",
    authors: ["Heming Xia", "Chak Tou Leong", "Wenjie Wang", "Yongqi Li", "Wenjie Li"],
    year: 2025,
    doi: "",
    sourceType: "期刊会议",
    venue: "EMNLP 2025",
    category: "显式压缩",
    abstract: "Token-level skipping with a controllable compression ratio, backed by importance heuristics.",
  },
  {
    id: "P0008",
    refNo: 8,
    title: "When More Is Less: Understanding Chain-of-Thought Length in LLMs",
    authors: ["Yuyang Wu", "Yifei Wang", "Ziyu Ye", "Tianqi Du", "Stefanie Jegelka", "Yisen Wang"],
    year: 2026,
    doi: "",
    sourceType: "期刊会议",
    venue: "ICLR 2026",
    category: "评估基准",
    abstract: "Longer is not always better: length and accuracy show a task-dependent turning point.",
  },
  {
    id: "P0009",
    refNo: 9,
    title: "When to Forget: Risk-Controlled Context Adaptation for Long-Horizon Agents",
    authors: ["Chenle Chen", "Yangbo Wei", "Zhijie Zheng", "Zhenyu Su", "Qifan Wang", "Junhong Qian", "Chao Yao", "Chen Wu", "Lei He"],
    year: 2026,
    doi: "10.48550/arXiv.2610.22897",
    sourceType: "预印本",
    venue: "arXiv",
    category: "智能体场景特化",
    abstract: "Deciding when to retain, compress or remove history blocks under risk control for long-horizon agents.",
  },
];

export const PLAN_STEPS: PlanStep[] = [
  {
    stepId: "step-1",
    agentName: "literature_search",
    title: "文献检索",
    description: "围绕「智能体思维链压缩」构造布尔检索式，跨源检索并筛选，目标 ≥200 篇且来源配额达标。",
    status: "done",
    dependsOn: [],
    durationMs: 42_000,
    artifactKind: "search.records",
  },
  {
    stepId: "step-2",
    agentName: "data_analysis",
    title: "分类归档",
    description: "按来源类型与分类学（显式压缩/隐式压缩/智能体场景特化/评估基准）归档，输出分类统计。",
    status: "done",
    dependsOn: ["step-1"],
    durationMs: 11_000,
    artifactKind: "stats.tables",
  },
  {
    stepId: "step-3",
    agentName: "method_design",
    title: "提纲设计",
    description: "生成三级提纲与每节文献预算，输出方法对比矩阵与论证结构草案。",
    status: "running",
    dependsOn: ["step-2"],
    artifactKind: "outline",
  },
  {
    stepId: "step-4",
    agentName: "survey_writing",
    title: "分节写作",
    description: "按提纲逐节撰写正文，每段绑定 [n] 引用，正文 ≥5 页。",
    status: "pending",
    dependsOn: ["step-3"],
    artifactKind: "survey.draft",
  },
  {
    stepId: "step-5",
    agentName: "citation_validation",
    title: "引用校验",
    description: "校验 [ID] 是否存在、DOI 是否重复、IEEE 格式是否统一，产出修订报告。",
    status: "pending",
    dependsOn: ["step-4"],
    artifactKind: "validation.report",
  },
];

export const MESSAGES: ChatMessage[] = [
  {
    id: "m1",
    role: "user",
    content: "帮我写一篇「智能体思维链压缩」方向的综述，不少于 5 页、200 篇参考文献。先出计划和提纲，我看过再继续。",
    at: "20:02",
  },
  {
    id: "m2",
    role: "agent",
    agentName: "planning_master",
    content:
      "已生成 5 步计划（v1），等待审批。种子文献 9 篇已入库：显式压缩 7 / 评估基准 1 / 智能体场景特化 1，隐式压缩 0 篇 —— 这类需要用隐空间推理（如 Coconut 路线）定向补检，否则分类学有一类是空的。",
    at: "20:02",
  },
  {
    id: "m3",
    role: "system",
    content: "计划 v1 已提交审批 · 审批人：本地工作区",
    at: "20:03",
  },
  {
    id: "m4",
    role: "agent",
    agentName: "literature_search",
    content:
      "种子集去重后 9 条，命中 7 条与「压缩」相关的记录；已写入 search.records（v1）。ACL/EMNLP 两篇暂无 DOI，已标记待补。",
    at: "20:05",
  },
  {
    id: "m5",
    role: "agent",
    agentName: "method_design",
    content:
      "正在生成三级提纲：摘要 / 1 引言 / 2 理论基础 / 3 相关工作 / 4 关键技术 / 5 挑战与趋势 / 6 结论。第 3 节拟按「压缩对象」再分四小节，文献预算 62 篇。",
    at: "20:11",
  },
];

export const ARTIFACTS: Artifact[] = [
  {
    id: "a1",
    kind: "outline",
    title: "综述提纲 outline.md",
    version: 3,
    agentName: "method_design",
    updatedAt: "20:11",
    size: "3.2 KB",
    status: "review",
  },
  {
    id: "a2",
    kind: "search.records",
    title: "候选文献 search.records.json",
    version: 1,
    agentName: "literature_search",
    updatedAt: "20:05",
    size: "18.4 KB",
    status: "draft",
  },
  {
    id: "a3",
    kind: "stats.tables",
    title: "来源分布 stats.tables.md",
    version: 1,
    agentName: "data_analysis",
    updatedAt: "20:06",
    size: "1.1 KB",
    status: "draft",
  },
  {
    id: "a4",
    kind: "refs.bib",
    title: "参考文献 refs.bib",
    version: 1,
    agentName: "literature_search",
    updatedAt: "20:05",
    size: "6.7 KB",
    status: "draft",
  },
];

export const TIMELINE: TimelineEvent[] = [
  {
    id: "t1",
    at: "20:02:11",
    actor: "planning_master",
    eventType: "plan.created",
    summary: "生成 5 步计划 v1（DAG 校验通过）",
    level: "success",
  },
  {
    id: "t2",
    at: "20:02:12",
    actor: "human",
    eventType: "human.approved",
    summary: "计划 v1 审批通过（本地工作区）",
    level: "info",
  },
  {
    id: "t3",
    at: "20:02:13",
    actor: "planning_master",
    eventType: "plan.step.scheduled",
    summary: "step-1 → literature_search 派发",
    level: "info",
  },
  {
    id: "t4",
    at: "20:05:02",
    actor: "literature_search",
    eventType: "tool.called",
    summary: "academic_search(seed_dois=9, keywords=压缩) → 7 命中",
    level: "info",
  },
  {
    id: "t5",
    at: "20:05:03",
    actor: "literature_search",
    eventType: "artifact.created",
    summary: "search.records v1（9 条，2 条 DOI 待补）",
    level: "warn",
  },
  {
    id: "t6",
    at: "20:06:20",
    actor: "data_analysis",
    eventType: "stats.computed",
    summary: "来源分布：期刊会议 5 / 预印本 4；隐式压缩 0 篇",
    level: "warn",
  },
  {
    id: "t7",
    at: "20:11:40",
    actor: "method_design",
    eventType: "outline.proposed",
    summary: "提纲 v3 生成，第 3 节文献预算 62 篇",
    level: "success",
  },
  {
    id: "t8",
    at: "20:12:02",
    actor: "system",
    eventType: "agent.finished",
    summary: "step-2 完成，step-3 运行中（3/5）",
    level: "info",
  },
];

export const SKILLS: Skill[] = [
  {
    id: "s1",
    name: "academic-search",
    provider: "MCP · OpenAlex/S2/Crossref/arXiv",
    description: "多源检索、去重、引文滚雪球",
    toolCount: 3,
    enabled: true,
  },
  {
    id: "s2",
    name: "pdf-parse",
    provider: "MCP · PyMuPDF",
    description: "章节树、参考文献抽取、引文定位",
    toolCount: 3,
    enabled: true,
  },
  {
    id: "s3",
    name: "reference-manager",
    provider: "MCP · SQLite",
    description: "citekey、BibTeX/RIS、配额核算",
    toolCount: 2,
    enabled: true,
  },
  {
    id: "s4",
    name: "data-visualization",
    provider: "MCP · 未注册",
    description: "文献计量图表（P5 实现）",
    toolCount: 0,
    enabled: false,
  },
];

export const TREE: TreeNode[] = [
  {
    id: "n0",
    label: "智能体思维链压缩综述",
    kind: "project",
    meta: "9 篇 · 1 运行中",
    children: [
      {
        id: "n1",
        label: "工作流",
        kind: "folder",
        children: [
          { id: "n1-1", label: "plan-first v1", kind: "workflow", meta: "3/5" },
          { id: "n1-2", label: "plan-first v0", kind: "workflow", meta: "已归档" },
        ],
      },
      {
        id: "n2",
        label: "文献库",
        kind: "library",
        meta: "9",
        children: [
          { id: "n2-1", label: "种子文献（9）", kind: "file", meta: "PDF" },
          { id: "n2-2", label: "待补 DOI（2）", kind: "file", meta: "TODO" },
        ],
      },
      {
        id: "n3",
        label: "产物",
        kind: "folder",
        children: [
          { id: "n3-1", label: "outline.md", kind: "file", meta: "v3" },
          { id: "n3-2", label: "search.records.json", kind: "file", meta: "v1" },
          { id: "n3-3", label: "refs.bib", kind: "file", meta: "v1" },
        ],
      },
      {
        id: "n4",
        label: "Notebook",
        kind: "file",
        meta: "2 cells",
      },
    ],
  },
];
