# check_connection.py — quick test of your .env settings (not part of the project, delete it after)

import time
from openai import OpenAI
from config import API_KEY, BASE_URL, MODEL

client = OpenAI(api_key=API_KEY, base_url=BASE_URL, timeout=30, max_retries=0)

print("BASE_URL:", BASE_URL or "(OpenAI default)")
print("MODEL:", MODEL)

# Test 1: is the key accepted? (asks for the list of models, very fast)
print("\nTest 1: checking the key...")
try:
    names = [m.id for m in client.models.list()]
    print("  OK - key accepted.", len(names), "models available")
    print("  Your model is in the list:", any(MODEL in n for n in names))
except Exception as e:
    print("  FAILED:", type(e).__name__, "-", e)

# Test 2: does the model answer a tiny message? (no tools)
print("\nTest 2: sending 'Say hi'...")
start = time.time()
try:
    r = client.chat.completions.create(model=MODEL, messages=[{"role": "user", "content": "Say hi"}])
    print(f"  OK in {time.time() - start:.1f}s -", r.choices[0].message.content)
except Exception as e:
    print(f"  FAILED after {time.time() - start:.1f}s:", type(e).__name__, "-", e)
