from botstate import queues

def add_track(chat_id, track):
    queues[chat_id].append(track)

def get_next_track(chat_id):
    if queues[chat_id]:
        return queues[chat_id].popleft()
    return None

def clear_queue(chat_id):
    queues[chat_id].clear()

def queue_list(chat_id):
    return list(queues[chat_id])

def shuffle_queue(chat_id):
    import random
    items = list(queues[chat_id])
    random.shuffle(items)
    queues[chat_id].clear()
    queues[chat_id].extend(items)
