"""综述写作智能体 / Survey Writing Agent.

作业2 图3 的 `AG4 综述写作智能体`，图4 工作流第 4–6 步（提纲 → 撰写 → 修订）。

职责
----
1. **分节撰写**：按提纲逐节生成，每节显式携带引用键（citekey），
   严禁出现无出处论断；篇幅按 ``citations_budget`` 与页数预算分配。
2. **证据约束**：每段写作前先取 ``search.screened`` + ``pdf_parse`` 的原文片段，
   生成「引用 → 原文 → 论断」映射，随草稿一起入库（这是引用校验的输入）。
3. **交叉引用**：确保正文引用的每个 citekey 都存在于引用库，反之引用库中的
   每条都在正文至少出现一次（双向闭环，避免"凑数文献"）。
4. **修订**：消费 ``validation.report``，逐条修复（删、换、补证据、改表述）。
5. **成稿导出**：Markdown / DOCX / PDF，参考文献按 GB/T 7714 或 IEEE 排序。

输入 / 输出
-----------
- 输入: ``{"outline": {...}, "records": [...], "validation": {...} | None,
  "target_pages": 6, "language": "zh"}``
- 输出: ``{"survey.draft": {...}, "survey.final": {...}, "refs.bib": str}``

账本事件
--------
``section.drafted`` / ``draft.revised`` / ``artifact.created``（kind=survey.draft）

实现状态：**CORE（核心实现）** —— 评分点「5 页正文 + 200 引用 + 论证质量」。
P5 阶段实现。
"""

from __future__ import annotations

from typing import Any, ClassVar

from .base import AgentRole, AgentSpec, AgentTask, AgentResult, BaseAgent, ImplementationLevel
from .registry import registry


@registry.register
class SurveyWritingAgent(BaseAgent):
    """分节撰写、交叉引用与修订。"""

    spec: ClassVar[AgentSpec] = AgentSpec(
        name="survey_writing",
        display_name="综述写作智能体 / Survey Writing",
        role=AgentRole.WORKER,
        implementation=ImplementationLevel.CORE,
        summary="按提纲分节撰写综述，逐段绑定引用证据，消费校验报告完成修订并导出终稿。",
        capabilities=("section_writing", "citation_binding", "cross_reference", "revision", "format_export"),
        consumes=("outline", "search.screened", "validation.report"),
        produces=("survey.draft", "survey.final", "refs.bib"),
        tools=("pdf_parse", "reference_manager"),
        required_inputs=("outline",),
        max_retries=1,
    )

    async def run(self, task: AgentTask) -> AgentResult:
        """按提纲撰写全文并产出草稿 Artifact。

        TODO(P5):
        1. 遍历提纲章节，逐节构造提示（含本节文献清单与要点），流式写入；
        2. 每段输出结构化引用：``{"text": ..., "cites": ["key1", ...], "evidence": [...]}``；
        3. 汇总为 ``survey.draft``（Markdown + 引用映射表），登记 Artifact；
        4. 页数估算：按 ``chars_per_page``（中文约 900–1100 字/页）换算，
           不足 5 页正文则回到 method_design 扩充提纲。
        """
        raise NotImplementedError("SurveyWritingAgent.run 计划在里程碑 P5 实现")

    async def revise(self, draft: dict[str, Any], report: dict[str, Any]) -> AgentResult:
        """根据 ``validation.report`` 逐条修订。

        TODO(P5): 支持三类修复动作 —— 删除无据论断、替换为可核实文献、
        补充原文引用位置；修订产生新版本 Artifact（version+1），旧版本保留。
        """
        raise NotImplementedError("TODO(P5): 校验报告驱动的定点修订")

    async def export(self, draft: dict[str, Any], *, fmt: str = "docx", style: str = "gbt7714") -> AgentResult:
        """导出终稿与参考文献文件。

        TODO(P5): python-docx 生成 DOCX；bibtex 由 reference_manager 输出；
        导出的文件登记为 Artifact（kind=survey.final / refs.bib）。
        """
        raise NotImplementedError("TODO(P5): 导出与排版")
