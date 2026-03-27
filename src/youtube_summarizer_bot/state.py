from __future__ import annotations

import json
from pathlib import Path
from typing import Any


class StateManager:
    def __init__(self, path: str = "data/state.json"):
        self.path = Path(path)

    def load(self) -> dict[str, Any]:
        default_state: dict[str, Any] = {
            "processed_video_ids": [],
            "channel_cache": {},
        }

        if not self.path.exists():
            return default_state

        try:
            content = self.path.read_text(encoding="utf-8").strip()
        except OSError:
            return default_state

        if not content:
            return default_state

        try:
            loaded = json.loads(content)
        except json.JSONDecodeError:
            return default_state

        if not isinstance(loaded, dict):
            return default_state

        processed_ids = loaded.get("processed_video_ids", [])
        channel_cache = loaded.get("channel_cache", {})

        if not isinstance(processed_ids, list):
            processed_ids = []
        if not isinstance(channel_cache, dict):
            channel_cache = {}

        clean_processed_ids = [str(video_id) for video_id in processed_ids if str(video_id)]
        clean_channel_cache = {
            str(url): str(channel_id)
            for url, channel_id in channel_cache.items()
            if str(url) and str(channel_id)
        }

        return {
            "processed_video_ids": clean_processed_ids,
            "channel_cache": clean_channel_cache,
        }

    def save(self, state: dict[str, Any]) -> None:
        self.path.parent.mkdir(parents=True, exist_ok=True)
        with self.path.open("w", encoding="utf-8") as handle:
            json.dump(state, handle, indent=2)

    @staticmethod
    def is_processed(video_id: str, state: dict[str, Any]) -> bool:
        return video_id in state.get("processed_video_ids", [])

    @staticmethod
    def mark_processed(video_id: str, state: dict[str, Any]) -> None:
        processed = state.setdefault("processed_video_ids", [])
        if video_id not in processed:
            processed.append(video_id)

    @staticmethod
    def get_cached_channel_id(url: str, state: dict[str, Any]) -> str | None:
        cache = state.get("channel_cache", {})
        if not isinstance(cache, dict):
            return None
        value = cache.get(url)
        return str(value) if value else None

    @staticmethod
    def cache_channel_id(url: str, channel_id: str, state: dict[str, Any]) -> None:
        cache = state.setdefault("channel_cache", {})
        cache[url] = channel_id
