from pydantic import BaseModel, EmailStr, Field

PHONE_PATTERN = r"^[0-9-]{9,20}$"  # 숫자·하이픈 9~20자 (api-spec §1)


class UserOut(BaseModel):
    id: str
    email: str
    name: str
    role: str
    created_at: str = ""  # ISO 8601 — 마이페이지 가입일 표시(F-ACCOUNT-001)
    school: str | None = None  # F-ACCOUNT-002 프로필 확장
    phone: str | None = None
    email_notifications: bool = True
    marketing_opt_in: bool = False
    # 가입 온보딩 프로필(F-AUTH-003) — 미완료 계정은 전부 null이다.
    is_worker: bool | None = None
    is_university_student: bool | None = None
    university: str | None = None
    major: str | None = None
    academic_year: int | None = None
    onboarding_completed: bool = False
    onboarding_completed_at: str | None = None


class OnboardingProfile(BaseModel):
    """직장인·대학생은 독립 선택이다 — 둘 다 참(재직 중 대학원생)이나 둘 다 거짓
    (취준생·전업 준비)도 실제로 존재한다. 택일로 좁히면 그 사람들이 사실이 아닌
    쪽을 고르게 되고, 그렇게 쌓인 값은 나중에 통계로 쓸 수 없다."""

    is_worker: bool
    is_university_student: bool
    university: str | None = None
    major: str | None = None
    academic_year: int | None = Field(default=None, ge=1, le=6)


class LoginRequest(BaseModel):
    email: EmailStr
    password: str


class RegisterRequest(OnboardingProfile):
    email: EmailStr
    password: str = Field(min_length=8)
    name: str = ""
    # 가입 단계에서는 받지 않는다(2026-08-05 — 휴대폰 인증 미도입). 계정 설정에서
    # 나중에 채울 수 있으므로 필드는 남기되, 값이 오면 형식만 검사한다.
    phone: str | None = Field(default=None, pattern=PHONE_PATTERN)
    marketing_opt_in: bool = False


class RefreshRequest(BaseModel):
    refresh_token: str


class TokenPair(BaseModel):
    access_token: str
    refresh_token: str
    token_type: str = "bearer"
    expires_in: int
    user: UserOut
