from __future__ import annotations

import re

from packages.chunking.base import Chunk

CITATION_PATTERN = re.compile(r"\[([a-f0-9-]{8,})\]")
NUMBER_PATTERN = re.compile(r"\$\d[\d,]*\.?\d*|\d[\d,]*\.?\d*%")


def validate_output(response_text: str, cited_chunks: list[Chunk]) -> dict:
    """Cheap, deterministic post-generation checks: citation presence + numeric grounding."""
    flags: list[str] = []

    has_citation = bool(CITATION_PATTERN.search(response_text))
    if not has_citation and cited_chunks:
        flags.append("missing_citation")

    response_text_no_citations = CITATION_PATTERN.sub("", response_text)
    chunk_text_blob = " ".join(c.text for c in cited_chunks)
    response_numbers = set(NUMBER_PATTERN.findall(response_text_no_citations))
    source_numbers = set(NUMBER_PATTERN.findall(chunk_text_blob))
    ungrounded_numbers = response_numbers - source_numbers
    if ungrounded_numbers:
        flags.append(f"ungrounded_numbers:{','.join(sorted(ungrounded_numbers))}")

    return {"passed": len(flags) == 0, "flags": flags}
