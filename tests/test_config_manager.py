from __future__ import annotations

import tempfile
import unittest
from pathlib import Path

from youtube_summarizer_bot.config_manager import ChannelConfig, ConfigManager


class ConfigManagerTests(unittest.TestCase):
    def test_load_channels_returns_empty_for_missing_file(self) -> None:
        with tempfile.TemporaryDirectory() as tmp_dir:
            path = Path(tmp_dir) / "channels.yaml"
            manager = ConfigManager(str(path))
            self.assertEqual(manager.load_channels(), [])

    def test_add_channel_prevents_duplicates_by_channel_id(self) -> None:
        with tempfile.TemporaryDirectory() as tmp_dir:
            path = Path(tmp_dir) / "channels.yaml"
            manager = ConfigManager(str(path))

            first = ChannelConfig(
                name="Example",
                channel_id="UC1234567890123456789012",
                url="https://youtube.com/@example",
                tags=["ml"],
            )
            duplicate = ChannelConfig(
                name="Example Copy",
                channel_id="UC1234567890123456789012",
                url="https://youtube.com/@example-copy",
                tags=["ml"],
            )

            self.assertTrue(manager.add_channel(first))
            self.assertFalse(manager.add_channel(duplicate))
            self.assertEqual(len(manager.load_channels()), 1)

    def test_remove_channel_by_name(self) -> None:
        with tempfile.TemporaryDirectory() as tmp_dir:
            path = Path(tmp_dir) / "channels.yaml"
            manager = ConfigManager(str(path))
            manager.save_channels(
                [
                    ChannelConfig(name="first", channel_id="UC1111111111111111111111"),
                    ChannelConfig(name="second", channel_id="UC2222222222222222222222"),
                ]
            )

            self.assertTrue(manager.remove_channel("first"))
            remaining = manager.load_channels()
            self.assertEqual(len(remaining), 1)
            self.assertEqual(remaining[0].name, "second")


if __name__ == "__main__":
    unittest.main()
