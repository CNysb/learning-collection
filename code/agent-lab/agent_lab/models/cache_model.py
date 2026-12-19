class CacheModel:
    _instance = None

    def __new__(cls):
        if cls._instance is None:
            cls._instance = super().__new__(cls)
        return cls._instance

    def __init__(self) -> None:
        self.STREAMS: dict[str, list[tuple[int, str]]] = {}
        self.MAX_BUFFER = 500

    def append(self, stream_id: str, token: str) -> int:
        """追加一个 token，返回它的事件 id（从 1 开始，递增）。"""
        sid = str(stream_id)
        events = self.STREAMS.setdefault(sid, [])
        event_id = events[-1][0] + 1 if events else 1
        events.append((event_id, token))
        if len(events) > self.MAX_BUFFER:
            del events[: len(events) - self.MAX_BUFFER]
        return event_id

    def events_after(self, stream_id: str, last_event_id: int) -> list[tuple[int, str]]:
        """返回 id 大于 last_event_id 的事件。"""
        return [
            (event_id, token)
            for event_id, token in self.STREAMS.get(str(stream_id), [])
            if event_id > last_event_id
        ]


TOKEN_CACHE = CacheModel()
