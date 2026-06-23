from fastapi import FastAPI

from apps.api.routers import health, ingest, query

app = FastAPI(title="RAG Financial Research API", version="0.1.0")

app.include_router(health.router)
app.include_router(query.router)
app.include_router(ingest.router)
