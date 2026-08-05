"""F-LEARN-001 라우터 (api-spec.md §2) — 문서형 응답, envelope 미적용."""

from typing import Annotated

from fastapi import APIRouter
from fastapi.responses import HTMLResponse

from app.core.deps import DbSession, OptionalUser
from app.domains.auth.permissions import require_permission
from app.domains.curriculum import service
from app.domains.curriculum.schemas import (
    ConceptEditRequest,
    DictEditRequest,
    NewsDoc,
    NotebookEditRequest,
)
from app.domains.diagnostics import service as diagnostics_service
from app.domains.diagnostics.schemas import LessonQuizOut
from app.domains.users.models import User
from app.shared.errors import ApiError

router = APIRouter(tags=["curriculum"])

# content.edit 가드(instructor/org_admin/super_admin) — learner/비인증 차단
ContentEditor = Annotated[User, require_permission("content", "edit")]


@router.get("/curriculum")
async def get_curriculum(db: DbSession, user: OptionalUser):
    # 비인증 허용. LessonRef.status는 실제 상태 노출(프로토타입 동형 — api-spec §2).
    return await service.get_curriculum_doc(db)


@router.get("/news", response_model=NewsDoc)
async def get_news(db: DbSession):
    return await service.get_news_doc(db)


@router.get("/lessons/{lesson_key}")
async def get_lesson(lesson_key: str, db: DbSession, user: OptionalUser):
    lesson = await service.get_visible_lesson(db, lesson_key, user)
    # 편집 권한 사용자에게만 metadata.updated_at(잠금 토큰) 노출
    return service.lesson_doc(lesson, viewer=user)


@router.put("/lessons/{lesson_key}/concept")
async def put_concept(
    lesson_key: str, body: ConceptEditRequest, db: DbSession, user: ContentEditor
):
    """콘텐츠 인라인 편집(F-CONTENT-001 §7) — 전체 문서 교체 + git dual-write."""
    return await service.edit_concept(
        db, lesson_key, user, body.concept, body.expected_updated_at
    )


@router.get("/lessons/{lesson_key}/concept")
async def get_concept(lesson_key: str, db: DbSession, user: OptionalUser):
    lesson = await service.get_visible_lesson(db, lesson_key, user)
    if lesson.concept is None:
        raise ApiError(404, "CONCEPT_NOT_FOUND", f"개념 문서가 없습니다: {lesson_key}")
    # 비로그인은 각 장의 첫 절만 읽는다(2026-08-05). 화면에서만 가리면 URL 직접
    # 입력으로 뚫리므로 여기서 본문을 지운다.
    if user is None:
        return service.redact_concept_for_anonymous(lesson.concept)
    return lesson.concept


@router.get("/lessons/{lesson_key}/notebook")
async def get_notebook(lesson_key: str, db: DbSession, user: OptionalUser):
    lesson = await service.get_visible_lesson(db, lesson_key, user)
    # 편집 권한 사용자에게만 최상위 updated_at(노트북 전용 잠금 토큰) 노출
    doc = await service.get_notebook_doc(db, lesson, viewer=user)
    # 개념만 지우고 실습을 두면 잠긴 절의 코드·정답이 노트북으로 새어 나간다.
    if user is None:
        return service.redact_notebook_for_anonymous(doc, lesson.concept)
    return doc


@router.put("/lessons/{lesson_key}/notebook")
async def put_notebook(
    lesson_key: str, body: NotebookEditRequest, db: DbSession, user: ContentEditor
):
    """노트북 인라인 편집(슬라이스4) — 산문 3필드 + markdown 셀 구조만 편집 가능."""
    return await service.edit_notebook(
        db, lesson_key, user, body.notebook, body.expected_updated_at
    )


@router.get("/lessons/{lesson_key}/applied")
async def get_applied(lesson_key: str, db: DbSession, user: OptionalUser):
    lesson = await service.get_visible_lesson(db, lesson_key, user)
    if lesson.applied is None:
        raise ApiError(404, "APPLIED_NOT_FOUND", f"응용 예제가 없습니다: {lesson_key}")
    return lesson.applied


@router.get("/lessons/{lesson_key}/visualizations")
async def get_visualizations(lesson_key: str, db: DbSession, user: OptionalUser):
    """visualizations/index.json (viz.v1) — 가시성 가드는 레슨과 동일."""
    lesson = await service.get_visible_lesson(db, lesson_key, user)
    if lesson.viz_index is None:
        raise ApiError(404, "VIZ_NOT_FOUND", f"시각화가 없습니다: {lesson_key}")
    return lesson.viz_index


@router.get("/lessons/{lesson_key}/visualizations/{viz_id}", response_class=HTMLResponse)
async def get_visualization_asset(
    lesson_key: str, viz_id: str, db: DbSession, user: OptionalUser
):
    """자체완결 HTML 에셋(text/html) — 부모가 sandbox iframe(srcDoc)으로 렌더.

    CSP는 index의 sandbox.csp 선언을 응답 헤더로 전달한다(콘텐츠 게이트는 시드에서 검증).
    """
    lesson = await service.get_visible_lesson(db, lesson_key, user)
    html = (lesson.viz_assets or {}).get(viz_id)
    if html is None:
        raise ApiError(404, "VIZ_NOT_FOUND", f"시각화 에셋이 없습니다: {viz_id}")
    csp = service.viz_csp(lesson, viz_id)
    headers = {"Content-Security-Policy": csp} if csp else {}
    return HTMLResponse(content=html, headers=headers)


@router.get("/lessons/{lesson_key}/quiz", response_model=LessonQuizOut)
async def get_lesson_quiz(lesson_key: str, db: DbSession, user: OptionalUser):
    """섹션 점검 문제(F-QUIZ-001) — 발행된 문항만 섹션별로 묶어 반환.

    가시성 가드는 레슨과 동일하고, 그 위에 문항 자체도 `published`만 나간다.
    문항이 없으면 빈 `sections`다 — 404가 아니다. "아직 안 만든 섹션"은 오류가
    아니라 정상 상태이고, 프론트는 이걸 버튼 미표시로 읽는다(계약 §5).
    """
    lesson = await service.get_visible_lesson(db, lesson_key, user)
    quiz = await diagnostics_service.lesson_quiz(db, lesson.lesson_id)
    if user is None:
        # 본문·노트북과 같은 기준으로 잠근다 — 문항만 열려 있으면 잠금이 뚫린다.
        quiz = service.redact_quiz_for_anonymous(quiz, lesson.concept)
    return quiz


# --- 코드 미니 사전(2026-07-09) — 전역 사전 오버라이드 ---------------------------


@router.get("/code-dictionary")
async def get_code_dictionary(db: DbSession):
    """오버라이드 맵(공개 읽기) — 정적 사전 위에 병합할 편집분."""
    return await service.get_code_dictionary_doc(db)


@router.put("/code-dictionary/{dict_key}")
async def put_code_dictionary_entry(
    dict_key: str, body: DictEditRequest, db: DbSession, user: ContentEditor
):
    """사전 항목 편집(관리자) — 업서트 + git dual-write."""
    return await service.edit_code_dictionary_entry(db, dict_key, user, body.doc)
