from __future__ import annotations


def transcript_to_text(fetched_transcript: object) -> str:
    return " ".join(
        snippet.text.strip()
        for snippet in fetched_transcript
        if getattr(snippet, "text", "").strip()
    )
