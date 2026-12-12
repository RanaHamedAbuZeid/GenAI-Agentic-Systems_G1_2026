import ast
import json
import operator
from datetime import datetime
from pathlib import Path
from zoneinfo import ZoneInfo, ZoneInfoNotFoundError

PRODUCTS_FILE = Path(__file__).parent / "data" / "products.json"
_BIN_OPS = {
    ast.Add: operator.add,
    ast.Sub: operator.sub,
    ast.Mult: operator.mul,
    ast.Div: operator.truediv,
    ast.FloorDiv: operator.floordiv,
    ast.Mod: operator.mod,
    ast.Pow: operator.pow,
}
_UNARY_OPS = {ast.UAdd: operator.pos, ast.USub: operator.neg}
MAX_EXPONENT = 100  # stops things like 9**9**9 from freezing the app 


def _eval_node(node):
    if isinstance(node, ast.Constant) and isinstance(node.value, (int, float)) \
            and not isinstance(node.value, bool):
        return node.value
    if isinstance(node, ast.BinOp) and type(node.op) in _BIN_OPS:
        left = _eval_node(node.left)
        right = _eval_node(node.right)
        if isinstance(node.op, ast.Pow) and abs(right) > MAX_EXPONENT:
            raise ValueError(f"exponent larger than {MAX_EXPONENT} is not allowed")
        return _BIN_OPS[type(node.op)](left, right)
    if isinstance(node, ast.UnaryOp) and type(node.op) in _UNARY_OPS:
        return _UNARY_OPS[type(node.op)](_eval_node(node.operand))
    raise ValueError(f"unsupported element: {type(node).__name__}")


def calculator(expression: str) -> dict:
    """Evaluate an arithmetic expression such as '(1850 + 350) * 0.85'."""
    tree = ast.parse(expression, mode="eval")
    result = _eval_node(tree.body)
    if isinstance(result, float):
        result = round(result, 6)
    return {"expression": expression, "result": result}


# ---------------------------------------------------------------------------
# Tool 2: product lookup over a small JSON file ,, as requested in the task file..: 
# ---------------------------------------------------------------------------

def _load_products() -> list:
    with open(PRODUCTS_FILE, encoding="utf-8") as f:
        return json.load(f)


def lookup_product(query: str) -> dict:
    """Find products by exact id (e.g. 'P002') or by part of name/category."""
    q = query.strip().lower()
    products = _load_products()
    by_id = [p for p in products if p["id"].lower() == q]
    if by_id:
        return {"query": query, "matches": by_id}
    matches = [p for p in products
               if q in p["name"].lower() or q in p["category"].lower()]
    if not matches:
        return {"query": query, "matches": [],
                "note": "No product found. Available ids: "
                        + ", ".join(p["id"] for p in products)}
    return {"query": query, "matches": matches}


# ---------------------------------------------------------------------------
# Tool 3: current date and time
# ---------------------------------------------------------------------------

def get_current_datetime(timezone: str = "UTC") -> dict:
    try:
        tz = ZoneInfo(timezone)
    except (ZoneInfoNotFoundError, ValueError):
        raise ValueError(f"unknown time zone '{timezone}', use a name like 'Africa/Cairo'")
    now = datetime.now(tz)
    return {
        "timezone": timezone,
        "date": now.strftime("%Y-%m-%d"),
        "time": now.strftime("%H:%M:%S"),
        "weekday": now.strftime("%A"),
    }


# ---------------------------------------------------------------------------
# Schemas sent to the model (OpenAI-compatible "tools" format)
# ---------------------------------------------------------------------------

TOOL_SCHEMAS = [
    {
        "type": "function",
        "function": {
            "name": "calculator",
            "description": "Evaluate an arithmetic expression. Supports + - * / // % ** "
                           "and parentheses. Use it for any math instead of computing yourself.",
            "parameters": {
                "type": "object",
                "properties": {
                    "expression": {"type": "string",
                                   "description": "Arithmetic expression, e.g. '(1850 + 350) * 0.85'"}
                },
                "required": ["expression"],
            },
        },
    },
    {
        "type": "function",
        "function": {
            "name": "lookup_product",
            "description": "Look up products in the store catalog (id, name, category, "
                           "price in EGP, stock). Search by product id or by part of the name or category.",
            "parameters": {
                "type": "object",
                "properties": {
                    "query": {"type": "string",
                              "description": "Product id like 'P002', or a word like 'keyboard'"}
                },
                "required": ["query"],
            },
        },
    },
    {
        "type": "function",
        "function": {
            "name": "get_current_datetime",
            "description": "Get the current date, time and weekday in a given time zone.",
            "parameters": {
                "type": "object",
                "properties": {
                    "timezone": {"type": "string",
                                 "description": "IANA time zone name, e.g. 'Africa/Cairo'. Default 'UTC'."}
                },
                "required": [],
            },
        },
    },
]

# Map tool names (as the model sends them) to the Python functions...
TOOL_FUNCTIONS = {
    "calculator": calculator,
    "lookup_product": lookup_product,
    "get_current_datetime": get_current_datetime,
}


def run_tool(name: str, arguments_json: str) -> str:
    if name not in TOOL_FUNCTIONS:
        return json.dumps({"error": f"unknown tool '{name}'"})
    try:
        args = json.loads(arguments_json or "{}")
        result = TOOL_FUNCTIONS[name](**args)
        return json.dumps(result, ensure_ascii=False)
    except Exception as e:  # bad JSON, wrong argument names, math errors...
        return json.dumps({"error": f"{type(e).__name__}: {e}"})
