# UniGuide – Academic Advisor Agent (Week 6)

**Emma** is a Streamlit academic-advising assistant for the fictional Northstar University.
She chats normally, answers university questions from an uploaded document (RAG), and
calculates GPA with a tool.

**No agent/RAG framework is used** (no LangChain, LlamaIndex, etc.). The message list,
the tool loop, chunking, similarity search and RAG context are written by hand.
The `openai` library is used **only to send requests** to the model. It works with OpenAI (`gpt-6-luna`, used for the screenshots) or with Google Gemini through its OpenAI-compatible endpoint; the choice is made in `.env` only.

## Project structure
```
uniguide/
├── app.py                  # Streamlit UI: chat, sidebar settings, upload, New Conversation
├── agent.py                # Emma's system prompt + the tool-calling loop
├── tools.py                # search_university_docs + calculate_gpa (functions + JSON schemas)
├── rag/
│   ├── document_loader.py  # DOCX -> ordered text blocks (headings, paragraphs, table rows)
│   ├── chunking.py         # blocks -> chunks (one per section, one per table row)
│   ├── embeddings.py       # text -> vectors (Gemini embeddings)
│   └── retrieval.py        # save vectors (numpy + JSON) and cosine-similarity search
├── data/                   # sample guide + the saved index
├── .env.example            # variable names only, no real key
└── requirements.txt
```

## Setup and run (Windows)
```bash
cd uniguide
python -m venv .venv
.venv\Scripts\activate          # macOS/Linux: source .venv/bin/activate
python -m pip install -r requirements.txt
copy .env.example .env          # macOS/Linux: cp .env.example .env
# open .env and paste your key after LLM_API_KEY= (OpenAI, or Gemini: see .env.example)
python -m streamlit run app.py
```
On Windows you can also double-click `2_open_app.bat`. `1_run_tests.bat` runs the 7 test questions and saves the answers to `test_results.txt`.
In the sidebar, click **Use sample Student Guide** (or upload the .docx and click
**Index uploaded document**), then start chatting.

## How it works

### 1. RAG pipeline
| Step | File | What happens |
|---|---|---|
| Upload | `app.py` | The user uploads the .docx (or uses the sample) |
| Extraction | `document_loader.py` | Paragraphs and tables are read **in document order**; Word "Heading" styles are detected; each table row becomes `Column: value \| ...` |
| Chunking | `chunking.py` | A new chunk starts at every Heading 1; each table row (one course) is its own chunk; very long sections are cut at paragraph borders (max 1200 characters) |
| Metadata | `chunking.py` | Each chunk keeps `source` (file name) and `section` (heading) |
| Embeddings | `embeddings.py` | Each chunk is sent to the embedding model (`text-embedding-3-small`, or `gemini-embedding-001` with Gemini) and turned into a vector |
| Storage | `retrieval.py` | Vectors are normalised and saved to `index_vectors.npy`; text + metadata go to `index_chunks.json` |
| Retrieval | `retrieval.py` | The question is embedded; **cosine similarity = dot product** of normalised vectors; the top 3 chunks are returned |
| Grounded answer | `agent.py` | The chunks go back to the LLM as a tool result; the system prompt says to answer only from them, cite the source, and say "not found" otherwise |

The sample guide produces 15 chunks: 8 sections plus 7 course rows.

### 2. Tools (`tools.py`)
Each tool is a normal Python function plus a JSON schema (name, description, parameters).
* `search_university_docs(query)` runs the RAG search and returns chunks with source and section.
* `calculate_gpa(courses)` computes GPA = Σ(grade points × credits) ÷ total credits, the formula from Section 6 of the guide. It validates its inputs.

Tool arguments are parsed with `json.loads` (never `eval()`), and only names listed in
`TOOL_FUNCTIONS` can run.

### 3. Agent loop (`agent.py`)
1. Send the **full history** (system + user + assistant + tool messages) and the tool schemas to the LLM.
2. If the LLM replies with text, that is the final answer.
3. If the LLM asks for a tool, run the Python function, add the result as a `tool` message, and go back to step 1 (at most 5 rounds).

The LLM decides which action to take: answer directly (greeting), search the documents, or calculate the GPA.

## Test questions
| Question | Expected |
|---|---|
| What is the minimum attendance requirement? | search → 75%, with source |
| What are the prerequisites for Machine Learning? | search → CS102 and STAT201 |
| How many credits is Database Systems? | search → 3 credits |
| Calculate my GPA: 3.7 in a 3-credit course and 3.0 in another 3-credit course. | calculate_gpa → 3.35 |
| Can I register for Machine Learning if I have not passed Statistics? | search → no, Statistics is a prerequisite |
| What is the university's scholarship policy? | search → not found, contact the Advising Office |
| Hello, my name is Sara. I am a second-year student. → then "What is my name?" | no tool; remembers Sara |

Expand **🔧 Tools used** under any answer to see which tool ran, with its arguments and result.

## Security
* The API key is read from `.env` and is never written in the code. `.env` is in `.gitignore`.
* No `eval()`. There is a whitelist of tool names, and the agent loop has a round limit.
