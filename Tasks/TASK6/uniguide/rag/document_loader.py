"""Step 1a - Extract readable text from a DOCX file.

We read the document body IN ORDER (paragraphs and tables mixed), so a table
stays under the heading it belongs to. Each piece becomes a small "block":

    {"type": "heading", "text": "2. Attendance Policy", "level": 1}
    {"type": "text",    "text": "Students are expected to ..."}
    {"type": "row",     "text": "Code: CS101 | Course: ... | Credits: 3 ..."}
"""

from docx import Document
from docx.table import Table
from docx.text.paragraph import Paragraph


def load_docx(file) -> list[dict]:
    """file can be a path or a file-like object (e.g. Streamlit upload)."""
    doc = Document(file)
    blocks = []

    for element in doc.element.body.iterchildren():
        tag = element.tag.split("}")[-1]          # 'p' = paragraph, 'tbl' = table

        if tag == "p":
            para = Paragraph(element, doc)
            text = para.text.strip()
            if not text:
                continue
            style = para.style.name if para.style is not None else ""
            if style.startswith("Heading"):
                level = int(style.split()[-1]) if style.split()[-1].isdigit() else 1
                blocks.append({"type": "heading", "text": text, "level": level})
            else:
                blocks.append({"type": "text", "text": text})

        elif tag == "tbl":
            table = Table(element, doc)
            rows = [[cell.text.strip() for cell in row.cells] for row in table.rows]
            if not rows:
                continue
            header = rows[0]
            # Each data row becomes "Column: value | Column: value" so it can be
            # understood on its own (the header meaning is not lost).
            for row in rows[1:]:
                pairs = [f"{h}: {v}" for h, v in zip(header, row) if v]
                blocks.append({"type": "row", "text": " | ".join(pairs)})

    return blocks
