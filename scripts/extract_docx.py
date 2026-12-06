"""把作业要求 docx 抽取成纯文本（含表格、编号、样式），供核对用。

用法：python extract_docx.py <input.docx> <output.txt>
"""

import sys

from docx import Document
from docx.table import Table
from docx.text.paragraph import Paragraph


def iter_block_items(parent):
    from docx.oxml.ns import qn

    body = parent.element.body
    for child in body.iterchildren():
        if child.tag == qn("w:p"):
            yield Paragraph(child, parent)
        elif child.tag == qn("w:tbl"):
            yield Table(child, parent)


def main() -> int:
    source, target = sys.argv[1], sys.argv[2]
    document = Document(source)
    lines: list[str] = []
    index = 0
    for block in iter_block_items(document):
        if isinstance(block, Paragraph):
            text = block.text.rstrip()
            if not text.strip():
                continue
            index += 1
            style = block.style.name if block.style is not None else ""
            tag = f"[{style}]" if style and style != "Normal" else ""
            lines.append(f"{index:03d} {tag}{text}")
        else:
            index += 1
            lines.append(f"{index:03d} <TABLE {len(block.rows)}x{len(block.columns)}>")
            for row_no, row in enumerate(block.rows, start=1):
                cells = []
                seen = set()
                for cell in row.cells:
                    if id(cell._tc) in seen:
                        continue
                    seen.add(id(cell._tc))
                    cells.append(" ".join(cell.text.split()))
                lines.append(f"     r{row_no}: " + " | ".join(cells))
            lines.append("     </TABLE>")
    with open(target, "w", encoding="utf-8") as handle:
        handle.write("\n".join(lines))
    print(f"paragraphs+tables: {index}; written: {target}")
    return 0


if __name__ == "__main__":
    raise SystemExit(main())
