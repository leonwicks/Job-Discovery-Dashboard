import asyncio
from types import SimpleNamespace
from app.enrichment import LocalExtractionService
def test_local_extraction_respects_controlled_enums():
    job=SimpleNamespace(title="Senior Machine Learning Engineer",clean_description="Python and PyTorch",location_raw="London / Hybrid",city=None,country=None,company=SimpleNamespace(name="Example"))
    value=asyncio.run(LocalExtractionService().enrich_job(job))
    assert value.role_family.value=="machine_learning_engineer"
    assert value.seniority.value=="senior"
    assert value.workplace_type.value=="hybrid"
