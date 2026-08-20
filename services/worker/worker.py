"""Run scheduled collection and enrichment independently from the HTTP API."""
import asyncio, sys
from pathlib import Path
sys.path.insert(0,str(Path(__file__).resolve().parents[2]/"apps"/"api"))
from app.database import SessionLocal
from app.ingestion import ingest_sources
from app.enrichment import enrich_companies_pending, enrich_pending
async def main():
    db=SessionLocal()
    try:
        collected=await ingest_sources(db)
        enriched=await enrich_pending(db)
        companies=await enrich_companies_pending(db)
        print(f"Collected {collected} candidate jobs; enriched {enriched} jobs and {companies} companies")
    finally: db.close()
if __name__=="__main__": asyncio.run(main())
