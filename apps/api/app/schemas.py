from datetime import datetime
from typing import Optional
import re
from pydantic import BaseModel, ConfigDict, Field, field_validator
from .models import RoleFamily, Seniority, WorkplaceType
class LocationExtraction(BaseModel): city: Optional[str]=None; country: Optional[str]=None
class SalaryExtraction(BaseModel): stated: bool=False; minimum: Optional[float]=None; maximum: Optional[float]=None; currency: Optional[str]=None; period: Optional[str]=None
class JobEnrichment(BaseModel):
    is_relevant: bool; role_family: RoleFamily; seniority: Seniority=Seniority.unspecified; job_summary: str=Field(default="", max_length=1200); role_overview: list[str]=Field(default_factory=list, min_length=1, max_length=5); responsibilities: list[str]=Field(default_factory=list); essential_requirements: list[str]=Field(default_factory=list); preferred_requirements: list[str]=Field(default_factory=list); skills: list[str]=Field(default_factory=list); workplace_type: WorkplaceType=WorkplaceType.unspecified; location: LocationExtraction=Field(default_factory=LocationExtraction); salary: SalaryExtraction=Field(default_factory=SalaryExtraction)
    @field_validator("role_overview")
    @classmethod
    def role_overview_is_concise(cls, value:list[str])->list[str]:
        if any(not item.strip() or len(item) > 320 for item in value): raise ValueError("Role overview bullets must be concise")
        return value
class CompanyEnrichment(BaseModel):
    company_summary: str=Field(min_length=40, max_length=900)
    @field_validator("company_summary")
    @classmethod
    def company_summary_has_two_or_three_sentences(cls, value:str)->str:
        sentences=[part for part in re.split(r"(?<=[.!?])\s+", value.strip()) if part]
        if not 2 <= len(sentences) <= 3: raise ValueError("Company summary must contain two or three sentences")
        return value
class CompanyOut(BaseModel): model_config=ConfigDict(from_attributes=True); id:int; name:str; slug:str; primary_industry:Optional[str]=None; secondary_industry:Optional[str]=None; company_summary:Optional[str]=None; logo_url:Optional[str]=None
class CompanyCard(CompanyOut): active_job_count:int
class JobCard(BaseModel):
    id:int; title:str; location_raw:Optional[str]; city:Optional[str]; workplace_type:WorkplaceType; role_family:Optional[RoleFamily]; seniority:Seniority; job_summary:Optional[str]; date_posted:Optional[datetime]; date_discovered:datetime; company:CompanyOut
class JobsPage(BaseModel): items:list[JobCard]; page:int; page_size:int; total:int; total_pages:int
class JobDetail(JobCard):
    application_url:Optional[str]; source_url:str; salary_raw:Optional[str]; salary_min:Optional[float]; salary_max:Optional[float]; salary_currency:Optional[str]; salary_period:Optional[str]; role_overview:list[str]; responsibilities:list[str]; essential_requirements:list[str]; preferred_requirements:list[str]; skills:list[str]
