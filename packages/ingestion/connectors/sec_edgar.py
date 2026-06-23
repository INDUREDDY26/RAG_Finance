from __future__ import annotations

import httpx
from pydantic import BaseModel

EDGAR_BASE = "https://www.sec.gov"
USER_AGENT = "rag-financial research-tool contact@example.com"


class FilingDocument(BaseModel):
    cik: str
    ticker: str
    filing_type: str
    fiscal_period: str
    html: str


def fetch_filing(filing_url: str, *, cik: str, ticker: str, filing_type: str, fiscal_period: str) -> FilingDocument:
    """Fetch a single SEC filing document by its full-text URL (e.g. EDGAR Archives link)."""
    response = httpx.get(filing_url, headers={"User-Agent": USER_AGENT}, timeout=30.0)
    response.raise_for_status()
    return FilingDocument(cik=cik, ticker=ticker, filing_type=filing_type, fiscal_period=fiscal_period, html=response.text)


def load_local_filing(path: str, *, cik: str, ticker: str, filing_type: str, fiscal_period: str) -> FilingDocument:
    """Load a filing from a local HTML/text file — used for sample/offline ingestion."""
    with open(path, encoding="utf-8") as f:
        html = f.read()
    return FilingDocument(cik=cik, ticker=ticker, filing_type=filing_type, fiscal_period=fiscal_period, html=html)
