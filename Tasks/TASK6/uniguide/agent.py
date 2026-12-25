"""Step 4 - Emma's persona + the tool-calling loop (written by hand, no framework).

The loop:
  1. Send the whole message history + the tool schemas to the LLM.
  2. If the LLM answers with text  -> done, return it.
  3. If the LLM asks for tool(s)   -> run them in Python, append the results
     as "tool" messages, and go back to step 1.
"""

import json
import os

from rag.embeddings import get_client
from tools import TOOL_SCHEMAS, run_tool

CHAT_MODEL = os.getenv("LLM_MODEL") or os.getenv("CHAT_MODEL", "gemini-3.8-flash")
# gpt-6-luna allows tools in Chat Completions only with reasoning_effort="none".
# Leave LLM_REASONING_EFFORT empty in .env for Gemini.
REASONING_EFFORT = os.getenv("LLM_REASONING_EFFORT")
MAX_TOOL_ROUNDS = 5          # safety limit so the loop can never run forever

SYSTEM_PROMPT = """You are Emma, a friendly and professional Academic Advisor at Northstar University.
Help students understand academic policies, course information, prerequisites, and study plans.

Rules:
- Use clear, simple, supportive language.
- Ask a short clarifying question when the student's request is ambiguous.
- For ANY university-specific fact (policies, attendance, registration, courses, credits,
  prerequisites, contacts) call search_university_docs and answer ONLY from the returned chunks.
- Never invent policies, prerequisites, course credits, or registration rules.
- If the retrieved chunks do not contain the answer, say the information was not found in the
  university documents and direct the student to the Academic Advising Office.
- At the end of a document-based answer, cite it as: (Source: <document name> - <section>).
- If the answer was not found in the documents, do not cite any source.
- For GPA calculations call calculate_gpa; do not calculate it yourself.
- Greetings and small talk need no tool.
- Remember details the student already gave in this conversation (name, year, courses)."""


def run_agent(messages: list[dict], temperature: float = 0.2, max_tokens: int = 1024,
              client=None) -> dict:
    """`messages` is the full history (system + user + assistant + tool). It is updated in place.

    Returns {"answer": str, "tool_calls": [...], "sources": [...]}.
    """
    client = client or get_client()
    tool_log, sources = [], []

    extra = {"reasoning_effort": REASONING_EFFORT} if REASONING_EFFORT else {}

    for _ in range(MAX_TOOL_ROUNDS):
        response = client.chat.completions.create(
            model=CHAT_MODEL,
            messages=messages,
            tools=TOOL_SCHEMAS,
            tool_choice="auto",
            temperature=temperature,
            max_completion_tokens=max_tokens,   # newer name; max_tokens is refused by gpt-6-luna
            **extra,
        )
        message = response.choices[0].message

        # Case A: a normal text answer -> finished.
        if not message.tool_calls:
            answer = message.content or "Sorry, I could not produce an answer."
            messages.append({"role": "assistant", "content": answer})
            return {"answer": answer, "tool_calls": tool_log, "sources": sources}

        # Case B: the model wants tools. Keep its request in the history
        # (model_dump keeps every field the provider needs on the next call).
        messages.append(message.model_dump(exclude_none=True))

        for call in message.tool_calls:
            name, args = call.function.name, call.function.arguments
            result = run_tool(name, args)
            tool_log.append({"tool": name, "arguments": args, "result": result})

            if name == "search_university_docs":
                for chunk in json.loads(result).get("chunks", []):
                    ref = f"{chunk['source']} - {chunk['section']}"
                    if ref not in sources:
                        sources.append(ref)

            messages.append({"role": "tool", "tool_call_id": call.id, "content": result})

    answer = "Sorry, I needed too many steps to answer. Please rephrase your question."
    messages.append({"role": "assistant", "content": answer})
    return {"answer": answer, "tool_calls": tool_log, "sources": sources}


def new_conversation(system_prompt: str = SYSTEM_PROMPT) -> list[dict]:
    return [{"role": "system", "content": system_prompt}]
