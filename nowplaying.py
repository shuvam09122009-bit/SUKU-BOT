from botstate import now_playing

def set_now_playing(chat_id, track):
    now_playing[chat_id] = track

def get_now_playing(chat_id):
    return now_playing.get(chat_id)

def clear_now_playing(chat_id):
    return now_playing.pop(chat_id, None)
