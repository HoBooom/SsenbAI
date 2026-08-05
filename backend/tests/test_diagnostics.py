"""F-DIAG-001 검증: 진단 세션(익명 e2e·리댁션·결정론 채점·claim)·퍼널 이벤트·시드 게이트.

계약: api-spec §8 · db-schema 0010 · shared-types 진단 타입.
"""

import copy

import pytest
from sqlalchemy import select, update

from app.domains.curriculum.models import Lesson
from app.domains.diagnostics import scoring
from app.domains.diagnostics.models import DiagnosticResponse, FunnelEvent
from scripts.seed import seed_assessments, validate_assessment_items
from tests.app_fixtures import client, db_session, login_tokens, make_user, test_db  # noqa: F401
from tests.content_fixtures import fixtures, seeded  # noqa: F401

pytestmark = pytest.mark.integration

PHONE = "010-1234-5678"


# ---------- 최소 뱅크 픽스처 (assessment.v1 동형 — 실제 뱅크는 병렬 저작 중) ----------

UNPUBLISHED_LESSON = "math.probability-statistics"


def _item(key, item_type, correct_id, *, binds=None, tags, stimulus=None, gap=None):
    options = []
    for oid in ("a", "b", "c"):
        opt = {"id": oid, "body_md": f"{key} 선택지 {oid}입니다.", "correct": oid == correct_id}
        if oid != correct_id:
            opt["explanation_md"] = f"{key} {oid}는 흔한 오개념이라 적절하지 않습니다."
        options.append(opt)
    return {
        "id": key,
        "usage": ["diagnostic"],
        "item_type": item_type,
        "difficulty": "medium",
        "concept_tags": tags,
        "gap_tag": gap,
        "binds_lesson": binds,
        "stem_md": f"{key} 문항 줄기입니다.",
        "stimulus": stimulus,
        "answer_format": "single_choice",
        "options": options,
        "block_placement": None,
        "explanation_md": f"{key} 종합 해설입니다.",
        "status": "published",
        "content_version": 1,
    }


BANK = {
    "schema_version": "assessment.v1",
    "bank": "diag-core-v1",
    "items": [
        _item("diag-t-001", "math_model_link", "a",
              binds="math.linear-algebra-numerics", tags=["math.rank"]),
        _item("diag-t-002", "math_model_link", "b",
              tags=["math.gradient"]),  # binds 없음 → key_concepts 폴백
        _item("diag-t-003", "code_reading", "c", binds="math.optimization",
              tags=["math.sgd"], gap="SGD 학습률",  # 뱅크 gap_tag 문안 서빙 검증
              stimulus={"code": "x = np.arange(3)", "language": "python"}),
        _item("diag-t-004", "code_reading", "a",
              binds="math.data-representation", tags=["math.vector"]),
        _item("diag-t-005", "data_eval_judgment", "b",
              tags=["ml.no-such-concept"]),  # 폴백 실패 → recommended_lesson null
        _item("diag-t-006", "ai_code_verification", "c",
              binds="math.transformer-math", tags=["math.q-k-v"]),
        _item("diag-t-007", "next_prompt_choice", "a",
              binds="math.generalization-high-dim", tags=["math.overfitting"]),
        # pipeline_judgment 부재 → areas에 total 0으로 고정 반환 검증
    ],
}

# 채점 계획: 001·002·004·006 정답, 003·005·007 오답 → readiness = round(100*4/7) = 57
ANSWER_PLAN = {
    "diag-t-001": "a", "diag-t-002": "b", "diag-t-003": "a",  # 003 오답
    "diag-t-004": "a", "diag-t-005": "a",                      # 005 오답
    "diag-t-006": "c", "diag-t-007": "b",                      # 007 오답
}


@pytest.fixture
async def diag_seeded(db_session, seeded):
    await seed_assessments(db_session, banks=[copy.deepcopy(BANK)])
    await db_session.commit()
    return seeded


async def _start_anon(client, scope="full", length=15):
    """F-DIAG-002: 출제는 과목 풀에서 랜덤 — 픽스처(7문항)는 몫보다 작아 전량 출제된다."""
    res = await client.post("/diagnostics/sessions", json={"scope": scope, "length": length})
    assert res.status_code == 201, res.text
    return res.json()


def _keys(session_doc):
    """출제 순서는 무작위다(§8.7.2) — 집합으로 본다."""
    return {i["item_key"] for i in session_doc["items"]}


ALL_KEYS = {f"diag-t-00{n}" for n in range(1, 8)}


def _answers(session_doc):
    return {
        "answers": [
            {"item_id": item["id"], "option_id": ANSWER_PLAN[item["item_key"]]}
            for item in session_doc["items"]
        ]
    }


async def _register(client, email):
    res = await client.post(
        "/auth/register",
        json={"email": email, "password": "pw-new-1234", "phone": PHONE,
            "is_worker": True,
            "is_university_student": False,
        },
    )
    assert res.status_code == 201, res.text
    return {"Authorization": f"Bearer {res.json()['access_token']}"}


# ---------- ① 익명 e2e ----------

async def test_anon_start_redacts_answers(client, diag_seeded):
    doc = await _start_anon(client)
    assert doc["anon_token"].startswith("dg_")
    assert _keys(doc) == ALL_KEYS  # 풀(7) < 요청(15) → 전량 출제
    assert doc["scope"] == "full" and doc["scope_label"] == "전체 진단"
    assert doc["item_count"] == 7
    for item in doc["items"]:
        for opt in item["options"]:
            assert set(opt) == {"id", "body_md"}  # correct·explanation_md 필드 자체가 없음
        assert "explanation_md" not in item
    stim = next(i for i in doc["items"] if i["item_key"] == "diag-t-003")["stimulus"]
    assert stim["code"] == "x = np.arange(3)" and stim["language"] == "python"


async def test_anon_submit_scores_and_result(client, db_session, diag_seeded, monkeypatch):
    from app.core.config import get_settings

    # 픽스처 math 레슨은 in_review — 추천 후보 게이트를 개발 게이트로 명시 고정
    # (환경 .env 유무와 무관하게 결정론 검증)
    monkeypatch.setattr(get_settings(), "diag_include_in_review", True)
    doc = await _start_anon(client)
    headers = {"X-Diagnostic-Token": doc["anon_token"]}

    res = await client.post(
        f"/diagnostics/sessions/{doc['session_id']}/responses",
        json=_answers(doc), headers=headers,
    )
    assert res.status_code == 200, res.text
    result = res.json()

    assert result["readiness_pct"] == 57  # round(100*4/7) 균등 가중
    assert result["claimed"] is False
    assert result["completed_at"]
    assert result["scope"] == "full" and result["item_count"] == 7

    # 익명 = 잠금(§8.7.4) — 오답 해설·로드맵은 서버가 지우고 가려진 개수만 알려 준다
    assert result["locked"] is True
    assert result["locked_counts"] == {"explanations": 3, "roadmap_steps": 3}
    assert result["roadmap"] == [] and result["recommended_start"] is None
    for entry in result["review"]:
        if entry["correct"]:
            continue
        assert "correct_option" not in entry and "explanation_md" not in entry
        assert "explanation_md" not in entry["chosen_option"]

    # 과목별 점수 — 픽스처는 math 6문항 + ml 1문항(diag-t-005 태그가 ml.*)
    by_subject = {s["subject"]: s for s in result["subjects"]}
    assert by_subject["math"]["total"] == 6 and by_subject["math"]["correct"] == 4
    assert by_subject["ml"] == {
        "subject": "ml", "label": "기계학습", "correct": 0, "total": 1, "pct": 0
    }

    # 잠금은 열람만 막는다 — 강·약점 요약은 무료 (§8.7.4)
    assert {g["label"] for g in result["weaknesses"]}  # 오답이 있으니 비어 있지 않다

    areas = {a["item_type"]: a for a in result["areas"]}
    assert len(result["areas"]) == 6  # 6영역 항상 고정
    assert areas["math_model_link"] == {
        "item_type": "math_model_link", "label": "수학-모델 연결",
        "correct": 2, "total": 2, "pct": 100,
    }
    assert (areas["code_reading"]["correct"], areas["code_reading"]["total"]) == (1, 2)
    assert areas["pipeline_judgment"] == {  # 뱅크에 없는 유형 — total 0 고정
        "item_type": "pipeline_judgment", "label": "실무 파이프라인 판단",
        "correct": 0, "total": 0, "pct": 0,
    }

    review = {r["item_id"]: r for r in result["review"]}
    by_key = {i["item_key"]: i["id"] for i in doc["items"]}
    wrong = review[by_key["diag-t-003"]]
    assert wrong["correct"] is False
    assert wrong["gap_tag"] == "SGD 학습률"  # 오답 → 뱅크 gap_tag 문안(잠금 대상 아님)
    assert wrong["chosen_option"]["id"] == "a"
    assert wrong["recommended_lesson"]["lesson_id"] == "math.optimization"

    right = review[by_key["diag-t-001"]]
    assert right["correct"] is True and right["gap_tag"] is None
    assert right["explanation_md"]  # 맞힌 문항의 해설은 무료로 공개된다

    fallback = review[by_key["diag-t-002"]]  # binds 없음 → key_concepts 매칭 폴백
    assert fallback["recommended_lesson"]["lesson_id"] == "math.functions-and-differentiation"
    unmatched = review[by_key["diag-t-005"]]  # 매칭 불가 → null
    assert unmatched["recommended_lesson"] is None
    assert unmatched["gap_tag"] == "ml.no-such-concept"  # gap_tag 부재 → concept_tags[0] 폴백

    # 결과 재조회 = 저장된 result 동일 shape(<1s 단일 read)
    res = await client.get(
        f"/diagnostics/sessions/{doc['session_id']}/result", headers=headers
    )
    assert res.status_code == 200
    assert res.json() == result

    # ---- 로그인(귀속) 시 잠금 해제 — 해설·로드맵이 복원된다 (§8.7.4) ----
    auth = await _register(client, "diag-unlock@t.dev")
    res = await client.post(
        f"/diagnostics/sessions/{doc['session_id']}/claim",
        json={"anon_token": doc["anon_token"]}, headers=auth,
    )
    assert res.status_code == 200, res.text
    opened = res.json()
    assert opened["locked"] is False
    assert opened["locked_counts"] == {"explanations": 0, "roadmap_steps": 0}

    opened_review = {r["item_id"]: r for r in opened["review"]}
    wrong_open = opened_review[by_key["diag-t-003"]]
    assert "오개념" in wrong_open["chosen_option"]["explanation_md"]  # 왜 아닌지 해설
    assert wrong_open["correct_option"] == {
        "id": "c", "body_md": "diag-t-003 선택지 c입니다."
    }
    assert wrong_open["explanation_md"] == "diag-t-003 종합 해설입니다."

    # 로드맵 = 오답(003·005·007) 묶음. 오답 수 동률이라 커리큘럼 순서 오름차순.
    assert [s["step"] for s in opened["roadmap"]] == [1, 2, 3]
    assert all(s["wrong_count"] == 1 for s in opened["roadmap"])
    assert opened["roadmap"][0]["lesson_id"] == "math.optimization"
    assert "오답 1개" in opened["roadmap"][0]["reason"]
    # ml 전용 태그 문항(005)은 갈 레슨이 없다 → lesson_id null + 준비 중 문안
    ml_step = next(s for s in opened["roadmap"] if s["subject"] == "ml")
    assert ml_step["lesson_id"] is None and "준비 중" in ml_step["reason"]

    # 추천 시작점 = 로드맵에서 학습 가능한 첫 단계
    assert opened["recommended_start"]["lesson_id"] == "math.optimization"
    assert opened["recommended_start"]["track"] == "math"
    assert opened["recommended_start"]["level"] == "L1"
    assert opened["recommended_start"]["title"]

    # 문항별 응답 영속(diagnostic_responses)
    rows = (await db_session.scalars(select(DiagnosticResponse))).all()
    assert sum(1 for r in rows if str(r.session_id) == doc["session_id"]) == 7


async def test_in_review_items_not_served_by_default(client, db_session, diag_seeded, monkeypatch):
    """서빙 게이트: diag_include_in_review 기본값 False → in_review 문항 미출제.

    (개발 편의로 backend/.env가 SSENBAI_DIAG_INCLUDE_IN_REVIEW=true를 켤 수 있어,
    프로덕션 기본 동작은 monkeypatch로 명시 고정해 검증한다.)
    """
    from app.core.config import Settings, get_settings

    assert Settings(_env_file=None).diag_include_in_review is False  # 모델 기본값 = False

    pending = _item("diag-t-900", "pipeline_judgment", "a", tags=["ml.data-drift"])
    pending["status"] = "in_review"
    await seed_assessments(
        db_session, banks=[{"schema_version": "assessment.v1", "bank": "diag-core-v1",
                            "items": copy.deepcopy(BANK["items"]) + [pending]}]
    )
    await db_session.commit()

    monkeypatch.setattr(get_settings(), "diag_include_in_review", False)
    doc = await _start_anon(client)
    assert _keys(doc) == ALL_KEYS  # in_review(900) 미출제 — 프로덕션 발행 게이트

    monkeypatch.setattr(get_settings(), "diag_include_in_review", True)
    doc2 = await client.post("/diagnostics/sessions", json={"scope": "full", "length": 15})
    assert doc2.status_code == 201
    assert "diag-t-900" in _keys(doc2.json())  # 개발 게이트 개방 시 출제


async def test_recommendation_excludes_unlearnable_lessons(client, db_session, diag_seeded, monkeypatch):
    """추천 후보 = 학습 가능한 레슨만(QA 리포트 리스크 4).

    픽스처(2026-08-05 발행 전환 반영): math는 published, programming은 in_review,
    ml.training-loop-optimization은 draft 스텁(key_concepts 폴백 매칭 대상이나 콘텐츠 없음).
    - 콘텐츠 없는 스텁만 가리키는 문항 → 게이트와 무관하게 recommended_lesson null
    - 미발행(in_review) 레슨 문항 → 게이트 개방 시만 추천, 프로덕션 게이트에서는 제외
    - 발행된 math 문항 → 두 경우 모두 추천
    """
    from app.core.config import get_settings

    bank = {
        "schema_version": "assessment.v1",
        "bank": "diag-core-v1",
        "items": [
            _item("diag-t-950", "math_model_link", "a",
                  binds="math.optimization", tags=["math.sgd"]),
            # draft ml 레슨(key_concepts 매칭됨)만 가리키는 문항 — 추천 금지
            _item("diag-t-951", "data_eval_judgment", "a",
                  tags=["ml.train-val-split", "ml.overfitting-x"]),
            # 미발행 레슨 — 프로덕션 게이트에서만 후보에서 빠져야 한다
            _item("diag-t-952", "code_reading", "a",
                  binds=UNPUBLISHED_LESSON, tags=["math.probability"]),
        ],
    }
    await seed_assessments(db_session, banks=[copy.deepcopy(bank)])
    # 게이트 의미를 보려면 미발행 레슨이 하나 필요하다. 2026-08-05 발행 전환으로
    # math/ml이 모두 published가 됐으므로 이 테스트 안에서만 한 레슨을 내린다
    # (진단 과목 풀은 math/ml/dl/llm/mlops뿐이라 programming 트랙은 출제되지 않는다).
    await db_session.execute(
        update(Lesson)
        .where(Lesson.lesson_id == UNPUBLISHED_LESSON)
        .values(status="in_review")
    )
    await db_session.commit()

    # 추천 규칙 자체를 보는 테스트다 — 잠금(§8.7.4)이 recommended_start를 지워
    # 검증을 무력화하지 않도록 로그인 세션으로 응시한다.
    auth = await _register(client, "diag-recommend@t.dev")

    async def _run(scope="full"):
        res = await client.post(
            "/diagnostics/sessions", json={"scope": scope, "length": 15}, headers=auth
        )
        assert res.status_code == 201, res.text
        started = res.json()
        res = await client.post(
            f"/diagnostics/sessions/{started['session_id']}/responses",
            json={  # 전부 오답(정답 a → b 제출)
                "answers": [{"item_id": i["id"], "option_id": "b"} for i in started["items"]]
            },
            headers=auth,
        )
        assert res.status_code == 200, res.text
        return started, res.json()

    monkeypatch.setattr(get_settings(), "diag_include_in_review", True)
    doc, result = await _run()
    assert result["locked"] is False  # 로그인 세션은 잠금 없음
    review = {r["item_id"]: r for r in result["review"]}
    by_key = {i["item_key"]: i["id"] for i in doc["items"]}

    # math 문항(오답) → in_review math 레슨 추천 유지(개발 게이트 개방 시)
    assert review[by_key["diag-t-950"]]["recommended_lesson"]["lesson_id"] == "math.optimization"
    # ml 전용 태그 문항 → draft 스텁 매칭 배제 → null(프론트 /curriculum 폴백)
    assert review[by_key["diag-t-951"]]["recommended_lesson"] is None
    # recommended_start = 로드맵에서 학습 가능한 첫 단계 = math 레슨
    assert result["recommended_start"]["lesson_id"] == "math.optimization"
    assert result["recommended_start"]["track"] == "math"
    # 갈 레슨이 없는 오답도 로드맵에서 사라지지 않는다 — 과목 덩어리로 남는다
    assert any(s["lesson_id"] is None for s in result["roadmap"])

    # 게이트 개방 시에는 미발행 레슨도 추천 후보다
    assert review[by_key["diag-t-952"]]["recommended_lesson"]["lesson_id"] == UNPUBLISHED_LESSON

    # 프로덕션 기본 게이트(published만) — 발행된 math는 남고 미발행 레슨만 빠진다.
    monkeypatch.setattr(get_settings(), "diag_include_in_review", False)
    doc2, result2 = await _run()
    review2 = {r["item_id"]: r for r in result2["review"]}
    by_key2 = {i["item_key"]: i["id"] for i in doc2["items"]}
    assert review2[by_key2["diag-t-950"]]["recommended_lesson"]["lesson_id"] == "math.optimization"
    assert review2[by_key2["diag-t-951"]]["recommended_lesson"] is None  # draft 스텁
    assert review2[by_key2["diag-t-952"]]["recommended_lesson"] is None  # in_review
    assert result2["recommended_start"]["lesson_id"] == "math.optimization"


async def test_result_before_completion_409(client, diag_seeded):
    doc = await _start_anon(client)
    res = await client.get(
        f"/diagnostics/sessions/{doc['session_id']}/result",
        headers={"X-Diagnostic-Token": doc["anon_token"]},
    )
    assert res.status_code == 409
    assert res.json()["error"]["code"] == "SESSION_NOT_COMPLETED"


async def test_scope_and_length_guards(client, diag_seeded):
    """F-DIAG-002 §8.7.6 — 미등록/상세 미제공 과목과 허용 외 문항 수는 422."""
    res = await client.post("/diagnostics/sessions", json={"scope": "no-such-subject"})
    assert res.status_code == 422
    assert res.json()["error"]["code"] == "DIAG_SCOPE_INVALID"

    # dl은 레지스트리에 있지만 detail_enabled=False(레슨 미저작) — 상세 진단 불가
    res = await client.post("/diagnostics/sessions", json={"scope": "dl", "length": 15})
    assert res.status_code == 422
    assert res.json()["error"]["code"] == "DIAG_SCOPE_INVALID"

    res = await client.post("/diagnostics/sessions", json={"scope": "full", "length": 20})
    assert res.status_code == 422
    assert res.json()["error"]["code"] == "DIAG_LENGTH_INVALID"


async def test_subject_scope_serves_only_that_subject(client, diag_seeded):
    """과목별 상세 진단 — 해당 과목 풀만 출제(§8.7.2)."""
    doc = await _start_anon(client, scope="math", length=15)
    assert doc["scope"] == "math"
    assert doc["scope_label"] == "수학 for 인공지능 상세 진단"
    assert _keys(doc) == ALL_KEYS - {"diag-t-005"}  # 005만 ml 태그
    assert doc["item_count"] == 6


async def test_subjects_availability(client, diag_seeded):
    """GET /diagnostics/subjects — 인트로 카드·길이 버튼의 근거(§8.7.5)."""
    res = await client.get("/diagnostics/subjects")
    assert res.status_code == 200, res.text
    doc = res.json()
    by_key = {s["subject"]: s for s in doc["subjects"]}
    assert [s["subject"] for s in doc["subjects"]] == ["math", "ml", "dl", "llm", "mlops"]
    # MVP 학습 가능 교과목 = 상세 진단 제공 과목
    assert by_key["math"]["detail_enabled"] is True and by_key["ml"]["detail_enabled"] is True
    assert by_key["dl"]["detail_enabled"] is False
    assert by_key["math"]["available"] == 6 and by_key["ml"]["available"] == 1
    assert by_key["math"]["lengths"] == []  # 픽스처 풀(6) < 15 → 길이 버튼 비활성
    assert doc["full"]["available"] == 7


async def test_answers_invalid_422(client, diag_seeded):
    doc = await _start_anon(client)
    headers = {"X-Diagnostic-Token": doc["anon_token"]}
    url = f"/diagnostics/sessions/{doc['session_id']}/responses"
    good = _answers(doc)["answers"]

    for bad in (
        good[:-1],                                                  # 문항 누락
        good + [good[0]],                                           # 중복 item_id
        [{**good[0], "option_id": "zz"}] + good[1:],                # 미존재 option_id
        [{**a, "item_id": doc["session_id"]} for a in good],        # 미존재 item_id
    ):
        res = await client.post(url, json={"answers": bad}, headers=headers)
        assert res.status_code == 422, res.text
        assert res.json()["error"]["code"] == "ANSWERS_INVALID"


# ---------- ② 가입 → claim ----------

async def test_claim_flow_and_repeat_sessions(client, diag_seeded):
    doc = await _start_anon(client)
    token_headers = {"X-Diagnostic-Token": doc["anon_token"]}
    sid = doc["session_id"]
    res = await client.post(
        f"/diagnostics/sessions/{sid}/responses", json=_answers(doc), headers=token_headers
    )
    assert res.status_code == 200

    auth = await _register(client, "diag-claim@t.dev")
    res = await client.post(
        f"/diagnostics/sessions/{sid}/claim",
        json={"anon_token": doc["anon_token"]}, headers=auth,
    )
    assert res.status_code == 200, res.text
    assert res.json()["claimed"] is True
    assert res.json()["readiness_pct"] == 57

    # 귀속 후 user 소유로 결과 접근(토큰 불요) — anon_token은 무효화
    res = await client.get(f"/diagnostics/sessions/{sid}/result", headers=auth)
    assert res.status_code == 200 and res.json()["claimed"] is True
    res = await client.get(f"/diagnostics/sessions/{sid}/result", headers=token_headers)
    assert res.status_code == 404  # 무효화된 토큰 — 은닉

    # 재claim → 본인 소유 세션이므로 멱등 200(F-DIAG-002: DIAG_ALREADY_CLAIMED 폐지)
    res = await client.post(
        f"/diagnostics/sessions/{sid}/claim",
        json={"anon_token": doc["anon_token"]}, headers=auth,
    )
    assert res.status_code == 200
    assert res.json()["claimed"] is True and res.json()["locked"] is False

    # 무료 1회 제한 폐지(§8.7.2) — 세션 보유 유저도 다시 응시할 수 있다
    res = await client.post(
        "/diagnostics/sessions", json={"scope": "math", "length": 15}, headers=auth
    )
    assert res.status_code == 201, res.text
    second = res.json()
    assert second["anon_token"] is None  # 로그인 세션은 익명 토큰 미발급
    assert second["scope"] == "math"

    # 로그인 상태로 시작한 세션은 처음부터 잠금이 아니다
    res = await client.post(
        f"/diagnostics/sessions/{second['session_id']}/responses",
        json={"answers": [{"item_id": i["id"], "option_id": "a"} for i in second["items"]]},
        headers=auth,
    )
    assert res.status_code == 200, res.text
    assert res.json()["locked"] is False

    # 이력에 두 건이 쌓인다(§8.7.5)
    res = await client.get("/me/diagnoses", headers=auth)
    assert res.status_code == 200, res.text
    hist = res.json()
    assert hist["total"] == 2
    assert {h["scope"] for h in hist["items"]} == {"full", "math"}
    assert {h["scope_label"] for h in hist["items"]} == {
        "전체 진단", "수학 for 인공지능 상세 진단"
    }
    assert all(h["completed_at"] for h in hist["items"])


async def test_history_requires_auth(client, diag_seeded):
    assert (await client.get("/me/diagnoses")).status_code == 401


async def test_claim_requires_auth_and_valid_token(client, diag_seeded):
    doc = await _start_anon(client)
    sid = doc["session_id"]
    await client.post(
        f"/diagnostics/sessions/{sid}/responses",
        json=_answers(doc), headers={"X-Diagnostic-Token": doc["anon_token"]},
    )
    res = await client.post(
        f"/diagnostics/sessions/{sid}/claim", json={"anon_token": doc["anon_token"]}
    )
    assert res.status_code == 401  # 🔒 인증 필수

    auth = await _register(client, "diag-badtoken@t.dev")
    res = await client.post(
        f"/diagnostics/sessions/{sid}/claim",
        json={"anon_token": "dg_wrong-token"}, headers=auth,
    )
    assert res.status_code == 404  # 해시 불일치 — 존재 은닉
    assert res.json()["error"]["code"] == "SESSION_NOT_FOUND"


# ---------- ⑤ 접근 규칙 ----------

async def test_foreign_token_hidden_404(client, diag_seeded):
    doc_a = await _start_anon(client)
    doc_b = await _start_anon(client)
    res = await client.post(
        f"/diagnostics/sessions/{doc_a['session_id']}/responses",
        json=_answers(doc_a),
        headers={"X-Diagnostic-Token": doc_b["anon_token"]},  # 타 세션 토큰
    )
    assert res.status_code == 404
    assert res.json()["error"]["code"] == "SESSION_NOT_FOUND"
    res = await client.post(  # 토큰 없음
        f"/diagnostics/sessions/{doc_a['session_id']}/responses", json=_answers(doc_a)
    )
    assert res.status_code == 404


async def test_resubmit_completed_409(client, diag_seeded):
    doc = await _start_anon(client)
    headers = {"X-Diagnostic-Token": doc["anon_token"]}
    url = f"/diagnostics/sessions/{doc['session_id']}/responses"
    assert (await client.post(url, json=_answers(doc), headers=headers)).status_code == 200
    res = await client.post(url, json=_answers(doc), headers=headers)
    assert res.status_code == 409
    assert res.json()["error"]["code"] == "SESSION_ALREADY_COMPLETED"


async def test_anon_start_rate_limited_429(client, diag_seeded):
    for _ in range(5):
        assert (await client.post("/diagnostics/sessions", json={})).status_code == 201
    res = await client.post("/diagnostics/sessions", json={})
    assert res.status_code == 429
    assert res.json()["error"]["code"] == "RATE_LIMITED"


# ---------- ②-b 유형 층화·블록 배치 (F-DIAG-002 §8.7.2·§8.7.7) ----------

def _block_item(key, *, binds, tags, answers):
    """블록 배치 문항 픽스처 — full_solution 안에 정답 블록이 순서대로 박혀 있다."""
    body = "\n".join(f"line{i} {a}" for i, a in enumerate(answers))
    return {
        "id": key,
        "usage": ["diagnostic"],
        "item_type": "code_reading",
        "difficulty": "medium",
        "concept_tags": tags,
        "gap_tag": None,
        "binds_lesson": binds,
        "bound_section": None,
        "stem_md": f"{key} 빈칸을 채우세요.",
        "stimulus": None,
        "answer_format": "block_placement",
        "options": [],
        "block_placement": {
            "full_solution": body,
            "slots": [
                {"id": f"s{i}", "answer": a, "note": f"{a} 자리"}
                for i, a in enumerate(answers)
            ],
            "block_split": {"blocks": list(answers)},
            "distractors": ["오답블록"],
            "static_output": "출력 예시",
        },
        "explanation_md": f"{key} 종합 해설입니다.",
        "status": "published",
        "content_version": 1,
    }


BLOCK_BANK = {
    "schema_version": "assessment.v1",
    "items": [
        _block_item("diag-b-001", binds="math.optimization", tags=["math.sgd"],
                    answers=["alpha = 0.1", "step()"]),
        _block_item("diag-b-002", binds="math.data-representation", tags=["math.vector"],
                    answers=["x = np.zeros(3)"]),
    ],
}


async def test_block_placement_is_served_redacted_and_graded(client, db_session, diag_seeded):
    """블록 배치 문항이 진단에 나오고, 정답은 지워진 채 나가며, 슬롯으로 채점된다."""
    await seed_assessments(db_session, banks=[copy.deepcopy(BLOCK_BANK)])
    await db_session.commit()

    doc = await _start_anon(client, scope="math", length=15)
    blocks = [i for i in doc["items"] if i["answer_format"] == "block_placement"]
    assert len(blocks) == 2, "블록 배치 문항이 출제 풀에 포함돼야 한다"

    item = next(i for i in blocks if i["item_key"] == "diag-b-001")
    bp = item["block_placement"]
    # 리댁션 — 마스킹 코드에 정답이 남아 있으면 devtools에서 그대로 읽힌다
    assert "alpha = 0.1" not in bp["masked_solution"]
    assert "step()" not in bp["masked_solution"]
    assert [set(s) for s in bp["slots"]] == [{"id", "token", "note"}] * 2
    assert all(s["token"] in bp["masked_solution"] for s in bp["slots"])
    # 팔레트 = 정답 블록 + 오답 블록(순서는 서버가 섞는다)
    assert sorted(bp["blocks"]) == sorted(["alpha = 0.1", "step()", "오답블록"])
    assert bp["has_distractors"] is True

    # 채점 — b-001은 한 칸 틀리게, b-002는 맞게
    payload = []
    for i in doc["items"]:
        if i["item_key"] == "diag-b-001":
            payload.append({"item_id": i["id"],
                            "slot_values": {"s0": "alpha = 0.1", "s1": "오답블록"}})
        elif i["item_key"] == "diag-b-002":
            payload.append({"item_id": i["id"], "slot_values": {"s0": "x = np.zeros(3)"}})
        else:
            payload.append({"item_id": i["id"], "option_id": ANSWER_PLAN[i["item_key"]]})
    res = await client.post(
        f"/diagnostics/sessions/{doc['session_id']}/responses",
        json={"answers": payload}, headers={"X-Diagnostic-Token": doc["anon_token"]},
    )
    assert res.status_code == 200, res.text
    review = {r["item_id"]: r for r in res.json()["review"]}
    by_key = {i["item_key"]: i["id"] for i in doc["items"]}

    wrong = review[by_key["diag-b-001"]]
    assert wrong["correct"] is False  # 한 칸이라도 틀리면 오답
    slots = {s["slot_id"]: s for s in wrong["block_review"]["slots"]}
    assert slots["s0"]["correct"] is True and slots["s1"]["correct"] is False
    assert slots["s1"]["placed"] == "오답블록"
    # 잠금 — 오답 문항의 정답 블록·완성 코드는 지워진다(§8.7.4)
    assert "answer" not in slots["s1"] and wrong["block_review"]["solution"] is None

    right = review[by_key["diag-b-002"]]
    assert right["correct"] is True
    assert right["block_review"]["solution"]  # 맞힌 문항은 정답 코드 공개


async def test_block_placement_requires_every_slot(client, db_session, diag_seeded):
    await seed_assessments(db_session, banks=[copy.deepcopy(BLOCK_BANK)])
    await db_session.commit()
    doc = await _start_anon(client, scope="math", length=15)
    payload = []
    for i in doc["items"]:
        if i["answer_format"] == "block_placement":
            payload.append({"item_id": i["id"], "slot_values": {}})  # 빈칸 미채움
        else:
            payload.append({"item_id": i["id"], "option_id": ANSWER_PLAN[i["item_key"]]})
    res = await client.post(
        f"/diagnostics/sessions/{doc['session_id']}/responses",
        json={"answers": payload}, headers={"X-Diagnostic-Token": doc["anon_token"]},
    )
    assert res.status_code == 422
    assert res.json()["error"]["code"] == "ANSWERS_INVALID"


async def test_sampling_spreads_across_item_types(client, db_session, diag_seeded):
    """유형 층화 — 한 유형이 풀을 지배해도 다른 유형이 밀려나지 않는다(§8.7.2).

    픽스처를 개념 확인 40문항으로 부풀린다. 장 층화만 하면 6문항이 전부 개념 확인으로
    차지만, 유형 층화가 걸리면 원래 뱅크의 다른 유형들이 함께 나온다.
    """
    flood = {
        "schema_version": "assessment.v1",
        "items": [
            {**_item(f"diag-f-{n:03d}", "concept_check", "a",
                     binds="math.optimization", tags=["math.sgd"])}
            for n in range(40)
        ],
    }
    await seed_assessments(db_session, banks=[copy.deepcopy(BANK), copy.deepcopy(flood)])
    await db_session.commit()

    seen: set[str] = set()
    for _ in range(5):
        doc = await _start_anon(client, scope="math", length=15)
        keys = _keys(doc)
        # 개념 확인 40개가 풀의 85%인데도 다른 유형이 매번 섞여 나온다
        assert keys - {f"diag-f-{n:03d}" for n in range(40)}, "다른 유형이 전혀 안 나왔다"
        seen |= keys
    assert len(seen) > 15  # 매번 같은 문항이 아니다(무작위)


# ---------- ③ scoring 순수 단위 ----------

def _score_items():
    def item(iid, item_type, correct_id, tags, gap=None):
        return {
            "id": iid, "item_key": iid, "item_type": item_type,
            "stem_md": "줄기", "concept_tags": tags, "gap_tag": gap,
            "explanation_md": "종합",
            "options": [
                {"id": "a", "body_md": "A", "correct": correct_id == "a",
                 "explanation_md": "a 해설"},
                {"id": "b", "body_md": "B", "correct": correct_id == "b",
                 "explanation_md": "b 해설"},
            ],
        }
    return [
        item("i1", "math_model_link", "a", ["math.rank"], gap="rank 붕괴"),
        item("i2", "math_model_link", "b", ["math.gradient"]),
        item("i3", "code_reading", "a", ["ml.overfitting", "ml.split"], gap="overfitting 진단"),
    ]


def _opts(m: dict[str, str]) -> dict[str, dict[str, str]]:
    return {k: {"option_id": v} for k, v in m.items()}


def test_scoring_deterministic_and_aggregates():
    items = _score_items()
    # F-DIAG-002: 응답 원소는 {"option_id"} 또는 {"slot_values"} — 선택형은 전자.
    answers = {k: {"option_id": v} for k, v in {"i1": "a", "i2": "a", "i3": "b"}.items()}  # 1/3 정답
    r1 = scoring.score_session(items, answers)
    r2 = scoring.score_session(items, answers)
    assert r1 == r2  # 결정론

    assert r1["readiness_pct"] == 33
    assert len(r1["areas"]) == 6  # 6영역 항상 고정(없는 유형 total 0)
    by_type = {a["item_type"]: a for a in r1["areas"]}
    assert by_type["math_model_link"] == {
        "item_type": "math_model_link", "label": "수학-모델 연결",
        "correct": 1, "total": 2, "pct": 50,
    }
    assert by_type["code_reading"]["total"] == 1 and by_type["code_reading"]["pct"] == 0
    assert by_type["pipeline_judgment"]["total"] == 0

    review = {r["item_id"]: r for r in r1["review"]}
    assert review["i1"]["correct"] is True and review["i1"]["gap_tag"] is None  # 정답 → 문안 있어도 null
    assert review["i2"]["gap_tag"] == "math.gradient"  # 오답·gap_tag 부재 → concept_tags[0] 폴백
    assert review["i3"]["gap_tag"] == "overfitting 진단"  # 오답 → 뱅크 gap_tag 문안 우선
    assert review["i3"]["chosen_option"]["explanation_md"] == "b 해설"
    assert review["i3"]["correct_option"] == {"id": "a", "body_md": "A"}


def test_scoring_enforces_single_correct():
    items = _score_items()
    items[0]["options"][1]["correct"] = True  # 정답 2개 — 위반
    with pytest.raises(ValueError, match="정확히 1개"):
        scoring.score_session(items, _opts({"i1": "a", "i2": "b", "i3": "a"}))
    items[0]["options"][0]["correct"] = False
    items[0]["options"][1]["correct"] = False  # 정답 0개 — 위반
    with pytest.raises(ValueError):
        scoring.score_session(items, _opts({"i1": "a", "i2": "b", "i3": "a"}))


# ---------- ④ 퍼널 이벤트 ----------

EVENT_TYPES = [
    "diag_start", "diag_complete", "signup", "recommended_chapter_start",
    "roadmap_visit", "chapter_complete", "pro_cta_click", "payment",
]


async def test_events_all_types_204_and_persisted(client, db_session, diag_seeded):
    for et in EVENT_TYPES:
        res = await client.post(
            "/events",
            json={"event_type": et, "anon_id": "fp_test", "properties": {"k": 1}},
        )
        assert res.status_code == 204, (et, res.text)

    rows = (
        await db_session.scalars(select(FunnelEvent).where(FunnelEvent.anon_id == "fp_test"))
    ).all()
    assert sorted(r.event_type for r in rows) == sorted(EVENT_TYPES)
    assert all(r.user_id is None for r in rows)
    assert rows[0].properties == {"k": 1}


async def test_events_user_attribution_and_invalid_422(client, db_session, diag_seeded):
    auth = await _register(client, "diag-events@t.dev")
    res = await client.post("/events", json={"event_type": "signup"}, headers=auth)
    assert res.status_code == 204
    row = await db_session.scalar(
        select(FunnelEvent)
        .where(FunnelEvent.event_type == "signup", FunnelEvent.user_id.is_not(None))
        .order_by(FunnelEvent.created_at.desc())
    )
    assert row is not None  # 인증 시 user_id 자동 귀속

    res = await client.post("/events", json={"event_type": "not-an-event"})
    assert res.status_code == 422


# ---------- ⑥ 시드 게이트 라이트 ----------

LESSON_IDS = {"math.optimization", "math.linear-algebra-numerics"}


def test_seed_gate_missing_wrong_explanation_fails():
    bad = copy.deepcopy(BANK)["items"][:1]
    del bad[0]["options"][1]["explanation_md"]  # 오답 옵션 해설 제거
    with pytest.raises(RuntimeError, match="explanation_md 누락"):
        validate_assessment_items(bad, LESSON_IDS)


def test_seed_gate_other_assertions():
    ok = copy.deepcopy(BANK)["items"]
    validate_assessment_items(ok, {i["binds_lesson"] for i in ok if i["binds_lesson"]})

    dup = copy.deepcopy(BANK)["items"][:2]
    dup[1]["id"] = dup[0]["id"]
    with pytest.raises(RuntimeError, match="중복"):
        validate_assessment_items(dup, LESSON_IDS)

    bad_enum = copy.deepcopy(BANK)["items"][:1]
    bad_enum[0]["item_type"] = "essay"
    with pytest.raises(RuntimeError, match="item_type enum"):
        validate_assessment_items(bad_enum, LESSON_IDS)

    no_tags = copy.deepcopy(BANK)["items"][:1]
    no_tags[0]["concept_tags"] = []
    with pytest.raises(RuntimeError, match="concept_tags"):
        validate_assessment_items(no_tags, LESSON_IDS)

    two_correct = copy.deepcopy(BANK)["items"][:1]
    two_correct[0]["options"][1]["correct"] = True
    with pytest.raises(RuntimeError, match="정확히 1개"):
        validate_assessment_items(two_correct, LESSON_IDS)

    # 레슨 퀴즈가 없는 레슨을 가리키면 갈 화면이 없다 — 차단
    ghost = copy.deepcopy(BANK)["items"][:1]
    ghost[0]["binds_lesson"] = "math.no-such-lesson"
    ghost[0]["usage"] = ["lesson_quiz"]
    ghost[0]["bound_section"] = "some-section"
    with pytest.raises(RuntimeError, match="미실존"):
        validate_assessment_items(ghost, LESSON_IDS)

    # 진단 전용 문항은 미저작 레슨을 예약 id로 가리킬 수 있다 — 통과(F-DIAG-002 §8.7.1).
    # 시드가 적재 시각에 binds_lesson을 비워 추천 링크로 새지 않게 한다.
    reserved = copy.deepcopy(BANK)["items"][:1]
    reserved[0]["binds_lesson"] = "dl.perceptron-to-nn"
    validate_assessment_items(reserved, LESSON_IDS)
