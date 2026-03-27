from __future__ import annotations

from pathlib import Path


class Writer:
    def __init__(self, base_dir: str = "notes") -> None:
        self.base_dir = Path(base_dir)

    def _sanitize_title(self, title: str) -> str:
        safe = "".join(c for c in title if c.isalnum() or c in (" ", "-", "_")).strip()
        slug = safe.replace(" ", "-").lower()
        return slug or "untitled"

    def _build_output_path(self, tags: list[str]) -> Path:
        path = self.base_dir
        for tag in tags:
            safe_tag = tag.strip().lower().replace(" ", "-")
            if safe_tag:
                path = path / safe_tag
        path.mkdir(parents=True, exist_ok=True)
        return path

    def write_markdown_note(
        self,
        title: str,
        video_id: str,
        summary: str,
        channel: str,
        published: str,
        tags: list[str],
        transcript: str | None = None,
    ) -> Path:
        output_dir = self._build_output_path(tags)
        safe_title = self._sanitize_title(title)
        path = output_dir / f"{safe_title}-{video_id}.md"

        tags_block = (
            "tags:\n" + "\n".join(f"  - {tag}" for tag in tags)
            if tags
            else "tags: []"
        )

        content = f"""---
title: \"{title}\"
channel: \"{channel}\"
video_id: \"{video_id}\"
url: \"https://www.youtube.com/watch?v={video_id}\"
published: \"{published}\"
{tags_block}
---

# {title}

## Summary
{summary}
"""

        path.write_text(content, encoding="utf-8")
        return path
