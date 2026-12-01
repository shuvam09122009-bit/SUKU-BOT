async def send_progress(message, text):
    try:
        return await message.edit_text(text)
    except Exception:
        return await message.reply_text(text)
