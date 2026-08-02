"""Paper 경향 API 및 content-as-code v2 입력 스키마."""

from __future__ import annotations

from datetime import date, datetime
from typing import Literal
from urllib.parse import urlparse

from pydantic import BaseModel, ConfigDict, Field, field_validator, model_validator

from app.domains.papers.identity import (
    is_https_landing,
    is_metadata_url,
    normalize_arxiv_id,
    normalize_doi,
    normalize_openalex_id,
)

PaperPeriod = Literal["week", "month", "year"]
PaperSourceProvider = Literal[
    "arxiv", "openalex", "crossref", "publisher", "manual", "other"
]
PaperPublicationType = Literal["journal", "conference", "preprint", "other"]
PaperReviewStatus = Literal["peer_reviewed", "preprint", "unknown"]
PaperAccessStatus = Literal["free", "open_access", "subscription", "unknown"]
PaperLinkKind = Literal[
    "arxiv", "publisher", "repository", "openalex", "crossref", "other"
]
ContentStatus = Literal["draft", "in_review", "approved", "published"]
MetricsSource = Literal["openalex", "crossref", "arxiv", "manual"]


def _nonblank(value: str) -> str:
    if not value.strip():
        raise ValueError("빈 문자열을 허용하지 않습니다")
    return value


def _https_landing(value: str) -> str:
    if not is_https_landing(value):
        raise ValueError("HTTPS landing URL이어야 하며 PDF 직접 URL은 금지됩니다")
    return value


def _https_optional(value: str | None) -> str | None:
    if value is None:
        return None
    parsed = urlparse(value)
    if parsed.scheme != "https" or not parsed.netloc:
        raise ValueError("HTTPS URL이어야 합니다")
    return value


class PaperRange(BaseModel):
    start: date
    end: date


class PaperIdentifiers(BaseModel):
    model_config = ConfigDict(extra="forbid")

    doi: str | None = None
    openalex_id: str | None = None
    arxiv_id: str | None = None

    @field_validator("doi")
    @classmethod
    def canonical_doi(cls, value: str | None) -> str | None:
        normalized = normalize_doi(value)
        if value is not None and normalized is None:
            raise ValueError("arXiv resolver DOI는 publisher DOI로 사용할 수 없습니다")
        return normalized

    @field_validator("openalex_id")
    @classmethod
    def canonical_openalex(cls, value: str | None) -> str | None:
        normalized = normalize_openalex_id(value)
        if value is not None and normalized is None:
            raise ValueError("openalex_id는 W<digits> 형식이어야 합니다")
        return normalized

    @field_validator("arxiv_id")
    @classmethod
    def canonical_arxiv(cls, value: str | None) -> str | None:
        return normalize_arxiv_id(value)


class RightsFields(BaseModel):
    access_status: PaperAccessStatus
    license_code: str | None = None
    license_url: str | None = None
    license_checked_at: datetime | None = None

    @field_validator("license_code")
    @classmethod
    def nonblank_license(cls, value: str | None) -> str | None:
        return _nonblank(value) if value is not None else None

    @field_validator("license_url")
    @classmethod
    def https_license(cls, value: str | None) -> str | None:
        return _https_optional(value)

    @model_validator(mode="after")
    def coherent_rights_evidence(self) -> RightsFields:
        has_fact = self.license_code is not None or self.license_url is not None
        if has_fact and self.license_checked_at is None:
            raise ValueError("license_code/license_url이 있으면 license_checked_at이 필요합니다")
        if not has_fact and self.license_checked_at is not None:
            raise ValueError("라이선스 미확인 시 license_checked_at도 null이어야 합니다")
        if self.license_checked_at is not None and self.license_checked_at.tzinfo is None:
            raise ValueError("license_checked_at은 timezone을 포함해야 합니다")
        return self


class PaperPrimaryPublication(RightsFields):
    model_config = ConfigDict(extra="forbid")

    publication_type: PaperPublicationType
    review_status: PaperReviewStatus
    venue: str | None = None
    publisher: str | None = None
    publication_date: date | None = None
    doi: str | None = None
    landing_url: str
    landing_url_kind: Literal["official", "doi_resolver", "arxiv"]
    metadata_source: PaperSourceProvider
    metadata_checked_at: datetime
    review_evidence_url: str | None = None

    @field_validator("venue", "publisher")
    @classmethod
    def optional_nonblank(cls, value: str | None) -> str | None:
        return _nonblank(value) if value is not None else None

    @field_validator("doi")
    @classmethod
    def canonical_doi(cls, value: str | None) -> str | None:
        normalized = normalize_doi(value)
        if value is not None and normalized is None:
            raise ValueError("arXiv resolver DOI는 publisher DOI로 사용할 수 없습니다")
        return normalized

    @field_validator("landing_url")
    @classmethod
    def valid_landing(cls, value: str) -> str:
        return _https_landing(value)

    @field_validator("review_evidence_url")
    @classmethod
    def valid_evidence(cls, value: str | None) -> str | None:
        return _https_optional(value)

    @model_validator(mode="after")
    def publication_review_gate(self) -> PaperPrimaryPublication:
        if self.metadata_checked_at.tzinfo is None:
            raise ValueError("metadata_checked_at은 timezone을 포함해야 합니다")
        if is_metadata_url(self.landing_url):
            raise ValueError("OpenAlex/Crossref metadata URL은 대표 landing이 될 수 없습니다")
        is_preprint = self.publication_type == "preprint"
        if is_preprint != (self.review_status == "preprint"):
            raise ValueError("preprint publication_type/review_status는 함께 사용해야 합니다")
        if is_preprint != (self.landing_url_kind == "arxiv"):
            raise ValueError("preprint 대표 landing은 arxiv kind여야 합니다")
        if self.review_status == "peer_reviewed":
            if self.publication_type not in {"journal", "conference"}:
                raise ValueError("peer_reviewed는 journal/conference만 허용합니다")
            if self.review_evidence_url is None:
                raise ValueError("peer_reviewed에는 review_evidence_url이 필요합니다")
            if is_metadata_url(self.review_evidence_url):
                raise ValueError("metadata record URL은 peer-review 증거가 아닙니다")
        return self


class PaperAlternateLink(RightsFields):
    model_config = ConfigDict(extra="forbid")

    kind: PaperLinkKind
    label: str = Field(min_length=1)
    url: str

    @field_validator("label")
    @classmethod
    def label_nonblank(cls, value: str) -> str:
        return _nonblank(value)

    @field_validator("url")
    @classmethod
    def valid_url(cls, value: str) -> str:
        return _https_landing(value)


class PaperRankingBasis(BaseModel):
    citation_count: int = Field(ge=0)
    metrics_source: MetricsSource
    citation_checked_at: datetime
    venue_tier: str = Field(min_length=1)
    venue_score: float = Field(ge=0, le=100)
    influence_score: float = Field(ge=0, le=100)
    editorial_score: float = Field(ge=0, le=100)
    total_score: float = Field(ge=0, le=100)
    policy_version: str = Field(min_length=1)
    rationale: str = Field(min_length=1)

    @field_validator("venue_tier", "policy_version", "rationale")
    @classmethod
    def ranking_strings_nonblank(cls, value: str) -> str:
        return _nonblank(value)


class PaperCoreFields(BaseModel):
    id: str = Field(min_length=1, max_length=180)
    title: str = Field(min_length=1)
    title_ko: str = Field(min_length=1)
    authors: list[str] = Field(min_length=1)
    paper_published_at: date
    identifiers: PaperIdentifiers
    primary_publication: PaperPrimaryPublication
    alternate_links: list[PaperAlternateLink] = Field(default_factory=list)

    @field_validator("id", "title", "title_ko")
    @classmethod
    def nonblank_text(cls, value: str) -> str:
        return _nonblank(value)

    @field_validator("authors")
    @classmethod
    def nonblank_authors(cls, values: list[str]) -> list[str]:
        if any(not value.strip() for value in values):
            raise ValueError("빈 저자명을 허용하지 않습니다")
        return values

    @model_validator(mode="after")
    def identity_publication_links_gate(self) -> PaperCoreFields:
        if self.primary_publication.doi != self.identifiers.doi:
            raise ValueError("primary_publication.doi는 identifiers.doi와 같아야 합니다")
        urls = [link.url for link in self.alternate_links]
        if self.primary_publication.landing_url in urls or len(urls) != len(set(urls)):
            raise ValueError("대표 landing과 alternate_links URL은 중복될 수 없습니다")
        if self.primary_publication.review_status == "peer_reviewed" and self.identifiers.arxiv_id:
            expected = f"https://arxiv.org/abs/{self.identifiers.arxiv_id}"
            if not any(
                link.kind == "arxiv"
                and link.access_status == "free"
                and link.url.rstrip("/") == expected
                for link in self.alternate_links
            ):
                raise ValueError("peer-reviewed arXiv work에는 무료 arXiv alternate가 필요합니다")
        if self.primary_publication.review_status == "preprint" and not self.identifiers.arxiv_id:
            raise ValueError("preprint 대표 출판물에는 arxiv_id가 필요합니다")
        return self


class PaperTrendItem(PaperCoreFields):
    issue_key: str
    weekly_rank: Literal[1, 2, 3, 4, 5]
    weekly_rationale: str = Field(min_length=1)
    period_rank: int | None
    ranking_basis: PaperRankingBasis | None
    tldr: list[str] = Field(min_length=4, max_length=4)
    related_lesson: str | None

    @field_validator("weekly_rationale")
    @classmethod
    def rationale_nonblank(cls, value: str) -> str:
        return _nonblank(value)

    @field_validator("tldr")
    @classmethod
    def tldr_nonblank(cls, values: list[str]) -> list[str]:
        if any(not value.strip() for value in values):
            raise ValueError("빈 TLDR 문장을 허용하지 않습니다")
        return values


class PaperTrendResponse(BaseModel):
    schema_version: Literal["paper-trends.v2"] = "paper-trends.v2"
    content_status: Literal["published"] = "published"
    period: PaperPeriod
    period_key: str
    range: PaperRange
    ranking_version: int | None
    ranking_as_of: date | None
    items: list[PaperTrendItem]
    total: int
    page: int
    page_size: int
    updated_at: datetime


class PaperReviewDoc(BaseModel):
    reviewed_at: datetime | None = None
    published_at: datetime | None = None


class WeeklyPaperDoc(PaperCoreFields):
    model_config = ConfigDict(extra="forbid")

    abstract: str = ""
    weekly_rank: Literal[1, 2, 3, 4, 5]
    weekly_rationale: str = Field(min_length=1)
    tldr: list[str] = Field(min_length=4, max_length=4)
    related_lesson: str | None = None

    @field_validator("weekly_rationale")
    @classmethod
    def non_empty_rationale(cls, value: str) -> str:
        return _nonblank(value)

    @field_validator("tldr")
    @classmethod
    def non_empty_tldr(cls, values: list[str]) -> list[str]:
        if any(not value.strip() for value in values):
            raise ValueError("빈 문자열을 허용하지 않습니다")
        return values


class PaperWeeklyContentDoc(BaseModel):
    model_config = ConfigDict(extra="forbid")

    schema_version: Literal["paper-weekly.v2"]
    issue_key: str
    range: PaperRange
    status: ContentStatus
    content_version: int = Field(ge=0)
    git_sha: str | None = Field(default=None, max_length=64)
    review: PaperReviewDoc
    items: list[WeeklyPaperDoc]


class PaperPeriodRankingItemDoc(BaseModel):
    model_config = ConfigDict(extra="forbid")

    paper_id: str = Field(min_length=1, max_length=180)
    period_rank: int = Field(ge=1)
    ranking_basis: PaperRankingBasis


class PaperRankingContentDoc(BaseModel):
    model_config = ConfigDict(extra="forbid")

    schema_version: Literal["paper-ranking.v1"]
    period: Literal["month", "year"]
    period_key: str
    range: PaperRange
    ranking_version: int = Field(ge=1)
    ranking_as_of: date
    status: ContentStatus
    review: PaperReviewDoc
    items: list[PaperPeriodRankingItemDoc] = Field(min_length=1)
