# Week 7 — Agent Foundations: Digital Twin

A chat agent that talks to visitors **as me**, built with a hand-written agent loop and **no agent framework**.

**Main idea:** the model never runs anything. It only *asks* for a tool, and my code runs it and sends the result back.

---

## Project structure

| File | What it does |
|---|---|
| `config.py` | Reads settings from `.env` (or Hugging Face Secrets) and loads `about_me.md` |
| `tools.py` | The tools, their JSON schemas (written by hand), and the `DISPATCH` dict |
| `agent.py` | `run_agent()`: the agent loop |
| `app.py` | The chat UI with `gr.ChatInterface` |
| `about_me.md` | My short bio, used as the twin's context |
| `requirements.txt` | Python packages |
| `.env.example` | The settings needed, without real keys |

---

## How the agent loop works

1. Send the conversation and the tool schemas to the model.
2. If the reply has no `tool_calls`, it is the final answer, so return it.
3. If it has `tool_calls`: add the assistant message first, then run **every** tool call and add each result.
4. Repeat, for at most 8 steps.

---

## How each task rule is applied

**Part 1: Tools and safe dispatch**
- `get_time` and `calculate` schemas are plain dicts, with no decorators.
- `DISPATCH` is a whitelist. An unknown tool name returns an error string, and `globals()` is never used.
- `calculate` uses `ast` with allowed operators only (`+ - * / % **`), with no `eval`. Exponents are capped at 100 so `9 ** 9 ** 9` can't freeze the program.

**Part 2: Agent loop**
- A `while` loop with a max-steps guard (default 8) that stops with a clear message.
- Handles several tool calls in one response.
- Tool errors are caught with `try/except` and sent back to the model, so it can fix its request.
- Every step is logged: tool name, arguments, result.

**Part 3: Digital twin**
- The system prompt tells the model to speak as me, using only `about_me.md`.
- The twin has two tools: `record_user_details(email, name)` and `record_unknown_question(question)`.
- Both send a push notification with **ntfy.sh**, or print it if no topic is set.

**Part 4: Deploy**
- `app.py` uses `gr.ChatInterface`.
- Keys stay in `.env` locally and in Space Secrets on Hugging Face, never in the repo (`.env` is in `.gitignore`).

---

## How to run

```bash
pip install -r requirements.txt
```

Copy `.env.example` to `.env` and fill it in:

```
LLM_API_KEY=your-key
LLM_BASE_URL=https://generativelanguage.googleapis.com/v1beta/openai/
LLM_MODEL=gemini-3.5-flash-lite
LLM_REASONING_EFFORT=low
NTFY_TOPIC=
```

| Command | What it tests |
|---|---|
| `python agent.py` | Part 1 + 2: the loop with `get_time` and `calculate` |
| `python app.py` | Part 3 + 4: the digital twin chat |

The code works with any OpenAI-compatible provider. Only the `.env` values change.

---

## Screenshots

**Part 1 + 2:** three tool calls in one step, run by my code.

![Agent loop](screenshots/part1_2_agent_loop.png)

**Part 3:** an answer from `about_me.md`, with no tool needed.

![Twin answer](screenshots/part3_twin_answer.png)

**Part 3:** an unknown question gets recorded instead of guessed.

![Unknown question](screenshots/part3_unknown_question.png)

**Part 3:** a visitor's contact details get recorded.

![User details](screenshots/part3_user_details.png)

---

## Issues I faced

- **Gradio is blocked on my laptop.** It is a university-managed device, and Windows Application Control blocks a DLL that Gradio needs (`meteorjson`). So I tested the twin by calling `run_agent()` from the command line (screenshots above). The Gradio UI itself is meant to run on Hugging Face.
- **Model choice.** `gemini-3.8-flash` timed out and `gemini-2.5-flash` returned 404 with my free key. I wrote a small connection test, found that `gemini-3.5-flash-lite` works, and switched to it by changing only `.env`.
- **Hugging Face hardware.** My first Space was created on ZeroGPU by mistake, and it can't be switched to the free CPU tier without a PRO plan. I paused it. The app only needs the free CPU tier, because the model runs on Gemini's servers.
