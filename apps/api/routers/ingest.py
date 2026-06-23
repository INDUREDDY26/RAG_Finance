from fastapi import APIRouter
from pydantic import BaseModel

from packages.ingestion.connectors.sec_edgar import load_local_filing
from packages.ingestion.pipelines.filings_pipeline import ingest_filing

router = APIRouter()


class IngestLocalFilingRequest(BaseModel):
    path: str
    cik: str
    ticker: str
    filing_type: str
    fiscal_period: str


@router.post("/ingest/sec-filing/local")
def ingest_local_filing(request: IngestLocalFilingRequest) -> dict:
    filing = load_local_filing(
        request.path,
        cik=request.cik,
        ticker=request.ticker,
        filing_type=request.filing_type,
        fiscal_period=request.fiscal_period,
    )
    chunk_count = ingest_filing(filing)
    return {"status": "ingested", "chunk_count": chunk_count}
