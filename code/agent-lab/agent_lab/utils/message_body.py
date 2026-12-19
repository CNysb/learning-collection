import json


def generate_stream_message_body_with_frame(event_id: int | str, token: str) -> str:
    return f"id: {event_id}\nevent: token\ndata: {json.dumps({'token': token}, ensure_ascii=False)}\n\n"
