from __future__ import annotations

import re

INJECTION_PATTERNS = [
    re.compile(r"ignore\s+(all|any|the)?\s*(previous|prior)?\s*instructions", re.IGNORECASE),
    re.compile(r"you are now", re.IGNORECASE),
    re.compile(r"system prompt", re.IGNORECASE),
    re.compile(r"reveal your (instructions|prompt)", re.IGNORECASE),
]


def screen_prompt(query: str) -> list[str]:
    """Return a list of guardrail flags triggered by the query, empty if clean."""
    flags = []
    for pattern in INJECTION_PATTERNS:
        if pattern.search(query):
            flags.append(f"possible_prompt_injection:{pattern.pattern}")
    return flags
