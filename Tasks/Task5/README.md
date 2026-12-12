# Chat Agent App

A Streamlit chatbot that remembers the conversation and can call three tools.
The model calls and the tool loop are written by hand in plain Python, with no LLM framework.

## Tools
| Tool | What it does |
|---|---|
| `calculator` | Safe arithmetic. It parses the expression with `ast` and evaluates only numbers and `+ - * / // % **`. No `eval()`. |
| `lookup_product` | Searches `data/products.json` by product id or by part of a name or category. |
| `get_current_datetime` | Gives the current date, time and weekday in any IANA time zone. |

## Files
- `app.py`: the Streamlit UI (sidebar settings, chat history, "New conversation" button)
- `agent.py`: the client and the tool loop
- `tools.py`: the three tools, their schemas, and `run_tool()`
- `data/products.json`: the product catalog for the lookup tool

## Run
```bash
pip install -r requirements.txt
cp .env.example .env       
streamlit run app.py
```

## Try
- "How much is P002, and what is it with 15% off?"
- "Which accessories are in stock?"
- "What day is it today in Cairo?"
