"""Step 3 - The two agent tools.

Each tool = (1) a normal Python function  +  (2) a JSON schema that tells the
LLM the tool's name, what it does, and which parameters it takes.
The LLM never runs code itself: it only *asks* us to run a tool by name.
"""

import json

from rag.retrieval import search


# ---------- Tool 1: search the university documents (RAG) ----------
def search_university_docs(query: str) -> dict:
    results = search(query)
    if not results:
        return {"found": False, "chunks": [],
                "note": "No documents are indexed yet. Upload the university guide first."}
    return {
        "found": True,
        "chunks": [
            {"source": r["source"], "section": r["section"], "score": r["score"], "text": r["text"]}
            for r in results
        ],
    }


# ---------- Tool 2: GPA calculator ----------
def calculate_gpa(courses: list[dict]) -> dict:
    """GPA = sum(grade_points x credits) / total credits   (formula from the guide, section 6)."""
    total_points, total_credits = 0.0, 0.0
    for course in courses:
        points = float(course["grade_points"])
        credits = float(course["credits"])
        if not 0 <= points <= 4.0:
            return {"error": f"Grade points must be between 0 and 4.0 (got {points})."}
        if credits <= 0:
            return {"error": f"Credits must be positive (got {credits})."}
        total_points += points * credits
        total_credits += credits
    if total_credits == 0:
        return {"error": "No courses were given."}
    return {
        "gpa": round(total_points / total_credits, 2),
        "total_quality_points": round(total_points, 2),
        "total_credits": total_credits,
        "formula": "GPA = sum(grade points x credits) / total attempted credits",
    }


# ---------- Schemas sent to the LLM ----------
TOOL_SCHEMAS = [
    {
        "type": "function",
        "function": {
            "name": "search_university_docs",
            "description": (
                "Search the uploaded Northstar University documents. Use it for ANY "
                "university-specific fact: policies, attendance, registration rules, "
                "courses, credits, prerequisites, study plan, contacts."
            ),
            "parameters": {
                "type": "object",
                "properties": {
                    "query": {"type": "string", "description": "The search question, e.g. 'attendance requirement'."}
                },
                "required": ["query"],
            },
        },
    },
    {
        "type": "function",
        "function": {
            "name": "calculate_gpa",
            "description": "Calculate a GPA on the 4.0 scale from each course's grade points and credit hours.",
            "parameters": {
                "type": "object",
                "properties": {
                    "courses": {
                        "type": "array",
                        "description": "One item per course.",
                        "items": {
                            "type": "object",
                            "properties": {
                                "grade_points": {"type": "number", "description": "Grade points, 0 to 4.0"},
                                "credits": {"type": "number", "description": "Credit hours of the course"},
                            },
                            "required": ["grade_points", "credits"],
                        },
                    }
                },
                "required": ["courses"],
            },
        },
    },
]

# Name -> Python function. Only these names can ever be executed (no eval()).
TOOL_FUNCTIONS = {
    "search_university_docs": search_university_docs,
    "calculate_gpa": calculate_gpa,
}


def run_tool(name: str, arguments_json: str) -> str:
    """Execute a tool requested by the LLM and return the result as a JSON string."""
    if name not in TOOL_FUNCTIONS:
        return json.dumps({"error": f"Unknown tool: {name}"})
    try:
        arguments = json.loads(arguments_json or "{}")   # safe parsing, not eval()
        result = TOOL_FUNCTIONS[name](**arguments)
    except Exception as error:                            # bad arguments from the model
        result = {"error": f"Tool failed: {error}"}
    return json.dumps(result, ensure_ascii=False)
