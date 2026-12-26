# app.py — the chat website (Gradio)

import gradio as gr
from agent import run_agent
from config import MY_NAME

demo = gr.ChatInterface(
    fn=run_agent,
    title=f"Chat with {MY_NAME}'s Digital Twin",
)

demo.launch()
