/**
 * 계정 관리 API 클라이언트 (F-ACCOUNT-001·002, api-spec.md §1 "계정 관리").
 *
 * 전 호출 authFetch(access JWT + 401→refresh 회전) 경유. 실패 시 계약 에러
 * shape `{error:{code,message}}`을 파싱해 AccountApiError(code 보존)를 던진다 —
 * 화면은 code로 분기(INVALID_CREDENTIALS·CONFIRM_EMAIL_MISMATCH 등)하고 message를 표시한다.
 */
import { API_BASE_URL } from "./config";
import { authFetch, hydrateUser, type StoredUser } from "./auth";

const JSON_HEADERS = { "content-type": "application/json" };

/** 계약 에러 `{error:{code,message}}` — code로 화면 분기 가능. */
export class AccountApiError extends Error {
  readonly code: string;
  readonly status: number;

  constructor(code: string, message: string, status: number) {
    super(message);
    this.name = "AccountApiError";
    this.code = code;
    this.status = status;
  }
}

async function throwApiError(res: Response): Promise<never> {
  let code = "UNKNOWN";
  let message = `요청에 실패했습니다 (HTTP ${res.status})`;
  try {
    const data: unknown = await res.json();
    const err = (data as { error?: { code?: string; message?: string } })?.error;
    if (typeof err?.code === "string") code = err.code;
    if (typeof err?.message === "string") message = err.message;
    else if (typeof err?.code === "string") message = err.code;
  } catch {
    /* non-JSON error body — keep defaults */
  }
  throw new AccountApiError(code, message, res.status);
}

/**
 * UserOut(확장, api-spec.md §1):
 * `{id, email, name, role, created_at, school, phone, email_notifications, marketing_opt_in}`.
 * school/phone은 null 가능. 확장 필드는 optional로 두어 StoredUser 폴백(로딩 중)과 호환.
 */
export type MeOut = StoredUser & {
  created_at?: string;
  school?: string | null;
  // 가입 온보딩 프로필(F-AUTH-003) — 계정 화면이 학교·소속 자리에 이 값을 쓴다.
  is_worker?: boolean | null;
  is_university_student?: boolean | null;
  university?: string | null;
  major?: string | null;
  academic_year?: number | null;
  onboarding_completed?: boolean;
  phone?: string | null;
  email_notifications?: boolean;
  marketing_opt_in?: boolean;
};

/** GET/PATCH /me 응답을 검증·정규화한다 (빈 문자열 school/phone → null). */
function parseMe(data: unknown, status: number): MeOut {
  const d = data as Partial<MeOut>;
  if (
    typeof d?.id !== "string" ||
    typeof d.email !== "string" ||
    typeof d.name !== "string" ||
    typeof d.role !== "string"
  ) {
    throw new AccountApiError(
      "BAD_SHAPE",
      "/me 응답 shape이 계약(api-spec.md §1)과 다릅니다.",
      status
    );
  }
  return {
    ...(d as MeOut),
    school: typeof d.school === "string" && d.school.length > 0 ? d.school : null,
    is_worker: typeof d.is_worker === "boolean" ? d.is_worker : null,
    is_university_student:
      typeof d.is_university_student === "boolean" ? d.is_university_student : null,
    university: typeof d.university === "string" ? d.university : null,
    major: typeof d.major === "string" ? d.major : null,
    academic_year: typeof d.academic_year === "number" ? d.academic_year : null,
    onboarding_completed: d.onboarding_completed === true,
    phone: typeof d.phone === "string" && d.phone.length > 0 ? d.phone : null,
    email_notifications: d.email_notifications !== false,
    marketing_opt_in: d.marketing_opt_in === true,
  };
}

export async function getMe(): Promise<MeOut> {
  const res = await authFetch(`${API_BASE_URL}/me`);
  if (!res.ok) return throwApiError(res);
  return parseMe(await res.json(), res.status);
}

/** PATCH /me 부분 업데이트 페이로드 — 최소 1개 키(빈 body 422). school/phone은 ""로 삭제(null 저장). */
export type ProfilePatch = {
  name?: string;
  school?: string;
  phone?: string;
  email_notifications?: boolean;
  marketing_opt_in?: boolean;
};

/**
 * PATCH /me(부분 업데이트) → UserOut(확장).
 * name 변경 시에만 hydrateUser()로 localStorage user·GlobalNav 동기화(best-effort).
 */
export async function patchProfile(patch: ProfilePatch): Promise<MeOut> {
  const res = await authFetch(`${API_BASE_URL}/me`, {
    method: "PATCH",
    headers: JSON_HEADERS,
    body: JSON.stringify(patch),
  });
  if (!res.ok) return throwApiError(res);
  const me = parseMe(await res.json(), res.status);
  if (patch.name !== undefined) {
    // 저장된 user 갱신 + AUTH_EVENT 발화는 hydrateUser가 담당 (실패해도 PATCH는 성공 상태).
    await hydrateUser();
  }
  return me;
}

/**
 * PUT /me/password → 204.
 * password identity 있으면 current_password 필수(불일치 401 INVALID_CREDENTIALS),
 * 없으면(소셜 전용) current 없이 신규 설정. 미제공 400 CURRENT_PASSWORD_REQUIRED.
 */
export async function putPassword({
  current_password,
  new_password,
}: {
  current_password?: string;
  new_password: string;
}): Promise<void> {
  const res = await authFetch(`${API_BASE_URL}/me/password`, {
    method: "PUT",
    headers: JSON_HEADERS,
    body: JSON.stringify(
      current_password === undefined ? { new_password } : { current_password, new_password }
    ),
  });
  if (!res.ok) return throwApiError(res);
}

/**
 * DELETE /me → 204 (soft delete + identity 전체 삭제 + 세션 전체 revoke).
 * password identity 있으면 `{password}` 필수(불일치 401 INVALID_CREDENTIALS),
 * 없으면(소셜 전용) `{confirm_email}` == 본인 이메일 필수(400 CONFIRM_EMAIL_MISMATCH).
 * 성공 후 로컬 세션 클리어는 호출자 책임(auth.logout() — 서버 revoke 실패는 무시됨).
 */
export async function deleteAccount(body: {
  password?: string;
  confirm_email?: string;
}): Promise<void> {
  const res = await authFetch(`${API_BASE_URL}/me`, {
    method: "DELETE",
    headers: JSON_HEADERS,
    body: JSON.stringify(body),
  });
  if (!res.ok) return throwApiError(res);
}

/** GET /me/identities — password·google·github·kakao·naver 5종 고정, {items} unwrap. */
export interface IdentityOut {
  provider: string;
  connected: boolean;
  created_at?: string;
}

export async function getIdentities(): Promise<IdentityOut[]> {
  const res = await authFetch(`${API_BASE_URL}/me/identities`);
  if (!res.ok) return throwApiError(res);
  const data = (await res.json()) as { items?: unknown };
  if (!Array.isArray(data?.items)) {
    throw new AccountApiError(
      "BAD_SHAPE",
      "GET /me/identities 응답 shape이 계약(api-spec.md §1)과 다릅니다.",
      res.status
    );
  }
  return (data.items as Partial<IdentityOut>[])
    .filter((it) => typeof it?.provider === "string")
    .map((it) => ({
      provider: it.provider as string,
      connected: it.connected === true,
      created_at: typeof it.created_at === "string" ? it.created_at : undefined,
    }));
}

/**
 * GET /me/activity — 요약 3지표 + 최근 365일 일일 정답 셀 수.
 * 계약(api-spec.md §1): `{completed_lessons, in_progress_lessons, last_learned_at,
 * daily:[{date:"YYYY-MM-DD", count}]}` (count>0인 날만 포함).
 */
export interface DailyActivity {
  date: string; // "YYYY-MM-DD"
  count: number;
}

export interface ActivityOut {
  completed_lessons: number;
  in_progress_lessons: number;
  last_learned_at: string | null;
  daily: DailyActivity[];
}

export async function getActivity(): Promise<ActivityOut> {
  const res = await authFetch(`${API_BASE_URL}/me/activity`);
  if (!res.ok) return throwApiError(res);
  const data = (await res.json()) as Partial<ActivityOut> & { daily?: unknown };
  const daily: DailyActivity[] = Array.isArray(data?.daily)
    ? (data.daily as Partial<DailyActivity>[])
        .filter((d) => typeof d?.date === "string" && typeof d?.count === "number")
        .map((d) => ({ date: d.date as string, count: d.count as number }))
    : [];
  return {
    completed_lessons: typeof data?.completed_lessons === "number" ? data.completed_lessons : 0,
    in_progress_lessons:
      typeof data?.in_progress_lessons === "number" ? data.in_progress_lessons : 0,
    last_learned_at: typeof data?.last_learned_at === "string" ? data.last_learned_at : null,
    daily,
  };
}
