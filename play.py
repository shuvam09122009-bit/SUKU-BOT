import logging
from pathlib import Path
from pyrogram import filters
from pytgcalls.types import MediaStream
from clients import bot
from client import calls
from botstate import now_playing
from music_queue import add_track
from youtube import search_and_download
from helpers import require_subscription
from progress import send_progress

log = logging.getLogger("sukuna-x-music")

@bot.on_message(filters.command("play") & filters.group)
async def play_command(_, message):
    if not await require_subscription(message):
        return
    if len(message.command) < 2:
        return await message.reply_text("Usage: /play song name")
    status = await message.reply_text("🔎 Searching and preparing audio...")
    try:
        import asyncio
        track = await asyncio.to_thread(
            search_and_download, " ".join(message.command[1:])
        )
        chat_id = message.chat.id
        if chat_id in now_playing:
            add_track(chat_id, track)
            return await send_progress(status, f"➕ Added to queue: **{track['title']}**")
        now_playing[chat_id] = track
        await calls.play(chat_id, MediaStream(track["path"]))
        await send_progress(status, f"🎶 Now playing: **{track['title']}**")
    except Exception as exc:
        now_playing.pop(message.chat.id, None)
        log.exception("Play failed")
        await send_progress(status, f"❌ Could not play: `{exc}`")

@bot.on_message(filters.command("radio") & filters.group)
async def radio_command(_, message):
    from config import STREAM_URL
    if not await require_subscription(message):
        return
    if not STREAM_URL:
        return await message.reply_text(
            "No stream URL configured. Add STREAM_URL in Render Environment."
        )
    chat_id = message.chat.id
    try:
        await calls.play(chat_id, MediaStream(STREAM_URL))
        now_playing[chat_id] = {"title": "Radio Stream", "path": ""}
        await message.reply_text("📻 Radio stream started.")
    except Exception as exc:
        log.exception("Radio stream failed")
        await message.reply_text(f"Could not start radio: `{exc}`")
