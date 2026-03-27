from __future__ import annotations

import os
from typing import Protocol

import requests
from dotenv import load_dotenv

load_dotenv()


class Summarizer(Protocol):
    def summarize(self, text: str) -> str:
        ...


class OpenRouterSummarizer:
    def __init__(self, model: str = "openrouter/free") -> None:
        self.api_key = os.getenv("OPENROUTER_API_KEY")
        self.model = model
        self.url = "https://openrouter.ai/api/v1/chat/completions"

        if not self.api_key:
            raise ValueError("OPENROUTER_API_KEY not set")

    def summarize(self, text: str) -> str:
        response = requests.post(
            self.url,
            headers={
                "Authorization": f"Bearer {self.api_key}",
                "Content-Type": "application/json",
            },
            json={
                "model": self.model,
                "messages": [
                    {
                        "role": "user",
                        "content": (
                            "Summarize this YouTube transcript in Markdown.\\n\\n"
                            "Return:\\n"
                            "- Bullet point summary\\n"
                            "- Key insights\\n"
                            "- Actionable ideas\\n\\n"
                            f"Transcript:\\n{text}"
                        ),
                    }
                ],
            },
            timeout=60,
        )
        response.raise_for_status()

        data = response.json()
        try:
            content = data["choices"][0]["message"]["content"]
        except (KeyError, IndexError, TypeError):
            raise RuntimeError(f"Unexpected response format: {data}")

        if not isinstance(content, str) or not content.strip():
            raise RuntimeError("Summarizer returned an empty response")

        return content.strip()
