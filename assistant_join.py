"""The assistant user account must be added to the target group manually.

Telegram voice-chat access depends on group permissions and the assistant
account's status. This module intentionally does not attempt to bypass them.
"""
async def check_assistant_ready(assistant, chat_id):
    try:
        return await assistant.get_chat(chat_id)
    except Exception:
        return None
