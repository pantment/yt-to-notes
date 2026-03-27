from __future__ import annotations

import argparse
from pathlib import Path
from typing import Sequence

from .channel_resolver import ChannelResolver
from .config_manager import ChannelConfig, ConfigManager
from .processor import Processor
from .writer import Writer


def build_parser() -> argparse.ArgumentParser:
    parser = argparse.ArgumentParser(description="YouTube Summarizer Bot")
    subparsers = parser.add_subparsers(dest="command")

    run_parser = subparsers.add_parser("run", help="Run the processing pipeline")
    run_parser.add_argument(
        "--notes-dir",
        default="notes",
        help="Directory where markdown notes are exported",
    )
    run_parser.set_defaults(handler=handle_run)

    init_parser = subparsers.add_parser(
        "init-export",
        help="Initialize notes export folder for Obsidian integration",
    )
    init_parser.add_argument(
        "--path",
        default="notes",
        help="Export directory path (default: notes)",
    )
    init_parser.set_defaults(handler=handle_init_export)

    add_parser = subparsers.add_parser("add-channel", help="Add a channel to config")
    add_parser.add_argument("url", help="YouTube channel URL")
    add_parser.add_argument(
        "--name",
        default="",
        help="Channel name override (defaults to inferred name)",
    )
    add_parser.add_argument(
        "--tags",
        nargs="*",
        default=[],
        help="Optional tags used for note folder/frontmatter",
    )
    add_parser.set_defaults(handler=handle_add_channel)

    list_parser = subparsers.add_parser("list-channels", help="List configured channels")
    list_parser.set_defaults(handler=handle_list_channels)

    remove_parser = subparsers.add_parser(
        "remove-channel", help="Remove by name, url, or channel id"
    )
    remove_parser.add_argument("value", help="name, URL, or channel_id")
    remove_parser.set_defaults(handler=handle_remove_channel)

    return parser


def run_cli(argv: Sequence[str] | None = None) -> int:
    parser = build_parser()
    args = parser.parse_args(argv)

    handler = getattr(args, "handler", None)
    if handler is None:
        args = parser.parse_args(["run"])
        handler = args.handler

    return int(handler(args))


def handle_run(args: argparse.Namespace) -> int:
    processor = Processor(writer=Writer(args.notes_dir))
    stats = processor.run()
    print(
        "Done. "
        f"channels={stats.channels_processed}, "
        f"processed={stats.videos_processed}, "
        f"skipped={stats.videos_skipped}, "
        f"failed={stats.videos_failed}"
    )
    return 0


def handle_init_export(args: argparse.Namespace) -> int:
    export_path = Path(args.path).expanduser()
    existed = export_path.exists()
    export_path.mkdir(parents=True, exist_ok=True)

    gitkeep_path = export_path / ".gitkeep"
    if not gitkeep_path.exists():
        gitkeep_path.write_text("", encoding="utf-8")

    if existed:
        print(f"Export folder already exists: {export_path}")
    else:
        print(f"Initialized export folder: {export_path}")
    return 0


def handle_add_channel(args: argparse.Namespace) -> int:
    manager = ConfigManager()
    resolver = ChannelResolver()

    try:
        resolved = resolver.resolve(args.url)
    except Exception as exc:
        print(f"Failed to resolve channel URL: {exc}")
        return 1

    name = args.name.strip() or (resolved.inferred_name or "unknown")
    tags = [tag.strip() for tag in args.tags if tag.strip()]

    channel = ChannelConfig(
        name=name,
        url=args.url.strip(),
        channel_id=resolved.channel_id,
        tags=tags,
    )

    created = manager.add_channel(channel)
    if not created:
        print("Channel already exists; no changes made.")
        return 0

    print(f"Added channel '{name}' ({resolved.channel_id})")
    return 0


def handle_list_channels(_: argparse.Namespace) -> int:
    manager = ConfigManager()
    channels = manager.load_channels()

    if not channels:
        print("No channels configured.")
        return 0

    for idx, channel in enumerate(channels, start=1):
        tags = ", ".join(channel.normalized_tags()) or "-"
        print(
            f"{idx}. name={channel.name} "
            f"channel_id={channel.channel_id or '-'} "
            f"url={channel.url or '-'} "
            f"tags={tags}"
        )
    return 0


def handle_remove_channel(args: argparse.Namespace) -> int:
    manager = ConfigManager()
    removed = manager.remove_channel(args.value)
    if not removed:
        print("Channel not found.")
        return 1

    print("Channel removed.")
    return 0
