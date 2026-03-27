from __future__ import annotations

from dataclasses import dataclass
from pathlib import Path
from typing import Any

import yaml


@dataclass(slots=True)
class ChannelConfig:
    name: str
    url: str = ""
    channel_id: str = ""
    tags: list[str] | None = None

    def normalized_tags(self) -> list[str]:
        if not self.tags:
            return []
        return [tag.strip() for tag in self.tags if tag and tag.strip()]


class ConfigManager:
    def __init__(self, path: str = "data/channels.yaml") -> None:
        self.path = Path(path)

    def load_channels(self) -> list[ChannelConfig]:
        raw = self._load_yaml()
        channels = raw.get("channels", [])
        if not isinstance(channels, list):
            return []

        parsed: list[ChannelConfig] = []
        for item in channels:
            if not isinstance(item, dict):
                continue

            name = str(item.get("name", "")).strip() or "unknown"
            url = str(item.get("url", "")).strip()
            channel_id = str(item.get("channel_id", "")).strip()
            tags = item.get("tags", [])
            tags_list: list[str]
            if isinstance(tags, list):
                tags_list = [str(tag).strip() for tag in tags if str(tag).strip()]
            else:
                tags_list = []

            parsed.append(
                ChannelConfig(name=name, url=url, channel_id=channel_id, tags=tags_list)
            )
        return parsed

    def save_channels(self, channels: list[ChannelConfig]) -> None:
        self.path.parent.mkdir(parents=True, exist_ok=True)
        payload = {
            "channels": [
                {
                    "name": channel.name,
                    **({"url": channel.url} if channel.url else {}),
                    **({"channel_id": channel.channel_id} if channel.channel_id else {}),
                    "tags": channel.normalized_tags(),
                }
                for channel in channels
            ]
        }
        with self.path.open("w", encoding="utf-8") as handle:
            yaml.safe_dump(payload, handle, sort_keys=False, allow_unicode=True)

    def add_channel(self, channel: ChannelConfig) -> bool:
        channels = self.load_channels()

        if self._find_duplicate(channel, channels):
            return False

        channels.append(channel)
        self.save_channels(channels)
        return True

    def remove_channel(self, value: str) -> bool:
        target = value.strip().lower()
        channels = self.load_channels()
        kept: list[ChannelConfig] = []
        removed = False
        for channel in channels:
            if self._matches(channel, target):
                removed = True
                continue
            kept.append(channel)

        if removed:
            self.save_channels(kept)
        return removed

    def _load_yaml(self) -> dict[str, Any]:
        if not self.path.exists():
            return {"channels": []}

        try:
            content = self.path.read_text(encoding="utf-8").strip()
        except OSError:
            return {"channels": []}

        if not content:
            return {"channels": []}

        try:
            parsed = yaml.safe_load(content)
        except yaml.YAMLError:
            return {"channels": []}

        if not isinstance(parsed, dict):
            return {"channels": []}

        return parsed

    def _find_duplicate(
        self, candidate: ChannelConfig, channels: list[ChannelConfig]
    ) -> ChannelConfig | None:
        for existing in channels:
            if existing.channel_id and candidate.channel_id:
                if existing.channel_id.lower() == candidate.channel_id.lower():
                    return existing
            if existing.url and candidate.url:
                if existing.url.strip().lower() == candidate.url.strip().lower():
                    return existing
            if existing.name.strip().lower() == candidate.name.strip().lower():
                if existing.channel_id == candidate.channel_id:
                    return existing
        return None

    @staticmethod
    def _matches(channel: ChannelConfig, target: str) -> bool:
        return (
            channel.name.strip().lower() == target
            or channel.url.strip().lower() == target
            or channel.channel_id.strip().lower() == target
        )
