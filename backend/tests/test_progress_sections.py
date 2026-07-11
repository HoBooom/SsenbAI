"""F-LEARN-001 검증: 섹션 단위 진도(api-spec §4, 2026-07-05) — upsert·강등 방지·개념 전용 완료."""

import pytest

from tests.app_fixtures import client, db_session, login_tokens, make_user, test_db  # noqa: F401
from tests.content_fixtures import fixtures, seeded  # noqa: F401

pytestmark = pytest.mark.integration

MATH_LESSON = "math.data-representation"  # 개념 전용(notebook 없음), in_review
CV_LESSON = "cv.image-classifier-cnn"  # published, notebook 있음


def _math_sections(fixtures) -> list[str]:
    bundle = next(
        b for b in fixtures["content_lessons"] if b["lesson"]["lesson_id"] == MATH_LESSON
    )
    return [s["id"] for s in bundle["concept"]["sections"]]


async def _user(client, db, email, role="learner"):
    """진도는 사용자별 상태라 테스트마다 격리된 사용자를 만든다."""
    user = await make_user(db, email, role=role)
    tokens = await login_tokens(client, email)
    return user, {"Authorization": f"Bearer {tokens['access_token']}"}


def _update(lesson_id, section_id, state="studying"):
    return {"lesson_id": lesson_id, "section_id": section_id, "state": state}


async def test_learner_cannot_write_unpublished_lesson_section(client, db_session, seeded):
    """math 레슨은 in_review — learner에게는 레슨 자체가 404(존재 노출 금지)."""
    _, headers = await _user(client, db_session, "sect-learner@t.dev")
    sections = _math_sections(seeded)
    res = await client.put("/me/progress", json=_update(MATH_LESSON, sections[0]), headers=headers)
    assert res.status_code == 404
    assert res.json()["error"]["code"] == "LESSON_NOT_FOUND"


async def test_studying_reflected_in_get(client, db_session, seeded):
    _, headers = await _user(client, db_session, "sect-study@t.dev", role="instructor")
    section = _math_sections(seeded)[0]
    res = await client.put("/me/progress", json=_update(MATH_LESSON, section), headers=headers)
    assert res.status_code == 204

    doc = (await client.get("/me/progress", headers=headers)).json()
    state = doc["section_states"][f"{MATH_LESSON}::{section}"]
    assert state["status"] == "studying"
    assert state["updated_at"]  # ISO datetime
    assert doc["completed_lessons"] == []


async def test_studying_does_not_downgrade_completed(client, db_session, seeded):
    _, headers = await _user(client, db_session, "sect-nodown@t.dev", role="instructor")
    section = _math_sections(seeded)[0]
    for state in ("completed", "studying"):  # completed 후 studying 재수신
        res = await client.put(
            "/me/progress", json=_update(MATH_LESSON, section, state), headers=headers
        )
        assert res.status_code == 204

    doc = (await client.get("/me/progress", headers=headers)).json()
    assert doc["section_states"][f"{MATH_LESSON}::{section}"]["status"] == "completed"


async def test_unknown_section_404(client, db_session, seeded):
    """published 레슨(cv)에서도 concept.sections에 없는 section_id는 404."""
    _, headers = await _user(client, db_session, "sect-nosec@t.dev")
    res = await client.put(
        "/me/progress", json=_update(CV_LESSON, "no-such-section"), headers=headers
    )
    assert res.status_code == 404
    assert res.json()["error"]["code"] == "SECTION_NOT_FOUND"


async def test_all_sections_completed_completes_concept_only_lesson(client, db_session, seeded):
    _, headers = await _user(client, db_session, "sect-complete@t.dev", role="instructor")
    sections = _math_sections(seeded)
    assert len(sections) == 6
    for i, section in enumerate(sections):
        res = await client.put(
            "/me/progress", json=_update(MATH_LESSON, section, "completed"), headers=headers
        )
        assert res.status_code == 204
        doc = (await client.get("/me/progress", headers=headers)).json()
        if i < len(sections) - 1:  # 마지막 섹션 전까지는 미완료
            assert MATH_LESSON not in doc["completed_lessons"]

    assert MATH_LESSON in doc["completed_lessons"]
    assert len(doc["section_states"]) == len(sections)


async def test_cell_update_union_still_works(client, db_session, seeded):
    """유니온 도입 후에도 기존 셀 갱신 body가 그대로 동작(회귀)."""
    _, headers = await _user(client, db_session, "sect-cellreg@t.dev")
    body = {
        "lesson_id": CV_LESSON, "cell_id": "cell-data-load",
        "framework": "pytorch", "difficulty": "easy", "correct": True,
    }
    res = await client.put("/me/progress", json=body, headers=headers)
    assert res.status_code == 204

    doc = (await client.get("/me/progress", headers=headers)).json()
    assert f"{CV_LESSON}::cell-data-load" in doc["cell_states"]
    assert doc["section_states"] == {}  # 셀 갱신은 섹션 상태를 만들지 않음
