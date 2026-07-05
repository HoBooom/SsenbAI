import re

from pydantic import BaseModel, Field, field_validator, model_validator

from app.domains.auth.schemas import PHONE_PATTERN

PROFILE_FIELDS = ("name", "school", "phone", "email_notifications", "marketing_opt_in")


class ProfileUpdate(BaseModel):
    """PATCH /me 부분 업데이트 (F-ACCOUNT-002) — 최소 1개 필드 필요."""

    name: str | None = Field(default=None, min_length=1, max_length=120)
    school: str | None = Field(default=None, max_length=120)  # "" → null 저장(삭제)
    phone: str | None = None  # "" → null 저장(삭제), 그 외 숫자·하이픈 9~20자
    email_notifications: bool | None = None
    marketing_opt_in: bool | None = None

    @field_validator("phone")
    @classmethod
    def _phone_format(cls, v: str | None) -> str | None:
        if v is None or v == "":
            return v
        if not re.fullmatch(PHONE_PATTERN, v):
            raise ValueError("전화번호는 숫자·하이픈 9~20자여야 합니다")
        return v

    @model_validator(mode="after")
    def _at_least_one_field(self) -> "ProfileUpdate":
        if all(getattr(self, f) is None for f in PROFILE_FIELDS):
            raise ValueError("업데이트할 필드가 최소 1개 필요합니다")
        return self


class PasswordUpdate(BaseModel):
    current_password: str | None = None
    new_password: str = Field(min_length=8)


class AccountDeleteRequest(BaseModel):
    """DELETE /me — password identity 있으면 password, 없으면(소셜 전용) confirm_email."""

    password: str | None = None
    confirm_email: str | None = None


class IdentityItem(BaseModel):
    provider: str  # password | google | github | kakao | naver
    connected: bool
    created_at: str | None = None


class IdentitiesOut(BaseModel):
    items: list[IdentityItem]


class DailyActivity(BaseModel):
    date: str  # "YYYY-MM-DD" (UTC)
    count: int


class ActivitySummary(BaseModel):
    completed_lessons: int
    in_progress_lessons: int
    last_learned_at: str | None
    daily: list[DailyActivity]  # 최근 365일, count>0인 날만, 날짜 오름차순
