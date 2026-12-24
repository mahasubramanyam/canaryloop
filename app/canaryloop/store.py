"""In-memory release-item store (demo data; swap for a DB in production)."""

import threading

_lock = threading.Lock()
_items = [
    {"id": 1, "name": "canary-web", "channel": "stable", "enabled": True},
    {"id": 2, "name": "canary-api", "channel": "beta", "enabled": True},
]
_next_id = 3


def list_items():
    with _lock:
        return [dict(i) for i in _items]


def create_item(name, channel="stable"):
    global _next_id
    with _lock:
        item = {"id": _next_id, "name": name, "channel": channel, "enabled": True}
        _next_id += 1
        _items.append(item)
        return dict(item)


def delete_item(item_id):
    with _lock:
        for idx, item in enumerate(_items):
            if item["id"] == item_id:
                del _items[idx]
                return True
        return False
