from __future__ import annotations

import os
import re
from dataclasses import dataclass

import requests


@dataclass(slots=True)
class ResolvedChannel:
    channel_id: str
    inferred_name: str | None = None


class ChannelResolver:
    CHANNEL_ID_PATTERN = re.compile(r"/channel/(UC[a-zA-Z0-9_-]{22})")
    PAGE_CHANNEL_ID_PATTERN = re.compile(r'"channelId":"(UC[a-zA-Z0-9_-]{22})"')
    PAGE_CHANNEL_NAME_PATTERN = re.compile(
        r'"channelMetadataRenderer":\{"title":"([^"]+)"'
    )
    HANDLE_PATTERN = re.compile(r"youtube\.com/@([A-Za-z0-9._-]+)")
    YOUTUBEI_RESOLVE_URL = (
        "https://www.youtube.com/youtubei/v1/navigation/resolve_url"
    )

    def __init__(self) -> None:
        raw_key = os.getenv("YOUTUBE_WEB_API_KEY", "").strip()
        self.youtubei_web_api_key = raw_key or None

    def resolve(self, url: str) -> ResolvedChannel:
        direct_match = self.CHANNEL_ID_PATTERN.search(url)
        if direct_match:
            inferred = self._infer_name_from_url(url)
            return ResolvedChannel(channel_id=direct_match.group(1), inferred_name=inferred)

        youtubei_result = self._resolve_via_youtubei(url)
        if youtubei_result is not None:
            return youtubei_result

        response = requests.get(
            url,
            headers={"User-Agent": "Mozilla/5.0"},
            timeout=30,
        )
        response.raise_for_status()

        html = response.text
        page_match = self.PAGE_CHANNEL_ID_PATTERN.search(html)
        if not page_match:
            raise ValueError(f"Could not resolve channel ID from URL: {url}")

        page_name_match = self.PAGE_CHANNEL_NAME_PATTERN.search(html)
        inferred_name = None
        if page_name_match:
            inferred_name = page_name_match.group(1).strip()

        return ResolvedChannel(channel_id=page_match.group(1), inferred_name=inferred_name)

    def _resolve_via_youtubei(self, url: str) -> ResolvedChannel | None:
        if not self.youtubei_web_api_key:
            return None

        try:
            response = requests.post(
                f"{self.YOUTUBEI_RESOLVE_URL}?key={self.youtubei_web_api_key}",
                json={
                    "context": {
                        "client": {
                            "clientName": "WEB",
                            "clientVersion": "2.20241010.00.00",
                        }
                    },
                    "url": url,
                },
                timeout=15,
            )
            response.raise_for_status()
            payload = response.json()
        except Exception:
            return None

        browse_endpoint = payload.get("endpoint", {}).get("browseEndpoint", {})
        browse_id = browse_endpoint.get("browseId", "")
        if not isinstance(browse_id, str) or not browse_id.startswith("UC"):
            return None

        inferred_name = self._infer_name_from_url(url)
        return ResolvedChannel(channel_id=browse_id, inferred_name=inferred_name)

    def resolve_channel_id(self, url: str) -> str:
        return self.resolve(url).channel_id

    @staticmethod
    def build_feed_url(channel_id: str) -> str:
        return f"https://www.youtube.com/feeds/videos.xml?channel_id={channel_id}"

    def _infer_name_from_url(self, url: str) -> str | None:
        handle = self.HANDLE_PATTERN.search(url)
        if handle:
            return handle.group(1)
        return None
