/**
 * 진단 세션 로컬 보존 (F-DIAG-001) — localStorage "ssenbai:diag".
 *
 * 계약(api-spec §8.1): anon_token은 세션 시작 시 1회만 발급되고 재조회 불가
 * → 프론트가 보관한다. 가입/로그인 후 claim되면 anonToken을 제거하고
 * status를 "claimed"로 바꾼다(토큰은 서버에서 무효화됨).
 * LoginV2/SignupV2의 claim 훅과 /diagnosis, /diagnosis/result가 공유한다.
 */

export type DiagSessionStatus = "in_progress" | "completed" | "claimed";

export interface DiagSessionRef {
  sessionId: string;
  anonToken: string | null;
  status: DiagSessionStatus;
}

const KEY = "ssenbai:diag";

function storage(): Storage | null {
  return typeof window === "undefined" ? null : window.localStorage;
}

export function loadDiagSession(): DiagSessionRef | null {
  const raw = storage()?.getItem(KEY);
  if (!raw) return null;
  try {
    const d = JSON.parse(raw) as Partial<DiagSessionRef>;
    if (
      typeof d?.sessionId === "string" &&
      (d.anonToken === null || typeof d.anonToken === "string") &&
      (d.status === "in_progress" || d.status === "completed" || d.status === "claimed")
    ) {
      return d as DiagSessionRef;
    }
  } catch {
    /* corrupted entry — treat as absent */
  }
  return null;
}

export function saveDiagSession(ref: DiagSessionRef): void {
  storage()?.setItem(KEY, JSON.stringify(ref));
}

/** claim 성공 후 — anonToken 제거(서버에서 무효화됨) + status "claimed" */
export function markDiagClaimed(): void {
  const cur = loadDiagSession();
  if (!cur) return;
  saveDiagSession({ sessionId: cur.sessionId, anonToken: null, status: "claimed" });
}
