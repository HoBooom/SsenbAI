"""F-CONTENT-001 슬라이스1: 콘텐츠 인라인 편집 (PUT /lessons/{key}/concept, api-spec §7).

검증: 저장 성공·403(learner)·409 상태가드(published)·409 잠금 충돌·422 구조검증
(flow-레거시 배타)·git dual-write 파일 내용 일치·미변경 concept 왕복 무손실.

git 내보내기는 tmp content_dir로 리다이렉트(실제 리포 _workspace/content 미오염).
"""

import copy
import json
from pathlib import Path

import pytest
from sqlalchemy import select

from app.core.config import get_settings
from app.domains.curriculum.service import _serialize_concept, normalize_concept_key_order
from app.domains.ops.models import AuditLog
from scripts.seed import deep_diff
from tests.app_fixtures import client, db_session, login_tokens, make_user, test_db  # noqa: F401
from tests.content_fixtures import fixtures, seeded  # noqa: F401

pytestmark = pytest.mark.integration

# 2026-08-05 발행 상태 전환 — math/ml은 published(편집 잠김), 데모 cv는 폐기(draft).
# 편집 가능(미발행) 기준은 MVP 범위 밖이라 in_review로 남은 programming 트랙으로 옮겼다.
EDITABLE_LESSON = "programming.ai-era-coding"  # in_review, 개념 전용(flow 기반) 6절
PUBLISHED_LESSON = "math.data-representation"  # published — 편집 잠금 대상


@pytest.fixture
def content_dir(tmp_path, monkeypatch):
    """git dual-write 대상을 tmp로 리다이렉트(실제 콘텐츠 파일 보호)."""
    monkeypatch.setattr(get_settings(), "content_dir", str(tmp_path))
    return tmp_path


def _concept(fx, lesson_id=EDITABLE_LESSON):
    bundle = next(b for b in fx["content_lessons"] if b["lesson"]["lesson_id"] == lesson_id)
    return copy.deepcopy(bundle["concept"])


async def _auth(client, email, password="ssenbai-dev"):
    tokens = await login_tokens(client, email, password)
    return {"Authorization": f"Bearer {tokens['access_token']}"}


def _exported_path(base: Path, lesson_id: str) -> Path:
    """git dual-write 경로 — slug를 따로 받지 않고 lesson_id에서 판다.

    슬러그를 인자로 받던 때는 기준 레슨을 바꿀 때마다 호출부 6곳이 함께
    어긋났다(2026-08-05 발행 전환에서 실제로 깨졌다)."""
    track, slug = lesson_id.split(".", 1)
    return base / track / slug / "concept.json"


# ---------- 저장 성공 + 응답 shape + git dual-write ----------

async def test_edit_success_response_and_export(client, db_session, seeded, content_dir):
    headers = await _auth(client, "instructor@ssenbai.dev")
    concept = _concept(seeded)
    # 편집 대상 텍스트 필드(flow text.body_md) 수정
    concept["sections"][0]["body"]["flow"][0]["body_md"] += "  \n**추가 문장.**"

    res = await client.put(
        f"/lessons/{EDITABLE_LESSON}/concept", json={"concept": concept}, headers=headers
    )
    assert res.status_code == 200, res.text
    body = res.json()
    # 응답 shape (ConceptEditResponse)
    assert body["lesson_id"] == EDITABLE_LESSON
    assert body["status"] == "in_review"  # 편집으로 불변
    assert body["content_version"] == 1  # 미증분
    assert body["updated_at"]  # 잠금 토큰
    assert deep_diff(body["concept"], concept) == []  # 저장 문서 에코

    # git dual-write — 파일 내용이 직렬화 규약과 바이트 동일
    path = _exported_path(content_dir, EDITABLE_LESSON)
    assert path.is_file()
    assert path.read_text(encoding="utf-8") == _serialize_concept(concept)
    assert deep_diff(json.loads(path.read_text(encoding="utf-8")), concept) == []

    # 감사 로그 적재
    rows = (
        await db_session.scalars(
            select(AuditLog).where(AuditLog.action == "content_edited")
        )
    ).all()
    assert any(r.resource == f"lesson:{EDITABLE_LESSON}" for r in rows)


# ---------- 미변경 concept 왕복 무손실 ----------

async def test_unchanged_concept_roundtrip_lossless(client, seeded, content_dir):
    headers = await _auth(client, "instructor@ssenbai.dev")
    original = _concept(seeded)
    res = await client.put(
        f"/lessons/{EDITABLE_LESSON}/concept", json={"concept": original}, headers=headers
    )
    assert res.status_code == 200, res.text
    path = _exported_path(content_dir, EDITABLE_LESSON)
    assert deep_diff(json.loads(path.read_text(encoding="utf-8")), original) == []


# ---------- 403: learner ----------

async def test_learner_forbidden(client, db_session, seeded, content_dir):
    await make_user(db_session, "edit-learner@t.dev", role="learner")
    headers = await _auth(client, "edit-learner@t.dev", password="pw-test-1234")
    res = await client.put(
        f"/lessons/{EDITABLE_LESSON}/concept", json={"concept": _concept(seeded)}, headers=headers
    )
    assert res.status_code == 403
    assert res.json()["error"]["code"] == "FORBIDDEN"
    # 파일 미생성(저장 미수행)
    assert not _exported_path(content_dir, EDITABLE_LESSON).exists()


async def test_anonymous_unauthorized(client, seeded, content_dir):
    res = await client.put(
        f"/lessons/{EDITABLE_LESSON}/concept", json={"concept": _concept(seeded)}
    )
    assert res.status_code == 401
    assert res.json()["error"]["code"] == "UNAUTHORIZED"


# ---------- 409: 상태 가드(published) ----------

async def test_published_edit_forbidden_status(client, seeded, content_dir):
    headers = await _auth(client, "instructor@ssenbai.dev")
    concept = _concept(seeded, PUBLISHED_LESSON)
    res = await client.put(
        f"/lessons/{PUBLISHED_LESSON}/concept", json={"concept": concept}, headers=headers
    )
    assert res.status_code == 409
    err = res.json()["error"]
    assert err["code"] == "EDIT_FORBIDDEN_STATUS"
    assert err["detail"]["status"] == "published"


# ---------- 409: 낙관적 잠금 충돌 / 정상 잠금 ----------

async def test_conflict_stale_token(client, seeded, content_dir):
    headers = await _auth(client, "instructor@ssenbai.dev")
    res = await client.put(
        f"/lessons/{EDITABLE_LESSON}/concept",
        json={"concept": _concept(seeded), "expected_updated_at": "2020-01-01T00:00:00+00:00"},
        headers=headers,
    )
    assert res.status_code == 409
    err = res.json()["error"]
    assert err["code"] == "EDIT_CONFLICT"
    assert "updated_at" in err["detail"]  # 현재 토큰 안내


async def test_matching_token_succeeds(client, seeded, content_dir):
    headers = await _auth(client, "instructor@ssenbai.dev")
    # 편집자는 GET에서 metadata.updated_at(잠금 토큰) 노출받음
    meta = (await client.get(f"/lessons/{EDITABLE_LESSON}", headers=headers)).json()["metadata"]
    token = meta["updated_at"]
    assert token
    res = await client.put(
        f"/lessons/{EDITABLE_LESSON}/concept",
        json={"concept": _concept(seeded), "expected_updated_at": token},
        headers=headers,
    )
    assert res.status_code == 200, res.text
    # 응답 updated_at은 다음 저장 토큰(이전과 달라짐)
    assert res.json()["updated_at"] != token


async def test_learner_get_lesson_has_no_lock_token(client, db_session, seeded):
    """잠금 토큰은 편집 권한자에게만 — 학습자/비인증 응답은 픽스처 동형(updated_at 부재)."""
    res = await client.get(f"/lessons/{PUBLISHED_LESSON}")  # published, anonymous
    assert res.status_code == 200
    assert "updated_at" not in res.json()["metadata"]


# ---------- 422: 구조 검증 ----------

async def test_invalid_schema_version(client, seeded, content_dir):
    headers = await _auth(client, "instructor@ssenbai.dev")
    concept = _concept(seeded)
    concept["schema_version"] = "concept.v2"
    res = await client.put(
        f"/lessons/{EDITABLE_LESSON}/concept", json={"concept": concept}, headers=headers
    )
    assert res.status_code == 422
    err = res.json()["error"]
    assert err["code"] == "CONCEPT_INVALID"
    assert any("schema_version" in v for v in err["detail"]["violations"])


async def test_flow_legacy_exclusivity_violation(client, seeded, content_dir):
    """flow가 있는 섹션에 body.body_md 공존 → 422 (§8-13-1)."""
    headers = await _auth(client, "instructor@ssenbai.dev")
    concept = _concept(seeded)
    concept["sections"][0]["body"]["body_md"] = "레거시 본문과 flow 공존(금지)"
    res = await client.put(
        f"/lessons/{EDITABLE_LESSON}/concept", json={"concept": concept}, headers=headers
    )
    assert res.status_code == 422
    violations = res.json()["error"]["detail"]["violations"]
    assert any("body.body_md" in v for v in violations)


async def test_empty_sections_rejected(client, seeded, content_dir):
    headers = await _auth(client, "instructor@ssenbai.dev")
    res = await client.put(
        f"/lessons/{EDITABLE_LESSON}/concept",
        json={"concept": {"schema_version": "concept.v1", "sections": []}},
        headers=headers,
    )
    assert res.status_code == 422
    assert any("sections" in v for v in res.json()["error"]["detail"]["violations"])


async def test_flow_block_bad_type_rejected(client, seeded, content_dir):
    headers = await _auth(client, "instructor@ssenbai.dev")
    concept = _concept(seeded)
    concept["sections"][0]["body"]["flow"][0] = {"type": "banana", "body_md": "x"}
    res = await client.put(
        f"/lessons/{EDITABLE_LESSON}/concept", json={"concept": concept}, headers=headers
    )
    assert res.status_code == 422
    assert any("type" in v for v in res.json()["error"]["detail"]["violations"])


# ---------- collapse(접기 영역) 블록 — §3.2 / §8-13-0 ----------

_COLLAPSE = {
    "type": "collapse",
    "title": "더 깊이 — 유도 과정",
    "default_open": False,
    "blocks": [{"type": "text", "body_md": "접혀 있는 심화 설명입니다."}],
}


async def test_collapse_block_accepted(client, seeded, content_dir):
    """collapse 블록(title + blocks[]) 저장 200 + 파일 왕복 보존."""
    headers = await _auth(client, "instructor@ssenbai.dev")
    concept = _concept(seeded)
    concept["sections"][0]["body"]["flow"].append(json.loads(json.dumps(_COLLAPSE)))
    res = await client.put(
        f"/lessons/{EDITABLE_LESSON}/concept", json={"concept": concept}, headers=headers
    )
    assert res.status_code == 200, res.text
    saved = res.json()["concept"]["sections"][0]["body"]["flow"][-1]
    assert saved["type"] == "collapse"
    assert saved["title"] == "더 깊이 — 유도 과정"
    assert saved["blocks"][0]["body_md"] == "접혀 있는 심화 설명입니다."
    # 정준 키 순서(type→title→default_open→blocks)로 export
    exported = json.loads(
        _exported_path(content_dir, EDITABLE_LESSON).read_text()
    )
    block = exported["sections"][0]["body"]["flow"][-1]
    assert list(block.keys()) == ["type", "title", "default_open", "blocks"]


async def test_collapse_without_blocks_rejected(client, seeded, content_dir):
    """내용 없는 접기(blocks 빈 배열) → 422."""
    headers = await _auth(client, "instructor@ssenbai.dev")
    concept = _concept(seeded)
    concept["sections"][0]["body"]["flow"].append({**_COLLAPSE, "blocks": []})
    res = await client.put(
        f"/lessons/{EDITABLE_LESSON}/concept", json={"concept": concept}, headers=headers
    )
    assert res.status_code == 422
    assert any("blocks" in v for v in res.json()["error"]["detail"]["violations"])


async def test_collapse_without_title_rejected(client, seeded, content_dir):
    headers = await _auth(client, "instructor@ssenbai.dev")
    concept = _concept(seeded)
    concept["sections"][0]["body"]["flow"].append({**_COLLAPSE, "title": ""})
    res = await client.put(
        f"/lessons/{EDITABLE_LESSON}/concept", json={"concept": concept}, headers=headers
    )
    assert res.status_code == 422
    assert any("title" in v for v in res.json()["error"]["detail"]["violations"])


async def test_nested_collapse_rejected(client, seeded, content_dir):
    """접기 안의 접기 → 422 (깊이 1 고정, §8-13-0)."""
    headers = await _auth(client, "instructor@ssenbai.dev")
    concept = _concept(seeded)
    concept["sections"][0]["body"]["flow"].append(
        {**_COLLAPSE, "blocks": [json.loads(json.dumps(_COLLAPSE))]}
    )
    res = await client.put(
        f"/lessons/{EDITABLE_LESSON}/concept", json={"concept": concept}, headers=headers
    )
    assert res.status_code == 422
    violations = res.json()["error"]["detail"]["violations"]
    assert any("blocks[0].type" in v for v in violations), violations


# ---------- 422: 제한 스타일 스팬 게이트 (§3.2 / §8-16) ----------

# 허용 3종: color(primary|emphasis|muted)·size(small|large)·align(문단 단일 래퍼)
_ALLOWED_SPANS = (
    '<span data-color="primary">핵심</span> 개념과 '
    '<span data-size="large">중요한 수식</span>을 정리합니다.  \n'
    '<span data-align="center">가운데 정렬 문단</span>'
)


async def test_allowed_style_spans_pass(client, seeded, content_dir):
    """디자인 토큰 enum 스팬 3종(color/size/align)은 통과(저장 200)."""
    headers = await _auth(client, "instructor@ssenbai.dev")
    concept = _concept(seeded)
    concept["sections"][0]["body"]["flow"][0]["body_md"] += "  \n" + _ALLOWED_SPANS
    res = await client.put(
        f"/lessons/{EDITABLE_LESSON}/concept", json={"concept": concept}, headers=headers
    )
    assert res.status_code == 200, res.text


async def test_math_inequality_not_false_positive(client, seeded, content_dir):
    """산문 속 수식 `$x < span$`/`$a<b$`는 태그가 아니므로 오탐 반려하지 않음."""
    headers = await _auth(client, "instructor@ssenbai.dev")
    concept = _concept(seeded)
    concept["sections"][0]["body"]["flow"][0]["body_md"] += (
        "  \n부등식 $x < span$ 과 $a<b$ 는 태그가 아닙니다."
    )
    res = await client.put(
        f"/lessons/{EDITABLE_LESSON}/concept", json={"concept": concept}, headers=headers
    )
    assert res.status_code == 200, res.text


@pytest.mark.parametrize(
    "bad_md",
    [
        pytest.param('<span style="color:red">x</span>', id="style-attr"),
        pytest.param('<font color="red">x</font>', id="font-tag"),
        pytest.param('<span data-color="red">x</span>', id="non-enum-value"),
        pytest.param('<span data-color="#ff0000">x</span>', id="hex-literal"),
    ],
)
async def test_restricted_span_rejected(client, seeded, content_dir, bad_md):
    headers = await _auth(client, "instructor@ssenbai.dev")
    concept = _concept(seeded)
    concept["sections"][0]["body"]["flow"][0]["body_md"] = bad_md
    res = await client.put(
        f"/lessons/{EDITABLE_LESSON}/concept", json={"concept": concept}, headers=headers
    )
    assert res.status_code == 422, res.text
    err = res.json()["error"]
    assert err["code"] == "CONCEPT_INVALID"
    violations = err["detail"]["violations"]
    # 위반 위치가 산문 md 필드 경로(flow[0].body_md)로 지목됨
    assert any("flow[0].body_md" in vv for vv in violations), violations
    # 파일 미생성(검증 실패 → 저장 미수행)
    assert not _exported_path(content_dir, EDITABLE_LESSON).exists()


# ---------- 정준 키 순서 (FINDING-1 회귀 — JSONB 순서 스크램블 방어) ----------

def _scramble(node):
    """dict 키 순서를 재귀적으로 역순 재배열(JSONB 정규화 순서 모사 — 의미 무변경)."""
    if isinstance(node, dict):
        return {k: _scramble(node[k]) for k in reversed(list(node.keys()))}
    if isinstance(node, list):
        return [_scramble(x) for x in node]
    return node


async def test_scrambled_key_order_exports_canonical(client, seeded, content_dir):
    """뒤섞인 키 순서 PUT → export 파일은 정준 순서(저작 파일과 바이트 동일) + 멱등."""
    headers = await _auth(client, "instructor@ssenbai.dev")
    original = _concept(seeded)  # 저작 파일 = 정준 순서(일회 정규화 완료)
    scrambled = _scramble(copy.deepcopy(original))
    assert list(scrambled.keys()) != list(original.keys())  # 실제로 뒤섞였는지 확인

    res = await client.put(
        f"/lessons/{EDITABLE_LESSON}/concept", json={"concept": scrambled}, headers=headers
    )
    assert res.status_code == 200, res.text

    path = _exported_path(content_dir, EDITABLE_LESSON)
    exported = path.read_text(encoding="utf-8")
    # 입력 키 순서와 무관하게 정준 직렬화와 바이트 동일(= 한 글자 편집이 최소 diff)
    assert exported == _serialize_concept(original)
    # 멱등: export를 다시 PUT해도 파일 불변
    res2 = await client.put(
        f"/lessons/{EDITABLE_LESSON}/concept",
        json={"concept": json.loads(exported)},
        headers=headers,
    )
    assert res2.status_code == 200
    assert path.read_text(encoding="utf-8") == exported
    # 응답 에코도 정규화 반영(shared-types: "서버 정규화 반영")
    assert list(res2.json()["concept"].keys()) == ["schema_version", "sections"]


def test_normalizer_preserves_unknown_keys_and_is_lossless(fixtures):
    """알 수 없는 키 보존(전방호환) + 정규화 deep-diff==0(의미 무변경) + 멱등."""
    doc = _concept(fixtures)
    doc["x_future_top"] = {"b": 1, "a": 2}
    doc["sections"][0]["x_future_section"] = ["keep"]
    scrambled = _scramble(copy.deepcopy(doc))

    normalized = normalize_concept_key_order(scrambled)
    assert deep_diff(normalized, doc) == []  # 의미 무변경(알 수 없는 키 포함 무손실)
    # 정준 키 우선, 알 수 없는 키는 삭제 없이 정준 키들 뒤에 보존
    assert list(normalized.keys()) == ["schema_version", "sections", "x_future_top"]
    # 알 수 없는 dict 내부는 입력(스크램블본)의 상대 순서 그대로 보존(재정렬 안 함)
    assert list(normalized["x_future_top"].keys()) == list(scrambled["x_future_top"].keys())
    assert normalized["sections"][0]["x_future_section"] == ["keep"]
    # 멱등
    assert normalize_concept_key_order(normalized) == normalized
