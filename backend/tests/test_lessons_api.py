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
    """직렬화 왕복은 로그인 뷰로 본다 — 비로그인은 2절부터 본문이 지워진다(열람 게이트)."""
    headers = await _auth(client, "instructor@ssenbai.dev")
    res = await client.get(f"/lessons/{LESSON}/concept", headers=headers)
    assert res.status_code == 200
    assert deep_diff(res.json(), _bundle(seeded)["concept"]) == []


async def test_concept_locked_for_anonymous(client, seeded):
    """비로그인 열람 게이트(2026-08-05) — 각 장 1절만 본문이 내려간다."""
    res = await client.get(f"/lessons/{LESSON}/concept")
    assert res.status_code == 200
    doc = res.json()
    assert doc["locked"] is True
    sections = doc["sections"]
    assert sections[0].get("locked") is not True and sections[0]["body"]
    for sec in sections[1:]:
        assert sec["locked"] is True
        assert sec["body"] == {}
        assert sec["title"]  # 제목은 남는다 — 무엇을 배우는지 보여야 가입 이유가 생긴다
    assert len(doc["locked_section_ids"]) == len(sections) - 1


async def test_quiz_locked_for_anonymous(client, seeded):
    """문항도 같은 기준으로 잠긴다 — 본문만 막으면 정답 코드가 문항으로 새어 나간다."""
    anon = (await client.get(f"/lessons/{LESSON}/quiz")).json()
    headers = await _auth(client, "learner@ssenbai.dev")
    full = (await client.get(f"/lessons/{LESSON}/quiz", headers=headers)).json()

    assert len(full["sections"]) > 1, "잠금 검증에는 절이 둘 이상인 레슨이 필요하다"
    assert anon["locked"] is True
    assert full.get("locked") is not True
    concept = (await client.get(f"/lessons/{LESSON}/concept", headers=headers)).json()
    free_id = concept["sections"][0]["id"]
    assert list(anon["sections"]) == [free_id]


async def test_block_placement_items_carry_their_payload(client, seeded):
    """블록 배치 문항은 코드·슬롯·팔레트를 함께 내려야 한다.

    2026-08-06까지 `/lessons/{id}/quiz`가 이 필드를 통째로 빼먹었다. 화면에는 지문만
    뜨고 답할 수단이 없어 "다음"이 영영 비활성이었다 — 그 절의 점검 문제를 **끝낼 수가
    없었다**. 발행 문항 861개 중 196개(전 ml 챕터)가 이 형식이다.
    """
    headers = await _auth(client, "learner@ssenbai.dev")
    quiz = (await client.get("/lessons/ml.data-contract-eda/quiz", headers=headers)).json()

    blocks = [
        item
        for items in quiz["sections"].values()
        for item in items
        if item["answer_format"] == "block_placement"
    ]
    assert blocks, "이 레슨에는 블록 배치 문항이 있어야 한다(회귀 기준점)"
    for item in blocks:
        bp = item["block_placement"]
        assert bp, f"{item['item_key']}: block_placement 누락"
        assert bp["full_solution"] and bp["slots"] and bp["block_split"]["blocks"]

    # 선택지 문항에는 붙지 않는다 — 불필요한 필드를 흘리지 않는다.
    choices = [
        item
        for items in quiz["sections"].values()
        for item in items
        if item["answer_format"] != "block_placement"
    ]
    assert all(item["block_placement"] is None for item in choices)


async def test_notebook_matches_fixture(client, seeded):
    # 편집 권한자는 잠금 토큰(updated_at)을 더 받으므로 일반 학습자로 본다.
    headers = await _auth(client, "learner@ssenbai.dev")
    res = await client.get(f"/lessons/{LESSON}/notebook", headers=headers)
    assert res.status_code == 200
    # cell_variants 재조립 — 원본에 없던 optional 키(distractors/hints) 생략 포함 완전 동형
    assert deep_diff(res.json(), _bundle(seeded)["notebook"]) == []


async def test_notebook_locked_for_anonymous(client, seeded):
    """개념만 지우고 실습을 두면 잠긴 절의 코드·정답이 노트북으로 새어 나간다."""
    full = _bundle(seeded)["notebook"]
    res = await client.get(f"/lessons/{LESSON}/notebook")
    assert res.status_code == 200
    doc = res.json()
    assert doc["locked"] is True
    assert 0 < len(doc["cells"]) < len(full["cells"])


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
