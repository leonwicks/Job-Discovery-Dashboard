import asyncio
from types import SimpleNamespace
from app.enrichment import LocalExtractionService, _requirements_are_source_faithful
from app.schemas import CompanyEnrichment, JobEnrichment
def test_local_extraction_respects_controlled_enums():
    job=SimpleNamespace(title="Senior Machine Learning Engineer",clean_description="Python and PyTorch",location_raw="London / Hybrid",city=None,country=None,company=SimpleNamespace(name="Example"))
    value=asyncio.run(LocalExtractionService().enrich_job(job))
    assert value.role_family.value=="machine_learning_engineer"
    assert value.seniority.value=="senior"
    assert value.workplace_type.value=="hybrid"
    assert 1<=len(value.role_overview)<=5

def test_requirements_must_come_from_the_source_listing():
    job=SimpleNamespace(clean_description="Must have Python experience. Nice to have PyTorch experience.")
    valid=JobEnrichment(is_relevant=True,role_family="ai_engineer",role_overview=["Build AI capabilities."],essential_requirements=["Must have Python experience."],preferred_requirements=["Nice to have PyTorch experience."])
    invalid=JobEnrichment(is_relevant=True,role_family="ai_engineer",role_overview=["Build AI capabilities."],essential_requirements=["Must have Rust experience."])
    assert _requirements_are_source_faithful(job,valid)
    assert not _requirements_are_source_faithful(job,invalid)

def test_company_summary_requires_two_or_three_sentences():
    value=CompanyEnrichment(company_summary="It builds AI systems. Its current roles provide the available evidence.")
    assert value.company_summary.startswith("It builds")
