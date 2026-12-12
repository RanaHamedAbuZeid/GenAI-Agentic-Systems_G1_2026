"""The agent: model client + the tool loop, written by hand.

Flow of one user turn:
  1. Send the whole message list + tool schemas to the model.
  2. If the reply asks for tools, run each one, append the results as
     "tool" messages, and go back to step 1.
  3. If the reply has no tool calls, it is the final answer: stop.
"""

import os
from openai import OpenAI

from tools import TOOL_SCHEMAS, run_tool

MAX_TOOL_ROUNDS = 5  


def make_client() -> OpenAI:

    api_key = os.getenv("LLM_API_KEY")
    if not api_key:
        raise RuntimeError("LLM_API_KEY is missing. Copy .env.example to .env and add your key.")
    return OpenAI(api_key=api_key, base_url=os.getenv("LLM_BASE_URL"))


def _assistant_message_to_dict(msg) -> dict:
    out = {"role": "assistant", "content": msg.content or ""}
    if msg.tool_calls:

        out["tool_calls"] = [call.model_dump(exclude_none=True)
                             for call in msg.tool_calls]
    return out


def run_agent(client, model: str, messages: list,
              temperature: float, max_tokens: int) -> str:
    for _ in range(MAX_TOOL_ROUNDS):
        response = client.chat.completions.create(
            model=model,
            messages=messages,       
            tools=TOOL_SCHEMAS,
            temperature=temperature,
            max_tokens=max_tokens,
        )
        msg = response.choices[0].message
        messages.append(_assistant_message_to_dict(msg))

        if not msg.tool_calls:  
            return msg.content or ""

        for call in msg.tool_calls:  
            result = run_tool(call.function.name, call.function.arguments)
            messages.append({
                "role": "tool",
                "tool_call_id": call.id, 
                "content": result,
            })

    final = "I stopped after too many tool steps. Please rephrase your question."
    messages.append({"role": "assistant", "content": final})
    return final
