"""paper source provenance, hard identifiers, publications, and links

Revision ID: 0020
Revises: 0019
"""

from collections.abc import Sequence

import sqlalchemy as sa
from alembic import op
from sqlalchemy.dialects import postgresql

revision: str = "0020"
down_revision: str | None = "0019"
branch_labels: str | Sequence[str] | None = None
depends_on: str | Sequence[str] | None = None


def _pk() -> sa.Column:
    return sa.Column(
        "id",
        postgresql.UUID(as_uuid=True),
        primary_key=True,
        server_default=sa.text("gen_random_uuid()"),
        nullable=False,
    )


def _created_at() -> sa.Column:
    return sa.Column(
        "created_at",
        sa.TIMESTAMP(timezone=True),
        server_default=sa.text("now()"),
        nullable=False,
    )


def _updated_at() -> sa.Column:
    return sa.Column(
        "updated_at",
        sa.TIMESTAMP(timezone=True),
        server_default=sa.text("now()"),
        nullable=False,
    )


def upgrade() -> None:
    # Legacy display/source columns remain writable during one-release cutover.
    op.add_column("papers", sa.Column("first_public_at", sa.Date(), nullable=True))
    op.add_column(
        "papers",
        sa.Column(
            "identity_status",
            sa.String(length=24),
            server_default=sa.text("'active'"),
            nullable=False,
        ),
    )
    op.add_column(
        "papers",
        sa.Column(
            "merged_into_id",
            postgresql.UUID(as_uuid=True),
            sa.ForeignKey("papers.id", ondelete="RESTRICT"),
            nullable=True,
        ),
    )
    op.execute("UPDATE papers SET first_public_at = published_at WHERE first_public_at IS NULL")
    op.create_check_constraint(
        "ck_papers_identity_status",
        "papers",
        "identity_status IN ('active','merged','identity_conflict')",
    )
    op.create_check_constraint(
        "ck_papers_merged_target",
        "papers",
        "((identity_status = 'merged' AND merged_into_id IS NOT NULL) OR "
        "(identity_status <> 'merged' AND merged_into_id IS NULL))",
    )
    op.create_check_constraint(
        "ck_papers_not_self_merged",
        "papers",
        "merged_into_id IS NULL OR merged_into_id <> id",
    )

    op.create_table(
        "paper_ingestion_records",
        _pk(),
        sa.Column("provider", sa.String(length=24), nullable=False),
        sa.Column("external_id", sa.String(length=255), nullable=False),
        sa.Column("source_url", sa.String(length=1000), nullable=False),
        sa.Column("source_license_code", sa.String(length=80), nullable=True),
        sa.Column(
            "candidate_state",
            sa.String(length=24),
            server_default=sa.text("'discovered'"),
            nullable=False,
        ),
        sa.Column(
            "paper_id",
            postgresql.UUID(as_uuid=True),
            sa.ForeignKey("papers.id", ondelete="SET NULL"),
            nullable=True,
        ),
        sa.Column(
            "metadata_snapshot",
            postgresql.JSONB(),
            server_default=sa.text("'{}'::jsonb"),
            nullable=False,
        ),
        sa.Column("fetched_at", sa.TIMESTAMP(timezone=True), nullable=False),
        sa.Column("identity_checked_at", sa.TIMESTAMP(timezone=True), nullable=True),
        _created_at(),
        _updated_at(),
        sa.UniqueConstraint(
            "provider",
            "external_id",
            name="uq_paper_ingestion_records_provider_external",
        ),
        sa.CheckConstraint(
            "provider IN ('arxiv','openalex','crossref','publisher','manual','other')",
            name="ck_paper_ingestion_records_provider",
        ),
        sa.CheckConstraint(
            "candidate_state IN ('discovered','matched','merged','rejected','identity_conflict')",
            name="ck_paper_ingestion_records_state",
        ),
        sa.CheckConstraint(
            "((candidate_state IN ('matched','merged')) = (paper_id IS NOT NULL))",
            name="ck_paper_ingestion_records_match",
        ),
    )
    op.create_table(
        "paper_identifiers",
        _pk(),
        sa.Column(
            "paper_id",
            postgresql.UUID(as_uuid=True),
            sa.ForeignKey("papers.id", ondelete="CASCADE"),
            nullable=False,
        ),
        sa.Column("identifier_type", sa.String(length=20), nullable=False),
        sa.Column("normalized_value", sa.String(length=500), nullable=False),
        sa.Column(
            "source_record_id",
            postgresql.UUID(as_uuid=True),
            sa.ForeignKey("paper_ingestion_records.id", ondelete="SET NULL"),
            nullable=True,
        ),
        sa.Column("resolver_url", sa.String(length=1000), nullable=True),
        sa.Column("verified_at", sa.TIMESTAMP(timezone=True), nullable=False),
        _created_at(),
        _updated_at(),
        sa.UniqueConstraint(
            "identifier_type", "normalized_value", name="uq_paper_identifiers_hard_key"
        ),
        sa.UniqueConstraint(
            "paper_id",
            "identifier_type",
            "normalized_value",
            name="uq_paper_identifiers_paper_key",
        ),
        sa.CheckConstraint(
            "identifier_type IN ('doi','openalex','arxiv','publisher')",
            name="ck_paper_identifiers_type",
        ),
    )
    op.create_table(
        "paper_publications",
        _pk(),
        sa.Column(
            "paper_id",
            postgresql.UUID(as_uuid=True),
            sa.ForeignKey("papers.id", ondelete="CASCADE"),
            nullable=False,
        ),
        sa.Column(
            "source_record_id",
            postgresql.UUID(as_uuid=True),
            sa.ForeignKey("paper_ingestion_records.id", ondelete="SET NULL"),
            nullable=True,
        ),
        sa.Column("publication_type", sa.String(length=20), nullable=False),
        sa.Column("review_status", sa.String(length=20), nullable=False),
        sa.Column("venue_name", sa.String(length=255), nullable=True),
        sa.Column("publisher_name", sa.String(length=255), nullable=True),
        sa.Column("publication_date", sa.Date(), nullable=True),
        sa.Column(
            "doi_identifier_id",
            postgresql.UUID(as_uuid=True),
            sa.ForeignKey("paper_identifiers.id", ondelete="SET NULL"),
            nullable=True,
        ),
        sa.Column("landing_url", sa.String(length=1000), nullable=False),
        sa.Column("landing_url_kind", sa.String(length=20), nullable=False),
        sa.Column(
            "access_status",
            sa.String(length=20),
            server_default=sa.text("'unknown'"),
            nullable=False,
        ),
        sa.Column("license_code", sa.String(length=80), nullable=True),
        sa.Column("license_url", sa.String(length=1000), nullable=True),
        sa.Column("license_checked_at", sa.TIMESTAMP(timezone=True), nullable=True),
        sa.Column("metadata_source", sa.String(length=24), nullable=False),
        sa.Column("metadata_checked_at", sa.TIMESTAMP(timezone=True), nullable=False),
        sa.Column("review_evidence_url", sa.String(length=1000), nullable=True),
        sa.Column(
            "is_primary", sa.Boolean(), server_default=sa.text("false"), nullable=False
        ),
        _created_at(),
        _updated_at(),
        sa.CheckConstraint(
            "publication_type IN ('journal','conference','preprint','other')",
            name="ck_paper_publications_type",
        ),
        sa.CheckConstraint(
            "review_status IN ('peer_reviewed','preprint','unknown')",
            name="ck_paper_publications_review",
        ),
        sa.CheckConstraint(
            "landing_url_kind IN ('official','doi_resolver','arxiv')",
            name="ck_paper_publications_landing_kind",
        ),
        sa.CheckConstraint(
            "access_status IN ('free','open_access','subscription','unknown')",
            name="ck_paper_publications_access",
        ),
        sa.CheckConstraint(
            "metadata_source IN ('arxiv','openalex','crossref','publisher','manual','other')",
            name="ck_paper_publications_metadata_source",
        ),
        sa.CheckConstraint(
            "((publication_type = 'preprint') = (review_status = 'preprint'))",
            name="ck_paper_publications_preprint_pair",
        ),
        sa.CheckConstraint(
            "review_status <> 'peer_reviewed' OR "
            "(publication_type IN ('journal','conference') AND review_evidence_url IS NOT NULL)",
            name="ck_paper_publications_peer_reviewed_evidence",
        ),
        sa.CheckConstraint(
            "((landing_url_kind = 'arxiv') = (publication_type = 'preprint'))",
            name="ck_paper_publications_arxiv_kind",
        ),
    )
    op.create_table(
        "paper_links",
        _pk(),
        sa.Column(
            "paper_id",
            postgresql.UUID(as_uuid=True),
            sa.ForeignKey("papers.id", ondelete="CASCADE"),
            nullable=False,
        ),
        sa.Column(
            "source_record_id",
            postgresql.UUID(as_uuid=True),
            sa.ForeignKey("paper_ingestion_records.id", ondelete="SET NULL"),
            nullable=True,
        ),
        sa.Column("link_kind", sa.String(length=20), nullable=False),
        sa.Column("label", sa.String(length=80), nullable=False),
        sa.Column("url", sa.String(length=1000), nullable=False),
        sa.Column(
            "access_status",
            sa.String(length=20),
            server_default=sa.text("'unknown'"),
            nullable=False,
        ),
        sa.Column("license_code", sa.String(length=80), nullable=True),
        sa.Column("license_url", sa.String(length=1000), nullable=True),
        sa.Column("license_checked_at", sa.TIMESTAMP(timezone=True), nullable=True),
        _created_at(),
        _updated_at(),
        sa.UniqueConstraint("paper_id", "url", name="uq_paper_links_paper_url"),
        sa.CheckConstraint(
            "link_kind IN ('arxiv','publisher','repository','openalex','crossref','other')",
            name="ck_paper_links_kind",
        ),
        sa.CheckConstraint(
            "access_status IN ('free','open_access','subscription','unknown')",
            name="ck_paper_links_access",
        ),
    )

    op.create_index(
        "idx_paper_ingestion_candidates",
        "paper_ingestion_records",
        ["candidate_state", "provider", sa.text("fetched_at DESC")],
    )
    op.create_index("idx_paper_identifiers_paper", "paper_identifiers", ["paper_id"])
    op.create_index(
        "uq_paper_publications_primary",
        "paper_publications",
        ["paper_id"],
        unique=True,
        postgresql_where=sa.text("is_primary"),
    )
    op.create_index(
        "uq_paper_publications_doi",
        "paper_publications",
        ["doi_identifier_id"],
        unique=True,
        postgresql_where=sa.text("doi_identifier_id IS NOT NULL"),
    )
    op.create_index("idx_paper_links_paper", "paper_links", ["paper_id", "link_kind"])

    # Preserve all legacy rows while projecting their known facts into v2. No DOI/venue
    # string is used to infer peer review; only arXiv provenance is classified as preprint.
    op.execute(
        """
        INSERT INTO paper_ingestion_records (
          provider, external_id, source_url, source_license_code, candidate_state,
          paper_id, metadata_snapshot, fetched_at, identity_checked_at
        )
        SELECT source_provider, external_id, canonical_url, NULLIF(license_code, 'unknown'),
               'matched', id,
               jsonb_build_object(
                 'title', title, 'authors', authors, 'venue', venue,
                 'publication_date', published_at, 'doi', doi
               ),
               COALESCE(license_checked_at, updated_at, created_at, now()),
               COALESCE(license_checked_at, updated_at, created_at, now())
          FROM papers
        ON CONFLICT (provider, external_id) DO NOTHING
        """
    )
    op.execute(
        """
        INSERT INTO paper_identifiers (
          paper_id, identifier_type, normalized_value, source_record_id, resolver_url, verified_at
        )
        SELECT p.id, 'arxiv',
               regexp_replace(lower(regexp_replace(p.external_id, '^arxiv:', '', 'i')), 'v[0-9]+$', ''),
               r.id, 'https://arxiv.org/abs/' ||
               regexp_replace(lower(regexp_replace(p.external_id, '^arxiv:', '', 'i')), 'v[0-9]+$', ''),
               COALESCE(p.license_checked_at, p.updated_at, p.created_at, now())
          FROM papers p
          JOIN paper_ingestion_records r ON r.provider = p.source_provider AND r.external_id = p.external_id
         WHERE p.source_provider = 'arxiv'
        ON CONFLICT (identifier_type, normalized_value) DO NOTHING
        """
    )
    op.execute(
        """
        INSERT INTO paper_identifiers (
          paper_id, identifier_type, normalized_value, source_record_id, resolver_url, verified_at
        )
        SELECT p.id, 'openalex', upper(regexp_replace(p.external_id, '^https?://openalex.org/', '', 'i')),
               r.id, 'https://openalex.org/' ||
               upper(regexp_replace(p.external_id, '^https?://openalex.org/', '', 'i')),
               COALESCE(p.updated_at, p.created_at, now())
          FROM papers p
          JOIN paper_ingestion_records r ON r.provider = p.source_provider AND r.external_id = p.external_id
         WHERE p.source_provider = 'openalex'
        ON CONFLICT (identifier_type, normalized_value) DO NOTHING
        """
    )
    op.execute(
        """
        INSERT INTO paper_identifiers (
          paper_id, identifier_type, normalized_value, source_record_id, resolver_url, verified_at
        )
        SELECT p.id, 'doi',
               lower(regexp_replace(regexp_replace(p.doi, '^https?://(dx\\.)?doi.org/', '', 'i'), '^doi:', '', 'i')),
               r.id,
               'https://doi.org/' || lower(regexp_replace(regexp_replace(p.doi, '^https?://(dx\\.)?doi.org/', '', 'i'), '^doi:', '', 'i')),
               COALESCE(p.updated_at, p.created_at, now())
          FROM papers p
          JOIN paper_ingestion_records r ON r.provider = p.source_provider AND r.external_id = p.external_id
         WHERE p.doi IS NOT NULL
           AND lower(regexp_replace(regexp_replace(p.doi, '^https?://(dx\\.)?doi.org/', '', 'i'), '^doi:', '', 'i'))
               NOT LIKE '10.48550/arxiv.%'
        ON CONFLICT (identifier_type, normalized_value) DO NOTHING
        """
    )
    op.execute(
        """
        INSERT INTO paper_publications (
          paper_id, source_record_id, publication_type, review_status, venue_name,
          publication_date, doi_identifier_id, landing_url, landing_url_kind,
          access_status, license_code, license_url, license_checked_at,
          metadata_source, metadata_checked_at, review_evidence_url, is_primary
        )
        SELECT p.id, r.id,
               CASE WHEN p.source_provider = 'arxiv' THEN 'preprint' ELSE 'other' END,
               CASE WHEN p.source_provider = 'arxiv' THEN 'preprint' ELSE 'unknown' END,
               p.venue, p.published_at, i.id, p.canonical_url,
               CASE WHEN p.source_provider = 'arxiv' THEN 'arxiv' ELSE 'official' END,
               CASE WHEN p.source_provider = 'arxiv' THEN 'free' ELSE 'unknown' END,
               NULLIF(p.license_code, 'unknown'), p.license_url, p.license_checked_at,
               p.source_provider, COALESCE(p.license_checked_at, p.updated_at, p.created_at, now()),
               NULL, true
          FROM papers p
          JOIN paper_ingestion_records r ON r.provider = p.source_provider AND r.external_id = p.external_id
          LEFT JOIN paper_identifiers i ON i.paper_id = p.id AND i.identifier_type = 'doi'
        """
    )


def downgrade() -> None:
    op.drop_index("idx_paper_links_paper", table_name="paper_links")
    op.drop_index("uq_paper_publications_doi", table_name="paper_publications")
    op.drop_index("uq_paper_publications_primary", table_name="paper_publications")
    op.drop_index("idx_paper_identifiers_paper", table_name="paper_identifiers")
    op.drop_index("idx_paper_ingestion_candidates", table_name="paper_ingestion_records")
    op.drop_table("paper_links")
    op.drop_table("paper_publications")
    op.drop_table("paper_identifiers")
    op.drop_table("paper_ingestion_records")
    op.drop_constraint("ck_papers_not_self_merged", "papers", type_="check")
    op.drop_constraint("ck_papers_merged_target", "papers", type_="check")
    op.drop_constraint("ck_papers_identity_status", "papers", type_="check")
    op.drop_column("papers", "merged_into_id")
    op.drop_column("papers", "identity_status")
    op.drop_column("papers", "first_public_at")
