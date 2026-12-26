# config.py — all settings in one place

import os
from dotenv import load_dotenv

load_dotenv()  # reads .env on your laptop (on Hugging Face, Space Secrets are used instead)

# ✏️ YOUR NAME
MY_NAME = "Rana Hamed Abouzeid"

# Model settings (from .env or Space Secrets)
API_KEY = os.getenv("LLM_API_KEY")
BASE_URL = os.getenv("LLM_BASE_URL")   # leave empty for OpenAI
MODEL = os.getenv("LLM_MODEL")
REASONING_EFFORT = os.getenv("LLM_REASONING_EFFORT")   # optional: none / low ... (less thinking = faster)

# Push notifications with ntfy.sh (leave empty to just print)
NTFY_TOPIC = os.getenv("NTFY_TOPIC")

# Stop the agent loop after this many steps
MAX_STEPS = 8

# Your bio (✏️ edit about_me.md)
with open(os.path.join(os.path.dirname(__file__), "about_me.md"), encoding="utf-8") as f:
    ABOUT_ME = f.read()
