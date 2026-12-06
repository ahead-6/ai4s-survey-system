/**
 * 兜底数据（step 4）。
 *
 * 正常路径下界面读的是后端真实响应：`/agents`、`/plan`、`/search`、`/ws/timeline`。
 * 本文件只在**后端未启动**时兜底，保证前端能独立演示（顶部会显示「mock 兜底」）。
 *
 * 文献 9 条来自 `data/seed_papers.json`（从 PDF 抽取的真实元数据）；两篇 ACL/EMNLP 论文
 * DOI 暂缺（`doi: ""`），UI 显示「DOI 待补」而不是假 DOI。
 */

import type {
  ArtifactView,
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
  topic: "智能体思维链压缩综述",
  owner: "本地工作区",
} as const;

export const MODELS = [
  { id: "deepseek-chat", label: "DeepSeek-Chat", note: "默认" },
  { id: "deepseek-reasoner", label: "DeepSeek-Reasoner", note: "长思考" },
  { id: "gpt-4o", label: "GPT-4o", note: "多模态" },
  { id: "qwen-max", label: "Qwen-Max", note: "中文" },
] as const;

export type ModelId = (typeof MODELS)[number]["id"];

export const AGENT_LABELS: Record<string, string> = {
  planning_master: "规划主智能体",
  literature_search: "文献检索智能体",
  method_design: "方法设计智能体",
  data_analysis: "数据分析智能体",
  survey_writing: "综述写作智能体",
  citation_validation: "引用校验智能体",
};

export const MOCK_PAPERS: Paper[] = [
  {
    id: "P0001",
    ref_no: 1,
    title: "Making Slow Thinking Faster: Compressing LLM Chain-of-Thought via Step Entropy",
    authors: ["Zeju Li", "Jianyuan Zhong", "Ziyang Zheng", "Xiangyu Wen", "Zhijian Xu", "Yingying Cheng", "Fan Zhang", "Qiang Xu"],
    year: 2026,
    doi: "10.48550/arxiv.2508.03346",
    source_type: "期刊会议",
    venue: "ICLR 2026",
    category: "显式压缩",
    citekey: "li2026making",
  },
  {
    id: "P0002",
    ref_no: 2,
    title: "CoT-Valve: Length-Compressible Chain-of-Thought Tuning",
    authors: ["Xinyin Ma", "Guangnian Wan", "Runpeng Yu", "Gongfan Fang", "Xinchao Wang"],
    year: 2025,
    doi: "",
    source_type: "期刊会议",
    venue: "ACL 2025",
    category: "显式压缩",
    citekey: "ma2025cotvalve",
  },
  {
    id: "P0003",
    ref_no: 3,
    title: "L1: Controlling How Long A Reasoning Model Thinks With Reinforcement Learning",
    authors: ["Pranjal Aggarwal", "Sean Welleck"],
    year: 2025,
    doi: "10.48550/arxiv.2503.04697",
    source_type: "期刊会议",
    venue: "COLM 2025",
    category: "显式压缩",
    citekey: "aggarwal2025l1",
  },
  {
    id: "P0004",
    ref_no: 4,
    title: "SmartThinker: Progressive Chain-of-Thought Length Calibration for Efficient Large Language Model Reasoning",
    authors: ["Chenzhi Hu", "Qinzhe Hu", "Yuhang Xu", "Junyi Chen", "Ruijie Wang", "Shengzhong Liu", "Jianxin Li", "Fan Wu", "Guihai Chen"],
    year: 2026,
    doi: "10.48550/arxiv.2603.08000",
    source_type: "预印本",
    venue: "arXiv",
    category: "显式压缩",
    citekey: "hu2026smartthinker",
  },
  {
    id: "P0005",
    ref_no: 5,
    title: "Think Less, Locally: Local Preference Learning for Reasoning Compression",
    authors: ["Muyao Yuan", "Liyan Xu", "Weizhan Zhang", "Muyan Jiao", "Jiangnan Li", "Jinchao Zhang", "Jie Zhou"],
    year: 2026,
    doi: "10.48550/arxiv.2611.04814",
    source_type: "预印本",
    venue: "arXiv",
    category: "显式压缩",
    citekey: "yuan2026think",
  },
  {
    id: "P0006",
    ref_no: 6,
    title: "ThinkPrune: Pruning Long Chain-of-Thought of LLMs via Reinforcement Learning",
    authors: ["Bairu Hou", "Yang Zhang", "Jiabao Ji", "Yujian Liu", "Kaizhi Qian", "Jacob Andreas", "Shiyu Chang"],
    year: 2025,
    doi: "10.48550/arxiv.2504.01296",
    source_type: "预印本",
    venue: "arXiv (under review)",
    category: "显式压缩",
    citekey: "hou2025thinkprune",
  },
  {
    id: "P0007",
    ref_no: 7,
    title: "TokenSkip: Controllable Chain-of-Thought Compression in LLMs",
    authors: ["Heming Xia", "Chak Tou Leong", "Wenjie Wang", "Yongqi Li", "Wenjie Li"],
    year: 2025,
    doi: "",
    source_type: "期刊会议",
    venue: "EMNLP 2025",
    category: "显式压缩",
    citekey: "xia2025tokenskip",
  },
  {
    id: "P0008",
    ref_no: 8,
    title: "When More Is Less: Understanding Chain-of-Thought Length in LLMs",
    authors: ["Yuyang Wu", "Yifei Wang", "Ziyu Ye", "Tianqi Du", "Stefanie Jegelka", "Yisen Wang"],
    year: 2026,
    doi: "",
    source_type: "期刊会议",
    venue: "ICLR 2026",
    category: "评估基准",
    citekey: "wu2026when",
  },
  {
    id: "P0009",
    ref_no: 9,
    title: "When to Forget: Risk-Controlled Context Adaptation for Long-Horizon Agents",
    authors: ["Chenle Chen", "Yangbo Wei", "Zhijie Zheng", "Zhenyu Su", "Qifan Wang", "Junhong Qian", "Chao Yao", "Chen Wu", "Lei He"],
    year: 2026,
    doi: "10.48550/arxiv.2610.22897",
    source_type: "预印本",
    venue: "arXiv",
    category: "智能体场景特化",
    citekey: "chen2026when",
  },
];

export const MOCK_STEPS: PlanStep[] = [
  {
    step_id: "step-1",
    agent_name: "literature_search",
    status: "pending",
    description: "文献检索：围绕「智能体思维链压缩综述」构造布尔检索式，跨源检索并筛选，目标 ≥200 篇且来源配额达标",
    depends_on: [],
  },
  {
    step_id: "step-2",
    agent_name: "data_analysis",
    status: "pending",
    description: "分类归档：按来源类型与主题分类学（显式压缩/隐式压缩/智能体场景特化/评估基准）归档，输出分类统计",
    depends_on: ["step-1"],
  },
  {
    step_id: "step-3",
    agent_name: "method_design",
    status: "pending",
    description: "提纲设计：生成三级提纲与每节文献预算，输出方法对比矩阵与论证结构草案",
    depends_on: ["step-2"],
  },
  {
    step_id: "step-4",
    agent_name: "survey_writing",
    status: "pending",
    description: "分节写作：按提纲逐节撰写「智能体思维链压缩综述」正文，每段绑定 [n] 引用，正文 ≥5 页",
    depends_on: ["step-3"],
  },
  {
    step_id: "step-5",
    agent_name: "citation_validation",
    status: "pending",
    description: "引用校验：校验 [ID] 是否存在、DOI 是否重复、IEEE 格式是否统一，产出修订报告",
    depends_on: ["step-4"],
  },
];

const MOCK_TS = "2026-12-05T20:02:11+08:00";

export const MOCK_EVENTS: TimelineEvent[] = [
  {
    seq: 1,
    at: "20:02:11",
    ts: MOCK_TS,
    run_id: "run-mock",
    actor: "system",
    event_type: "system.ready",
    level: "info",
    summary: "后端未连接，当前显示 mock 兜底数据",
    payload: {},
  },
  {
    seq: 2,
    at: "20:02:12",
    ts: MOCK_TS,
    run_id: "run-mock",
    actor: "planning_master",
    event_type: "plan.created",
    level: "success",
    summary: "生成 5 步计划（plan-first v1，DAG 校验通过）",
    payload: {},
  },
  {
    seq: 3,
    at: "20:05:03",
    ts: MOCK_TS,
    run_id: "run-mock",
    actor: "literature_search",
    event_type: "artifact.created",
    level: "success",
    summary: "search.records v1 已产出",
    payload: { step_id: "step-1", kind: "search.records", version: 1 },
  },
  {
    seq: 4,
    at: "20:06:20",
    ts: MOCK_TS,
    run_id: "run-mock",
    actor: "data_analysis",
    event_type: "agent.degraded",
    level: "warn",
    summary: "data_analysis 为占位实现，改用规则脚本产出统计",
    payload: { step_id: "step-2" },
  },
  {
    seq: 5,
    at: "20:11:40",
    ts: MOCK_TS,
    run_id: "run-mock",
    actor: "method_design",
    event_type: "outline.proposed",
    level: "success",
    summary: "提纲 v3 生成，第 3 节文献预算 62 篇",
    payload: { step_id: "step-3" },
  },
];

export const ARTIFACTS: ArtifactView[] = [
  { id: "a1", kind: "outline", version: 3, agentName: "method_design", at: "20:11", title: "综述提纲 outline.md" },
  { id: "a2", kind: "search.records", version: 1, agentName: "literature_search", at: "20:05", title: "候选文献 search.records.json" },
  { id: "a3", kind: "stats.tables", version: 1, agentName: "data_analysis", at: "20:06", title: "来源分布 stats.tables.md" },
  { id: "a4", kind: "refs.bib", version: 1, agentName: "literature_search", at: "20:05", title: "参考文献 refs.bib" },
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
      "已生成 5 步计划（v1），等待审批。文献库现有 209 篇（真实检索：期刊会议 136 / 白皮书 18 / 综述 16 / 标准 15 / 预印本 14 / 专著 10）：显式压缩 108 / 评估基准 48 / 智能体场景特化 36 / 隐式压缩 17 —— 隐式压缩这一类偏薄，建议再对 Coconut、连续思维链路线定向补检。",
    at: "20:02",
  },
  {
    id: "m3",
    role: "system",
    content: "计划 v1 已提交审批 · 审批人：本地工作区",
    at: "20:03",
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
      { id: "n4", label: "Notebook", kind: "file", meta: "3 cells" },
    ],
  },
];
