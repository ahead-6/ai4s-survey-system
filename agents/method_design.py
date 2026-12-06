"""方法设计智能体 / Method Design Agent.

作业2 图3 的 `AG2 方法设计智能体`，图4 工作流第 3 步（分类归档 → 提纲设计）。

职责
----
1. **方法分类学（Taxonomy）**：以「压缩对象 × 压缩时机 × 监督信号 × 评测协议」四维
   归纳文献；数据来自文献表的 ``category`` 字段 + 标题关键词（规则式抽取，不编造）。
2. **提纲设计（Outline）**：按作业2 建议结构生成三级提纲，按各分类文献量为每节分
   配 ``citations_budget``，并给出每节代表文献（ref_no）。
3. **方法对比表**：抽取「年份 / venue / 分类 / 显式或隐式」字段；**压缩率与精度损失
   一律标 ``未抽取``** —— 这些数字必须来自原文，规则脚本不能猜。

输入 / 输出
-----------
- 输入: ``{"screened": [...], "stats": {...}, "topic": str}``
- 输出: ``{"taxonomy": {...}, "outline": {...}, "method.matrix": [...]}``

账本事件
--------
``taxonomy.built`` / ``outline.proposed`` / ``matrix.built``（私有事件，前缀 ``agent.method_design.*``）

实现状态：**SUPPORTING（支撑实现）** —— 提纲与分类学由规则 + 模板生成，
保证写作流程闭环；接 LLM 后改为生成式抽取（提纲质量会明显提升）。
"""

from __future__ import annotations

from typing import Any, ClassVar

from .base import AgentRole, AgentSpec, AgentTask, AgentResult, BaseAgent, ImplementationLevel
from .registry import registry

#: 综述正文结构（作业2 §5 建议结构，按「写作顺序」排列）
#:
#: 章号与作业建议表一一对应：摘要与关键词 → 1 引言 → 2 理论基础 →
#: 3 国内外研究现状（含 3.1/3.2/3.3 三个方法分支）→ 4 关键技术 → 5 挑战与趋势 → 6 结论。
#: ``focus`` 只决定该节从哪个分类的文献池里取证据，不影响章号。
SECTION_TEMPLATE: tuple[tuple[str, str, str], ...] = (
    ("abstract", "摘要与关键词", "全篇"),
    ("intro", "1 引言", "全篇"),
    ("background", "2 理论基础与概念界定", "隐式压缩"),
    ("taxonomy", "3 国内外研究现状：分类学总览", "显式压缩"),
    ("explicit", "3.1 显式压缩：步骤级裁剪、token 跳读与蒸馏", "显式压缩"),
    ("implicit", "3.2 隐式压缩：隐空间推理与长度可控微调", "隐式压缩"),
    ("agentic", "3.3 智能体场景特化：长程上下文准入与遗忘", "智能体场景特化"),
    ("evaluation", "4 关键技术：评测与基准（压缩率-精度-可解释性）", "评估基准"),
    ("challenge", "5 挑战与趋势", "全篇"),
    ("conclusion", "6 结论", "全篇"),
)

#: 压缩对象的四条技术路线（用于从标题关键词归组，不做真假判断之外的推断）
ROUTE_KEYWORDS: dict[str, tuple[str, ...]] = {
    "token 级跳读": ("token", "skip", "sparse", "prune token"),
    "步骤级裁剪": ("step", "prune", "pruning", "entropy", "truncat"),
    "轨迹蒸馏": ("distill", "distillation", "compress model", "student"),
    "隐空间推理": ("latent", "continuous thought", "coconut", "hidden state", "implicit"),
    "长度可控微调": ("length", "budget", "adaptive", "control", "valve", "shorten"),
    "上下文管理": ("context", "memory", "long-horizon", "forget", "retrieval"),
}


@registry.register
class MethodDesignAgent(BaseAgent):
    """构建领域分类学与综述提纲。"""

    spec: ClassVar[AgentSpec] = AgentSpec(
        name="method_design",
        display_name="方法设计智能体 / Method Design",
        role=AgentRole.WORKER,
        implementation=ImplementationLevel.SUPPORTING,
        summary="从筛选后的文献中归纳分类学、生成三级提纲与章节文献预算，并输出方法对比矩阵。",
        capabilities=("taxonomy_building", "outline_design", "comparison_matrix", "argument_structuring"),
        consumes=("search.screened", "search.coverage"),
        produces=("taxonomy", "outline", "method.matrix"),
        tools=("pdf_parse", "reference_manager"),
        required_inputs=("screened",),
        max_retries=1,
    )

    async def run(self, task: AgentTask) -> AgentResult:
        """生成分类学 + 提纲 + 对比矩阵，并各自登记为版本化产物。"""
        papers: list[dict[str, Any]] = list(task.inputs.get("screened") or [])
        topic = str(task.inputs.get("topic") or "智能体思维链压缩")
        if not papers:
            return AgentResult.failed("上游没有筛出文献，无法设计提纲")

        taxonomy = self._build_taxonomy(papers)
        self.emit("taxonomy.built", {"dimensions": list(taxonomy["dimensions"]), "papers": len(papers)})
        self.save_artifact("taxonomy", taxonomy, metadata={"papers": len(papers)})

        outline = self._build_outline(topic, taxonomy, papers)
        self.emit("outline.proposed", {"sections": len(outline["sections"]), "budget": outline["citations_budget"]})
        self.save_artifact("outline", outline, metadata={"sections": len(outline["sections"])})

        matrix = self._comparison_matrix(papers)
        self.emit("matrix.built", {"rows": len(matrix)})
        self.save_artifact("method.matrix", matrix, metadata={"rows": len(matrix)})

        return AgentResult.ok(
            {"taxonomy": taxonomy, "outline": outline, "method.matrix": matrix},
            notes=f"{len(taxonomy['routes'])} 条技术路线、{len(outline['sections'])} 节提纲、{len(matrix)} 行对比表",
            metrics={"sections": float(len(outline["sections"])), "papers": float(len(papers))},
        )

    # ------------------------------------------------------------------ 内部
    def _build_taxonomy(self, papers: list[dict[str, Any]]) -> dict[str, Any]:
        """四维分类学：分类（category）× 技术路线（标题关键词）× 年份 × 来源类型。"""
        by_category: dict[str, list[dict[str, Any]]] = {}
        routes: dict[str, list[dict[str, Any]]] = {name: [] for name in ROUTE_KEYWORDS}
        for paper in papers:
            by_category.setdefault(str(paper.get("category") or "未分类"), []).append(paper)
            title = str(paper.get("title") or "").lower()
            for route, keywords in ROUTE_KEYWORDS.items():
                if any(keyword in title for keyword in keywords):
                    routes[route].append(paper)

        def _brief(items: list[dict[str, Any]], top: int = 3) -> list[dict[str, Any]]:
            ranked = sorted(items, key=lambda item: (item.get("citation_count") or 0, item.get("year") or 0), reverse=True)
            return [
                {
                    "ref_no": item.get("ref_no"),
                    "title": item.get("title"),
                    "year": item.get("year"),
                    "venue": item.get("venue"),
                }
                for item in ranked[:top]
            ]

        return {
            "topic": "压缩对象 × 压缩时机 × 监督信号 × 评测协议",
            "dimensions": ("压缩对象", "压缩时机", "监督信号", "评测协议"),
            "by_category": {name: len(items) for name, items in by_category.items()},
            "category_examples": {name: _brief(items) for name, items in by_category.items()},
            "routes": {name: {"count": len(items), "examples": _brief(items)} for name, items in routes.items()},
            "years": _count(paper.get("year") for paper in papers),
            "source_types": _count(paper.get("source_type") for paper in papers),
            "note": "分类来自文献表 category 字段；技术路线由标题关键词规则归组（可复核，不引入外部判断）。",
        }

    def _build_outline(self, topic: str, taxonomy: dict[str, Any], papers: list[dict[str, Any]]) -> dict[str, Any]:
        """按分类文献量分配每节引用预算，并把代表文献写入节内。"""
        by_category = taxonomy.get("by_category") or {}
        total = max(1, len(papers))
        sections: list[dict[str, Any]] = []

        for section_id, title, focus in SECTION_TEMPLATE:
            pool = papers if focus == "全篇" else [p for p in papers if p.get("category") == focus]
            ranked = sorted(pool, key=lambda item: (item.get("citation_count") or 0, item.get("year") or 0), reverse=True)
            budget = max(3, round(len(ranked) / total * 60)) if focus != "全篇" else 6
            sections.append(
                {
                    "id": section_id,
                    "title": title,
                    "focus": focus,
                    "citations_budget": budget,
                    "available": len(ranked),
                    "key_papers": [
                        {"ref_no": item.get("ref_no"), "title": (item.get("title") or "")[:80]}
                        for item in ranked[:5]
                    ],
                    "key_points": _key_points(focus, by_category, ranked),
                }
            )

        return {
            "topic": topic,
            "level": 3,
            "sections": sections,
            "citations_budget": sum(section["citations_budget"] for section in sections),
            "available_papers": len(papers),
            "note": "预算按各分类文献量占比分配；实际引用数由写作与校验阶段回收。",
        }

    def _comparison_matrix(self, papers: list[dict[str, Any]]) -> list[dict[str, Any]]:
        """方法对比表：只放**文献表里真实存在**的字段，缺失一律显式标注。"""
        rows: list[dict[str, Any]] = []
        for paper in sorted(papers, key=lambda item: (item.get("year") or 0), reverse=True)[:40]:
            title = str(paper.get("title") or "")
            routes = [route for route, keywords in ROUTE_KEYWORDS.items() if any(k in title.lower() for k in keywords)]
            rows.append(
                {
                    "ref_no": paper.get("ref_no"),
                    "title": title[:90],
                    "year": paper.get("year"),
                    "venue": paper.get("venue"),
                    "category": paper.get("category"),
                    "route": "/".join(routes) or "未归类",
                    "compression_rate": "未抽取",
                    "accuracy_drop": "未抽取",
                    "needs_training": "未抽取",
                    "note": "数值需人工从原文核对后补（规则脚本不猜数字）",
                }
            )
        return rows


def _count(values: Any) -> dict[str, int]:
    counts: dict[str, int] = {}
    for value in values:
        key = str(value or "未知")
        counts[key] = counts.get(key, 0) + 1
    return counts


def _key_points(focus: str, by_category: dict[str, int], ranked: list[dict[str, Any]]) -> list[str]:
    """每节的论证要点（模板 + 实际文献量，避免空话）。"""
    top = ranked[0] if ranked else None
    anchor = f"代表工作：{(top.get('title') or '')[:60]}（{top.get('year')}）" if top else "暂无代表工作"
    if focus == "全篇":
        return ["研究问题与动机", anchor]
    return [
        f"该分类共 {by_category.get(focus, len(ranked))} 篇（本节可引 {len(ranked)} 篇）",
        anchor,
        "压缩率-精度权衡证据",
    ]
