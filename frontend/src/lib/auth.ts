/**
 * Auth client for api mode (F-AUTH-001). Plain module functions — no React
 * context; components read via getStoredUser() + the AUTH_EVENT window event.
 *
 * Contract (architecture.md §3 + api-spec.md §1):
 * - access JWT 15min + rotating opaque refresh token.
 * - MVP storage = localStorage (contractually allowed; hardening is follow-up).
 * - refresh rotation: /auth/refresh returns a NEW pair; old-refresh reuse makes
 *   the server invalidate every session for the user.
 *
 * All storage access is SSR-guarded: on the server every getter returns null
 * and authFetch degrades to an unauthenticated fetch (auth'd calls are
 * client-only by design).
 */
import { API_BASE_URL } from "./config";

export type Role = "learner" | "instructor" | "org_admin" | "super_admin";

export type AcademicYear = 1 | 2 | 3 | 4 | 5 | 6;

/**
 * 가입 온보딩 프로필(F-AUTH-003) — 서버 OnboardingProfile과 같은 shape.
 * 직장인·대학생은 독립 선택이라 둘 다 true이거나 둘 다 false일 수 있다.
 */
export interface OnboardingProfile {
  is_worker: boolean;
  is_university_student: boolean;
  university?: string | null;
  major?: string | null;
  academic_year?: AcademicYear | null;
}

export interface StoredUser {
  id: string;
  email: string;
  name: string;
  role: Role;
}

const ACCESS_KEY = "ssenbai.access";
const REFRESH_KEY = "ssenbai.refresh";
const USER_KEY = "ssenbai.user";

/** window event fired on any session change (login / logout / forced expiry). */
export const AUTH_EVENT = "ssenbai:auth";

const JSON_HEADERS = { "content-type": "application/json" };

function storage(): Storage | null {
  return typeof window === "undefined" ? null : window.localStorage;
}

function notifyAuthChange(): void {
  if (typeof window !== "undefined") window.dispatchEvent(new Event(AUTH_EVENT));
}

export function getAccessToken(): string | null {
  return storage()?.getItem(ACCESS_KEY) ?? null;
}

/** `{Authorization: "Bearer …"}` when logged in, `{}` otherwise. */
export function authHeaders(): Record<string, string> {
  const token = getAccessToken();
  return token ? { Authorization: `Bearer ${token}` } : {};
}

export function getStoredUser(): StoredUser | null {
  const raw = storage()?.getItem(USER_KEY);
  if (!raw) return null;
  try {
    const u = JSON.parse(raw) as Partial<StoredUser>;
    if (
      typeof u?.id === "string" &&
      typeof u.email === "string" &&
      typeof u.name === "string" &&
      typeof u.role === "string"
    ) {
      return u as StoredUser;
    }
  } catch {
    /* corrupted entry — treat as logged out */
  }
  return null;
}

function storeSession(access: string, refresh: string, user?: StoredUser): void {
  const s = storage();
  if (!s) return;
  s.setItem(ACCESS_KEY, access);
  s.setItem(REFRESH_KEY, refresh);
  if (user) s.setItem(USER_KEY, JSON.stringify(user));
}

/**
 * Token bundle from any auth flow — password login response body or the
 * OAuth callback fragment (`#access_token=..&refresh_token=..&expires_in=..`,
 * api-spec.md §1 F-AUTH-002). `expires_in` is accepted for contract
 * completeness but not persisted: access expiry is handled reactively via
 * 401 → refresh rotation. `user` is absent in OAuth flows — call
 * hydrateUser() afterwards.
 */
export interface TokenBundle {
  access_token: string;
  refresh_token: string;
  expires_in?: number;
  user?: StoredUser;
}

/** Stores a token pair (+ optional user) under the ssenbai.* keys and fires AUTH_EVENT. */
export function storeTokens(bundle: TokenBundle): void {
  storeSession(bundle.access_token, bundle.refresh_token, bundle.user);
  notifyAuthChange();
}

/**
 * GET /me → validates + stores the user, fires AUTH_EVENT. Used after OAuth
 * token delivery (fragment carries no user object). Returns null on any
 * failure — tokens are kept; the session just stays user-unhydrated.
 */
export async function hydrateUser(): Promise<StoredUser | null> {
  try {
    const res = await authFetch(`${API_BASE_URL}/me`);
    if (!res.ok) return null;
    const data = (await res.json()) as Partial<StoredUser>;
    if (
      typeof data?.id === "string" &&
      typeof data.email === "string" &&
      typeof data.name === "string" &&
      typeof data.role === "string"
    ) {
      const user = data as StoredUser;
      storage()?.setItem(USER_KEY, JSON.stringify(user));
      notifyAuthChange();
      return user;
    }
  } catch {
    /* network failure — keep tokens */
  }
  return null;
}

function clearSession(): void {
  const s = storage();
  if (!s) return;
  s.removeItem(ACCESS_KEY);
  s.removeItem(REFRESH_KEY);
  s.removeItem(USER_KEY);
  notifyAuthChange();
}

/** Extracts the api-spec error shape `{error:{code,message}}` for display. */
async function errorMessage(res: Response): Promise<string> {
  try {
    const data: unknown = await res.json();
    const err = (data as { error?: { code?: string; message?: string } })?.error;
    if (err?.message) return err.message;
    if (err?.code) return err.code;
  } catch {
    /* non-JSON error body */
  }
  return `요청에 실패했습니다 (HTTP ${res.status})`;
}

/** POST /auth/login → stores token pair + user, returns the user. */
export async function login(email: string, password: string): Promise<StoredUser> {
  const res = await fetch(`${API_BASE_URL}/auth/login`, {
    method: "POST",
    headers: JSON_HEADERS,
    body: JSON.stringify({ email, password }),
  });
  if (!res.ok) throw new Error(await errorMessage(res));
  const data = (await res.json()) as {
    access_token?: unknown;
    refresh_token?: unknown;
    user?: Partial<StoredUser>;
  };
  if (
    typeof data.access_token !== "string" ||
    typeof data.refresh_token !== "string" ||
    typeof data.user?.id !== "string" ||
    typeof data.user.email !== "string" ||
    typeof data.user.name !== "string" ||
    typeof data.user.role !== "string"
  ) {
    throw new Error("로그인 응답 shape이 계약(api-spec.md §1)과 다릅니다.");
  }
  const user = data.user as StoredUser;
  storeTokens({
    access_token: data.access_token,
    refresh_token: data.refresh_token,
    user,
  });
  return user;
}

/**
 * POST /auth/register → 가입 즉시 자동 로그인(토큰쌍+user 저장), returns the user.
 *
 * 전화번호는 받지 않는다(2026-08-05 — 휴대폰 인증 미도입). 대신 가입 온보딩
 * 프로필(직장인·대학생 여부와 대학생의 대학·학과·학년)을 같은 요청에 실어
 * 보낸다 — 서버가 가입과 한 트랜잭션으로 저장하고 온보딩을 완료 처리한다.
 */
export async function register(
  email: string,
  password: string,
  name: string,
  profile: OnboardingProfile,
  marketingOptIn: boolean
): Promise<StoredUser> {
  const res = await fetch(`${API_BASE_URL}/auth/register`, {
    method: "POST",
    headers: JSON_HEADERS,
    body: JSON.stringify({
      email,
      password,
      name,
      ...profile,
      marketing_opt_in: marketingOptIn,
    }),
  });
  if (!res.ok) throw new Error(await errorMessage(res));
  const data = (await res.json()) as {
    access_token?: unknown;
    refresh_token?: unknown;
    user?: Partial<StoredUser>;
  };
  if (
    typeof data.access_token !== "string" ||
    typeof data.refresh_token !== "string" ||
    typeof data.user?.id !== "string" ||
    typeof data.user.email !== "string" ||
    typeof data.user.name !== "string" ||
    typeof data.user.role !== "string"
  ) {
    throw new Error("가입 응답 shape이 계약(api-spec.md §1)과 다릅니다.");
  }
  const user = data.user as StoredUser;
  storeTokens({
    access_token: data.access_token,
    refresh_token: data.refresh_token,
    user,
  });
  return user;
}

/** Best-effort server-side revoke, then local session clear (always). */
export async function logout(): Promise<void> {
  const headers = authHeaders();
  clearSession();
  if (headers.Authorization) {
    try {
      await fetch(`${API_BASE_URL}/auth/logout`, { method: "POST", headers });
    } catch {
      /* local logout already done */
    }
  }
}

/* Rotating refresh — single-flight so parallel 401s trigger one refresh. */
let refreshInFlight: Promise<boolean> | null = null;

function refreshSession(): Promise<boolean> {
  const s = storage();
  const refreshToken = s?.getItem(REFRESH_KEY);
  if (!s || !refreshToken) return Promise.resolve(false);
  if (!refreshInFlight) {
    refreshInFlight = (async () => {
      try {
        const res = await fetch(`${API_BASE_URL}/auth/refresh`, {
          method: "POST",
          headers: JSON_HEADERS,
          body: JSON.stringify({ refresh_token: refreshToken }),
        });
        if (!res.ok) {
          // REFRESH_REUSED / expired — server killed the session; log out locally.
          clearSession();
          return false;
        }
        const data = (await res.json()) as {
          access_token?: unknown;
          refresh_token?: unknown;
        };
        if (
          typeof data.access_token !== "string" ||
          typeof data.refresh_token !== "string"
        ) {
          return false;
        }
        storeSession(data.access_token, data.refresh_token);
        return true;
      } catch {
        return false;
      }
    })().finally(() => {
      refreshInFlight = null;
    });
  }
  return refreshInFlight;
}

/**
 * fetch with the Bearer access token. On 401: refresh once (rotation) and
 * retry; if the refresh fails the session is cleared and the original 401
 * response is returned to the caller.
 */
export async function authFetch(
  input: string,
  init: RequestInit = {}
): Promise<Response> {
  const attempt = () =>
    fetch(input, {
      ...init,
      headers: {
        ...(init.headers as Record<string, string> | undefined),
        ...authHeaders(),
      },
    });
  const res = await attempt();
  if (res.status !== 401) return res;
  const refreshed = await refreshSession();
  if (!refreshed) return res;
  return attempt();
}
