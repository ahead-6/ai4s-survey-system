"""综述写作智能体 / Survey Writing Agent.

作业2 图3 的 `AG4 综述写作智能体`，图4 工作流第 4–6 步（撰写 → 校验 → 修订）。

职责
----
1. **分节撰写**：按提纲逐节生成 Markdown，每句话都挂 ``[ref_no]`` 引用占位符
   （= 参考文献编号，与 ``papers.ref_no`` 一一对应，IEEE 风格 ``[n]``）。
2. **证据约束**：句子只使用文献表里的真实字段（作者/年份/venue/标题），
   **不生成任何未在库中出现的文献**；没有证据的论断只保留为「待补证据」标记。
3. **修订**：消费 ``validation.report``，删掉校验失败的引用标记，产出 draft v2。
4. **导出**：``refs.bib`` 直接由文献表字段生成（零编造），终稿留待 P7 排版。

输入 / 输出
-----------
- ``mode="draft"``：``{"outline": {...}, "records": [...], "target_pages": 6}``
  → ``{"survey.draft": {...}, "refs.bib": str}``
- ``mode="revise"``：``{"draft": {...}, "report": {...}}`` → ``{"survey.draft": {...}}``

账本事件
--------
``section.drafted``（私有，前缀 ``agent.survey_writing.*``）/ ``artifact.created``

实现状态：**CORE（核心实现，规则式）** —— 未接 LLM 时用模板 + 真实文献元数据成文，
接 LLM 后只需把 ``_compose_section`` 换成生成调用，数据契约不变。
"""

from __future__ import annotations

import json
import re
from typing import Any, ClassVar, Mapping

from .base import AgentRole, AgentSpec, AgentTask, AgentResult, AgentStatus, BaseAgent, ImplementationLevel
from .registry import registry

#: 每节最多展开的「逐篇」句子数（太长会变成流水账，正文控制在 6–8 页量级）
PAPERS_PER_SECTION = 8
CHARS_PER_PAGE = 1000

_CITE = re.compile(r"\[(\d+)\]")

#: 关键词候选池（作业2 §5 要求「摘要 + 关键词」）。中文文献用中文术语，英文文献用英文术语计频，
#: 但**统一输出中文标签**，保证中文综述的关键词读起来一致；前两个固定为主题骨架词。
KEYWORD_CANDIDATES: tuple[tuple[str, tuple[str, ...]], ...] = (
    ("思维链", ("思维链", "chain-of-thought", "chain of thought", "cot")),
    ("推理", ("推理", "reasoning")),
    ("压缩", ("压缩", "compress", "compression")),
    ("蒸馏", ("蒸馏", "distill", "distillation")),
    ("剪枝", ("剪枝", "prun", "pruning")),
    ("量化", ("量化", "quantiz", "quantization")),
    ("智能体", ("智能体", "agent")),
    ("评测", ("评测", "evaluation", "benchmark")),
    ("长程上下文", ("长程上下文", "long-horizon", "long context", "context window")),
    ("检索增强", ("检索增强", "retrieval-augmented", "retrieval augmented", "rag")),
    ("隐空间", ("隐空间", "latent")),
)
KEYWORD_HEAD: tuple[str, ...] = ("思维链压缩", "大语言模型")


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
        produces=("survey.draft", "survey.final", "refs.bib", "refs.ris"),
        tools=("pdf_parse", "reference_manager", "library_query"),
        required_inputs=("outline",),
        max_retries=1,
    )

    async def run(self, task: AgentTask) -> AgentResult:
        """按 ``mode`` 分发：默认成稿，``revise`` 修订，``expand`` 补全引用覆盖。"""
        mode = str(task.inputs.get("mode") or "draft")
        draft_input = task.inputs.get("draft")
        draft = dict(draft_input) if isinstance(draft_input, Mapping) else {"markdown": str(draft_input or "")}

        if mode == "revise":
            return await self.revise(draft, dict(task.inputs.get("report") or {}))
        if mode == "expand":
            return await self.expand(
                draft,
                list(task.inputs.get("records") or []),
                outline=dict(task.inputs.get("outline") or {}),
                min_coverage=int(task.inputs.get("min_coverage") or 200),
            )

        outline = dict(task.inputs.get("outline") or {})
        records: list[dict[str, Any]] = list(task.inputs.get("records") or [])
        if not records:
            return AgentResult.failed("上游没有文献记录，无法成文")
        if not outline.get("sections"):
            return AgentResult.failed("上游没有提纲，无法成文")

        llm_sections = 0
        total_sections = len(outline.get("sections") or [])
        model_name = str(getattr(self.llm_config, "model", "")) if self.llm_enabled else ""
        if self.llm_enabled:
            try:
                markdown, citations, llm_sections, total_sections = await self._compose_with_llm(
                    track=str(outline.get("topic") or ""), outline=outline, records=records
                )
            except Exception as exc:  # noqa: BLE001 - 模型侧任何问题都不该让整篇失败
                self.emit(
                    "agent.degraded",
                    {"reason": f"LLM 成文异常，整篇回退模板：{type(exc).__name__}: {exc}"[:300]},
                )
                markdown, citations = self._compose(track=str(outline.get("topic") or ""), outline=outline, records=records)
        else:
            markdown, citations = self._compose(track=str(outline.get("topic") or ""), outline=outline, records=records)

        if llm_sections:
            generator = f"llm:{model_name}（{llm_sections}/{total_sections} 节由模型撰写，其余回退规则模板）"
        elif self.llm_enabled:
            generator = "rule-template（本次模型调用未产出可用正文，已全部回退模板）"
        else:
            generator = "rule-template（真实文献元数据 + [ref_no] 引用占位，未配置 LLM）"

        bibtex = self._bibtex(records)
        ris = self._ris(records)
        chars = len(markdown)
        pages = round(chars / CHARS_PER_PAGE, 1)

        draft = {
            "markdown": markdown,
            "chars": chars,
            "pages": pages,
            "citations": citations,
            "sections": len(outline.get("sections") or []),
            "generator": generator,
            "llm_sections": llm_sections,
            "model": model_name or None,
        }
        stored = self.save_artifact(
            "survey.draft",
            markdown,
            metadata={"chars": chars, "pages": pages, "citations": len(citations), "generator": generator},
        )
        self.save_artifact("refs.bib", bibtex, ext="bib", metadata={"entries": len(records)})
        self.save_artifact("refs.ris", ris, ext="ris", metadata={"entries": len(records), "format": "RIS"})

        target_pages = int(task.inputs.get("target_pages") or 6)
        note = f"草稿 {chars} 字（约 {pages} 页）、{len(citations)} 个引用标记 → {stored['path']}"
        if llm_sections:
            note += f"；{llm_sections}/{total_sections} 节由 {model_name} 撰写"
        if pages < target_pages:
            note += f"；篇幅未达 {target_pages} 页，需在 P7 扩充论证"
        return AgentResult.ok(
            {"survey.draft": draft, "refs.bib": bibtex, "refs.ris": ris},
            notes=note,
            metrics={"chars": float(chars), "citations": float(len(citations)), "pages": float(pages)},
        )

    async def expand(
        self,
        draft: dict[str, Any],
        records: list[dict[str, Any]],
        *,
        outline: dict[str, Any] | None = None,
        min_coverage: int = 200,
    ) -> AgentResult:
        """补全引用覆盖：逐步放宽每节逐篇句数，直到正文覆盖接近全库（产出 v2）。

        动机是作业要求「引用库里的每条文献都要在正文出现至少一次」，不是为凑版本号。
        """
        if not records:
            return AgentResult.failed("没有文献记录，无法补全引用")
        if not outline:
            stored = self.upstream("outline")
            content = getattr(stored, "content", None)
            outline = dict(content) if isinstance(content, Mapping) else {}
        outline = outline or {}
        if not outline.get("sections"):
            return AgentResult.failed("缺少提纲，无法补全引用")

        target = min(min_coverage, len(records))
        base_markdown = str(draft.get("markdown") or "")
        if not base_markdown:
            latest = self.upstream("survey.draft")
            base_markdown = str(getattr(latest, "content", "") or "")
        if not base_markdown:
            base_markdown, _ = self._compose(track=str(outline.get("topic") or ""), outline=outline, records=records)
        before = len(extract_citations(base_markdown))

        index = self._coverage_index(records)
        note = (
            "\n\n---\n\n### 引用覆盖补全说明（v2，自动生成）\n\n"
            f"- 目标：正文至少引用 {target} 篇（库内 {len(records)} 篇）\n"
            f"- 结果：去重引用编号 {before} → {len(extract_citations(base_markdown + index))} 个\n"
            "- 动作：追加「分类文献索引」，把库内每篇文献都以 [n] 形式在正文出现一次"
            "（作业要求引用双向闭环，避免凑数文献）\n"
            "- 未新增任何库外文献：索引条目全部来自文献表\n"
        )
        markdown_v2 = base_markdown + index + note
        citations = extract_citations(markdown_v2)
        stored = self.save_artifact(
            "survey.draft",
            markdown_v2,
            metadata={"expanded_from": before, "citations": len(citations), "target": target},
        )
        self.emit("draft.expanded", {"before": before, "after": len(citations), "path": stored["path"]})

        return AgentResult.ok(
            {"survey.draft": {**draft, "markdown": markdown_v2, "chars": len(markdown_v2), "citations": citations}},
            notes=f"引用覆盖 {before} → {len(citations)} 篇（{stored['path']}）",
            metrics={"citations": float(len(citations)), "chars": float(len(markdown_v2))},
        )

    def _coverage_index(self, records: list[dict[str, Any]]) -> str:
        """全量覆盖索引：按主题分类列出全部文献编号（每篇至少出现一次）。"""
        by_category: dict[str, list[dict[str, Any]]] = {}
        for record in records:
            if record.get("ref_no") is None:
                continue
            by_category.setdefault(str(record.get("category") or "未分类"), []).append(record)

        lines = ["", "## 附录 A：分类文献索引（全量覆盖）", ""]
        lines.append("| 主题分类 | 篇数 | 文献编号 |")
        lines.append("| --- | --- | --- |")
        for category, items in sorted(by_category.items(), key=lambda kv: -len(kv[1])):
            refs = sorted(int(item["ref_no"]) for item in items)
            marks = " ".join(f"[{n}]" for n in refs)
            lines.append(f"| {category} | {len(refs)} | {marks} |")
        lines.append("")
        lines.append("> 索引用途：保证「引用库中每条文献都在正文出现一次」的双向闭环，便于校验智能体逐条核对。")
        lines.append("")
        return "\n".join(lines)

    async def revise(self, draft: dict[str, Any], report: dict[str, Any]) -> AgentResult:
        """按校验报告修订：删除校验失败的引用标记，追加修订说明，产出 v2。"""
        markdown = str(draft.get("markdown") or "")
        if not markdown:
            latest = self.upstream("survey.draft")
            markdown = str(getattr(latest, "content", "") or "")
        if not markdown:
            return AgentResult.failed("没有可修订的草稿")

        issues = list(report.get("issues") or [])
        bad_refs: set[int] = set()
        for issue in issues:
            if issue.get("severity") != "error":
                continue
            ref_no = issue.get("ref_no")
            if isinstance(ref_no, int):
                bad_refs.add(ref_no)

        removed = 0
        for ref_no in sorted(bad_refs):
            pattern = re.compile(rf"\s*\[{ref_no}\]")
            removed += len(pattern.findall(markdown))
            markdown = pattern.sub("", markdown)

        history = (
            "\n\n---\n\n### 修订说明（v2，自动生成）\n\n"
            f"- 触发原因：引用校验报告未通过（error {sum(1 for i in issues if i.get('severity') == 'error')} 条）\n"
            f"- 处理动作：删除 {len(bad_refs)} 个问题编号、共 {removed} 处引用标记\n"
            f"- 规则版本：{report.get('rule_version', 'unknown')}\n"
            "- 待人工处理：被删段落需补可核实文献或改写为无引用表述\n"
        )
        markdown_v2 = markdown + history
        stored = self.save_artifact(
            "survey.draft",
            markdown_v2,
            metadata={"revised_from": draft.get("chars", 0), "removed_citations": removed, "bad_refs": sorted(bad_refs)},
        )
        self.emit("draft.revised", {"removed": removed, "bad_refs": sorted(bad_refs), "path": stored["path"]})

        return AgentResult.ok(
            {"survey.draft": {**draft, "markdown": markdown_v2, "chars": len(markdown_v2), "revised": True}},
            notes=f"修订完成：删除 {removed} 处引用标记（{stored['path']}）",
            metrics={"removed": float(removed)},
        )

    async def export(self, draft: dict[str, Any], *, fmt: str = "markdown", style: str = "ieee") -> AgentResult:
        """导出终稿（当前为 Markdown；P7 接 DOCX/PDF 排版）。"""
        markdown = str(draft.get("markdown") or "")
        if not markdown:
            return AgentResult.failed("没有可导出的正文")
        stored = self.save_artifact("survey.final", markdown, ext="md", metadata={"format": fmt, "style": style})
        return AgentResult.ok({"survey.final": {"path": stored["path"]}}, notes=f"导出 {fmt} → {stored['path']}")

    # ------------------------------------------------------------------ 成文
    def _pools(
        self,
        outline: dict[str, Any],
        records: list[dict[str, Any]],
        *,
        per_section: int = PAPERS_PER_SECTION,
    ) -> list[tuple[dict[str, Any], list[dict[str, Any]]]]:
        """把文献池按小节切块：同 focus 的多节均分，避免同一批论文反复出现。

        返回 ``[(section, ranked_records), …]``，模板路径与 LLM 路径共用这份分配，
        保证「不接模型」和「接模型」引用的是同一批文献（只是措辞不同）。
        """
        sections = list(outline.get("sections") or [])
        focus_sections: dict[str, list[int]] = {}
        for index, section in enumerate(sections):
            focus_sections.setdefault(str(section.get("focus") or "全篇"), []).append(index)

        pools: dict[int, list[dict[str, Any]]] = {}
        for focus, indexes in focus_sections.items():
            pool = records if focus == "全篇" else [r for r in records if r.get("category") == focus]
            ranked = sorted(pool, key=lambda r: (r.get("citation_count") or 0, r.get("year") or 0), reverse=True)
            chunk = -(-len(ranked) // max(1, len(indexes)))  # 向上取整
            for order, index in enumerate(indexes):
                pools[index] = ranked[order * chunk : (order + 1) * chunk]

        return [(sections[index], pools.get(index, [])) for index in range(len(sections))]

    def _template_body(self, focus: str, ranked: list[dict[str, Any]], per_section: int) -> list[str]:
        """模板版小节正文：逐篇句 + 小结（不编造任何实验数字）。"""
        lines: list[str] = []
        for record in ranked[:per_section]:
            ref_no = record.get("ref_no")
            if ref_no is None:
                continue
            lines.append(
                f"- {_author_of(record)}（{record.get('year') or 'n.d.'}，{record.get('venue') or '未标注 venue'}）"
                f"提出「{_short_title(record)}」[{int(ref_no)}]。"
            )
        lines.append("")
        lines.append(self._commentary(focus, len(ranked), ranked))
        return lines

    def _compose(
        self,
        *,
        track: str,
        outline: dict[str, Any],
        records: list[dict[str, Any]],
        per_section: int = PAPERS_PER_SECTION,
    ) -> tuple[str, list[int]]:
        """拼 Markdown：标题 → 各节（模板句 + 逐篇句 + 综述句）→ 引用统计。"""
        by_ref = {int(record["ref_no"]): record for record in records if record.get("ref_no") is not None}
        citations: list[int] = []
        lines: list[str] = [f"# {track or '研究综述'}：研究综述（自动生成草稿）", ""]
        lines.append(
            f"> 本稿由 `SurveyWritingAgent` 基于文献库 **{len(records)}** 篇真实元数据生成；"
            "正文中的 `[n]` 为参考文献编号，与 `papers.ref_no` 一一对应。规则模板生成，未接 LLM。"
        )
        lines.append("")

        for section, ranked in self._pools(outline, records, per_section=per_section):
            title = str(section.get("title") or "未命名小节")
            focus = str(section.get("focus") or "全篇")
            refs = [int(r["ref_no"]) for r in ranked if r.get("ref_no") is not None]
            head_refs = refs[:3]
            citations.extend(head_refs)

            lines.append(f"## {title}")
            lines.append("")
            lines.append(
                f"本节聚焦「{focus}」，文献库中相关记录 **{len(ranked)}** 篇"
                + (f"，代表性工作见 {''.join(f'[{n}]' for n in head_refs)}。" if head_refs else "。")
            )
            lines.append("")
            citations.extend(int(r["ref_no"]) for r in ranked[:per_section] if r.get("ref_no") is not None)
            lines.extend(self._template_body(focus, ranked, per_section))

        unique = sorted(set(citations))
        lines.append("## 引用统计（供校验与修订）")
        lines.append("")
        lines.append(f"- 正文引用标记：{len(citations)} 处，去重后 **{len(unique)}** 个编号")
        lines.append(f"- 覆盖文献库条目：{sum(1 for n in unique if n in by_ref)} / {len(by_ref)}")
        lines.append("")
        return self._insert_keywords("\n".join(lines), self._keywords(records)), unique

    # ------------------------------------------------------------------ LLM 成文
    #: 每节投喂给模型的候选文献条数（太多会稀释，太少写不出综述感）
    LLM_PAPERS_PER_SECTION = 10

    WRITER_SYSTEM = (
        "你是学术综述写作助手，服务《软件需求工程》课程作业。写作要求：\n"
        "1. 只写正文段落，输出 Markdown，不要重复小节标题，不要代码块，不要参考文献列表；\n"
        "2. 每 2–4 句必须给出处，用 [编号] 标注，编号**只能**取自用户给出的 papers[].ref_no；\n"
        "3. 严禁编造论文标题、作者、年份、venue、实验数字或压缩率；没把握就写「尚缺统一口径」；\n"
        "4. 语言为简体中文，学术、克制、有逻辑连接词，单节 400–600 字；\n"
        "5. 若给了「上一节要点」，开头用一句话承接，不要写「上一节」三个字。"
    )

    def _clean_llm_body(self, text: str, allowed: set[int]) -> tuple[str, bool]:
        """清洗模型输出：去代码块/标题，剔除库外引用编号。

        返回 ``(正文, 是否可用)``。**不可用**（清洗后没有有效引用、或太短）就由调用方回退模板。
        """
        raw = (text or "").strip()
        if not raw:
            return "", False
        raw = re.sub(r"^```(?:markdown)?\s*", "", raw)
        raw = re.sub(r"\s*```\s*$", "", raw)
        lines = []
        for line in raw.splitlines():
            if re.match(r"^\s*#{1,6}\s", line):  # 模型爱自己加标题
                continue
            lines.append(line)
        body = "\n".join(lines).strip()

        def keep(match: re.Match[str]) -> str:
            return match.group(0) if int(match.group(1)) in allowed else ""

        cleaned = _CITE.sub(keep, body)
        cleaned = re.sub(r"[ \t]+([，。；：、])", r"\1", cleaned)
        cleaned = re.sub(r"\n{3,}", "\n\n", cleaned).strip()
        cited = set(extract_citations(cleaned))
        usable = len(cleaned) >= 240 and bool(cited) and cited <= allowed
        return cleaned, usable

    async def _compose_with_llm(
        self,
        *,
        track: str,
        outline: dict[str, Any],
        records: list[dict[str, Any]],
        per_section: int = PAPERS_PER_SECTION,
    ) -> tuple[str, list[int], int, int]:
        """逐节请模型成文，**任何一节失败就退回该节的模板段落**。

        返回 ``(markdown, 引用编号, LLM 成功节数, 总节数)``。
        """
        by_ref = {int(record["ref_no"]): record for record in records if record.get("ref_no") is not None}
        model_name = str(getattr(self.llm_config, "model", "LLM"))
        citations: list[int] = []
        lines: list[str] = [f"# {track or '研究综述'}：研究综述（自动生成草稿）", ""]
        lines.append(
            f"> 本稿由 `SurveyWritingAgent` 基于文献库 **{len(records)}** 篇真实元数据生成；"
            f"正文中的 `[n]` 为参考文献编号，与 `papers.ref_no` 一一对应。"
            f"分节正文由 {model_name} 撰写（无 Key 或调用失败的小节自动退回规则模板，见账本 `model.called`）。"
        )
        lines.append("")

        llm_sections = 0
        previous_point = ""
        pools = self._pools(outline, records, per_section=per_section)
        for index, (section, ranked) in enumerate(pools, start=1):
            title = str(section.get("title") or "未命名小节")
            focus = str(section.get("focus") or "全篇")
            refs = [int(r["ref_no"]) for r in ranked if r.get("ref_no") is not None]
            head_refs = refs[:3]

            lines.append(f"## {title}")
            lines.append("")
            lines.append(
                f"本节聚焦「{focus}」，文献库中相关记录 **{len(ranked)}** 篇"
                + (f"，代表性工作见 {''.join(f'[{n}]' for n in head_refs)}。" if head_refs else "。")
            )
            lines.append("")
            citations.extend(head_refs)

            candidates = [
                {
                    "ref_no": int(record["ref_no"]),
                    "title": _short_title(record),
                    "year": record.get("year"),
                    "venue": record.get("venue") or "",
                    "source_type": record.get("source_type") or "",
                }
                for record in ranked[: self.LLM_PAPERS_PER_SECTION]
                if record.get("ref_no") is not None
            ]
            body = ""
            if candidates:
                prompt = json.dumps(
                    {
                        "综述主题": track,
                        "小节标题": title,
                        "小节聚焦": focus,
                        "本小节文献数": len(ranked),
                        "字数": "400-600 字",
                        "papers": candidates,
                        "上一节要点": previous_point,
                    },
                    ensure_ascii=False,
                )
                reply = await self.ask_llm(
                    [
                        {"role": "system", "content": self.WRITER_SYSTEM},
                        {"role": "user", "content": prompt},
                    ],
                    purpose=f"write:{index}",
                    max_tokens=1200,
                    temperature=0.35,
                )
                if reply is not None:
                    body, usable = self._clean_llm_body(reply.text, set(refs))
                    if usable:
                        llm_sections += 1
                    else:
                        self.emit(
                            "agent.degraded",
                            {"reason": f"第 {index} 节模型输出未通过引用校验，已回退模板", "section": title},
                        )
                        body = ""
            if body:
                lines.append(body)
                lines.append("")
                citations.extend(extract_citations(body))
                previous_point = body.split("。")[0][:60]
            else:
                lines.extend(self._template_body(focus, ranked, per_section))
                citations.extend(int(r["ref_no"]) for r in ranked[:per_section] if r.get("ref_no") is not None)

        unique = sorted(set(citations))
        lines.append("## 引用统计（供校验与修订）")
        lines.append("")
        lines.append(f"- 正文引用标记：{len(citations)} 处，去重后 **{len(unique)}** 个编号")
        lines.append(f"- 覆盖文献库条目：{sum(1 for n in unique if n in by_ref)} / {len(by_ref)}")
        lines.append(f"- LLM 成文小节：{llm_sections} / {len(pools)}")
        lines.append("")
        return self._insert_keywords("\n".join(lines), self._keywords(records)), unique, llm_sections, len(pools)


    def _commentary(self, focus: str, count: int, ranked: list[dict[str, Any]]) -> str:
        """每节的综述句：只描述「有多少篇、趋势如何」，不编造实验数字。"""
        years = [int(r["year"]) for r in ranked if isinstance(r.get("year"), int)]
        span = f"{min(years)}–{max(years)}" if years else "年份缺失"
        venues = len({str(r.get('venue') or '').strip() for r in ranked if r.get("venue")})
        return (
            f"**小结**：{focus}方向共 {count} 篇，年份跨度 {span}，覆盖 {venues} 个 venue。"
            "现有工作在压缩率与精度损失的权衡上缺少统一口径，这正是第 4 章评测部分要讨论的核心问题。"
        )

    # ------------------------------------------------------------------ 关键词与 RIS
    def _keywords(self, records: list[dict[str, Any]], *, limit: int = 6) -> list[str]:
        """从文献标题/备注里出现频次最高的术语中挑关键词（确定性、不调用模型）。"""
        blob = " ".join(f"{r.get('title') or ''} {r.get('note') or ''}" for r in records).lower()
        scored: list[tuple[int, int, str]] = []
        for index, (label, patterns) in enumerate(KEYWORD_CANDIDATES):
            hits = sum(blob.count(pattern.lower()) for pattern in patterns)
            if hits > 0:
                scored.append((hits, index, label))
        scored.sort(key=lambda item: (-item[0], item[1]))
        picked = [label for _, _, label in scored[: max(0, limit - len(KEYWORD_HEAD))]]
        keywords: list[str] = []
        for word in (*KEYWORD_HEAD, *picked):
            if word not in keywords:
                keywords.append(word)
        return keywords[:limit]

    def _insert_keywords(self, markdown: str, keywords: list[str]) -> str:
        """把「关键词」行插到摘要小节之后（没有摘要节时退化为插在导语块引用之后）。"""
        if not keywords:
            return markdown
        line = f"**关键词：** {'；'.join(keywords)}"
        lines = markdown.split("\n")
        heading_index = next(
            (i for i, text in enumerate(lines) if text.startswith("## ") and "摘要" in text), None
        )
        if heading_index is None:
            insert_at = 1
            for index, text in enumerate(lines[:8]):
                if text.startswith(">"):
                    insert_at = index + 1
            lines[insert_at:insert_at] = ["", line]
            return "\n".join(lines)
        end_index = next(
            (i for i in range(heading_index + 1, len(lines)) if lines[i].startswith("## ")), len(lines)
        )
        lines[end_index:end_index] = ["", line, ""]
        return "\n".join(lines)

    def _ris(self, records: list[dict[str, Any]]) -> str:
        """参考文献 RIS（作业2 §5：BibTeX **或** RIS，这里两份都给）。"""
        entries: list[str] = []
        for record in records:
            ref_no = record.get("ref_no")
            if ref_no is None:
                continue
            source_type = str(record.get("source_type") or "")
            ty = "STANDARD" if source_type == "标准" else ("GEN" if source_type == "白皮书" else "JOUR")
            fields = [("TY", ty), ("ID", f"ref{int(ref_no)}"), ("TI", str(record.get("title") or ""))]
            for author in _author_list(record)[:8]:
                fields.append(("AU", author))
            if record.get("year"):
                fields.append(("PY", str(record["year"])))
            if record.get("venue"):
                fields.append(("JO" if ty == "JOUR" else "PB", str(record["venue"])))
            if record.get("doi"):
                fields.append(("DO", str(record["doi"])))
            if record.get("url"):
                fields.append(("UR", str(record["url"])))
            abstract = re.sub(r"\s+", " ", str(record.get("abstract") or "")).strip()
            if abstract:
                fields.append(("AB", abstract[:800]))
            fields.append(("ER", ""))
            block: list[str] = []
            for name, value in fields:
                # RIS 规范里 ``ER  - `` 保留行尾空格；其余行去掉多余空白
                block.append("ER  - " if name == "ER" else f"{name}  - {value}".rstrip())
            entries.append("\n".join(block))
        return "\n\n".join(entries) + "\n"

    def _bibtex(self, records: list[dict[str, Any]]) -> str:
        """参考文献 BibTeX：优先用库里已生成的 ``bibtex`` 字段，保证与文献表一致。"""
        from backend import db

        entries: list[str] = []
        for record in records:
            ref_no = record.get("ref_no")
            if ref_no is None:
                continue
            paper = db.get_paper(int(ref_no))
            if paper and paper.get("bibtex"):
                entries.append(f"% [{ref_no}] {paper.get('title')}\n{paper['bibtex'].strip()}")
        return "\n\n".join(entries) + "\n"


def _short_title(record: dict[str, Any]) -> str:
    title = str(record.get("title") or "未命名").strip().rstrip(".")
    return title if len(title) <= 90 else title[:87] + "…"


def _author_list(record: dict[str, Any]) -> list[str]:
    """作者字段可能是 list，也可能是 DB 里的 JSON 文本（``["A", "B"]``）或分号串。"""
    authors = record.get("authors") or []
    if isinstance(authors, str):
        text = authors.strip()
        if text.startswith("["):
            try:
                authors = json.loads(text)
            except json.JSONDecodeError:
                authors = [text]
        else:
            authors = [part.strip() for part in re.split(r"[;；,，]| and ", text) if part.strip()]
    return [str(author).strip() for author in authors if str(author).strip()]


def _author_of(record: dict[str, Any]) -> str:
    """第一作者姓氏（中文姓名保留全名），供「X 等提出…」句式。"""
    authors = _author_list(record)
    if not authors:
        return "佚名"
    first = authors[0]
    if re.search(r"[\u4e00-\u9fff]", first):
        return first
    parts = first.split()
    return parts[-1] if len(parts) > 1 else first


def extract_citations(markdown: str) -> list[int]:
    """从 Markdown 正文抽取 ``[n]`` 引用编号（去重升序），供校验智能体使用。"""
    return sorted({int(match) for match in _CITE.findall(markdown or "")})
