"""F-LEARN-001 검증: 콘텐츠 직렬화 스냅샷(원본 픽스처 동형) + 발행 상태 가드 + news."""

import pytest

from scripts.seed import deep_diff, public_news_doc
from tests.app_fixtures import client, db_session, login_tokens, make_user, test_db  # noqa: F401
from tests.content_fixtures import fixtures, seeded  # noqa: F401

pytestmark = pytest.mark.integration

# 2026-08-05 발행 전환 — 스냅샷 기준을 발행된 ml 레슨으로 옮겼다(데모 cv는 폐기).
LESSON = "ml.linear-regression"
# 미발행 스텁(콘텐츠 디렉토리 없음) — concept/applied 404 검증에 쓴다.
# 이전 상수 ml.python-numpy-foundations는 커리큘럼에서 사라진 이름이었다.
UNPUBLISHED = "nlp.text-preprocessing-tokenization"  # 픽스처 status=draft
# applied.json을 가진 유일한 레슨. 제품에서는 폐기(draft)됐지만 applied 직렬화
# 왕복을 검증할 픽스처가 여기뿐이라, 열람 권한이 있는 instructor로 읽어 확인한다.
APPLIED_LESSON = "cv.image-classifier-cnn"


def _bundle(fixtures):
    return next(
        b for b in fixtures["content_lessons"] if b["lesson"]["lesson_id"] == LESSON
    )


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
    assert deep_diff(res.json(), _bundle(seeded)["lesson"]) == []


async def test_concept_matches_fixture(client, seeded):
    res = await client.get(f"/lessons/{LESSON}/concept")
    assert res.status_code == 200
    assert deep_diff(res.json(), _bundle(seeded)["concept"]) == []


async def test_notebook_matches_fixture(client, seeded):
    res = await client.get(f"/lessons/{LESSON}/notebook")
    assert res.status_code == 200
    # cell_variants 재조립 — 원본에 없던 optional 키(distractors/hints) 생략 포함 완전 동형
    assert deep_diff(res.json(), _bundle(seeded)["notebook"]) == []


async def test_applied_matches_fixture(client, seeded):
    headers = await _auth(client, "instructor@ssenbai.dev")
    bundle = next(
        b for b in seeded["content_lessons"]
        if b["lesson"]["lesson_id"] == APPLIED_LESSON
    )
    res = await client.get(f"/lessons/{APPLIED_LESSON}/applied", headers=headers)
    assert res.status_code == 200
    assert deep_diff(res.json(), bundle["applied"]) == []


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
    assert res.json() == public_news_doc(seeded["news"])
