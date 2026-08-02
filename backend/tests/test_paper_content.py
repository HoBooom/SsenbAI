"""Paper content-as-code 게이트와 OpenAlex 수집기 단위 검증."""

import json
from datetime import date

import httpx
import pytest

from app.domains.papers.content import PaperContentError
from app.domains.papers.schemas import PaperIdentifiers
from app.domains.papers.service import validate_query
from app.shared.errors import ApiError
from scripts.papers_openalex import (
    build_candidate_filter,
    collect_candidates,
    dedupe_candidates,
    enrich_content,
    normalize_commercial_license,
    normalize_crossref_work,
    normalize_work,
    openalex_search_query,
    peer_reviewed_promotion,
)
from tests.paper_factories import month_ranking_doc, weekly_doc, write_catalog


def test_valid_catalog_allows_historical_ranking_as_of(tmp_path):
    catalog = write_catalog(tmp_path, ranking=month_ranking_doc())
    assert len(catalog.weekly) == 1
    assert catalog.rankings[0].ranking_as_of == date(2027, 8, 2)


def test_versioned_ranking_paths_preserve_all_versions(tmp_path):
    v1 = month_ranking_doc(ranking_version=1)
    v2 = month_ranking_doc(status="in_review", ranking_version=2)
    catalog = write_catalog(tmp_path, ranking=[v1, v2])
    assert [doc.ranking_version for doc in catalog.rankings] == [1, 2]
    assert (
        tmp_path / "papers" / "rankings" / "month" / "2027-01.v1.json"
    ).is_file()
    assert (
        tmp_path / "papers" / "rankings" / "month" / "2027-01.v2.json"
    ).is_file()


def test_archived_ranking_with_replaced_papers_is_not_active(tmp_path):
    archived = month_ranking_doc(ranking_version=1)
    for rank, entry in enumerate(archived["items"], start=1):
        entry["paper_id"] = f"arxiv:legacy.{rank}"
    latest = month_ranking_doc(status="in_review", ranking_version=2)

    catalog = write_catalog(tmp_path, ranking=[archived, latest])

    assert [doc.ranking_version for doc in catalog.rankings] == [2]
    assert (
        tmp_path / "papers" / "rankings" / "month" / "2027-01.v1.json"
    ).is_file()


def test_ranking_lifecycle_accepts_same_or_later_weekly_stage(tmp_path):
    catalog = write_catalog(
        tmp_path,
        weekly=weekly_doc(status="in_review"),
        ranking=month_ranking_doc(status="in_review"),
    )
    assert catalog.rankings[0].status == "in_review"

    with pytest.raises(PaperContentError, match="lifecycle"):
        write_catalog(
            tmp_path / "published",
            weekly=weekly_doc(status="in_review"),
            ranking=month_ranking_doc(status="published"),
        )


@pytest.mark.parametrize(
    ("mutate", "message"),
    [
        (lambda doc: doc["items"].pop(), "정확히 5편"),
        (lambda doc: doc["items"][1].update(id=doc["items"][0]["id"]), "중복"),
        (lambda doc: doc["items"][0].update(tldr=["하나", "둘"]), "스키마 검증 실패"),
        (lambda doc: doc["items"][0].update(title_ko="   "), "스키마 검증 실패"),
        (
            lambda doc: doc["items"][0]["primary_publication"].update(
                landing_url="http://arxiv.org/abs/2701.00001"
            ),
            "HTTPS",
        ),
        (
            lambda doc: doc["items"][0].update(paper_published_at="2025-12-31"),
            "공개 하한",
        ),
        (
            lambda doc: doc["items"][0]["identifiers"].update(arxiv_id=None),
            "스키마 검증 실패",
        ),
        (
            lambda doc: doc["items"][0]["primary_publication"].update(license_code="   "),
            "스키마 검증 실패",
        ),
        (
            lambda doc: doc["items"][0]["primary_publication"].update(
                license_url="http://example.com/license"
            ),
            "스키마 검증 실패",
        ),
        (
            lambda doc: doc["items"][0].update(weekly_rationale="   "),
            "스키마 검증 실패",
        ),
    ],
)
def test_weekly_quality_gates(tmp_path, mutate, message):
    doc = weekly_doc()
    mutate(doc)
    with pytest.raises(PaperContentError, match=message):
        write_catalog(tmp_path, weekly=doc)


def test_ranking_policy_and_tie_break_gate(tmp_path):
    ranking = month_ranking_doc()
    ranking["items"][0]["ranking_basis"]["policy_version"] = "paper-rank.v0"
    with pytest.raises(PaperContentError, match="policy_version"):
        write_catalog(tmp_path, ranking=ranking)

    other_root = tmp_path / "tie"
    ranking = month_ranking_doc()
    # 1·2위 총점/인용수를 동점으로 만들면 paper_id ASC상 00001이 먼저여야 한다.
    ranking["items"][1]["ranking_basis"].update(
        total_score=ranking["items"][0]["ranking_basis"]["total_score"],
        citation_count=ranking["items"][0]["ranking_basis"]["citation_count"],
    )
    ranking["items"][0]["period_rank"] = 2
    ranking["items"][1]["period_rank"] = 1
    with pytest.raises(PaperContentError, match="동점 규칙"):
        write_catalog(other_root, ranking=ranking)

    rationale_root = tmp_path / "rationale"
    ranking = month_ranking_doc()
    ranking["items"][0]["ranking_basis"]["rationale"] = "   "
    with pytest.raises(PaperContentError, match="스키마 검증 실패"):
        write_catalog(rationale_root, ranking=ranking)


def test_query_contract_errors_and_defaults():
    query = validate_query(
        period="week",
        year=None,
        month=None,
        week=None,
        ranking_version=None,
        page=1,
        page_size=None,
    )
    assert query.page_size == 5

    with pytest.raises(ApiError) as invalid_period:
        validate_query(
            period="month",
            year=2027,
            month=None,
            week=None,
            ranking_version=None,
            page=1,
            page_size=20,
        )
    assert invalid_period.value.detail["code"] == "INVALID_PAPER_PERIOD"

    with pytest.raises(ApiError) as invalid_page:
        validate_query(
            period="year",
            year=2027,
            month=None,
            week=None,
            ranking_version=None,
            page=0,
            page_size=20,
        )
    assert invalid_page.value.detail["code"] == "INVALID_PAGINATION"


async def test_openalex_filter_and_normalization_without_network():
    responses = [
        {
            "results": [
                {
                    "id": "https://openalex.org/W1",
                    "display_name": "Example",
                    "publication_date": "2026-01-02",
                    "doi": None,
                    "cited_by_count": 7,
                    "ids": {"openalex": "https://openalex.org/W1"},
                    "authorships": [{"author": {"display_name": "A. Author"}}],
                    "locations": [
                        {"landing_page_url": "https://arxiv.org/abs/2601.01234", "pdf_url": None}
                    ],
                    "primary_location": {
                        "landing_page_url": "https://arxiv.org/abs/2601.01234",
                        "license": "cc-by",
                        "source": {"display_name": "arXiv"},
                    },
                    "primary_topic": {"subfield": {"id": "https://openalex.org/subfields/1702"}},
                }
            ],
            "meta": {"next_cursor": None},
        }
    ]

    def handler(request: httpx.Request) -> httpx.Response:
        assert "primary_location.source.id%3AS4306400194" not in str(request.url)
        return httpx.Response(200, json=responses.pop(0))

    doc = await collect_candidates(
        date(2026, 1, 1),
        date(2026, 1, 4),
        transport=httpx.MockTransport(handler),
    )
    assert "primary_topic.subfield.id:1702|1707" in build_candidate_filter(
        date(2026, 1, 1), date(2026, 1, 4)
    )
    assert doc["source_license"] == "CC0"
    assert doc["items"][0]["paper_id"] == "arxiv:2601.01234"
    assert doc["items"][0]["citation_count"] == 7


async def test_openalex_non_arxiv_candidate_and_optional_arxiv_filter():
    payload = {
        "results": [
            {
                "id": "https://openalex.org/W99",
                "display_name": "Proceedings Example",
                "publication_date": "2026-01-02",
                "type_crossref": "proceedings-article",
                "doi": "https://doi.org/10.1000/example",
                "authorships": [{"author": {"display_name": "A. Author"}}],
                "locations": [],
                "primary_location": {
                    "landing_page_url": "https://publisher.example/paper",
                    "source": {"display_name": "ExampleConf", "type": "conference"},
                },
                "primary_topic": {"subfield": {"id": "1707"}},
            }
        ],
        "meta": {"next_cursor": None},
    }

    def handler(request: httpx.Request) -> httpx.Response:
        assert "primary_location.source.id%3AS4306400194" in str(request.url)
        return httpx.Response(200, json=payload)

    doc = await collect_candidates(
        date(2026, 1, 1),
        date(2026, 1, 4),
        arxiv_only=True,
        transport=httpx.MockTransport(handler),
    )
    item = doc["items"][0]
    assert item["publication_type"] == "conference"
    assert item["review_status"] == "unknown"
    assert item["identifiers"]["doi"] == "10.1000/example"


def test_arxiv_resolver_doi_is_rejected():
    with pytest.raises(ValueError, match="arXiv resolver DOI"):
        PaperIdentifiers(doi="https://doi.org/10.48550/arXiv.2601.01234")


def test_crossref_does_not_copy_abstract_or_infer_peer_review():
    item = normalize_crossref_work(
        {
            "DOI": "10.1000/example",
            "type": "journal-article",
            "title": ["Example"],
            "author": [{"given": "A.", "family": "Author"}],
            "abstract": "must not be copied",
            "link": [{"URL": "https://publisher.example/paper.pdf"}],
        }
    )
    assert "abstract" not in item and "link" not in item
    assert item["publication_type"] == "journal"
    assert item["review_status"] == "unknown"


@pytest.mark.parametrize(
    ("code", "url", "expected"),
    [
        ("cc-by", None, "cc-by"),
        ("cc-by-sa-4.0", None, "cc-by-sa"),
        (None, "https://creativecommons.org/publicdomain/zero/1.0/", "cc0"),
        (None, "https://creativecommons.org/licenses/by-nc/4.0/", None),
        ("cc-by-nc-nd", None, None),
        ("unknown", None, None),
    ],
)
def test_commercial_license_gate_is_explicit_and_rejects_nc_nd(code, url, expected):
    normalized, _ = normalize_commercial_license(code, url)
    assert normalized == expected


def test_openalex_uses_licensed_secondary_location():
    item = normalize_work(
        {
            "id": "https://openalex.org/W123",
            "doi": "https://doi.org/10.1000/licensed",
            "display_name": "Licensed work",
            "publication_date": "2026-01-07",
            "type": "article",
            "type_crossref": "journal-article",
            "primary_location": {
                "landing_page_url": "https://publisher.example/article",
                "license": None,
                "source": {"display_name": "Example Journal", "type": "journal"},
            },
            "locations": [
                {
                    "landing_page_url": "https://repository.example/article",
                    "license": "cc-by",
                }
            ],
        }
    )
    assert item["license_code"] == "cc-by"
    assert item["licensed_source_url"] == "https://repository.example/article"


def test_openalex_prefers_publisher_doi_classification_over_arxiv_primary():
    item = normalize_work(
        {
            "id": "https://openalex.org/W456",
            "doi": "https://doi.org/10.1000/conference",
            "display_name": "Published conference work",
            "publication_date": "2026-07-15",
            "type": "preprint",
            "type_crossref": "proceedings-article",
            "primary_location": {
                "landing_page_url": "https://arxiv.org/abs/2607.00001",
                "license": "cc-by",
                "source": {
                    "id": "https://openalex.org/S4306400194",
                    "display_name": "arXiv",
                    "type": "repository",
                },
            },
            "locations": [],
        }
    )
    assert item["publication_type"] == "conference"
    assert item["review_status"] == "unknown"


def test_crossref_keeps_only_compatible_license_evidence():
    item = normalize_crossref_work(
        {
            "DOI": "10.1000/licensed",
            "type": "journal-article",
            "title": ["Licensed work"],
            "license": [
                {"URL": "https://creativecommons.org/licenses/by-nc/4.0/"},
                {"URL": "https://creativecommons.org/licenses/by/4.0/"},
            ],
            "link": [{"URL": "https://publisher.example/article.pdf"}],
        }
    )
    assert item["license_code"] == "cc-by"
    assert item["license_url"].endswith("/by/4.0/")
    assert item["licensed_source_url"] == "https://publisher.example/article.pdf"


def test_hard_key_dedupe_and_peer_reviewed_promotion():
    candidates = [
        {
            "provider": "openalex",
            "paper_id": "openalex:W1",
            "identifiers": {"doi": "10.1000/example", "openalex_id": "W1", "arxiv_id": None},
        },
        {
            "provider": "crossref",
            "paper_id": "doi:10.1000/example",
            "identifiers": {"doi": "10.1000/example", "openalex_id": None, "arxiv_id": None},
        },
    ]
    assert len(dedupe_candidates(candidates)) == 1

    content = weekly_doc()["items"][0]
    promotion = peer_reviewed_promotion(
        content,
        {
            "DOI": "10.1000/example",
            "type": "proceedings-article",
            "title": [content["title"]],
            "author": [{"given": "Author", "family": "1"}],
            "container-title": ["ExampleConf"],
            "publisher": "Example Society",
        },
        official_landing_url="https://publisher.example/conference/paper",
        checked_at="2027-01-12T00:00:00+00:00",
    )
    assert promotion is not None
    assert promotion["primary_publication"]["review_status"] == "peer_reviewed"
    assert promotion["primary_publication"]["review_evidence_url"].startswith("https://")
    assert promotion["alternate_links"][0]["kind"] == "arxiv"


async def test_enrichment_records_openalex_400_and_continues_batch(tmp_path):
    weekly = weekly_doc()
    weekly["items"][0]["title"] = "Is Grokking Worthwhile?"
    write_catalog(tmp_path, weekly=weekly)
    searches: list[str] = []

    def handler(request: httpx.Request) -> httpx.Response:
        assert request.url.path == "/works"
        query = request.url.params["search.exact"].strip('"')
        searches.append(query)
        if len(searches) == 1:
            return httpx.Response(400, json={"error": "wildcard query rejected"})
        return httpx.Response(200, json={"results": [], "meta": {"next_cursor": None}})

    report = await enrich_content(
        tmp_path,
        limit=2,
        batch_size=1,
        transport=httpx.MockTransport(handler),
    )

    assert openalex_search_query("Is Grokking Worthwhile?") == "is grokking worthwhile"
    assert searches == ["is grokking worthwhile", "paper 2"]
    assert report["checked"] == 2
    assert report["proposals"] == 0
    assert report["errors"] == 1
    assert report["items"] == [
        {
            "paper_id": "arxiv:2701.00001",
            "status": "source_error",
            "errors": [
                {
                    "provider": "openalex",
                        "stage": "title_search_batch",
                    "error_type": "HTTPStatusError",
                    "http_status": 400,
                    "retryable": False,
                    "message": report["items"][0]["errors"][0]["message"],
                }
            ],
            "query": '"is grokking worthwhile"',
        }
    ]


async def test_enrichment_retries_transient_error_then_continues(tmp_path):
    write_catalog(tmp_path, weekly=weekly_doc())
    calls = 0

    def handler(_request: httpx.Request) -> httpx.Response:
        nonlocal calls
        calls += 1
        if calls <= 2:
            return httpx.Response(503, json={"error": "temporarily unavailable"})
        return httpx.Response(200, json={"results": [], "meta": {"next_cursor": None}})

    report = await enrich_content(
        tmp_path,
        limit=2,
        batch_size=1,
        transport=httpx.MockTransport(handler),
    )

    assert calls == 3
    assert report["checked"] == 2
    assert report["errors"] == 1
    assert report["items"][0]["errors"][0]["http_status"] == 503
    assert report["items"][0]["errors"][0]["retryable"] is True


async def test_enrichment_batches_exact_search_and_passes_api_key(tmp_path):
    weekly = weekly_doc()
    weekly["items"][0]["title"] = "Is Grokking Worthwhile?"
    write_catalog(tmp_path, weekly=weekly)
    requests: list[httpx.Request] = []

    def handler(request: httpx.Request) -> httpx.Response:
        requests.append(request)
        return httpx.Response(200, json={"results": [], "meta": {"next_cursor": None}})

    report = await enrich_content(
        tmp_path,
        api_key="test-openalex-key",
        limit=5,
        transport=httpx.MockTransport(handler),
    )

    assert len(requests) == 2
    first, second = (request.url.params for request in requests)
    assert first["api_key"] == second["api_key"] == "test-openalex-key"
    assert first["per-page"] == second["per-page"] == "100"
    assert first["search.exact"] == (
        '"is grokking worthwhile" OR "paper 2" OR "paper 3"'
    )
    assert second["search.exact"] == '"paper 4" OR "paper 5"'
    assert "?" not in first["search.exact"]
    assert report["checked"] == 5
    assert report["openalex_search_batches"] == 2
    assert report["openalex_auth"] == "api_key"
    assert report["warnings"] == []


async def test_enrichment_only_missing_openalex_skips_linked_items(tmp_path):
    weekly = weekly_doc()
    weekly["items"][0]["identifiers"]["openalex_id"] = "W101"
    weekly["items"][1]["identifiers"]["openalex_id"] = "W102"
    write_catalog(tmp_path, weekly=weekly)
    queries: list[str] = []

    def handler(request: httpx.Request) -> httpx.Response:
        queries.append(request.url.params["search.exact"])
        return httpx.Response(200, json={"results": [], "meta": {"next_cursor": None}})

    report = await enrich_content(
        tmp_path,
        only_missing_openalex=True,
        transport=httpx.MockTransport(handler),
    )

    assert queries == ['"paper 3" OR "paper 4" OR "paper 5"']
    assert report["checked"] == 3
    assert report["skipped"] == 2
    assert report["openalex_search_batches"] == 1

    with pytest.raises(ValueError, match="batch_size는 1..3"):
        await enrich_content(tmp_path, batch_size=4)


async def test_enrichment_applies_openalex_id_for_hard_arxiv_match_only(tmp_path):
    weekly = weekly_doc()
    content_item = weekly["items"][0]
    write_catalog(tmp_path, weekly=weekly)

    def handler(_request: httpx.Request) -> httpx.Response:
        arxiv_id = content_item["identifiers"]["arxiv_id"]
        return httpx.Response(
            200,
            json={
                "results": [
                    {
                        "id": "https://openalex.org/W777",
                        "display_name": content_item["title"],
                        "publication_date": content_item["paper_published_at"],
                        "doi": None,
                        "authorships": [
                            {"author": {"display_name": content_item["authors"][0]}}
                        ],
                        "locations": [
                            {
                                "landing_page_url": f"https://arxiv.org/abs/{arxiv_id}",
                                "pdf_url": None,
                            }
                        ],
                        "primary_location": {
                            "landing_page_url": f"https://arxiv.org/abs/{arxiv_id}",
                            "source": {
                                "id": "https://openalex.org/S4306400194",
                                "display_name": "arXiv",
                            },
                        },
                    }
                ]
            },
        )

    report = await enrich_content(
        tmp_path,
        apply=True,
        limit=1,
        transport=httpx.MockTransport(handler),
    )
    saved = json.loads(
        (tmp_path / "papers" / "2027" / "2027-W01.json").read_text(encoding="utf-8")
    )["items"][0]

    assert report["linked_openalex"] == 1
    assert report["applied"] == 0  # review promotion count; metadata link is separate
    assert report["items"][0]["match"] == "hard_arxiv_id"
    assert report["items"][0]["openalex_link"] == "applied"
    assert saved["identifiers"]["openalex_id"] == "W777"
    assert saved["primary_publication"]["review_status"] == "preprint"


async def test_peer_reviewed_promotion_keeps_hard_matched_openalex_id(tmp_path):
    weekly = weekly_doc()
    content_item = weekly["items"][0]
    arxiv_id = content_item["identifiers"]["arxiv_id"]
    write_catalog(tmp_path, weekly=weekly)

    def handler(request: httpx.Request) -> httpx.Response:
        if request.url.host == "api.openalex.org":
            return httpx.Response(
                200,
                json={
                    "results": [
                        {
                            "id": "https://openalex.org/W999",
                            "display_name": content_item["title"],
                            "publication_date": content_item["paper_published_at"],
                            "doi": "https://doi.org/10.1000/reviewed",
                            "authorships": [
                                {"author": {"display_name": content_item["authors"][0]}}
                            ],
                            "locations": [
                                {
                                    "landing_page_url": f"https://arxiv.org/abs/{arxiv_id}",
                                    "pdf_url": None,
                                }
                            ],
                            "primary_location": {
                                "landing_page_url": f"https://arxiv.org/abs/{arxiv_id}",
                                "source": {
                                    "id": "https://openalex.org/S4306400194",
                                    "display_name": "arXiv",
                                },
                            },
                        }
                    ]
                },
            )
        if request.url.host == "api.crossref.org":
            return httpx.Response(
                200,
                json={
                    "message": {
                        "DOI": "10.1000/reviewed",
                        "type": "journal-article",
                        "title": [content_item["title"]],
                        "author": [{"given": "Author", "family": "1"}],
                        "container-title": ["Example Journal"],
                        "publisher": "Example Publisher",
                    }
                },
            )
        if request.url.host == "doi.org":
            return httpx.Response(
                302, headers={"location": "https://publisher.example/reviewed"}
            )
        return httpx.Response(200)

    report = await enrich_content(
        tmp_path,
        apply=True,
        limit=1,
        transport=httpx.MockTransport(handler),
    )
    saved = json.loads(
        (tmp_path / "papers" / "2027" / "2027-W01.json").read_text(encoding="utf-8")
    )["items"][0]

    assert report["linked_openalex"] == 1
    assert report["verified_peer_reviewed"] == 1
    assert report["applied"] == 1
    assert saved["identifiers"]["openalex_id"] == "W999"
    assert saved["identifiers"]["doi"] == "10.1000/reviewed"
    assert saved["primary_publication"]["review_status"] == "peer_reviewed"


async def test_enrichment_keeps_title_author_match_proposal_only(tmp_path):
    weekly = weekly_doc()
    content_item = weekly["items"][0]
    write_catalog(tmp_path, weekly=weekly)

    def handler(_request: httpx.Request) -> httpx.Response:
        return httpx.Response(
            200,
            json={
                "results": [
                    {
                        "id": "https://openalex.org/W888",
                        "display_name": content_item["title"],
                        "publication_date": content_item["paper_published_at"],
                        "doi": "https://doi.org/10.1000/title-only",
                        "authorships": [
                            {"author": {"display_name": content_item["authors"][0]}}
                        ],
                        "locations": [],
                        "primary_location": {
                            "landing_page_url": "https://publisher.example/paper",
                            "source": {"display_name": "Example Journal", "type": "journal"},
                        },
                    }
                ]
            },
        )

    report = await enrich_content(
        tmp_path,
        apply=True,
        limit=1,
        transport=httpx.MockTransport(handler),
    )
    saved = json.loads(
        (tmp_path / "papers" / "2027" / "2027-W01.json").read_text(encoding="utf-8")
    )["items"][0]

    assert report["linked_openalex"] == 0
    assert report["applied"] == 0
    assert report["items"][0]["match"] == "title_author"
    assert report["items"][0]["status"] == "proposal_only"
    assert saved["identifiers"]["openalex_id"] is None
    assert saved["primary_publication"]["review_status"] == "preprint"
