import sys, yaml
from pathlib import Path
sys.path.insert(0,str(Path(__file__).resolve().parents[1]))
from sqlalchemy import select
from app.database import SessionLocal
from app.models import Company, CompanySource, SourceType
def slug(text): return text.lower().replace(" ","-")
with open(Path(__file__).resolve().parents[3]/"infrastructure"/"seed-companies.yaml") as f: data=yaml.safe_load(f)
db=SessionLocal()
for row in data["companies"]:
    company=db.scalar(select(Company).where(Company.name==row["name"]))
    if not company:
        company=Company(name=row["name"],slug=slug(row["name"]),website_url=row.get("website"),primary_industry=row.get("industry"),company_summary=row.get("summary")); db.add(company); db.flush()
    configured={(SourceType(source["type"]),source["identifier"]) for source in row["sources"]}
    for existing in company.sources:
        existing.enabled=(existing.source_type,existing.source_identifier) in configured
    for source_type,identifier in configured:
        existing=db.scalar(select(CompanySource).where(CompanySource.source_type==source_type,CompanySource.source_identifier==identifier))
        if existing: existing.enabled=True
        else: db.add(CompanySource(company_id=company.id,source_type=source_type,source_identifier=identifier))
db.commit(); print("Companies seeded")
