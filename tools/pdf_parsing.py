"""PDF 解析工具 / PDF parsing MCP tool.

对应作业2 图3 的 `T2 PDF解析`，以及「质量保证」一节要求的
「使用文献检索、PDF 解析、引用校验智能体，确保引用真实、格式统一、可追溯」。

能力规划：
- 版面分析：标题/作者/摘要/章节/图表标题/参考文献区分块
- 章节树：输出 ``[{level, heading, text, page}]``，供写作智能体做证据定位
- 参考文献抽取：把 PDF 末尾条目解析为结构化记录（作者、题名、年、DOI）
- 证据定位：``(paper_id, page, quote)``，用于综述中的引文溯源

实现状态：SUPPORTING（P3 落地；先支持文本层 PDF，扫描件 OCR 为可选增强）。
"""

from __future__ import annotations

from typing import Any, ClassVar

from .base import MCPTool, ToolMaturity, ToolResult, ToolSpec


class PdfParsingTool(MCPTool):
    """PDF 结构化解析。"""

    spec: ClassVar[ToolSpec] = ToolSpec(
        name="pdf_parse",
        description=(
            "Parse a PDF into sections, references and page-anchored quotes. "
            "Returns a document tree plus extracted bibliography entries."
        ),
        maturity=ToolMaturity.SUPPORTING,
        input_schema={
            "type": "object",
            "properties": {
                "uri": {"type": "string", "description": "MinIO key / 本地路径 / https URL"},
                "mode": {"type": "string", "enum": ["sections", "references", "full"], "default": "full"},
                "max_pages": {"type": "integer"},
            },
            "required": ["uri"],
        },
        side_effects=("network", "fs"),
        cacheable=True,
    )

    async def call(self, **kwargs: Any) -> ToolResult:
        """解析 PDF 并返回文档树。

        TODO(P3): 选用 ``pymupdf``（速度快）或 ``docling``（版面质量高）；
        大文件走异步任务 + 结果缓存（按 content hash 命中）。
        """
        raise NotImplementedError("PdfParsingTool.call 计划在里程碑 P3 实现")

    async def extract_references(self, uri: str) -> ToolResult:
        """抽取参考文献条目并尽量补全 DOI。"""
        raise NotImplementedError("TODO(P3): 参考文献切分 + Crossref 反查")

    async def locate_quote(self, uri: str, claim: str, *, top_k: int = 3) -> ToolResult:
        """为一条论断定位支撑原文（页 + 引文），供引用校验与综述写作共用。"""
        raise NotImplementedError("TODO(P3): 向量检索 + 段落级匹配")
