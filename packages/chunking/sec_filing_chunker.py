from __future__ import annotations

import re
import uuid

from bs4 import BeautifulSoup

from packages.chunking.base import Chunk, ChunkMetadata
from packages.ingestion.connectors.sec_edgar import FilingDocument

ITEM_PATTERN = re.compile(r"(Item\s+\d+[A-Z]?\.[^\n]*)", re.IGNORECASE)

CHUNK_TARGET_CHARS = 3000
CHUNK_OVERLAP_CHARS = 400


def _split_into_sections(plain_text: str) -> list[tuple[str, str]]:
    """Split filing text into (section_item, section_text) pairs on Item boundaries."""
    matches = list(ITEM_PATTERN.finditer(plain_text))
    if not matches:
        return [("unknown", plain_text)]

    sections: list[tuple[str, str]] = []
    for i, match in enumerate(matches):
        start = match.start()
        end = matches[i + 1].start() if i + 1 < len(matches) else len(plain_text)
        section_item = match.group(1).strip()
        sections.append((section_item, plain_text[start:end]))
    return sections


def _recursive_split(text: str, target_chars: int, overlap_chars: int) -> list[str]:
    if len(text) <= target_chars:
        return [text]
    chunks = []
    start = 0
    while start < len(text):
        end = min(start + target_chars, len(text))
        # try to break on a paragraph/sentence boundary near the end
        boundary = text.rfind("\n", start, end)
        if boundary == -1 or boundary <= start:
            boundary = end
        chunks.append(text[start:boundary])
        start = max(boundary - overlap_chars, start + 1)
    return chunks


def _extract_tables(soup: BeautifulSoup) -> list[str]:
    tables = []
    for table_tag in soup.find_all("table"):
        rows = []
        for tr in table_tag.find_all("tr"):
            cells = [td.get_text(strip=True) for td in tr.find_all(["td", "th"])]
            if any(cells):
                rows.append(" | ".join(cells))
        if rows:
            tables.append("\n".join(rows))
        table_tag.decompose()
    return tables


def chunk_filing(filing: FilingDocument) -> list[Chunk]:
    soup = BeautifulSoup(filing.html, "lxml")
    tables = _extract_tables(soup)
    plain_text = soup.get_text("\n")
    plain_text = re.sub(r"\n{3,}", "\n\n", plain_text).strip()

    chunks: list[Chunk] = []

    for section_item, section_text in _split_into_sections(plain_text):
        for piece in _recursive_split(section_text.strip(), CHUNK_TARGET_CHARS, CHUNK_OVERLAP_CHARS):
            piece = piece.strip()
            if not piece:
                continue
            chunks.append(
                Chunk(
                    chunk_id=str(uuid.uuid4()),
                    text=piece,
                    metadata=ChunkMetadata(
                        source_id=f"{filing.cik}:{filing.filing_type}:{filing.fiscal_period}",
                        source_type="sec_filing",
                        chunk_type="prose",
                        classification="public",
                        extra={
                            "cik": filing.cik,
                            "ticker": filing.ticker,
                            "filing_type": filing.filing_type,
                            "fiscal_period": filing.fiscal_period,
                            "section_item": section_item,
                        },
                    ),
                )
            )

    for table_text in tables:
        chunks.append(
            Chunk(
                chunk_id=str(uuid.uuid4()),
                text=table_text,
                metadata=ChunkMetadata(
                    source_id=f"{filing.cik}:{filing.filing_type}:{filing.fiscal_period}",
                    source_type="sec_filing",
                    chunk_type="table",
                    classification="public",
                    extra={
                        "cik": filing.cik,
                        "ticker": filing.ticker,
                        "filing_type": filing.filing_type,
                        "fiscal_period": filing.fiscal_period,
                        "section_item": "table",
                    },
                ),
            )
        )

    return chunks
