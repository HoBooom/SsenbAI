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


class LoginRequest(BaseModel):
    email: EmailStr
    password: str


class RegisterRequest(BaseModel):
    email: EmailStr
    password: str = Field(min_length=8)
    name: str = ""
    phone: str = Field(pattern=PHONE_PATTERN)  # 일반 가입 필수(OAuth 가입은 별도 경로)
    marketing_opt_in: bool = False


class RefreshRequest(BaseModel):
    refresh_token: str


class TokenPair(BaseModel):
    access_token: str
    refresh_token: str
    token_type: str = "bearer"
    expires_in: int
    user: UserOut
