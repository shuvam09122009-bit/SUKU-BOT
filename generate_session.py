"""Run locally to create a Pyrogram user session string for the assistant.

Keep the printed session private. Never upload it to GitHub or share it.
"""
from pyrogram import Client
from config import API_ID, API_HASH

with Client("sukuna_assistant_session", api_id=API_ID, api_hash=API_HASH) as app:
    print("\\nYour STRING_SESSION (keep it secret):\\n")
    print(app.export_session_string())
