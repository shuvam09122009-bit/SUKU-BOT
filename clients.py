from pyrogram import Client
from config import API_ID, API_HASH, BOT_TOKEN, STRING_SESSION

bot = Client(
    "sukuna_music_bot",
    api_id=API_ID,
    api_hash=API_HASH,
    bot_token=BOT_TOKEN,
)
assistant = Client(
    "sukuna_music_assistant",
    api_id=API_ID,
    api_hash=API_HASH,
    session_string=STRING_SESSION,
)
