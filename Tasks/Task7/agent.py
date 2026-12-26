# agent.py — the agent loop (no framework)

import json
from openai import OpenAI

from config import API_KEY, BASE_URL, MODEL, REASONING_EFFORT, MAX_STEPS, MY_NAME, ABOUT_ME
from tools import PART1_TOOLS, TWIN_TOOLS, run_tool

# timeout: give up after 60 seconds instead of hanging; max_retries: retry only once
client = OpenAI(api_key=API_KEY, base_url=BASE_URL, timeout=60, max_retries=1)
extra = {"reasoning_effort": REASONING_EFFORT} if REASONING_EFFORT else {}

SYSTEM_PROMPT = f"""You are the digital twin of {MY_NAME}. Speak as {MY_NAME}, in first person,
to visitors who want to know about her background and work.
- Answer only from the profile below. Never make things up.
- If you can't answer from the profile, call record_unknown_question.
- If the visitor wants to get in touch, ask for their email and name, then call record_user_details.

Profile:
{ABOUT_ME}
"""


def run_agent(user_message, history=None, tools=TWIN_TOOLS, system_prompt=SYSTEM_PROMPT, max_steps=MAX_STEPS):
    # 1. Build the conversation: system prompt + old chat + new message
    messages = [{"role": "system", "content": system_prompt}]
    for msg in history or []:
        content = msg["content"]
        if isinstance(content, list):   # Gradio sometimes sends text as a list of parts
            content = " ".join(part.get("text", "") for part in content)
        messages.append({"role": msg["role"], "content": content})
    messages.append({"role": "user", "content": user_message})

    # 2. The loop
    step = 0
    while step < max_steps:
        step += 1
        print(f"\n--- Step {step} ---")

        response = client.chat.completions.create(model=MODEL, messages=messages, tools=tools, **extra)
        message = response.choices[0].message

        # No tool requested -> final answer
        if not message.tool_calls:
            return message.content

        # Add the assistant message FIRST, then the tool results
        messages.append(message.model_dump(exclude_none=True))

        for tool_call in message.tool_calls:
            name = tool_call.function.name
            try:
                args = json.loads(tool_call.function.arguments)
                result = run_tool(name, args)
            except Exception as e:
                args = tool_call.function.arguments
                result = f"Error: {e}"   # the model sees the error and can fix it

            print(f"Tool: {name} | Args: {args} | Result: {result}")
            messages.append({"role": "tool", "tool_call_id": tool_call.id, "content": str(result)})

    return "Sorry, I couldn't finish this. Please try again."


# Part 1 + 2 test: run "python agent.py" to try the same loop with get_time and calculate
if __name__ == "__main__":
    answer = run_agent(
        "What time is it in Cairo and in Tokyo? And what is (15 + 5) * 3?",
        tools=PART1_TOOLS,
        system_prompt="You are a helpful assistant. Always use the tools for time and math.",
    )
    print("\nFinal answer:", answer)
