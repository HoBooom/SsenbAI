"""F-CONTENT-001 진단 문항 슬라이스: 관리 콘솔 검수·발행 API (api-spec §8.6).

검증: RBAC(401/403/200)·목록 필터(status/item_type/q)·관리자 뷰(correct·해설 포함)·
상태 전이(content-pipeline 상태머신, 유효 200 + DB / 무효 409)·git dual-write
(diag-core-v1.json status 동기, 항목/파일 부재 스킵)·404.

git dual-write는 tmp content_dir로 리다이렉트(실제 _workspace/content 미오염).
"""

import copy
import json

import pytest
from sqlalchemy import select

from app.core.config import get_settings
from app.domains.diagnostics.models import DiagnosticItem
from app.domains.ops.models import AuditLog
from scripts.seed import seed_assessments
from tests.app_fixtures import client, db_session, login_tokens, make_user, test_db  # noqa: F401
from tests.content_fixtures import fixtures, seeded  # noqa: F401

pytestmark = pytest.mark.integration


# ---------- 검수 큐 뱅크 픽스처 (assessment.v1 동형 — 상태 혼재) ----------

def _item(key, item_type, status, *, stem=None):
    options = [
        {"id": "a", "body_md": f"{key} 선택지 a입니다.", "correct": True,
         "explanation_md": f"{key} a가 맞는 이유입니다."},
        {"id": "b", "body_md": f"{key} 선택지 b입니다.", "correct": False,
         "explanation_md": f"{key} b는 흔한 오개념입니다."},
    ]
    return {
        "id": key,
        "usage": ["diagnostic"],
        "item_type": item_type,
        "difficulty": "medium",
        "concept_tags": ["math.rank"],
        "gap_tag": None,
        "binds_lesson": None,
        "stem_md": stem or f"{key} 문항 줄기입니다.",
        "stimulus": None,
        "answer_format": "single_choice",
        "options": options,
        "block_placement": None,
        "explanation_md": f"{key} 종합 해설입니다.",
        "status": status,
        "content_version": 1,
    }


BANK = {
    "schema_version": "assessment.v1",
    "bank_slug": "diag-core-v1",
    "items": [
        _item("adm-t-001", "math_model_link", "draft"),
        _item("adm-t-002", "code_reading", "in_review", stem="소프트맥스 dim 인자를 읽어보세요."),
        _item("adm-t-003", "code_reading", "approved"),
        _item("adm-t-004", "data_eval_judgment", "published"),
    ],
}


@pytest.fixture
async def bank_seeded(db_session, seeded):
    await seed_assessments(db_session, banks=[copy.deepcopy(BANK)])
    await db_session.commit()
    return seeded


@pytest.fixture
def content_dir(tmp_path, monkeypatch):
    """git dual-write 대상을 tmp로 리다이렉트(실제 뱅크 파일 보호) — PUT 테스트 전부 필수."""
    monkeypatch.setattr(get_settings(), "content_dir", str(tmp_path))
    return tmp_path


@pytest.fixture
def bank_file(content_dir):
    """tmp content_dir에 정본 뱅크 파일(diag-core-v1.json)을 시드 문항과 동형으로 생성."""
    d = content_dir / "assessments"
    d.mkdir(parents=True)
    path = d / "diag-core-v1.json"
    path.write_text(
        json.dumps(BANK, ensure_ascii=False, indent=2) + "\n", encoding="utf-8"
    )
    return path


async def _auth(client, email, password="ssenbai-dev"):
    tokens = await login_tokens(client, email, password)
    return {"Authorization": f"Bearer {tokens['access_token']}"}


async def _db_status(db_session, item_key):
    db_session.expire_all()  # client 세션 커밋분 반영(identity map 무효화)
    return await db_session.scalar(
        select(DiagnosticItem.status).where(DiagnosticItem.item_key == item_key)
    )


# ---------- ① 권한 ----------

async def test_list_requires_token(client, bank_seeded):
    res = await client.get("/admin/diagnostics/items")
    assert res.status_code == 401
    assert res.json()["error"]["code"] == "UNAUTHORIZED"


async def test_list_learner_forbidden(client, db_session, bank_seeded):
    await make_user(db_session, "adm-learner@t.dev", role="learner")
    headers = await _auth(client, "adm-learner@t.dev", password="pw-test-1234")
    res = await client.get("/admin/diagnostics/items", headers=headers)
    assert res.status_code == 403
    assert res.json()["error"]["code"] == "FORBIDDEN"


async def test_put_learner_forbidden(client, db_session, bank_seeded, content_dir):
    await make_user(db_session, "adm-learner2@t.dev", role="learner")
    headers = await _auth(client, "adm-learner2@t.dev", password="pw-test-1234")
    res = await client.put(
        "/admin/diagnostics/items/adm-t-001/status",
        json={"status": "in_review"},
        headers=headers,
    )
    assert res.status_code == 403
    assert await _db_status(db_session, "adm-t-001") == "draft"  # 미반영


async def test_list_instructor_allowed(client, bank_seeded):
    headers = await _auth(client, "instructor@ssenbai.dev")
    res = await client.get("/admin/diagnostics/items", headers=headers)
    assert res.status_code == 200, res.text


# ---------- ② 목록: shape·정렬·관리자 뷰(correct·해설)·필터 ----------

async def test_list_shape_and_admin_fields(client, bank_seeded):
    headers = await _auth(client, "instructor@ssenbai.dev")
    body = (await client.get("/admin/diagnostics/items", headers=headers)).json()
    items = body["items"]
    # 상태 무관 전체 + item_key 오름차순
    assert [i["item_key"] for i in items] == [f"adm-t-00{n}" for n in range(1, 5)]
    first = items[0]
    assert first["id"] and first["id"] != first["item_key"]  # UUID
    assert first["status"] == "draft"
    assert first["usage"] == ["diagnostic"]
    assert first["concept_tags"] == ["math.rank"]
    assert first["gap_tag"] is None and first["binds_lesson"] is None
    assert first["answer_format"] == "single_choice"
    assert first["explanation_md"] == "adm-t-001 종합 해설입니다."
    assert first["content_version"] == 1
    assert first["updated_at"].endswith("Z")
    # 관리자 뷰 — 옵션에 correct·explanation_md 포함(학습자 리댁션과 별도)
    assert [o["correct"] for o in first["options"]] == [True, False]
    assert all(o["explanation_md"] for o in first["options"])


async def test_list_filters(client, bank_seeded):
    headers = await _auth(client, "instructor@ssenbai.dev")

    res = await client.get("/admin/diagnostics/items?status=in_review", headers=headers)
    assert [i["item_key"] for i in res.json()["items"]] == ["adm-t-002"]

    res = await client.get("/admin/diagnostics/items?item_type=code_reading", headers=headers)
    assert [i["item_key"] for i in res.json()["items"]] == ["adm-t-002", "adm-t-003"]

    res = await client.get("/admin/diagnostics/items?q=소프트맥스", headers=headers)
    assert [i["item_key"] for i in res.json()["items"]] == ["adm-t-002"]

    res = await client.get(
        "/admin/diagnostics/items?status=approved&item_type=code_reading", headers=headers
    )
    assert [i["item_key"] for i in res.json()["items"]] == ["adm-t-003"]

    res = await client.get("/admin/diagnostics/items?q=미존재검색어", headers=headers)
    assert res.json()["items"] == []


async def test_list_invalid_enum_rejected(client, bank_seeded):
    headers = await _auth(client, "instructor@ssenbai.dev")
    res = await client.get("/admin/diagnostics/items?status=banana", headers=headers)
    assert res.status_code == 422


# ---------- ③ 상태 전이 (content-pipeline 상태머신) ----------

async def test_valid_transition_chain(client, db_session, bank_seeded, bank_file):
    """draft→in_review→approved→published→draft(회수) 전 구간 200 + DB 반영."""
    headers = await _auth(client, "instructor@ssenbai.dev")
    for target in ("in_review", "approved", "published", "draft"):
        res = await client.put(
            "/admin/diagnostics/items/adm-t-001/status",
            json={"status": target},
            headers=headers,
        )
        assert res.status_code == 200, res.text
        assert res.json() == {"item_key": "adm-t-001", "status": target}
        assert await _db_status(db_session, "adm-t-001") == target


async def test_reject_transitions_to_draft(client, db_session, bank_seeded, bank_file):
    """반려: in_review→draft, approved→draft."""
    headers = await _auth(client, "instructor@ssenbai.dev")
    for key in ("adm-t-002", "adm-t-003"):  # in_review, approved
        res = await client.put(
            f"/admin/diagnostics/items/{key}/status",
            json={"status": "draft"},
            headers=headers,
        )
        assert res.status_code == 200, res.text
        assert await _db_status(db_session, key) == "draft"


@pytest.mark.parametrize(
    ("key", "from_status", "bad_target"),
    [
        ("adm-t-001", "draft", "published"),   # 건너뛰기 발행 금지
        ("adm-t-001", "draft", "approved"),    # 건너뛰기 승인 금지
        ("adm-t-001", "draft", "draft"),       # 자기 전이 금지
        ("adm-t-002", "in_review", "published"),
        ("adm-t-004", "published", "in_review"),
        ("adm-t-004", "published", "approved"),
    ],
)
async def test_invalid_transition_409(
    client, db_session, bank_seeded, content_dir, key, from_status, bad_target
):
    headers = await _auth(client, "instructor@ssenbai.dev")
    res = await client.put(
        f"/admin/diagnostics/items/{key}/status", json={"status": bad_target}, headers=headers
    )
    assert res.status_code == 409, res.text
    err = res.json()["error"]
    assert err["code"] == "INVALID_STATUS_TRANSITION"
    assert err["detail"] == {"from": from_status, "to": bad_target}
    assert await _db_status(db_session, key) == from_status  # 미반영


async def test_invalid_status_enum_422(client, bank_seeded, content_dir):
    headers = await _auth(client, "instructor@ssenbai.dev")
    res = await client.put(
        "/admin/diagnostics/items/adm-t-001/status", json={"status": "banana"}, headers=headers
    )
    assert res.status_code == 422


async def test_transition_writes_audit_log(client, db_session, bank_seeded, bank_file):
    headers = await _auth(client, "instructor@ssenbai.dev")
    res = await client.put(
        "/admin/diagnostics/items/adm-t-002/status",
        json={"status": "approved"},
        headers=headers,
    )
    assert res.status_code == 200
    db_session.expire_all()
    # 감사 로그는 테스트 간 보존(append-only) — 해당 리소스의 최신 행으로 단언
    entry = await db_session.scalar(
        select(AuditLog)
        .where(
            AuditLog.action == "diagnostic_item.status_changed",
            AuditLog.resource == "diagnostic-item:adm-t-002",
        )
        .order_by(AuditLog.created_at.desc())
        .limit(1)
    )
    assert entry is not None
    assert entry.detail == {"from": "in_review", "to": "approved"}


# ---------- git dual-write ----------

async def test_dual_write_updates_bank_file(client, bank_seeded, bank_file):
    headers = await _auth(client, "instructor@ssenbai.dev")
    res = await client.put(
        "/admin/diagnostics/items/adm-t-002/status",
        json={"status": "approved"},
        headers=headers,
    )
    assert res.status_code == 200, res.text

    doc = json.loads(bank_file.read_text(encoding="utf-8"))
    by_id = {i["id"]: i for i in doc["items"]}
    assert by_id["adm-t-002"]["status"] == "approved"  # 대상만 갱신
    # 나머지 항목·키 순서·직렬화 규약 보존 — status 한 줄만 diff
    expected = copy.deepcopy(BANK)
    next(i for i in expected["items"] if i["id"] == "adm-t-002")["status"] = "approved"
    assert bank_file.read_text(encoding="utf-8") == (
        json.dumps(expected, ensure_ascii=False, indent=2) + "\n"
    )


async def test_dual_write_skips_missing_item(client, db_session, bank_seeded, bank_file):
    """파일에 해당 id가 없으면(병렬 저작분) 스킵 + 경고 — DB 전이는 정상 수행."""
    original = bank_file.read_text(encoding="utf-8")
    # 파일에서 adm-t-003 제거(정본에 없는 문항 모사)
    doc = json.loads(original)
    doc["items"] = [i for i in doc["items"] if i["id"] != "adm-t-003"]
    bank_file.write_text(json.dumps(doc, ensure_ascii=False, indent=2) + "\n", encoding="utf-8")
    before = bank_file.read_text(encoding="utf-8")

    headers = await _auth(client, "instructor@ssenbai.dev")
    res = await client.put(
        "/admin/diagnostics/items/adm-t-003/status",
        json={"status": "published"},
        headers=headers,
    )
    assert res.status_code == 200, res.text
    assert await _db_status(db_session, "adm-t-003") == "published"
    assert bank_file.read_text(encoding="utf-8") == before  # 파일 불변


async def test_dual_write_skips_missing_file(client, db_session, bank_seeded, content_dir):
    """뱅크 파일 자체가 없어도(assessments/ 미생성) 전이는 정상 — 스킵 + 경고."""
    headers = await _auth(client, "instructor@ssenbai.dev")
    res = await client.put(
        "/admin/diagnostics/items/adm-t-001/status",
        json={"status": "in_review"},
        headers=headers,
    )
    assert res.status_code == 200, res.text
    assert await _db_status(db_session, "adm-t-001") == "in_review"
    assert not (content_dir / "assessments").exists()  # 파일·디렉토리 미생성


# ---------- ④ 404 ----------

async def test_unknown_item_404(client, bank_seeded, content_dir):
    headers = await _auth(client, "instructor@ssenbai.dev")
    res = await client.put(
        "/admin/diagnostics/items/no-such-item/status",
        json={"status": "in_review"},
        headers=headers,
    )
    assert res.status_code == 404
    assert res.json()["error"]["code"] == "ITEM_NOT_FOUND"
