"""Step 1b - Split the extracted blocks into meaningful chunks.

Rule (simple):
  * A new "Heading 1" starts a new section -> a new chunk.
  * Sub-headings (Heading 2, e.g. "Semester 1") stay inside their section.
  * Every table row becomes its OWN chunk (one course = one chunk), because
    students ask about one course at a time.
  * If a section is very long (> MAX_CHARS) it is cut at paragraph borders,
    so the code still works for bigger documents.

Each chunk keeps metadata: source document name + section heading.
"""

MAX_CHARS = 1200


def chunk_blocks(blocks: list[dict], source: str) -> list[dict]:
    chunks = []
    section = "Introduction"        # text before the first heading
    buffer = []                     # paragraphs of the current section

    def flush():
        """Save the collected paragraphs of the current section as chunk(s)."""
        part, size = [], 0
        for para in buffer:
            if part and size + len(para) > MAX_CHARS:
                chunks.append(_make(section, part, source))
                part, size = [], 0
            part.append(para)
            size += len(para)
        if part:
            chunks.append(_make(section, part, source))
        buffer.clear()

    for block in blocks:
        if block["type"] == "heading" and block["level"] == 1:
            flush()
            section = block["text"]
        elif block["type"] == "row":
            chunks.append(_make(section, [block["text"]], source))
        else:                        # normal text or a sub-heading
            buffer.append(block["text"])
    flush()

    for i, chunk in enumerate(chunks):
        chunk["id"] = i
    return chunks


def _make(section: str, paragraphs: list[str], source: str) -> dict:
    # The section name is written at the top of the text too: this helps the
    # embedding understand what the chunk is about.
    text = f"{section}\n" + "\n".join(paragraphs)
    return {"text": text, "source": source, "section": section}
