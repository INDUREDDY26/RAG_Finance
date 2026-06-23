# RAG Financial Research — Phase 1

Phase 1 of the financial research RAG system: single source (SEC EDGAR filings), full
LangGraph agent graph (Retrieval / Research-stub / Validation / Context Builder), OpenAI
embeddings + chat, Pinecone (free tier) vector store, basic guardrails, and audit logging.

## Setup

```bash
python -m venv .venv && source .venv/bin/activate
pip install -e .
python -m spacy download en_core_web_sm
cp .env.example .env   # fill in OPENAI_API_KEY and PINECONE_API_KEY
```

## Run the API

```bash
uvicorn apps.api.main:app --reload
```

## Ingest the sample filing

```bash
curl -X POST http://localhost:8000/ingest/sec-filing/local \
  -H "Content-Type: application/json" \
  -d '{
    "path": "data/sample_filings/aapl_10k_sample.html",
    "cik": "0000320193",
    "ticker": "AAPL",
    "filing_type": "10-K",
    "fiscal_period": "FY2023"
  }'
```

## Ask a question

```bash
curl -X POST http://localhost:8000/query \
  -H "Content-Type: application/json" \
  -d '{"query": "What were Apple'"'"'s risk factors in the latest 10-K?"}'
```

Each query is logged to the audit DB (`audit.db` by default) with the chunk IDs used,
model used, and any guardrail flags raised.
