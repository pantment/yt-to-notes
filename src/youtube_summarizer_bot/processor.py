from __future__ import annotations

from dataclasses import dataclass

import feedparser
from youtube_transcript_api import YouTubeTranscriptApi

from .channel_resolver import ChannelResolver
from .config_manager import ChannelConfig, ConfigManager
from .data import Transcript
from .state import StateManager
from .summarizer import OpenRouterSummarizer, Summarizer
from .utils import transcript_to_text
from .writer import Writer


@dataclass(slots=True)
class ProcessorStats:
    channels_processed: int = 0
    videos_processed: int = 0
    videos_skipped: int = 0
    videos_failed: int = 0


class Processor:
    def __init__(
        self,
        config_manager: ConfigManager | None = None,
        state_manager: StateManager | None = None,
        resolver: ChannelResolver | None = None,
        summarizer: Summarizer | None = None,
        writer: Writer | None = None,
    ) -> None:
        self.config_manager = config_manager or ConfigManager()
        self.state_manager = state_manager or StateManager()
        self.resolver = resolver or ChannelResolver()
        self.summarizer = summarizer or OpenRouterSummarizer()
        self.writer = writer or Writer("notes")
        self.ytt_api = YouTubeTranscriptApi()
        self.state = self.state_manager.load()

    def run(self) -> ProcessorStats:
        channels = self.config_manager.load_channels()
        stats = ProcessorStats()

        for channel in channels:
            try:
                self.process_channel(channel, stats)
                stats.channels_processed += 1
            except Exception as exc:
                print(f"Failed channel {channel.name}: {exc}")

        return stats

    def process_channel(self, channel: ChannelConfig, stats: ProcessorStats) -> None:
        channel_name = channel.name or "unknown"
        tags = channel.normalized_tags()
        print(f"\nProcessing channel: {channel_name}")

        channel_id = self.get_channel_id(channel)
        if not channel_id:
            raise ValueError(f"Missing channel ID for {channel_name}")

        feed_url = self.resolver.build_feed_url(channel_id)
        feed = feedparser.parse(feed_url)
        entries = getattr(feed, "entries", [])

        if not entries:
            print("No videos found")
            return

        for entry in entries:
            video_id = str(getattr(entry, "yt_videoid", "")).strip()
            if not video_id:
                stats.videos_failed += 1
                print("Skipping entry without yt_videoid")
                continue

            if self.state_manager.is_processed(video_id, self.state):
                stats.videos_skipped += 1
                continue

            try:
                self.process_video(entry, channel_name=channel_name, tags=tags)
                stats.videos_processed += 1
            except Exception as exc:
                stats.videos_failed += 1
                print(f"Failed video {video_id}: {exc}")

    def get_channel_id(self, channel: ChannelConfig) -> str:
        if channel.channel_id:
            return channel.channel_id

        if not channel.url:
            return ""

        cached_channel_id = self.state_manager.get_cached_channel_id(channel.url, self.state)
        if cached_channel_id:
            return cached_channel_id

        resolved_channel_id = self.resolver.resolve_channel_id(channel.url)
        self.state_manager.cache_channel_id(channel.url, resolved_channel_id, self.state)
        self.state_manager.save(self.state)
        return resolved_channel_id

    def process_video(self, entry: object, channel_name: str, tags: list[str]) -> None:
        video_id = str(getattr(entry, "yt_videoid"))
        title = str(getattr(entry, "title", video_id))
        print(f"New video: {title}")

        try:
            fetched_transcript = self.ytt_api.fetch(video_id)
        except Exception as exc:
            raise RuntimeError(f"transcript fetch failed: {exc}")

        transcript_text = transcript_to_text(fetched_transcript)
        if not transcript_text:
            raise RuntimeError("transcript was empty")

        transcript = Transcript(
            video_id=video_id,
            segments=list(fetched_transcript),
            text=transcript_text,
        )

        try:
            summary = self.summarizer.summarize(transcript.text)
        except Exception as exc:
            raise RuntimeError(f"summarization failed: {exc}")

        note_path = self.writer.write_markdown_note(
            title=title,
            video_id=video_id,
            summary=summary,
            channel=channel_name,
            published=str(getattr(entry, "published", "")),
            tags=tags,
            transcript=transcript.text,
        )

        print(f"Saved note: {note_path}")
        self.state_manager.mark_processed(video_id, self.state)
        self.state_manager.save(self.state)
