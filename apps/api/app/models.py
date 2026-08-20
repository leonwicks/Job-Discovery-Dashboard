import enum
from datetime import datetime
from typing import Optional
from sqlalchemy import DateTime, Enum, ForeignKey, Integer, Numeric, String, Text, UniqueConstraint, Index, func
from sqlalchemy.dialects.postgresql import JSONB
from sqlalchemy.orm import Mapped, mapped_column, relationship
from .database import Base

class SourceType(str, enum.Enum): greenhouse="greenhouse"; lever="lever"; ashby="ashby"; workable="workable"
class JobStatus(str, enum.Enum): active="active"; closed="closed"; unknown="unknown"
class EnrichmentStatus(str, enum.Enum): pending="pending"; processing="processing"; completed="completed"; failed="failed"
class WorkplaceType(str, enum.Enum): onsite="onsite"; hybrid="hybrid"; remote="remote"; unspecified="unspecified"
class RoleFamily(str, enum.Enum): ai_engineer="ai_engineer"; machine_learning_engineer="machine_learning_engineer"; data_scientist="data_scientist"; applied_scientist="applied_scientist"; research_engineer="research_engineer"; ml_platform_engineer="ml_platform_engineer"; mlops_engineer="mlops_engineer"; other_relevant="other_relevant"; not_relevant="not_relevant"
class Seniority(str, enum.Enum): intern="intern"; graduate="graduate"; junior="junior"; mid="mid"; senior="senior"; staff="staff"; principal="principal"; lead="lead"; manager="manager"; director="director"; executive="executive"; unspecified="unspecified"

class TimestampMixin:
    created_at: Mapped[datetime] = mapped_column(DateTime(timezone=True), server_default=func.now())
    updated_at: Mapped[datetime] = mapped_column(DateTime(timezone=True), server_default=func.now(), onupdate=func.now())
class Company(TimestampMixin, Base):
    __tablename__="companies"
    id: Mapped[int] = mapped_column(primary_key=True); name: Mapped[str] = mapped_column(String(200), unique=True); slug: Mapped[str] = mapped_column(String(220), unique=True)
    website_url: Mapped[Optional[str]] = mapped_column(String(1000)); careers_url: Mapped[Optional[str]] = mapped_column(String(1000)); primary_industry: Mapped[Optional[str]] = mapped_column(String(100)); secondary_industry: Mapped[Optional[str]] = mapped_column(String(100)); company_summary: Mapped[Optional[str]] = mapped_column(Text); logo_url: Mapped[Optional[str]] = mapped_column(String(1000))
    summary_enrichment_status: Mapped[EnrichmentStatus] = mapped_column(Enum(EnrichmentStatus), default=EnrichmentStatus.pending); summary_enriched_at: Mapped[Optional[datetime]] = mapped_column(DateTime(timezone=True)); summary_ai_schema_version: Mapped[Optional[int]] = mapped_column(Integer); summary_enrichment_attempt_count: Mapped[int] = mapped_column(default=0); summary_last_enrichment_error: Mapped[Optional[str]] = mapped_column(Text)
    sources: Mapped[list["CompanySource"]] = relationship(back_populates="company", cascade="all, delete-orphan"); jobs: Mapped[list["Job"]] = relationship(back_populates="company")
class CompanySource(TimestampMixin, Base):
    __tablename__="company_sources"; __table_args__=(UniqueConstraint("source_type","source_identifier",name="uq_source_identity"),)
    id: Mapped[int] = mapped_column(primary_key=True); company_id: Mapped[int] = mapped_column(ForeignKey("companies.id")); source_type: Mapped[SourceType] = mapped_column(Enum(SourceType)); source_identifier: Mapped[str] = mapped_column(String(200)); source_url: Mapped[Optional[str]] = mapped_column(String(1000)); enabled: Mapped[bool] = mapped_column(default=True); last_checked_at: Mapped[Optional[datetime]] = mapped_column(DateTime(timezone=True)); last_successful_check_at: Mapped[Optional[datetime]] = mapped_column(DateTime(timezone=True)); last_error: Mapped[Optional[str]] = mapped_column(Text)
    company: Mapped[Company] = relationship(back_populates="sources")
class Job(TimestampMixin, Base):
    __tablename__="jobs"; __table_args__=(UniqueConstraint("source_type","source_job_id",name="uq_job_source_identity"),Index("ix_jobs_filters","status","role_family","seniority","workplace_type"),)
    id: Mapped[int] = mapped_column(primary_key=True); company_id: Mapped[int] = mapped_column(ForeignKey("companies.id")); source_type: Mapped[SourceType] = mapped_column(Enum(SourceType)); source_job_id: Mapped[str] = mapped_column(String(255)); source_url: Mapped[str] = mapped_column(String(1000)); application_url: Mapped[Optional[str]] = mapped_column(String(1000))
    title: Mapped[str] = mapped_column(String(500)); title_normalised: Mapped[str] = mapped_column(String(500)); location_raw: Mapped[Optional[str]] = mapped_column(String(500)); location_normalised: Mapped[Optional[str]] = mapped_column(String(500)); country: Mapped[Optional[str]] = mapped_column(String(100)); city: Mapped[Optional[str]] = mapped_column(String(100)); workplace_type: Mapped[WorkplaceType] = mapped_column(Enum(WorkplaceType), default=WorkplaceType.unspecified)
    salary_raw: Mapped[Optional[str]] = mapped_column(String(500)); salary_min: Mapped[Optional[float]] = mapped_column(Numeric); salary_max: Mapped[Optional[float]] = mapped_column(Numeric); salary_currency: Mapped[Optional[str]] = mapped_column(String(10)); salary_period: Mapped[Optional[str]] = mapped_column(String(20)); raw_description: Mapped[str] = mapped_column(Text); clean_description: Mapped[str] = mapped_column(Text)
    date_posted: Mapped[Optional[datetime]] = mapped_column(DateTime(timezone=True), index=True); date_discovered: Mapped[datetime] = mapped_column(DateTime(timezone=True), server_default=func.now(), index=True); last_seen_at: Mapped[datetime] = mapped_column(DateTime(timezone=True), server_default=func.now()); status: Mapped[JobStatus] = mapped_column(Enum(JobStatus), default=JobStatus.active, index=True)
    role_family: Mapped[Optional[RoleFamily]] = mapped_column(Enum(RoleFamily), index=True); seniority: Mapped[Seniority] = mapped_column(Enum(Seniority), default=Seniority.unspecified, index=True); job_summary: Mapped[Optional[str]] = mapped_column(Text); role_overview: Mapped[list] = mapped_column(JSONB, default=list); responsibilities: Mapped[list] = mapped_column(JSONB, default=list); essential_requirements: Mapped[list] = mapped_column(JSONB, default=list); preferred_requirements: Mapped[list] = mapped_column(JSONB, default=list); skills: Mapped[list] = mapped_column(JSONB, default=list)
    ai_enrichment_status: Mapped[EnrichmentStatus] = mapped_column(Enum(EnrichmentStatus), default=EnrichmentStatus.pending); ai_enriched_at: Mapped[Optional[datetime]] = mapped_column(DateTime(timezone=True)); ai_model: Mapped[Optional[str]] = mapped_column(String(100)); ai_schema_version: Mapped[Optional[int]] = mapped_column(Integer); enrichment_attempt_count: Mapped[int] = mapped_column(default=0); last_enrichment_error: Mapped[Optional[str]] = mapped_column(Text); content_hash: Mapped[str] = mapped_column(String(64))
    company: Mapped[Company] = relationship(back_populates="jobs")
