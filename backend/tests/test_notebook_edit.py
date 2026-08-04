"""F-CONTENT-001 슬라이스4: 노트북 인라인 편집 (PUT /lessons/{key}/notebook).

계약: _workspace/contracts/notebook-inline-edit.md — §8.1 backend 검증 항목 전량.

핵심 검증축:
  - 잠금 필드 변경은 **422 하드 반려**(조용한 무시 금지, D-E)
  - 낙관적 잠금 토큰은 **notebooks.updated_at**이며 명시 전진한다(D-C)
  - 개념/노트북 토큰이 **서로를 밀지 않는다**(D-A/D-B — lessons 행 미기록)
  - viewer=None 문서에 토큰 키가 없다(시드 왕복 deep-equal 보호, D-D)

git 내보내기는 tmp content_dir로 리다이렉트(실제 리포 _workspace/content 미오염).
"""

import copy
import json
from pathlib import Path

import pytest
from sqlalchemy import select

from app.core.config import get_settings
from app.domains.curriculum import service
from app.domains.curriculum.models import Cell, Lesson, Notebook
from app.domains.curriculum.service import _serialize_notebook, validate_notebook
from app.domains.ops.models import AuditLog
from scripts.seed import deep_diff
from tests.app_fixtures import client, db_session, login_tokens, make_user, test_db  # noqa: F401
from tests.content_fixtures import fixtures, seeded  # noqa: F401

pytestmark = pytest.mark.integration

NB_LESSON = "programming.python-bridge"  # in_review + 실습형(노트북 보유)
NB_SLUG = "python-bridge"
# 2026-08-05 발행 전환 — ml이 published(편집 잠김), 데모 cv는 폐기(draft).
PUBLISHED_LESSON = "ml.linear-regression"  # published + 노트북 보유 — 편집 잠금 대상
# 노트북 없음 → 404 NOTEBOOK_NOT_FOUND. 발행 상태 가드(409)가 먼저 걸리면 안 되므로
# 미발행이어야 한다 — math는 이제 published라 스텁으로 옮겼다.
NO_NOTEBOOK = "nlp.text-preprocessing-tokenization"  # draft 스텁, 노트북 없음

# 셀 id는 하드코딩하지 않는다 — 재저작으로 id가 바뀌면 조회가 StopIteration으로 새어
# 테스트 전량이 조용히 무력화된다. 문서에서 대상 셀을 찾아 쓴다
# (test_notebook_outputs.py의 `_code_cell` 패턴).


@pytest.fixture
def content_dir(tmp_path, monkeypatch):
    """git dual-write 대상을 tmp로 리다이렉트(실제 콘텐츠 파일 보호)."""
    monkeypatch.setattr(get_settings(), "content_dir", str(tmp_path))
    return tmp_path


def _notebook(fx, lesson_id=NB_LESSON):
    bundle = next(b for b in fx["content_lessons"] if b["lesson"]["lesson_id"] == lesson_id)
    return copy.deepcopy(bundle["notebook"])


async def _auth(client, email, password="ssenbai-dev"):
    tokens = await login_tokens(client, email, password)
    return {"Authorization": f"Bearer {tokens['access_token']}"}


def _exported_path(base: Path, lesson_id: str, slug: str) -> Path:
    return base / lesson_id.split(".", 1)[0] / slug / "notebook.json"


def _cell(doc, cell_id):
    cell = next((c for c in doc["cells"] if c["id"] == cell_id), None)
    assert cell is not None, (
        f"셀 id {cell_id!r}가 문서에 없다 — 현재 id: {[c['id'] for c in doc['cells']]}"
    )
    return cell


def _code_cell(doc) -> dict:
    """첫 code 셀(implementations 보유)."""
    cell = next(
        (c for c in doc["cells"] if c["type"] == "code" and c.get("implementations")), None
    )
    assert cell is not None, "implementations를 가진 code 셀이 없다 — 픽스처 노트북 확인"
    return cell


def _md_cell(doc) -> dict:
    """첫 markdown 셀(편집 가능한 산문 표면)."""
    cell = next((c for c in doc["cells"] if c["type"] == "markdown"), None)
    assert cell is not None, "markdown 셀이 없다 — 픽스처 노트북 확인"
    return cell


def _bound_md_cell(fx, doc, lesson_id=NB_LESSON) -> dict:
    """개념 섹션 binds_cells가 참조 중인 markdown 셀 — D-6 가드의 검증 대상."""
    bundle = next(b for b in fx["content_lessons"] if b["lesson"]["lesson_id"] == lesson_id)
    bound = {
        cid for s in bundle["concept"]["sections"] for cid in (s.get("binds_cells") or [])
    }
    cell = next(
        (c for c in doc["cells"] if c["type"] == "markdown" and c["id"] in bound), None
    )
    assert cell is not None, "binds_cells가 참조하는 markdown 셀이 없다 — D-6 검증 불가"
    return cell


# ---------- 저장 성공 + 응답 shape + git dual-write + 다음 GET 일치 ----------

async def test_edit_markdown_success(client, db_session, seeded, content_dir):
    headers = await _auth(client, "instructor@ssenbai.dev")
    doc = _notebook(seeded)
    _md_cell(doc)["source"] += "\n\n**편집으로 추가된 문장.**"

    res = await client.put(
        f"/lessons/{NB_LESSON}/notebook", json={"notebook": doc}, headers=headers
    )
    assert res.status_code == 200, res.text
    body = res.json()
    assert body["lesson_id"] == NB_LESSON
    assert body["status"] == "in_review"  # 편집으로 불변
    assert body["content_version"] == 1  # 미증분
    assert body["updated_at"]  # notebooks.updated_at 토큰
    # 응답 notebook은 요청 에코가 아니라 DB 재조립 문서 — 토큰 키는 포함되지 않는다(§5.2)
    assert set(body["notebook"].keys()) == {"schema_version", "cells"}
    assert deep_diff(body["notebook"], doc) == []

    # git dual-write — 정준 직렬화와 바이트 동일
    path = _exported_path(content_dir, NB_LESSON, NB_SLUG)
    assert path.is_file()
    assert path.read_text(encoding="utf-8") == _serialize_notebook(body["notebook"])

    # 다음 GET(편집자) = 응답 문서 + 토큰 키
    got = (await client.get(f"/lessons/{NB_LESSON}/notebook", headers=headers)).json()
    assert got.pop("updated_at") == body["updated_at"]
    assert deep_diff(got, body["notebook"]) == []

    rows = (
        await db_session.scalars(select(AuditLog).where(AuditLog.action == "notebook_edited"))
    ).all()
    assert any(r.resource == f"lesson:{NB_LESSON}" for r in rows)


async def test_edit_learning_objective_and_hints(client, seeded, content_dir):
    """code 셀의 편집 가능 3필드 중 learning_objective·hints (§1.1)."""
    headers = await _auth(client, "instructor@ssenbai.dev")
    doc = _notebook(seeded)
    cell = _code_cell(doc)
    code_cell = cell["id"]
    cell["learning_objective"] = "편집된 학습 목표"
    variant = cell["implementations"][0]["variants"]["easy"]
    variant["hints"] = ["편집된 힌트 1", "편집된 힌트 2"]

    res = await client.put(
        f"/lessons/{NB_LESSON}/notebook", json={"notebook": doc}, headers=headers
    )
    assert res.status_code == 200, res.text
    saved = _cell(res.json()["notebook"], code_cell)
    assert saved["learning_objective"] == "편집된 학습 목표"
    assert saved["implementations"][0]["variants"]["easy"]["hints"] == [
        "편집된 힌트 1",
        "편집된 힌트 2",
    ]


async def test_unchanged_put_is_byte_identical(client, seeded, content_dir):
    """GET → 무변경 PUT → GET이 무손실이고 export 파일이 정준 직렬화와 동일(§8.1)."""
    headers = await _auth(client, "instructor@ssenbai.dev")
    before = (await client.get(f"/lessons/{NB_LESSON}/notebook", headers=headers)).json()
    token = before.pop("updated_at")

    res = await client.put(
        f"/lessons/{NB_LESSON}/notebook",
        json={"notebook": before, "expected_updated_at": token},
        headers=headers,
    )
    assert res.status_code == 200, res.text
    assert deep_diff(res.json()["notebook"], before) == []

    path = _exported_path(content_dir, NB_LESSON, NB_SLUG)
    exported = path.read_text(encoding="utf-8")
    assert exported == _serialize_notebook(before)
    # 멱등: export 파일을 다시 PUT해도 파일 불변
    res2 = await client.put(
        f"/lessons/{NB_LESSON}/notebook",
        json={"notebook": json.loads(exported)},
        headers=headers,
    )
    assert res2.status_code == 200
    assert path.read_text(encoding="utf-8") == exported


# ---------- 422: 잠금 필드 하드 반려 (D-E) ----------

async def test_static_output_change_rejected(client, db_session, seeded, content_dir):
    """static_output 1글자 변경 → 422 + changes[0].path가 정확한 변형을 지목(§8.1)."""
    headers = await _auth(client, "instructor@ssenbai.dev")
    doc = _notebook(seeded)
    cell = _code_cell(doc)
    code_cell = cell["id"]
    stack = cell["implementations"][0]["stack"]
    cell["implementations"][0]["variants"]["easy"]["static_output"] += "X"

    res = await client.put(
        f"/lessons/{NB_LESSON}/notebook", json={"notebook": doc}, headers=headers
    )
    assert res.status_code == 422, res.text
    err = res.json()["error"]
    assert err["code"] == "NOTEBOOK_LOCKED_FIELD_MODIFIED"
    change = err["detail"]["changes"][0]
    assert change["path"] == (
        f"cells[{code_cell}].implementations[0].variants.easy.static_output"
    ), change
    assert change["submitted"].endswith("X")
    assert not change["stored"].endswith("X")
    assert stack  # 구현 인덱스 0이 실재함을 명시

    # 안전 방향 실패: 파일 미생성(DB 무변경)
    assert not _exported_path(content_dir, NB_LESSON, NB_SLUG).exists()


async def test_structurally_valid_full_solution_change_hits_locked_guard(
    client, seeded, content_dir
):
    """잠금 가드가 **의도된 경로**로 발화함을 증명한다.

    full_solution 뒤에 주석 줄만 덧붙이면 V10(blocks==answers)·V12(앵커 순차 탐색)는
    여전히 통과하므로 구조 검증을 지나 §3.2 잠금 가드가 잡는다 — 프론트가 "새로고침 후
    재시도"로 안내해야 하는 바로 그 사건이다(§2.4).
    """
    headers = await _auth(client, "instructor@ssenbai.dev")
    doc = _notebook(seeded)
    cell = _code_cell(doc)
    code_cell = cell["id"]
    variant = cell["implementations"][0]["variants"]["easy"]
    variant["full_solution"] = variant["full_solution"] + "\n# 덧붙인 주석"

    res = await client.put(
        f"/lessons/{NB_LESSON}/notebook", json={"notebook": doc}, headers=headers
    )
    assert res.status_code == 422, res.text
    err = res.json()["error"]
    assert err["code"] == "NOTEBOOK_LOCKED_FIELD_MODIFIED"
    assert err["detail"]["changes"][0]["path"] == (
        f"cells[{code_cell}].implementations[0].variants.easy.full_solution"
    )


@pytest.mark.parametrize(
    "field, value, expected_code",
    [
        # 구조적으로 유효한 변조 → §3.2 잠금 가드(의도된 코드)
        pytest.param("reveal_on_complete", True, "NOTEBOOK_LOCKED_FIELD_MODIFIED", id="reveal"),
        # 아래 3건은 값 자체가 렌더러 불변식(V10/V12/V13)도 깨뜨린다. 계약 §4.1의 단계
        # 순서(5 validate → 6 locked diff)를 문자 그대로 구현하면 NOTEBOOK_INVALID가
        # 먼저 발화한다. 계약 §3.1은 "V10~V14는 잠금 가드가 먼저 걸러내 정상 경로에서
        # 도달 불가능한 방어선"이라고 서술하므로 두 조항이 충돌한다.
        # → §4.1의 명시적 단계 순서를 채택했고, 이 충돌은 리드에게 보고했다.
        #   (어느 쪽이든 422 + DB 무변경으로 안전 실패한다. 차이는 프론트 안내 문구뿐.)
        pytest.param("full_solution", "print('tampered')", "NOTEBOOK_INVALID", id="full_solution"),
        pytest.param("slots", [{"id": "s9", "answer": "x"}], "NOTEBOOK_INVALID", id="slots"),
        pytest.param("block_split", {"blocks": ["x"]}, "NOTEBOOK_INVALID", id="block_split"),
    ],
)
async def test_locked_variant_fields_rejected(
    client, seeded, content_dir, field, value, expected_code
):
    headers = await _auth(client, "instructor@ssenbai.dev")
    doc = _notebook(seeded)
    _code_cell(doc)["implementations"][0]["variants"]["easy"][field] = value
    res = await client.put(
        f"/lessons/{NB_LESSON}/notebook", json={"notebook": doc}, headers=headers
    )
    assert res.status_code == 422, res.text
    err = res.json()["error"]
    assert err["code"] == expected_code
    if expected_code == "NOTEBOOK_LOCKED_FIELD_MODIFIED":
        assert any(c["path"].endswith(f".{field}") for c in err["detail"]["changes"])
    # 어느 경로든 안전 방향 실패: 저장 미수행
    assert not _exported_path(content_dir, NB_LESSON, NB_SLUG).exists()


async def test_code_cell_deletion_rejected(client, seeded, content_dir):
    """코드 셀 집합·상대 순서는 잠금(§1.1 — 흐름형 노트북의 상태 승계 전제)."""
    headers = await _auth(client, "instructor@ssenbai.dev")
    doc = _notebook(seeded)
    code_cell = _code_cell(doc)["id"]
    doc["cells"] = [c for c in doc["cells"] if c["id"] != code_cell]
    res = await client.put(
        f"/lessons/{NB_LESSON}/notebook", json={"notebook": doc}, headers=headers
    )
    assert res.status_code == 422
    err = res.json()["error"]
    assert err["code"] == "NOTEBOOK_LOCKED_FIELD_MODIFIED"
    assert err["detail"]["changes"][0]["path"] == "cells[].code_cell_order"


async def test_code_cell_reorder_rejected(client, seeded, content_dir):
    headers = await _auth(client, "instructor@ssenbai.dev")
    doc = _notebook(seeded)
    codes = [i for i, c in enumerate(doc["cells"]) if c["type"] == "code"]
    a, b = codes[0], codes[1]
    doc["cells"][a], doc["cells"][b] = doc["cells"][b], doc["cells"][a]
    res = await client.put(
        f"/lessons/{NB_LESSON}/notebook", json={"notebook": doc}, headers=headers
    )
    assert res.status_code == 422
    assert res.json()["error"]["code"] == "NOTEBOOK_LOCKED_FIELD_MODIFIED"


async def test_intentional_error_change_rejected(client, seeded, content_dir):
    headers = await _auth(client, "instructor@ssenbai.dev")
    doc = _notebook(seeded)
    cell = _code_cell(doc)
    cell["intentional_error"] = not cell.get("intentional_error", False)
    res = await client.put(
        f"/lessons/{NB_LESSON}/notebook", json={"notebook": doc}, headers=headers
    )
    assert res.status_code == 422
    assert any(
        c["path"].endswith(".intentional_error")
        for c in res.json()["error"]["detail"]["changes"]
    )


# ---------- 422: 구조 검증 ----------

async def test_invalid_schema_version(client, seeded, content_dir):
    headers = await _auth(client, "instructor@ssenbai.dev")
    doc = _notebook(seeded)
    doc["schema_version"] = "notebook.v2"
    res = await client.put(
        f"/lessons/{NB_LESSON}/notebook", json={"notebook": doc}, headers=headers
    )
    assert res.status_code == 422
    err = res.json()["error"]
    # 구조 검증(V1)이 잠금 diff보다 먼저 발화한다(§4.1 5→6 순서)
    assert err["code"] == "NOTEBOOK_INVALID"
    assert any("schema_version" in v for v in err["detail"]["violations"])


async def test_empty_markdown_source_rejected(client, seeded, content_dir):
    headers = await _auth(client, "instructor@ssenbai.dev")
    doc = _notebook(seeded)
    cell = _md_cell(doc)
    md_cell = cell["id"]
    cell["source"] = "   "
    res = await client.put(
        f"/lessons/{NB_LESSON}/notebook", json={"notebook": doc}, headers=headers
    )
    assert res.status_code == 422
    err = res.json()["error"]
    assert err["code"] == "NOTEBOOK_INVALID"
    assert any(f"cells[{md_cell}].source" in v for v in err["detail"]["violations"])


async def test_restricted_span_in_markdown_rejected(client, seeded, content_dir):
    """V9 — 산문 md 제한 스타일 스팬 게이트(개념과 같은 sanitize 표면)."""
    headers = await _auth(client, "instructor@ssenbai.dev")
    doc = _notebook(seeded)
    _md_cell(doc)["source"] = '<span style="color:red">금지</span>'
    res = await client.put(
        f"/lessons/{NB_LESSON}/notebook", json={"notebook": doc}, headers=headers
    )
    assert res.status_code == 422
    err = res.json()["error"]
    assert err["code"] == "NOTEBOOK_INVALID"
    assert any("style=" in v for v in err["detail"]["violations"])


async def test_bad_cell_id_rejected(client, seeded, content_dir):
    headers = await _auth(client, "instructor@ssenbai.dev")
    doc = _notebook(seeded)
    doc["cells"].append({"id": "bad id!", "type": "markdown", "source": "x"})
    res = await client.put(
        f"/lessons/{NB_LESSON}/notebook", json={"notebook": doc}, headers=headers
    )
    assert res.status_code == 422
    assert res.json()["error"]["code"] == "NOTEBOOK_INVALID"


# ---------- markdown 셀 추가·삭제(프루닝) + D-6 binds_cells 가드 ----------

async def test_markdown_add_then_delete_prunes_row(client, db_session, seeded, content_dir):
    headers = await _auth(client, "instructor@ssenbai.dev")
    doc = _notebook(seeded)
    doc["cells"].append(
        {"id": "nb-tmp-note", "type": "markdown", "source": "임시 메모 셀입니다."}
    )
    res = await client.put(
        f"/lessons/{NB_LESSON}/notebook", json={"notebook": doc}, headers=headers
    )
    assert res.status_code == 200, res.text
    assert _cell(res.json()["notebook"], "nb-tmp-note")["source"] == "임시 메모 셀입니다."
    assert await _cell_row(db_session, "nb-tmp-note") is not None

    # 삭제 → 프루닝(§4.2 규칙 4)
    doc2 = copy.deepcopy(res.json()["notebook"])
    doc2["cells"] = [c for c in doc2["cells"] if c["id"] != "nb-tmp-note"]
    res2 = await client.put(
        f"/lessons/{NB_LESSON}/notebook", json={"notebook": doc2}, headers=headers
    )
    assert res2.status_code == 200, res2.text
    assert all(c["id"] != "nb-tmp-note" for c in res2.json()["notebook"]["cells"])
    assert await _cell_row(db_session, "nb-tmp-note") is None


async def _cell_row(db, cell_key):
    lesson = await db.scalar(select(Lesson).where(Lesson.lesson_id == NB_LESSON))
    notebook = await db.scalar(select(Notebook).where(Notebook.lesson_id == lesson.id))
    return await db.scalar(
        select(Cell).where(Cell.notebook_id == notebook.id, Cell.cell_key == cell_key)
    )


async def test_bound_markdown_deletion_rejected(client, seeded, content_dir):
    """D-6 — 개념 섹션 binds_cells가 참조 중인 markdown 셀 삭제는 422."""
    headers = await _auth(client, "instructor@ssenbai.dev")
    doc = _notebook(seeded)
    md_cell = _bound_md_cell(seeded, doc)["id"]
    doc["cells"] = [c for c in doc["cells"] if c["id"] != md_cell]
    res = await client.put(
        f"/lessons/{NB_LESSON}/notebook", json={"notebook": doc}, headers=headers
    )
    assert res.status_code == 422
    err = res.json()["error"]
    assert err["code"] == "NOTEBOOK_INVALID"
    assert any("binds_cells" in v and md_cell in v for v in err["detail"]["violations"])
    assert not _exported_path(content_dir, NB_LESSON, NB_SLUG).exists()


# ---------- 권한·상태·부재 ----------

async def test_learner_forbidden(client, db_session, seeded, content_dir):
    await make_user(db_session, "nb-learner@t.dev", role="learner")
    headers = await _auth(client, "nb-learner@t.dev", password="pw-test-1234")
    res = await client.put(
        f"/lessons/{NB_LESSON}/notebook", json={"notebook": _notebook(seeded)}, headers=headers
    )
    assert res.status_code == 403
    assert res.json()["error"]["code"] == "FORBIDDEN"
    assert not _exported_path(content_dir, NB_LESSON, NB_SLUG).exists()


async def test_anonymous_unauthorized(client, seeded, content_dir):
    res = await client.put(f"/lessons/{NB_LESSON}/notebook", json={"notebook": _notebook(seeded)})
    assert res.status_code == 401
    assert res.json()["error"]["code"] == "UNAUTHORIZED"


async def test_published_edit_forbidden_status(client, seeded, content_dir):
    headers = await _auth(client, "instructor@ssenbai.dev")
    res = await client.put(
        f"/lessons/{PUBLISHED_LESSON}/notebook",
        json={"notebook": _notebook(seeded, PUBLISHED_LESSON)},
        headers=headers,
    )
    assert res.status_code == 409
    err = res.json()["error"]
    assert err["code"] == "EDIT_FORBIDDEN_STATUS"
    assert err["detail"]["status"] == "published"


async def test_concept_only_lesson_notebook_not_found(client, seeded, content_dir):
    """노트북 신규 생성은 슬라이스4 범위 밖(§7)."""
    headers = await _auth(client, "instructor@ssenbai.dev")
    res = await client.put(
        f"/lessons/{NO_NOTEBOOK}/notebook",
        json={"notebook": {"schema_version": "notebook.v1", "cells": [
            {"id": "x1", "type": "markdown", "source": "새 노트북"}
        ]}},
        headers=headers,
    )
    assert res.status_code == 404
    assert res.json()["error"]["code"] == "NOTEBOOK_NOT_FOUND"


async def test_missing_lesson_404(client, seeded, content_dir):
    headers = await _auth(client, "instructor@ssenbai.dev")
    res = await client.put(
        f"/lessons/nope.nope/notebook",
        json={"notebook": _notebook(seeded)},
        headers=headers,
    )
    assert res.status_code == 404
    assert res.json()["error"]["code"] == "LESSON_NOT_FOUND"


# ---------- 낙관적 잠금 (D-C) — 토큰 명시 전진 증명 ----------

async def test_reused_token_conflicts(client, seeded, content_dir):
    """토큰을 1회 저장 후 재사용하면 409 — notebooks.updated_at 명시 갱신의 증거(§8.1).

    이 테스트가 빠지면 낙관적 잠금이 조용히 무력화된다(셀만 바뀌면 onupdate 미발화).
    """
    headers = await _auth(client, "instructor@ssenbai.dev")
    got = (await client.get(f"/lessons/{NB_LESSON}/notebook", headers=headers)).json()
    token = got.pop("updated_at")
    assert token

    doc = copy.deepcopy(got)
    _md_cell(doc)["source"] += "\n\n첫 번째 저장."
    res1 = await client.put(
        f"/lessons/{NB_LESSON}/notebook",
        json={"notebook": doc, "expected_updated_at": token},
        headers=headers,
    )
    assert res1.status_code == 200, res1.text
    assert res1.json()["updated_at"] != token  # 토큰이 실제로 전진했다

    doc2 = copy.deepcopy(res1.json()["notebook"])
    _md_cell(doc2)["source"] += "\n\n두 번째 저장(같은 토큰 재사용)."
    res2 = await client.put(
        f"/lessons/{NB_LESSON}/notebook",
        json={"notebook": doc2, "expected_updated_at": token},  # stale
        headers=headers,
    )
    assert res2.status_code == 409, res2.text
    err = res2.json()["error"]
    assert err["code"] == "EDIT_CONFLICT"
    assert err["detail"]["updated_at"] == res1.json()["updated_at"]


async def test_stale_token_conflicts(client, seeded, content_dir):
    headers = await _auth(client, "instructor@ssenbai.dev")
    res = await client.put(
        f"/lessons/{NB_LESSON}/notebook",
        json={
            "notebook": _notebook(seeded),
            "expected_updated_at": "2020-01-01T00:00:00+00:00",
        },
        headers=headers,
    )
    assert res.status_code == 409
    assert res.json()["error"]["code"] == "EDIT_CONFLICT"


# ---------- 토큰 분리 (D-A / D-B) ----------

async def test_concept_and_notebook_tokens_are_independent(client, seeded, content_dir):
    """개념 저장 → 노트북 저장 → 개념 재저장이 **같은 개념 토큰**으로 성공(§8.1).

    실패하면 노트북 PUT이 어딘가에서 lessons 행을 쓰고 있다는 뜻이다(onupdate로 토큰이 밀림).
    """
    headers = await _auth(client, "instructor@ssenbai.dev")
    bundle = next(
        b for b in seeded["content_lessons"] if b["lesson"]["lesson_id"] == NB_LESSON
    )
    concept = copy.deepcopy(bundle["concept"])

    # 1) 개념 저장 → 새 개념 토큰 확보
    r1 = await client.put(
        f"/lessons/{NB_LESSON}/concept", json={"concept": concept}, headers=headers
    )
    assert r1.status_code == 200, r1.text
    concept_token = r1.json()["updated_at"]

    # 2) 노트북 저장(개념 토큰을 밀면 안 된다)
    doc = (await client.get(f"/lessons/{NB_LESSON}/notebook", headers=headers)).json()
    doc.pop("updated_at", None)
    _md_cell(doc)["source"] += "\n\n노트북만 편집."
    r2 = await client.put(
        f"/lessons/{NB_LESSON}/notebook", json={"notebook": doc}, headers=headers
    )
    assert r2.status_code == 200, r2.text

    # 3) 같은 개념 토큰으로 개념 재저장 — 성공해야 한다
    r3 = await client.put(
        f"/lessons/{NB_LESSON}/concept",
        json={"concept": concept, "expected_updated_at": concept_token},
        headers=headers,
    )
    assert r3.status_code == 200, r3.text


# ---------- 507: git export 실패 → DB 롤백 ----------

async def test_export_failure_rolls_back(client, db_session, seeded, tmp_path, monkeypatch):
    """content_dir을 쓰기 불가로 만들고 PUT → 507 + DB 무변경(§8.1)."""
    headers = await _auth(client, "instructor@ssenbai.dev")
    before = (await client.get(f"/lessons/{NB_LESSON}/notebook", headers=headers)).json()
    before.pop("updated_at", None)

    blocker = tmp_path / "not-a-dir"
    blocker.write_text("이 경로는 디렉터리가 아니라 mkdir이 실패한다")
    monkeypatch.setattr(get_settings(), "content_dir", str(blocker))

    doc = copy.deepcopy(before)
    _md_cell(doc)["source"] += "\n\n저장되면 안 되는 변경."
    res = await client.put(
        f"/lessons/{NB_LESSON}/notebook", json={"notebook": doc}, headers=headers
    )
    assert res.status_code == 507, res.text
    err = res.json()["error"]
    assert err["code"] == "CONTENT_EXPORT_FAILED"
    assert err["detail"]["reason"]

    # DB 무변경 — 롤백이 실제로 걸렸다
    after = (await client.get(f"/lessons/{NB_LESSON}/notebook", headers=headers)).json()
    after.pop("updated_at", None)
    assert deep_diff(after, before) == []


# ---------- 토큰 노출 경계 (D-D) ----------

async def test_learner_notebook_get_has_no_token(client, seeded):
    """viewer가 편집 권한자가 아니면 최상위 updated_at 키가 없다(픽스처 동형 유지)."""
    res = await client.get(f"/lessons/{PUBLISHED_LESSON}/notebook")  # published, anonymous
    assert res.status_code == 200
    assert "updated_at" not in res.json()


async def test_viewer_none_doc_has_no_token(db_session, seeded):
    """seed.py 왕복 검증 호출부(viewer 없음)에 토큰 키가 새지 않는다 — D-D."""
    lesson = await db_session.scalar(select(Lesson).where(Lesson.lesson_id == NB_LESSON))
    doc = await service.get_notebook_doc(db_session, lesson)
    assert set(doc.keys()) == {"schema_version", "cells"}


# ---------- 픽스처 전량 교차 통과 (§8.4 — 검증기 드리프트 감지) ----------

def test_all_authored_notebooks_pass_validation(fixtures):
    """현재 저작된 전 노트북이 validate_notebook을 통과한다.

    통과하지 못하면 **검증기가 틀린 것**이다(콘텐츠가 아니라). V12/V13은
    frontend/src/lib/cell.ts·CodeSkeleton.buildSegments의 파이썬 이식본이므로,
    이 테스트가 두 구현의 드리프트를 잡는 1차 감지기다(계약 §8.4).
    """
    checked = 0
    for bundle in fixtures["content_lessons"]:
        doc = bundle["notebook"]
        if doc is None:
            continue
        checked += 1
        violations = validate_notebook(doc)
        assert violations == [], f"{bundle['lesson']['lesson_id']}: {violations}"
    assert checked > 0, "노트북 픽스처가 하나도 없다 — 교차검증이 무의미"


def test_validator_catches_anchor_drift(fixtures):
    """V12 방어선 — 슬롯 앵커가 full_solution에서 유실되면 반려(빈칸 오배치 방지)."""
    doc = None
    for bundle in fixtures["content_lessons"]:
        if bundle["notebook"] is None:
            continue
        doc = copy.deepcopy(bundle["notebook"])
        break
    variant = None
    for cell in doc["cells"]:
        if cell["type"] != "code":
            continue
        for impl in cell["implementations"]:
            for diff, v in impl["variants"].items():
                if not service._is_whole_cell(v) and len(v["slots"]) >= 1:
                    variant = v
                    break
            if variant:
                break
        if variant:
            break
    assert variant is not None, "inline 모드 변형을 찾지 못함"
    # full_solution에 존재하지 않는 앵커로 교체 → V10(blocks 불일치) + V12(앵커 유실)
    variant["slots"][0]["answer"] = "존재하지_않는_앵커_문자열"
    violations = validate_notebook(doc)
    assert any("앵커" in v for v in violations), violations
