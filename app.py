import asyncio
import logging
from pathlib import Path

from pyrogram import filters
from pyrogram.enums import ChatMemberStatus
from pytgcalls import idle
from pytgcalls import filters as call_filters
from pytgcalls.types import StreamEnded

from clients import bot, assistant
from client import calls
from config import OWNER_USERNAME
from botstate import queues, now_playing
from music_queue import get_next_track, clear_queue, queue_list, shuffle_queue
from nowplaying import clear_now_playing
from helpers import require_subscription
import play  # Registers /play and /radio handlers.

logging.basicConfig(level=logging.INFO)
log = logging.getLogger("sukuna-x-music")

@bot.on_message(filters.command("start") & filters.private)
async def start_command(_, message):
    if not await require_subscription(message):
        return
    await message.reply_text(
        "🎧 **Sukuna X Music**\\n"
        "Add the bot and assistant account to your group, start a voice chat, "
        "then use /play or /radio.\\n\\n"
        f"👑 **Bot Owner:** {OWNER_USERNAME}"
    )

@bot.on_message(filters.command("help"))
async def help_command(_, message):
    if message.chat.type != "private" and not await require_subscription(message):
        return
    await message.reply_text(
        "**Sukuna X Music commands**\\n"
        "/play song name — play or queue a song\\n"
        "/radio — play configured stream\\n"
        "/skip — skip current track\\n"
        "/pause — pause\\n/resume — resume\\n"
        "/stop — stop and clear queue\\n/queue — show queue\\n"
        "/shuffle — shuffle queue\\n/clear — clear queue\\n"
        "/volume 1-200 — change volume\\n"
        f"\\n👑 **Bot Owner:** {OWNER_USERNAME}"
    )

@bot.on_callback_query(filters.regex("^check_subscription$"))
async def check_subscription_callback(_, query):
    try:
        member = await bot.get_chat_member("@youcanplaymusicbyurchoice", query.from_user.id)
        if member.status in (
            ChatMemberStatus.MEMBER,
            ChatMemberStatus.ADMINISTRATOR,
            ChatMemberStatus.OWNER,
        ):
            await query.message.edit_text("✅ Membership verified. Send /start.")
        else:
            await query.answer("Please join the channel first.", show_alert=True)
    except Exception:
        await query.answer(
            "Membership check failed. Ask the owner to check channel admin permissions.",
            show_alert=True,
        )

@bot.on_message(filters.command("skip") & filters.group)
async def skip_command(_, message):
    if not await require_subscription(message):
        return
    chat_id = message.chat.id
    if chat_id not in now_playing:
        return await message.reply_text("Nothing is playing.")
    old = clear_now_playing(chat_id)
    try:
        await calls.leave_call(chat_id)
        if old and old.get("path"):
            Path(old["path"]).unlink(missing_ok=True)
        next_track = get_next_track(chat_id)
        if next_track:
            from pytgcalls.types import MediaStream
            now_playing[chat_id] = next_track
            await calls.play(chat_id, MediaStream(next_track["path"]))
            await message.reply_text(f"🎶 Now playing: **{next_track['title']}**")
        else:
            await message.reply_text("⏭ Skipped. Queue is empty.")
    except Exception as exc:
        await message.reply_text(f"Skip failed: `{exc}`")

@bot.on_message(filters.command("pause") & filters.group)
async def pause_command(_, message):
    if not await require_subscription(message): return
    try:
        await calls.pause(message.chat.id)
        await message.reply_text("⏸ Paused.")
    except Exception as exc:
        await message.reply_text(f"Pause failed: `{exc}`")

@bot.on_message(filters.command("resume") & filters.group)
async def resume_command(_, message):
    if not await require_subscription(message): return
    try:
        await calls.resume(message.chat.id)
        await message.reply_text("▶️ Resumed.")
    except Exception as exc:
        await message.reply_text(f"Resume failed: `{exc}`")

@bot.on_message(filters.command("stop") & filters.group)
async def stop_command(_, message):
    if not await require_subscription(message): return
    chat_id = message.chat.id
    clear_queue(chat_id)
    old = clear_now_playing(chat_id)
    try: await calls.leave_call(chat_id)
    except Exception: pass
    if old and old.get("path"):
        Path(old["path"]).unlink(missing_ok=True)
    await message.reply_text("⏹ Stopped and cleared the queue.")

@bot.on_message(filters.command("queue") & filters.group)
async def queue_command(_, message):
    if not await require_subscription(message): return
    chat_id = message.chat.id
    lines = []
    current = now_playing.get(chat_id)
    if current: lines.append(f"▶️ **Playing:** {current['title']}")
    lines.extend(f"{i}. {track['title']}" for i, track in enumerate(queue_list(chat_id), 1))
    await message.reply_text("\\n".join(lines) if lines else "Queue is empty.")

@bot.on_message(filters.command("shuffle") & filters.group)
async def shuffle_command(_, message):
    if not await require_subscription(message): return
    shuffle_queue(message.chat.id)
    await message.reply_text("🔀 Queue shuffled.")

@bot.on_message(filters.command("clear") & filters.group)
async def clear_command(_, message):
    if not await require_subscription(message): return
    clear_queue(message.chat.id)
    await message.reply_text("🧹 Queue cleared.")

@bot.on_message(filters.command("volume") & filters.group)
async def volume_command(_, message):
    if not await require_subscription(message): return
    if len(message.command) != 2 or not message.command[1].isdigit():
        return await message.reply_text("Usage: /volume 1-200")
    volume = int(message.command[1])
    if not 1 <= volume <= 200:
        return await message.reply_text("Volume must be between 1 and 200.")
    try:
        await calls.change_volume_call(message.chat.id, volume)
        await message.reply_text(f"🔊 Volume set to {volume}.")
    except Exception as exc:
        await message.reply_text(f"Volume change failed: `{exc}`")

@calls.on_update(call_filters.stream_end())
async def stream_end_handler(_, update: StreamEnded):
    chat_id = update.chat_id
    old = clear_now_playing(chat_id)
    if old and old.get("path"):
        Path(old["path"]).unlink(missing_ok=True)
    next_track = get_next_track(chat_id)
    if next_track:
        try:
            from pytgcalls.types import MediaStream
            now_playing[chat_id] = next_track
            await calls.play(chat_id, MediaStream(next_track["path"]))
            await bot.send_message(chat_id, f"🎶 Now playing: **{next_track['title']}**")
        except Exception:
            log.exception("Could not start next queued track")

async def main():
    await bot.start()
    await assistant.start()
    await calls.start()
    log.info("Sukuna X Music started.")
    try:
        await idle()
    finally:
        await calls.stop()
        await assistant.stop()
        await bot.stop()

if __name__ == "__main__":
    asyncio.run(main())
