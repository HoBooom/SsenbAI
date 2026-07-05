"""F-LEARN-001 검증: 콘텐츠 직렬화 스냅샷(원본 픽스처 동형) + 발행 상태 가드 + news."""

import re

import pytest

from scripts.seed import deep_diff
from tests.app_fixtures import client, db_session, login_tokens, make_user, test_db  # noqa: F401
from tests.content_fixtures import fixtures, seeded  # noqa: F401

pytestmark = pytest.mark.integration

LESSON = "cv.image-classifier-cnn"
UNPUBLISHED = "ml.python-numpy-foundations"  # 픽스처 status=draft


async def _auth(client, email, password="ssenbai-dev"):
    tokens = await login_tokens(client, email, password)
    return {"Authorization": f"Bearer {tokens['access_token']}"}


# ---------- 직렬화 스냅샷 (원본 픽스처와 deep-equal) ----------

async def test_curriculum_matches_fixture(client, seeded):
    res = await client.get("/curriculum")
    assert res.status_code == 200
    # status 치환 없음 — 픽스처(curriculum.json ↔ lesson.json metadata)가 이미 동기 상태
    assert deep_diff(res.json(), seeded["curriculum"]) == []


async def test_lesson_doc_matches_fixture(client, seeded):
    res = await client.get(f"/lessons/{LESSON}")
    assert res.status_code == 200
    assert deep_diff(res.json(), seeded["lesson"]) == []


async def test_concept_matches_fixture(client, seeded):
    res = await client.get(f"/lessons/{LESSON}/concept")
    assert res.status_code == 200
    assert deep_diff(res.json(), seeded["concept"]) == []


async def test_notebook_matches_fixture(client, seeded):
    res = await client.get(f"/lessons/{LESSON}/notebook")
    assert res.status_code == 200
    # cell_variants 재조립 — 원본에 없던 optional 키(distractors/hints) 생략 포함 완전 동형
    assert deep_diff(res.json(), seeded["notebook"]) == []


async def test_applied_matches_fixture(client, seeded):
    res = await client.get(f"/lessons/{LESSON}/applied")
    assert res.status_code == 200
    assert deep_diff(res.json(), seeded["applied"]) == []


# ---------- 발행 상태 가드 (api-spec §2) ----------

async def test_unpublished_404_for_anonymous(client, seeded):
    res = await client.get(f"/lessons/{UNPUBLISHED}")
    assert res.status_code == 404
    assert res.json()["error"]["code"] == "LESSON_NOT_FOUND"


async def test_unpublished_404_for_learner(client, seeded):
    headers = await _auth(client, "learner@ssenbai.dev")
    res = await client.get(f"/lessons/{UNPUBLISHED}", headers=headers)
    assert res.status_code == 404
    assert res.json()["error"]["code"] == "LESSON_NOT_FOUND"


async def test_unpublished_200_for_instructor(client, seeded):
    headers = await _auth(client, "instructor@ssenbai.dev")
    res = await client.get(f"/lessons/{UNPUBLISHED}", headers=headers)
    assert res.status_code == 200
    assert res.json()["metadata"]["status"] == "draft"


async def test_unknown_lesson_404(client, seeded):
    res = await client.get("/lessons/cv.does-not-exist")
    assert res.status_code == 404
    assert res.json()["error"]["code"] == "LESSON_NOT_FOUND"


async def test_applied_not_found_on_stub_lesson(client, seeded):
    headers = await _auth(client, "instructor@ssenbai.dev")
    res = await client.get(f"/lessons/{UNPUBLISHED}/applied", headers=headers)
    assert res.status_code == 404
    assert res.json()["error"]["code"] == "APPLIED_NOT_FOUND"


async def test_concept_not_found_on_stub_lesson(client, seeded):
    headers = await _auth(client, "instructor@ssenbai.dev")
    res = await client.get(f"/lessons/{UNPUBLISHED}/concept", headers=headers)
    assert res.status_code == 404
    assert res.json()["error"]["code"] == "CONCEPT_NOT_FOUND"


# ---------- news ----------

async def test_news_items(client, seeded):
    res = await client.get("/news")
    assert res.status_code == 200
    doc = res.json()
    assert doc["schema_version"] == "news.v1"
    # 픽스처와 같은 순서(date desc), date는 ISO "YYYY-MM-DD"로 정규화
    assert [i["id"] for i in doc["items"]] == [i["id"] for i in seeded["news"]["items"]]
    for item in doc["items"]:
        assert re.fullmatch(r"\d{4}-\d{2}-\d{2}", item["date"])
        assert "related_lesson" in item  # null이어도 키 유지 (types.ts 계약)
