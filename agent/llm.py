from __future__ import annotations

import os


def model() -> str:
    return os.environ.get("OPENAI_MODEL", "gpt-4o-mini")
