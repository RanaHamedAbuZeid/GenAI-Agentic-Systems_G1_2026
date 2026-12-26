# tools.py — the tools, their JSON schemas, and the DISPATCH dict

import ast
import operator
from datetime import datetime
from zoneinfo import ZoneInfo

import requests
from config import NTFY_TOPIC


# ---------- Push notification ----------

def push(text):
    if not NTFY_TOPIC:
        print("[PUSH]", text)   # no topic -> just print
        return
    try:
        requests.post(f"https://ntfy.sh/{NTFY_TOPIC}", data=text.encode("utf-8"), timeout=10)
    except requests.RequestException as e:
        print("[PUSH failed]", e, "|", text)   # a failed notification must not lose the record


# ---------- Part 1 tools ----------

def get_time(timezone):
    return datetime.now(ZoneInfo(timezone)).strftime("%Y-%m-%d %H:%M")


OPERATORS = {
    ast.Add: operator.add,
    ast.Sub: operator.sub,
    ast.Mult: operator.mul,
    ast.Div: operator.truediv,
    ast.Mod: operator.mod,
    ast.Pow: operator.pow,
}

def calculate(expression):
    def evaluate(node):
        if isinstance(node, ast.Constant) and isinstance(node.value, (int, float)):
            return node.value
        if isinstance(node, ast.BinOp) and type(node.op) in OPERATORS:
            left, right = evaluate(node.left), evaluate(node.right)
            if isinstance(node.op, ast.Pow) and abs(right) > 100:
                raise ValueError("Exponent too large (max 100)")
            return OPERATORS[type(node.op)](left, right)
        if isinstance(node, ast.UnaryOp) and isinstance(node.op, ast.USub):
            return -evaluate(node.operand)
        raise ValueError("Only numbers and + - * / % ** are allowed")

    tree = ast.parse(expression, mode="eval")   # reads the text, does NOT run it
    return str(evaluate(tree.body))


# ---------- Digital twin tools ----------

def record_user_details(email, name):
    push(f"New contact: {name} - {email}")
    return "Saved. Thank the user."

def record_unknown_question(question):
    push(f"Unanswered question: {question}")
    return "Saved. Tell the user you don't know the answer."


# ---------- JSON schemas (written by hand) ----------

# Part 1 tools
PART1_TOOLS = [
    {
        "type": "function",
        "function": {
            "name": "get_time",
            "description": "Get the current time in a timezone.",
            "parameters": {
                "type": "object",
                "properties": {
                    "timezone": {"type": "string", "description": "e.g. Africa/Cairo"}
                },
                "required": ["timezone"],
            },
        },
    },
    {
        "type": "function",
        "function": {
            "name": "calculate",
            "description": "Calculate a math expression.",
            "parameters": {
                "type": "object",
                "properties": {
                    "expression": {"type": "string", "description": "e.g. (2 + 3) * 4"}
                },
                "required": ["expression"],
            },
        },
    },
]

# Digital twin tools (the only tools the twin gets)
TWIN_TOOLS = [
    {
        "type": "function",
        "function": {
            "name": "record_user_details",
            "description": "Save the contact details of a visitor who wants to get in touch.",
            "parameters": {
                "type": "object",
                "properties": {
                    "email": {"type": "string"},
                    "name": {"type": "string"},
                },
                "required": ["email", "name"],
            },
        },
    },
    {
        "type": "function",
        "function": {
            "name": "record_unknown_question",
            "description": "Save any question you could not answer from the profile.",
            "parameters": {
                "type": "object",
                "properties": {
                    "question": {"type": "string"}
                },
                "required": ["question"],
            },
        },
    },
]


# ---------- DISPATCH (only these tools can run) ----------

DISPATCH = {
    "get_time": get_time,
    "calculate": calculate,
    "record_user_details": record_user_details,
    "record_unknown_question": record_unknown_question,
}

def run_tool(name, args):
    if name not in DISPATCH:
        return f"Error: unknown tool '{name}'"
    return DISPATCH[name](**args)
