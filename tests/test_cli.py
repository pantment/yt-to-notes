from __future__ import annotations

import unittest

from youtube_summarizer_bot.cli import build_parser


class CliParserTests(unittest.TestCase):
    def test_add_channel_parses_url_and_tags(self) -> None:
        parser = build_parser()
        args = parser.parse_args(
            [
                "add-channel",
                "https://www.youtube.com/@example",
                "--tags",
                "health",
                "science",
            ]
        )

        self.assertEqual(args.command, "add-channel")
        self.assertEqual(args.url, "https://www.youtube.com/@example")
        self.assertEqual(args.tags, ["health", "science"])

    def test_remove_channel_parser(self) -> None:
        parser = build_parser()
        args = parser.parse_args(["remove-channel", "UCabc"])
        self.assertEqual(args.command, "remove-channel")
        self.assertEqual(args.value, "UCabc")

    def test_init_export_parser(self) -> None:
        parser = build_parser()
        args = parser.parse_args(["init-export", "--path", "vault/yt-notes"])
        self.assertEqual(args.command, "init-export")
        self.assertEqual(args.path, "vault/yt-notes")

    def test_run_parser_notes_dir(self) -> None:
        parser = build_parser()
        args = parser.parse_args(["run", "--notes-dir", "vault/yt-notes"])
        self.assertEqual(args.command, "run")
        self.assertEqual(args.notes_dir, "vault/yt-notes")


if __name__ == "__main__":
    unittest.main()
