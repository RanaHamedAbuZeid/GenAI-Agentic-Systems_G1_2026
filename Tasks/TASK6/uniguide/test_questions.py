"""Run the 7 test questions from the assignment and save the answers.

Run:  python test_questions.py      (results are also saved to test_results.txt)
"""

from pathlib import Path

from agent import new_conversation, run_agent
from rag.chunking import chunk_blocks
from rag.document_loader import load_docx
from rag.retrieval import build_index

SAMPLE = Path(__file__).parent / "data" / "UniGuide_Computer_Science_Student_Guide_Sample.docx"

QUESTIONS = [
    ["What is the minimum attendance requirement?"],
    ["What are the prerequisites for Machine Learning?"],
    ["How many credits is Database Systems?"],
    ["Calculate my GPA: 3.7 in a 3-credit course and 3.0 in another 3-credit course."],
    ["Can I register for Machine Learning if I have not passed Statistics?"],
    ["What is the university's scholarship policy?"],
    ["Hello, my name is Sara. I am a second-year student.", "What is my name and which year am I in?"],
]

lines = []


RESULTS = Path(__file__).parent / "test_results.txt"
RESULTS.write_text("", encoding="utf-8")


def log(text=""):
    print(text, flush=True)
    lines.append(text)
    with RESULTS.open("a", encoding="utf-8") as f:   # save each line at once
        f.write(text + "\n")


n = build_index(chunk_blocks(load_docx(SAMPLE), SAMPLE.name))
log(f"Indexed {n} chunks from {SAMPLE.name}")

for i, conversation in enumerate(QUESTIONS, 1):
    messages = new_conversation()          # every test starts a fresh chat
    for question in conversation:
        log("=" * 70)
        log(f"Q{i}: {question}")
        try:
            messages.append({"role": "user", "content": question})
            result = run_agent(messages)
            tools = [t["tool"] for t in result["tool_calls"]] or ["none"]
            log(f"Tools used: {', '.join(tools)}")
            log(f"Answer: {result['answer']}")
            if result["sources"]:
                log(f"Retrieved from: {'; '.join(result['sources'])}")
        except Exception as error:
            log(f"ERROR: {error}")

log("\nSaved to test_results.txt")
