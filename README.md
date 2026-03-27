# YouTube to Notes

![YouTube to Notes Logo](logo.png)

Python CLI app that processes configured YouTube channels and writes Obsidian-friendly markdown notes from transcript summaries.

## What It Does

- Reads channels from `data/channels.yaml`
- Resolves channel URLs to channel IDs
- Reads channel feeds
- Fetches transcripts
- Summarizes transcripts
- Writes markdown notes to an export directory (`notes/` by default)
- Tracks processed videos and channel resolution cache in `data/state.json`

## Setup

1. Create `.env`:

```bash
OPENROUTER_API_KEY=your_key_here
YOUTUBE_WEB_API_KEY=your_youtube_web_key_here
```

`YOUTUBE_WEB_API_KEY` is optional. If omitted, resolver falls back to direct HTML parsing only.

2. Install dependencies (example with `uv`):

```bash
uv sync
```

## CLI Usage

Run with Python (inside the project venv):

```bash
.venv/bin/python main.py <command>
```

Or via uv-installed script (recommended):

```bash
uv run yt-notes <command>
```

### `run`

Process all configured channels.

```bash
uv run yt-notes run
uv run yt-notes run --notes-dir ~/ObsidianVault/YoutubeNotes
```

### `init-export [--path ...]`

Initialize a notes export folder for Obsidian integration.

```bash
uv run yt-notes init-export
uv run yt-notes init-export --path ~/ObsidianVault/YoutubeNotes
```

This command creates the folder (if missing) and adds a `.gitkeep` file.

### `add-channel <url> [--tags ...] [--name ...]`

Adds a channel entry to `data/channels.yaml`.

- Resolves channel URL to channel ID
- Infers a default name when possible
- Prevents duplicates by URL or channel ID

```bash
uv run yt-notes add-channel https://www.youtube.com/@hubermanlab --tags health neuroscience
uv run yt-notes add-channel https://www.youtube.com/@example --name "Example Channel"
```

### `list-channels`

List configured channels.

```bash
uv run yt-notes list-channels
```

### `remove-channel <name|url|channel_id>`

Remove a channel by name, URL, or channel ID.

```bash
uv run yt-notes remove-channel huberman
uv run yt-notes remove-channel https://www.youtube.com/@hubermanlab
```

## Project Structure

```text
src/youtube_to_notes/   # application package
main.py                       # thin local runner wrapper
data/                         # channels/state persistence
notes/                        # generated markdown notes
tests/                        # unit tests
```

## Testing

Run all tests:

```bash
.venv/bin/python -m unittest discover -s tests -v
```

## Config Format

`data/channels.yaml`:

```yaml
channels:
- name: hubermanlab
  url: https://www.youtube.com/@hubermanlab
  channel_id: UC2D2CMWXMOVWx7giW1n3LIg
  tags:
  - health
- name: MachineLearningStreetTalk
  url: https://www.youtube.com/@MachineLearningStreetTalk
  channel_id: UCMLtBahI5DMrt0NPvDSoIRQ
  tags:
  - machine-learning

```

## Notes

- Empty/malformed channels YAML falls back to an empty channel list.
- Empty/malformed state JSON falls back to default state.
- Transcript, summarization, and channel failures are handled per-item so processing continues.
