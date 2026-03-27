from __future__ import annotations

import tempfile
import unittest
from pathlib import Path

from youtube_summarizer_bot.state import StateManager


class StateManagerTests(unittest.TestCase):
    def test_load_handles_empty_and_invalid_files(self) -> None:
        with tempfile.TemporaryDirectory() as tmp_dir:
            path = Path(tmp_dir) / "state.json"
            manager = StateManager(str(path))

            self.assertEqual(
                manager.load(),
                {"processed_video_ids": [], "channel_cache": {}},
            )

            path.write_text("", encoding="utf-8")
            self.assertEqual(
                manager.load(),
                {"processed_video_ids": [], "channel_cache": {}},
            )

            path.write_text("{not json", encoding="utf-8")
            self.assertEqual(
                manager.load(),
                {"processed_video_ids": [], "channel_cache": {}},
            )

    def test_mark_processed_and_cache_channel(self) -> None:
        state = {"processed_video_ids": [], "channel_cache": {}}

        StateManager.mark_processed("abc", state)
        StateManager.mark_processed("abc", state)
        StateManager.cache_channel_id("https://x", "UC123", state)

        self.assertEqual(state["processed_video_ids"], ["abc"])
        self.assertEqual(StateManager.get_cached_channel_id("https://x", state), "UC123")


if __name__ == "__main__":
    unittest.main()
