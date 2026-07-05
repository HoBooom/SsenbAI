"""F-LEARN-001 라우터 (api-spec.md §2) — 문서형 응답, envelope 미적용."""

from fastapi import APIRouter

from app.core.deps import DbSession, OptionalUser
from app.domains.curriculum import service
from app.shared.errors import ApiError

router = APIRouter(tags=["curriculum"])


@router.get("/curriculum")
async def get_curriculum(db: DbSession, user: OptionalUser):
    # 비인증 허용. LessonRef.status는 실제 상태 노출(프로토타입 동형 — api-spec §2).
    return await service.get_curriculum_doc(db)


@router.get("/news")
async def get_news(db: DbSession):
    return await service.get_news_doc(db)


@router.get("/lessons/{lesson_key}")
async def get_lesson(lesson_key: str, db: DbSession, user: OptionalUser):
    lesson = await service.get_visible_lesson(db, lesson_key, user)
    return service.lesson_doc(lesson)


@router.get("/lessons/{lesson_key}/concept")
async def get_concept(lesson_key: str, db: DbSession, user: OptionalUser):
    lesson = await service.get_visible_lesson(db, lesson_key, user)
    if lesson.concept is None:
        raise ApiError(404, "CONCEPT_NOT_FOUND", f"개념 문서가 없습니다: {lesson_key}")
    return lesson.concept


@router.get("/lessons/{lesson_key}/notebook")
async def get_notebook(lesson_key: str, db: DbSession, user: OptionalUser):
    lesson = await service.get_visible_lesson(db, lesson_key, user)
    return await service.get_notebook_doc(db, lesson)


@router.get("/lessons/{lesson_key}/applied")
async def get_applied(lesson_key: str, db: DbSession, user: OptionalUser):
    lesson = await service.get_visible_lesson(db, lesson_key, user)
    if lesson.applied is None:
        raise ApiError(404, "APPLIED_NOT_FOUND", f"응용 예제가 없습니다: {lesson_key}")
    return lesson.applied
