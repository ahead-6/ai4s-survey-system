"""文献检索智能体 / Literature Search Agent.

作业2 图3 的 `AG1 文献检索智能体`，图4 工作流第 1–2 步（检索 → 筛选）。

职责
----
1. **检索式构造**：把研究主题拆成概念块并扩展同义词，生成布尔检索式。
   示例（智能体思维链压缩方向）::

       ("chain-of-thought" OR "CoT" OR "reasoning trace")
       AND ("compress*" OR "summariz*" OR "distill*" OR "prun*" OR "latent")
       AND ("agent" OR "LLM" OR "multi-agent")

2. **多源检索**：OpenAlex / Semantic Scholar / Crossref / arXiv（中文核心可选）。
3. **筛选（Screening）**：标题摘要级 → 全文级；纳入/排除标准可解释、可回放。
4. **去重与配额管理**：DOI 归一 + 标题 SimHash；对照作业配额（期刊会议 80+、
   综述 30+、标准 20+、中文核心 30+、白皮书 20+、专著 10+、预印本 10+）
   给出缺口并触发补充检索轮次。
5. **滚雪球**：前向/后向引文扩展，直到达到 200 篇且覆盖饱和。

输入 / 输出
-----------
- 输入: ``{"topic": str, "query": str | None, "year_from": int, "target_count": 200,
  "quota": {...}}``
- 输出: ``{"search.query_plan": {...}, "search.records": [...],
  "search.screened": [...], "search.coverage": {...}}``

账本事件
--------
``tool.called``（academic_search）/ ``search.round`` / ``search.screened`` /
``search.coverage``

实现状态：**CORE（核心实现）** —— 评分点「200 篇真实可追溯文献」。
P3 阶段实现；依赖 ``tools.academic_search``。
"""

from __future__ import annotations

from typing import Any, ClassVar

from .base import AgentRole, AgentSpec, AgentTask, AgentResult, BaseAgent, ImplementationLevel
from .registry import registry


@registry.register
class LiteratureSearchAgent(BaseAgent):
    """面向研究主题的多源检索与筛选。"""

    spec: ClassVar[AgentSpec] = AgentSpec(
        name="literature_search",
        display_name="文献检索智能体 / Literature Search",
        role=AgentRole.WORKER,
        implementation=ImplementationLevel.CORE,
        summary="构造检索式，跨源检索并筛选文献，输出满足 200 篇与来源配额的候选集合。",
        capabilities=("query_expansion", "multi_source_search", "screening", "deduplication", "citation_snowballing"),
        consumes=("plan.execution", "user.request"),
        produces=("search.query_plan", "search.records", "search.screened", "search.coverage"),
        tools=("academic_search", "pdf_parse", "reference_manager"),
        required_inputs=("topic",),
        max_retries=2,
    )

    async def run(self, task: AgentTask) -> AgentResult:
        """执行一轮「构造检索式 → 检索 → 去重 → 筛选 → 配额核算」。

        TODO(P3):
        1. 主题词抽取与同义词扩展（可用领域词表 + LLM 生成，结果落账本便于复现）；
        2. 调 ``academic_search``（多源并发），按 DOI/标题去重；
        3. 标题摘要级筛选：纳入/排除标准显式记录（``search.screened`` 事件带理由）；
        4. 调 ``reference_manager`` 的 ``upsert`` 与 ``coverage_report``；
        5. 配额不足则返回 ``AgentStatus.SUCCEEDED`` 但 ``notes`` 标注缺口，
           由主智能体决定追加轮次（不要在此处自循环，避免失去全局预算控制）。
        """
        raise NotImplementedError("LiteratureSearchAgent.run 计划在里程碑 P3 实现")

    async def build_query(self, topic: str, *, synonyms: dict[str, list[str]] | None = None) -> str:
        """把主题转换为布尔检索式（纯函数，便于单测与缓存）。"""
        raise NotImplementedError("TODO(P3): 概念块拆分 + 同义词扩展 + 字段限定")

    async def snowball(self, seed_dois: list[str], *, rounds: int = 2, limit_per_seed: int = 20) -> AgentResult:
        """以 10 篇种子文献为起点做引文滚雪球，补齐长尾文献。

        TODO(P3): 前向/后向扩展 → 去重 → 按被引量与新近度排序 → 交筛选。
        """
        raise NotImplementedError("TODO(P3): 依赖 academic_search.expand_citations")

    async def screen(self, records: list[dict], criteria: dict[str, Any]) -> list[dict]:
        """可解释筛选：每条记录返回 ``{keep, reason, stage}``。"""
        raise NotImplementedError("TODO(P3): 规则 + 模型双通道，理由必须可回放")
