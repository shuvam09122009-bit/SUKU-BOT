import logging
from pyrogram.enums import ChatMemberStatus
from pyrogram.types import InlineKeyboardMarkup, InlineKeyboardButton
from clients import bot
from config import FORCE_CHANNEL, CHANNEL_LINK

log = logging.getLogger("sukuna-x-music")

async def is_subscribed(user_id):
    try:
        member = await bot.get_chat_member(FORCE_CHANNEL, user_id)
        return member.status in (
            ChatMemberStatus.MEMBER,
            ChatMemberStatus.ADMINISTRATOR,
            ChatMemberStatus.OWNER,
        )
    except Exception as exc:
        log.warning("Channel membership check failed: %s", exc)
        return None

async def require_subscription(message):
    if not message.from_user:
        return True
    result = await is_subscribed(message.from_user.id)
    if result is True:
        return True
    if result is None:
        await message.reply_text(
            "I couldn't check channel membership. Please ask the owner to "
            "make the bot an administrator in the required channel."
        )
        return False
    keyboard = InlineKeyboardMarkup([
        [InlineKeyboardButton("📢 Join Channel", url=CHANNEL_LINK)],
        [InlineKeyboardButton("🔄 Try Again", callback_data="check_subscription")],
    ])
    await message.reply_text(
        "🔒 Please join our channel first, then press Try Again.",
        reply_markup=keyboard,
    )
    return False
