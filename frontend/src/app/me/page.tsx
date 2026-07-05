"use client";

/**
 * 마이페이지 (F-ACCOUNT-001·002) — 좌 사이드바("내 정보") + 우 콘텐츠.
 * 탭: 계정 관리(기본정보·알림 설정·연결된 로그인·비밀번호·계정 삭제)
 *    / 나의 활동(요약 3카드 + 일일 활동 잔디).
 *
 * api 모드 전용 — 비로그인은 /login으로, mock 모드는 안내 카드만.
 * 계약: api-spec.md §1 "계정 관리" (lib/account.ts 경유).
 */
import { useCallback, useEffect, useState, type FormEvent, type ReactNode } from "react";
import Link from "next/link";
import { useRouter } from "next/navigation";
import { AUTH_EVENT, getStoredUser, logout, type Role, type StoredUser } from "@/lib/auth";
import {
  AccountApiError,
  deleteAccount,
  getActivity,
  getIdentities,
  getMe,
  patchProfile,
  putPassword,
  type ActivityOut,
  type DailyActivity,
  type IdentityOut,
  type MeOut,
  type ProfilePatch,
} from "@/lib/account";
import { DATA_SOURCE } from "@/lib/config";
import { GoogleIcon, GitHubIcon, KakaoIcon, NaverIcon } from "@/components/site/BrandIcons";

/* ---------- 공통 스타일 (login 카드 문법과 동일) ---------- */

const inputCls =
  "w-full rounded-btn border border-border-soft bg-surface-muted px-4 py-2.5 text-[15px] text-ink outline-none transition-colors focus:border-primary focus:bg-canvas";
const cardCls = "rounded-card border border-hairline bg-canvas p-6 shadow-card-idle";
const btnPrimaryCls =
  "rounded-btn bg-primary px-4 py-2 text-[13px] font-bold text-on-dark transition-transform duration-100 active:scale-95 disabled:opacity-40 disabled:active:scale-100";
const btnSecondaryCls =
  "rounded-btn border border-border-input bg-canvas px-4 py-2 text-[13px] font-bold text-ink transition-transform duration-100 active:scale-95 disabled:opacity-40 disabled:active:scale-100";
const btnDangerCls =
  "rounded-btn border border-err-border bg-err-surface px-4 py-2 text-[13px] font-bold text-err transition-transform duration-100 active:scale-95 disabled:opacity-40 disabled:active:scale-100";
const errBannerCls =
  "m-0 rounded-sm border border-err-border bg-err-surface px-3 py-2 text-[13px] text-err";
const rowLabelCls = "w-[88px] shrink-0 text-[13px] font-semibold text-faint";

const ROLE_LABELS: Record<Role, string> = {
  learner: "학습자",
  instructor: "교수자",
  org_admin: "기관 관리자",
  super_admin: "관리자",
};

const PHONE_RE = /^[\d-]{9,20}$/;

function fmtDate(iso: string | null | undefined): string | null {
  if (!iso) return null;
  const d = new Date(iso);
  if (Number.isNaN(d.getTime())) return null;
  return d.toLocaleDateString("ko-KR", { year: "numeric", month: "long", day: "numeric" });
}

function errText(err: unknown, fallback: string): string {
  if (err instanceof AccountApiError && err.code === "INVALID_CREDENTIALS") {
    return "비밀번호가 올바르지 않습니다.";
  }
  return err instanceof Error ? err.message : fallback;
}

/* ---------- 아이콘 ---------- */

const iconSvgProps = {
  width: 16,
  height: 16,
  viewBox: "0 0 24 24",
  fill: "none",
  stroke: "currentColor",
  strokeWidth: 2,
  strokeLinecap: "round",
  strokeLinejoin: "round",
} as const;

function LockIcon() {
  return (
    <svg {...iconSvgProps} aria-hidden>
      <rect x="5" y="10.5" width="14" height="10" rx="2" />
      <path d="M8 10.5V7.5a4 4 0 0 1 8 0v3" />
    </svg>
  );
}

function CheckCircleIcon() {
  return (
    <svg {...iconSvgProps} width={20} height={20} aria-hidden>
      <path d="M22 11.08V12a10 10 0 1 1-5.93-9.14" />
      <path d="m9 11 3 3L22 4" />
    </svg>
  );
}

function PlayCircleIcon() {
  return (
    <svg {...iconSvgProps} width={20} height={20} aria-hidden>
      <circle cx="12" cy="12" r="10" />
      <path d="m10 8 6 4-6 4V8Z" />
    </svg>
  );
}

function CalendarIcon() {
  return (
    <svg {...iconSvgProps} width={20} height={20} aria-hidden>
      <rect x="3" y="5" width="18" height="16" rx="2" />
      <path d="M8 3v4M16 3v4M3 10h18" />
    </svg>
  );
}

/* ---------- 연결된 로그인: 5종 고정 메타 (아이콘 타일은 .btn-* 브랜드 클래스) ---------- */

const PROVIDER_META: { provider: string; label: string; tileCls: string; icon: ReactNode }[] = [
  {
    provider: "password",
    label: "이메일 로그인",
    tileCls: "border border-hairline bg-surface-muted text-ink",
    icon: <LockIcon />,
  },
  { provider: "google", label: "Google", tileCls: "btn-google", icon: <GoogleIcon /> },
  { provider: "github", label: "GitHub", tileCls: "btn-github", icon: <GitHubIcon /> },
  { provider: "kakao", label: "카카오", tileCls: "btn-kakao", icon: <KakaoIcon /> },
  { provider: "naver", label: "네이버", tileCls: "btn-naver", icon: <NaverIcon /> },
];

/* ---------- 인라인 수정 행 (이름·학교·전화번호 공용 패턴) ---------- */

function EditableRow({
  label,
  value,
  placeholder,
  note,
  inputType = "text",
  maxLength,
  validate,
  onSave,
  last = false,
}: {
  label: string;
  /** null/빈 값 → "미입력" 표시. */
  value: string | null;
  placeholder?: string;
  /** 값 아래 작은 보조문구 (예: 전화번호 결제 안내). */
  note?: string;
  inputType?: string;
  maxLength?: number;
  /** trim된 draft에 대한 검증 — 에러 메시지 반환 시 저장 중단. */
  validate?: (v: string) => string | null;
  /** trim된 값 저장 (빈 문자열 = 삭제, PATCH /me 계약). */
  onSave: (v: string) => Promise<void>;
  last?: boolean;
}) {
  const [editing, setEditing] = useState(false);
  const [draft, setDraft] = useState("");
  const [saving, setSaving] = useState(false);
  const [error, setError] = useState<string | null>(null);

  async function handleSave(e: FormEvent) {
    e.preventDefault();
    const v = draft.trim();
    const msg = validate?.(v) ?? null;
    if (msg) {
      setError(msg);
      return;
    }
    setSaving(true);
    setError(null);
    try {
      await onSave(v);
      setEditing(false);
    } catch (err) {
      setError(errText(err, `${label} 저장에 실패했습니다.`));
    } finally {
      setSaving(false);
    }
  }

  return (
    <div className={`py-4 ${last ? "" : "border-b border-border-soft"}`}>
      <div className="flex flex-wrap items-center gap-x-6 gap-y-2">
        <span className={rowLabelCls}>{label}</span>
        {editing ? (
          <form onSubmit={handleSave} className="flex min-w-0 flex-1 flex-wrap items-center gap-2">
            <input
              autoFocus
              type={inputType}
              value={draft}
              onChange={(e) => setDraft(e.target.value)}
              maxLength={maxLength}
              placeholder={placeholder}
              className={`${inputCls} max-w-[280px] flex-1 !py-2`}
              aria-label={label}
            />
            <button type="submit" disabled={saving} className={btnPrimaryCls}>
              {saving ? "저장 중…" : "저장"}
            </button>
            <button
              type="button"
              disabled={saving}
              onClick={() => {
                setEditing(false);
                setError(null);
              }}
              className={btnSecondaryCls}
            >
              취소
            </button>
          </form>
        ) : (
          <div className="flex min-w-0 flex-1 items-center justify-between gap-3">
            <span className="min-w-0">
              <span
                className={`block truncate text-[15px] ${
                  value ? "font-semibold text-ink" : "text-faint"
                }`}
              >
                {value || "미입력"}
              </span>
              {note && <span className="mt-0.5 block text-[12px] text-faint">{note}</span>}
            </span>
            <button
              type="button"
              onClick={() => {
                setDraft(value ?? "");
                setEditing(true);
                setError(null);
              }}
              className={btnSecondaryCls}
            >
              수정
            </button>
          </div>
        )}
      </div>
      {error && <p className={`${errBannerCls} mt-2`}>{error}</p>}
    </div>
  );
}

/* ---------- 기본정보 카드 ---------- */

function ProfileCard({ me, onSaved }: { me: MeOut; onSaved: (m: MeOut) => void }) {
  async function save(patch: ProfilePatch): Promise<void> {
    onSaved(await patchProfile(patch));
  }

  const joined = fmtDate(me.created_at);
  const staticRowCls = "flex flex-wrap items-center gap-x-6 gap-y-2 border-b border-border-soft py-4";

  return (
    <section className={cardCls}>
      <h2 className="m-0 font-sans text-[17px] font-bold text-ink">기본정보</h2>

      <div className="mt-2">
        <EditableRow
          label="이름"
          value={me.name}
          maxLength={120}
          validate={(v) =>
            !v ? "이름을 입력해주세요." : v.length > 120 ? "이름은 120자 이하여야 합니다." : null
          }
          onSave={(v) => save({ name: v })}
        />

        {/* 이메일 (조회 전용) */}
        <div className={staticRowCls}>
          <span className={rowLabelCls}>이메일</span>
          <span className="truncate text-[15px] text-ink">{me.email}</span>
        </div>

        <EditableRow
          label="학교"
          value={me.school ?? null}
          maxLength={120}
          placeholder="학교명 (비우면 삭제)"
          onSave={(v) => save({ school: v })}
        />

        <EditableRow
          label="전화번호"
          value={me.phone ?? null}
          inputType="tel"
          placeholder="010-1234-5678"
          note="구독 결제 시 필요할 수 있어요"
          validate={(v) =>
            v && !PHONE_RE.test(v) ? "전화번호는 숫자와 하이픈(-)으로 9~20자여야 합니다." : null
          }
          onSave={(v) => save({ phone: v })}
        />

        {/* 역할 */}
        <div className={staticRowCls}>
          <span className={rowLabelCls}>역할</span>
          <span className="rounded-pill bg-accent-surface px-2.5 py-0.5 text-[12px] font-semibold text-primary">
            {ROLE_LABELS[me.role] ?? me.role}
          </span>
        </div>

        {/* 가입일 */}
        <div className="flex flex-wrap items-center gap-x-6 gap-y-2 py-4">
          <span className={rowLabelCls}>가입일</span>
          <span className="text-[15px] text-ink">{joined ?? "—"}</span>
        </div>
      </div>
    </section>
  );
}

/* ---------- 알림 설정 카드 (토글 2개 — 즉시 PATCH, 낙관적 업데이트) ---------- */

type NotifKey = "email_notifications" | "marketing_opt_in";

const NOTIF_ROWS: { key: NotifKey; title: string; desc: string }[] = [
  {
    key: "email_notifications",
    title: "이메일 알림",
    desc: "학습 소식과 중요한 계정 알림을 이메일로 받겠습니다.",
  },
  {
    key: "marketing_opt_in",
    title: "마케팅 활용 동의 및 광고 수신 동의",
    desc: "각종 이벤트, 회원 혜택, 할인 행사 등 마케팅 알림을 받겠습니다.",
  },
];

/** iOS식 토글 스위치 — 켜짐 bg-primary / 꺼짐 bg-dot-idle, 흰 원 이동 transition. */
function ToggleSwitch({
  checked,
  disabled,
  onToggle,
  label,
}: {
  checked: boolean;
  disabled?: boolean;
  onToggle: () => void;
  label: string;
}) {
  return (
    <button
      type="button"
      role="switch"
      aria-checked={checked}
      aria-label={label}
      disabled={disabled}
      onClick={onToggle}
      className={`relative h-7 w-12 shrink-0 rounded-pill transition-colors duration-200 ${
        checked ? "bg-primary" : "bg-dot-idle"
      } disabled:opacity-50`}
    >
      <span
        aria-hidden
        className={`absolute left-[3px] top-[3px] h-[22px] w-[22px] rounded-pill bg-canvas shadow-card-idle transition-transform duration-200 ${
          checked ? "translate-x-[20px]" : "translate-x-0"
        }`}
      />
    </button>
  );
}

function NotificationsCard({
  me,
  onSaved,
}: {
  me: MeOut | null;
  onSaved: (m: MeOut) => void;
}) {
  // 낙관적 업데이트: 토글 즉시 override에 반영 → PATCH 성공 시 서버값(me)으로,
  // 실패 시 override 제거로 롤백.
  const [override, setOverride] = useState<Partial<Record<NotifKey, boolean>>>({});
  const [saving, setSaving] = useState<NotifKey | null>(null);
  const [error, setError] = useState<string | null>(null);

  function valueOf(key: NotifKey): boolean {
    const o = override[key];
    if (o !== undefined) return o;
    if (!me) return false;
    return key === "email_notifications"
      ? me.email_notifications !== false
      : me.marketing_opt_in === true;
  }

  async function toggle(key: NotifKey) {
    if (!me || saving) return;
    const next = !valueOf(key);
    setOverride((o) => ({ ...o, [key]: next }));
    setSaving(key);
    setError(null);
    try {
      const updated = await patchProfile({ [key]: next });
      onSaved(updated);
    } catch (err) {
      setError(errText(err, "알림 설정 저장에 실패했습니다."));
    } finally {
      // 성공 = onSaved로 me가 서버값이 됨 / 실패 = 이전 me 값으로 롤백.
      setOverride((o) => {
        const c = { ...o };
        delete c[key];
        return c;
      });
      setSaving(null);
    }
  }

  return (
    <section className={cardCls}>
      <h2 className="m-0 font-sans text-[17px] font-bold text-ink">알림 설정</h2>
      <p className="mt-1.5 text-[13px] text-faint">수신 설정은 변경 즉시 저장됩니다.</p>

      {error && <p className={`${errBannerCls} mt-4`}>{error}</p>}
      {!me && <p className="mt-4 text-[14px] text-faint">불러오는 중…</p>}

      {me && (
        <ul className="m-0 mt-2 list-none p-0">
          {NOTIF_ROWS.map((row, i) => (
            <li
              key={row.key}
              className={`flex items-center gap-4 py-4 ${
                i < NOTIF_ROWS.length - 1 ? "border-b border-border-soft" : ""
              }`}
            >
              <div className="min-w-0 flex-1">
                <div className="text-[14px] font-semibold text-ink">{row.title}</div>
                <p className="m-0 mt-0.5 text-[13px] text-faint">{row.desc}</p>
              </div>
              <ToggleSwitch
                checked={valueOf(row.key)}
                disabled={saving !== null}
                onToggle={() => toggle(row.key)}
                label={row.title}
              />
            </li>
          ))}
        </ul>
      )}
    </section>
  );
}

/* ---------- 연결된 로그인 카드 (조회 전용) ---------- */

function IdentitiesCard({
  identities,
  loading,
  error,
}: {
  identities: IdentityOut[] | null;
  loading: boolean;
  error: string | null;
}) {
  return (
    <section className={cardCls}>
      <h2 className="m-0 font-sans text-[17px] font-bold text-ink">연결된 로그인</h2>
      <p className="mt-1.5 text-[13px] text-faint">
        이 계정으로 로그인할 수 있는 방법입니다.
      </p>

      {error && <p className={`${errBannerCls} mt-4`}>{error}</p>}
      {!error && loading && <p className="mt-4 text-[14px] text-faint">불러오는 중…</p>}

      {!error && !loading && identities && (
        <ul className="m-0 mt-3 list-none p-0">
          {PROVIDER_META.map((meta, i) => {
            const found = identities.find((it) => it.provider === meta.provider);
            const connected = found?.connected === true;
            const since = fmtDate(found?.created_at);
            return (
              <li
                key={meta.provider}
                className={`flex items-center gap-3.5 py-3.5 ${
                  i < PROVIDER_META.length - 1 ? "border-b border-border-soft" : ""
                }`}
              >
                <span
                  className={`${meta.tileCls} flex h-9 w-9 shrink-0 items-center justify-center rounded-md`}
                  aria-hidden
                >
                  {meta.icon}
                </span>
                <div className="min-w-0 flex-1">
                  <div className="text-[14px] font-semibold text-ink">{meta.label}</div>
                  {connected && since && (
                    <div className="text-[12px] text-faint">{since} 연결</div>
                  )}
                </div>
                {connected ? (
                  <span className="shrink-0 rounded-pill bg-success/10 px-2.5 py-1 text-[11px] font-bold text-success">
                    연결됨
                  </span>
                ) : (
                  <span className="shrink-0 rounded-pill bg-surface-muted px-2.5 py-1 text-[11px] font-bold text-faint">
                    미연결
                  </span>
                )}
              </li>
            );
          })}
        </ul>
      )}
    </section>
  );
}

/* ---------- 비밀번호 카드 ---------- */

function PasswordCard({
  identities,
  loading,
  onPasswordSet,
}: {
  identities: IdentityOut[] | null;
  loading: boolean;
  /** 소셜 전용 계정이 비밀번호를 신규 설정하면 identities 재조회. */
  onPasswordSet: () => void;
}) {
  const hasPassword =
    identities?.find((it) => it.provider === "password")?.connected === true;

  const [open, setOpen] = useState(false);
  const [current, setCurrent] = useState("");
  const [next, setNext] = useState("");
  const [confirm, setConfirm] = useState("");
  const [saving, setSaving] = useState(false);
  const [error, setError] = useState<string | null>(null);
  const [success, setSuccess] = useState<string | null>(null);

  function resetForm() {
    setCurrent("");
    setNext("");
    setConfirm("");
    setError(null);
  }

  async function handleSubmit(e: FormEvent) {
    e.preventDefault();
    if (next.length < 8) {
      setError("새 비밀번호는 8자 이상이어야 합니다.");
      return;
    }
    if (next !== confirm) {
      setError("새 비밀번호 확인이 일치하지 않습니다.");
      return;
    }
    setSaving(true);
    setError(null);
    try {
      await putPassword(
        hasPassword
          ? { current_password: current, new_password: next }
          : { new_password: next }
      );
      setSuccess(hasPassword ? "비밀번호가 변경되었습니다." : "비밀번호가 설정되었습니다.");
      resetForm();
      setOpen(false);
      if (!hasPassword) onPasswordSet();
    } catch (err) {
      setError(errText(err, "비밀번호 저장에 실패했습니다."));
    } finally {
      setSaving(false);
    }
  }

  const showForm = hasPassword ? open : true; // 소셜 전용은 설정 폼 상시 노출
  const fieldLabelCls = "flex flex-col gap-1.5 text-[13px] font-semibold text-ink";

  return (
    <section className={cardCls}>
      <h2 className="m-0 font-sans text-[17px] font-bold text-ink">비밀번호</h2>

      {loading && <p className="mt-4 text-[14px] text-faint">불러오는 중…</p>}

      {!loading && identities && (
        <>
          <p className="mt-1.5 text-[13px] text-faint">
            {hasPassword
              ? "이메일 로그인에 사용하는 비밀번호를 변경합니다."
              : "소셜 로그인 전용 계정입니다 — 비밀번호를 설정하면 이메일로도 로그인할 수 있습니다."}
          </p>

          {success && (
            <p className="m-0 mt-4 rounded-sm border border-hairline bg-accent-surface px-3 py-2 text-[13px] font-semibold text-primary">
              {success}
            </p>
          )}

          {hasPassword && !open && (
            <button
              type="button"
              onClick={() => {
                setOpen(true);
                setSuccess(null);
              }}
              className={`${btnSecondaryCls} mt-4`}
            >
              비밀번호 변경
            </button>
          )}

          {showForm && (
            <form onSubmit={handleSubmit} className="mt-4 flex max-w-[360px] flex-col gap-3.5">
              {hasPassword && (
                <label className={fieldLabelCls}>
                  현재 비밀번호
                  <input
                    type="password"
                    required
                    autoComplete="current-password"
                    value={current}
                    onChange={(e) => setCurrent(e.target.value)}
                    placeholder="••••••••"
                    className={inputCls}
                  />
                </label>
              )}
              <label className={fieldLabelCls}>
                새 비밀번호
                <input
                  type="password"
                  required
                  autoComplete="new-password"
                  value={next}
                  onChange={(e) => setNext(e.target.value)}
                  placeholder="8자 이상"
                  className={inputCls}
                />
              </label>
              <label className={fieldLabelCls}>
                새 비밀번호 확인
                <input
                  type="password"
                  required
                  autoComplete="new-password"
                  value={confirm}
                  onChange={(e) => setConfirm(e.target.value)}
                  placeholder="••••••••"
                  className={inputCls}
                />
              </label>

              {error && <p className={errBannerCls}>{error}</p>}

              <div className="flex gap-2">
                <button type="submit" disabled={saving} className={btnPrimaryCls}>
                  {saving ? "저장 중…" : hasPassword ? "비밀번호 변경" : "비밀번호 설정"}
                </button>
                {hasPassword && (
                  <button
                    type="button"
                    disabled={saving}
                    onClick={() => {
                      setOpen(false);
                      resetForm();
                    }}
                    className={btnSecondaryCls}
                  >
                    취소
                  </button>
                )}
              </div>
            </form>
          )}
        </>
      )}
    </section>
  );
}

/* ---------- 계정 삭제 카드 (위험 영역 — 맨 아래) ---------- */

function DangerCard({
  email,
  identities,
  loading,
}: {
  email: string;
  identities: IdentityOut[] | null;
  loading: boolean;
}) {
  const router = useRouter();
  // password identity 연결 시 비밀번호로, 아니면(소셜 전용) 이메일 입력으로 확인.
  const hasPassword =
    identities?.find((it) => it.provider === "password")?.connected === true;

  const [open, setOpen] = useState(false);
  const [confirmValue, setConfirmValue] = useState("");
  const [busy, setBusy] = useState(false);
  const [error, setError] = useState<string | null>(null);

  async function handleDelete(e: FormEvent) {
    e.preventDefault();
    if (busy) return;
    if (!hasPassword && confirmValue.trim().toLowerCase() !== email.toLowerCase()) {
      setError("계정 이메일이 일치하지 않습니다.");
      return;
    }
    setBusy(true);
    setError(null);
    try {
      await deleteAccount(
        hasPassword ? { password: confirmValue } : { confirm_email: confirmValue.trim() }
      );
      // 서버는 이미 삭제·세션 전체 revoke — logout()은 로컬 클리어가 핵심이고
      // 서버 revoke 실패(이미 삭제)는 내부에서 무시된다.
      await logout();
      router.replace("/");
    } catch (err) {
      if (err instanceof AccountApiError && err.code === "CONFIRM_EMAIL_MISMATCH") {
        setError("계정 이메일이 일치하지 않습니다.");
      } else {
        setError(errText(err, "계정 삭제에 실패했습니다."));
      }
      setBusy(false);
    }
  }

  return (
    <section className="rounded-card border border-err-border bg-canvas p-6 shadow-card-idle">
      <h2 className="m-0 font-sans text-[17px] font-bold text-err">계정 삭제</h2>
      <p className="mt-1.5 text-[13px] text-faint">
        삭제하면 학습 기록과 계정 정보가 모두 사라지며 되돌릴 수 없습니다. 연결된 소셜
        로그인도 모두 해제됩니다.
      </p>

      {loading && <p className="mt-4 text-[14px] text-faint">불러오는 중…</p>}

      {!loading && !open && (
        <button
          type="button"
          onClick={() => {
            setOpen(true);
            setConfirmValue("");
            setError(null);
          }}
          className={`${btnDangerCls} mt-4`}
        >
          계정 삭제
        </button>
      )}

      {!loading && open && (
        <form onSubmit={handleDelete} className="mt-4 flex max-w-[360px] flex-col gap-3">
          <p className="m-0 text-[13px] font-semibold text-ink">
            {hasPassword
              ? "비밀번호를 입력해 확인해주세요."
              : "계정 이메일을 입력해 확인해주세요."}
          </p>
          <input
            type={hasPassword ? "password" : "email"}
            required
            autoComplete={hasPassword ? "current-password" : "email"}
            value={confirmValue}
            onChange={(e) => setConfirmValue(e.target.value)}
            placeholder={hasPassword ? "••••••••" : email}
            className={inputCls}
            aria-label={hasPassword ? "비밀번호 확인" : "계정 이메일 확인"}
          />

          {error && <p className={errBannerCls}>{error}</p>}

          <div className="flex gap-2">
            <button type="submit" disabled={busy} className={btnDangerCls}>
              {busy ? "삭제 중…" : "영구 삭제"}
            </button>
            <button
              type="button"
              disabled={busy}
              onClick={() => {
                setOpen(false);
                setConfirmValue("");
                setError(null);
              }}
              className={btnSecondaryCls}
            >
              취소
            </button>
          </div>
        </form>
      )}
    </section>
  );
}

/* ---------- 일일 활동 잔디 (GitHub 스타일 주×요일 히트맵) ---------- */

function isoOf(d: Date): string {
  const m = String(d.getMonth() + 1).padStart(2, "0");
  const day = String(d.getDate()).padStart(2, "0");
  return `${d.getFullYear()}-${m}-${day}`;
}

function grassCls(count: number): string {
  if (count <= 0) return "bg-surface-muted";
  if (count <= 2) return "grass-1";
  if (count <= 4) return "grass-2";
  return "grass-3";
}

function HeatmapCard({ daily }: { daily: DailyActivity[] }) {
  const counts = new Map(daily.map((d) => [d.date, d.count]));
  const totalDays = daily.filter((d) => d.count > 0).length;

  // 최근 12개월(365일) 창을 주 시작(일요일)에 정렬 — 열=주, 행=요일 7.
  const today = new Date();
  today.setHours(0, 0, 0, 0);
  const start = new Date(today);
  start.setDate(start.getDate() - 364);
  start.setDate(start.getDate() - start.getDay());

  const weeks: { iso: string; count: number; inRange: boolean; month: number }[][] = [];
  const cursor = new Date(start);
  while (cursor.getTime() <= today.getTime()) {
    const week: (typeof weeks)[number] = [];
    for (let i = 0; i < 7; i++) {
      week.push({
        iso: isoOf(cursor),
        count: counts.get(isoOf(cursor)) ?? 0,
        inRange: cursor.getTime() <= today.getTime(),
        month: cursor.getMonth(),
      });
      cursor.setDate(cursor.getDate() + 1);
    }
    weeks.push(week);
  }

  // 월 라벨(상단): 열의 첫 날이 새 달로 넘어가는 열에만 표시.
  const monthLabels = weeks.map((w, i) =>
    i === 0 || w[0].month !== weeks[i - 1][0].month ? `${w[0].month + 1}월` : null
  );

  const cellBase = "h-[10px] w-[10px] rounded-[2px]";

  return (
    <section className={cardCls}>
      <div className="flex flex-wrap items-baseline justify-between gap-2">
        <h2 className="m-0 font-sans text-[17px] font-bold text-ink">일일 활동 기록</h2>
        <span className="text-[13px] font-semibold text-faint">총 {totalDays}일 활동</span>
      </div>

      <div className="ssb-scroll mt-4 overflow-x-auto pb-1">
        <div className="w-max">
          {/* 월 라벨 — 열 폭(10px 셀 + 3px 간격 = 13px)에 정렬 */}
          <div className="flex">
            {monthLabels.map((label, i) => (
              <span
                key={i}
                className="w-[13px] shrink-0 overflow-visible whitespace-nowrap text-[10px] font-semibold text-faint"
              >
                {label ?? ""}
              </span>
            ))}
          </div>

          <div className="mt-1 flex gap-[3px]">
            {weeks.map((week, wi) => (
              <div key={wi} className="flex flex-col gap-[3px]">
                {week.map((cell) =>
                  cell.inRange ? (
                    <div
                      key={cell.iso}
                      title={`${cell.iso} · ${cell.count}개`}
                      className={`${cellBase} ${grassCls(cell.count)}`}
                    />
                  ) : (
                    <div key={cell.iso} className={`${cellBase} opacity-0`} aria-hidden />
                  )
                )}
              </div>
            ))}
          </div>
        </div>
      </div>

      <div className="mt-3 flex items-center gap-1.5 text-[11px] text-faint">
        적음
        <span className={`${cellBase} bg-surface-muted`} />
        <span className={`${cellBase} grass-1`} />
        <span className={`${cellBase} grass-2`} />
        <span className={`${cellBase} grass-3`} />
        많음
      </div>
    </section>
  );
}

/* ---------- 나의 활동 탭 ---------- */

function ActivityTab() {
  const [activity, setActivity] = useState<ActivityOut | null>(null);
  const [error, setError] = useState<string | null>(null);

  useEffect(() => {
    let alive = true;
    getActivity()
      .then((a) => {
        if (alive) setActivity(a);
      })
      .catch((err: unknown) => {
        if (alive) setError(errText(err, "활동 정보를 불러오지 못했습니다."));
      });
    return () => {
      alive = false;
    };
  }, []);

  if (error) return <p className={errBannerCls}>{error}</p>;
  if (!activity) return <p className="m-0 text-[14px] text-faint">불러오는 중…</p>;

  const lastLearned = fmtDate(activity.last_learned_at);
  const stats: { label: string; value: string; icon: ReactNode; small?: boolean }[] = [
    {
      label: "완료 레슨",
      value: `${activity.completed_lessons}개`,
      icon: <CheckCircleIcon />,
    },
    {
      label: "진행 중인 레슨",
      value: `${activity.in_progress_lessons}개`,
      icon: <PlayCircleIcon />,
    },
    {
      label: "최근 학습일",
      value: lastLearned ?? "아직 없음",
      icon: <CalendarIcon />,
      small: true,
    },
  ];

  return (
    <div className="flex flex-col gap-5">
      <div className="grid grid-cols-1 gap-4 sm:grid-cols-3">
        {stats.map((s) => (
          <div key={s.label} className={`${cardCls} !p-5`}>
            <div className="flex items-center gap-3">
              <span className="flex h-10 w-10 shrink-0 items-center justify-center rounded-md bg-accent-surface text-primary">
                {s.icon}
              </span>
              <div className="min-w-0">
                <div className="text-[12px] font-semibold text-faint">{s.label}</div>
                <div
                  className={`mt-0.5 font-bold text-ink ${
                    s.small ? "text-[15px] leading-snug" : "text-[24px]"
                  }`}
                >
                  {s.value}
                </div>
              </div>
            </div>
          </div>
        ))}
      </div>

      <HeatmapCard daily={activity.daily} />

      <div className={cardCls}>
        <div className="flex flex-wrap items-center justify-between gap-4">
          <div>
            <div className="text-[15px] font-bold text-ink">학습을 이어가세요</div>
            <p className="mt-1 text-[13px] text-faint">
              난이도는 easy → medium → hard 순서로 시스템이 졸업시킵니다.
            </p>
          </div>
          <Link
            href="/curriculum"
            className="rounded-btn bg-primary px-5 py-2.5 text-[14px] font-bold text-on-dark transition-transform duration-100 active:scale-95"
          >
            이어서 학습하기 →
          </Link>
        </div>
      </div>
    </div>
  );
}

/* ---------- 페이지 ---------- */

type Tab = "account" | "activity";

const TABS: { id: Tab; label: string }[] = [
  { id: "account", label: "계정 관리" },
  { id: "activity", label: "나의 활동" },
];

export default function MePage() {
  const router = useRouter();
  const [tab, setTab] = useState<Tab>("account");

  // ---- 세션 가드 (api 모드) — SSR은 로그아웃으로 렌더, 마운트 후 판정 ----
  const [checked, setChecked] = useState(false);
  const [user, setUser] = useState<StoredUser | null>(null);
  useEffect(() => {
    if (DATA_SOURCE !== "api") return;
    const sync = () => {
      const u = getStoredUser();
      setUser(u);
      setChecked(true);
      if (!u) router.replace("/login");
    };
    sync();
    window.addEventListener(AUTH_EVENT, sync);
    return () => window.removeEventListener(AUTH_EVENT, sync);
  }, [router]);

  // ---- 데이터: GET /me(UserOut 확장) + GET /me/identities ----
  const [me, setMe] = useState<MeOut | null>(null);
  const [meError, setMeError] = useState<string | null>(null);
  const [identities, setIdentities] = useState<IdentityOut[] | null>(null);
  const [identitiesLoading, setIdentitiesLoading] = useState(true);
  const [identitiesError, setIdentitiesError] = useState<string | null>(null);

  const loadIdentities = useCallback(() => {
    setIdentitiesLoading(true);
    setIdentitiesError(null);
    getIdentities()
      .then(setIdentities)
      .catch((err: unknown) =>
        setIdentitiesError(errText(err, "연결된 로그인 정보를 불러오지 못했습니다."))
      )
      .finally(() => setIdentitiesLoading(false));
  }, []);

  useEffect(() => {
    if (DATA_SOURCE !== "api" || !user) return;
    let alive = true;
    getMe()
      .then((m) => {
        if (alive) setMe(m);
      })
      .catch((err: unknown) => {
        if (alive) setMeError(errText(err, "계정 정보를 불러오지 못했습니다."));
      });
    loadIdentities();
    return () => {
      alive = false;
    };
    // user?.id: 로그인 사용자가 바뀔 때만 재조회
    // eslint-disable-next-line react-hooks/exhaustive-deps
  }, [user?.id, loadIdentities]);

  /** PATCH /me 응답(UserOut 확장)을 화면 상태에 반영 — created_at 등 기존 필드 보존. */
  const handleMeSaved = useCallback((m: MeOut) => {
    setMe((prev) => ({ ...(prev ?? m), ...m }));
  }, []);

  // ---- mock 모드: 계정 관리 미지원 안내 ----
  if (DATA_SOURCE !== "api") {
    return (
      <div className="mx-auto max-w-[1000px] px-6 pb-24 pt-10">
        <h1 className="m-0 text-[34px] text-ink">마이페이지</h1>
        <div className={`${cardCls} mt-8 text-center`}>
          <p className="m-0 text-[15px] font-semibold text-ink">
            mock 모드에서는 계정 관리를 사용할 수 없습니다
          </p>
          <p className="mt-2 text-[14px] text-faint">
            api 모드(<code className="rounded-[4px] bg-code-inline px-1 font-mono text-[13px]">NEXT_PUBLIC_DATA_SOURCE=api</code>
            )에서 로그인 후 이용해주세요.
          </p>
        </div>
      </div>
    );
  }

  // 가드 판정 전/리다이렉트 중 — 콘텐츠 플래시 방지
  if (!checked || !user) {
    return (
      <div className="mx-auto max-w-[1000px] px-6 pb-24 pt-10">
        <p className="m-0 text-[14px] text-faint">불러오는 중…</p>
      </div>
    );
  }

  const displayMe: MeOut = me ?? user;

  return (
    <div className="mx-auto max-w-[1000px] px-6 pb-24 pt-10">
      <h1 className="m-0 text-[34px] text-ink">마이페이지</h1>

      <div className="mt-8 flex flex-col gap-6 lg:flex-row lg:items-start">
        {/* ---- 좌 사이드바 (lg+) / 상단 가로 탭 (모바일) ---- */}
        <div className="w-full lg:sticky lg:top-[96px] lg:w-[240px] lg:shrink-0">
          {/* lg+: 세로 사이드바 카드 */}
          <div className="hidden rounded-card border border-hairline bg-canvas p-3 shadow-card-idle lg:block">
            <div className="px-3 pb-2 pt-1.5 text-[13px] font-bold text-faint">내 정보</div>
            <nav className="flex flex-col gap-1" aria-label="마이페이지 메뉴">
              {TABS.map((t) => (
                <button
                  key={t.id}
                  type="button"
                  onClick={() => setTab(t.id)}
                  aria-current={tab === t.id ? "page" : undefined}
                  className={`rounded-btn px-3 py-2.5 text-left text-[14px] font-semibold transition-colors ${
                    tab === t.id
                      ? "bg-accent-surface text-primary"
                      : "text-ink hover:bg-surface-muted"
                  }`}
                >
                  {t.label}
                </button>
              ))}
            </nav>
          </div>

          {/* <lg: 가로 탭 */}
          <div className="flex gap-2 lg:hidden" role="tablist" aria-label="마이페이지 메뉴">
            {TABS.map((t) => (
              <button
                key={t.id}
                type="button"
                role="tab"
                aria-selected={tab === t.id}
                onClick={() => setTab(t.id)}
                className={`rounded-pill px-4 py-2 text-[14px] font-semibold transition-colors ${
                  tab === t.id
                    ? "bg-accent-surface text-primary"
                    : "border border-hairline bg-canvas text-ink"
                }`}
              >
                {t.label}
              </button>
            ))}
          </div>
        </div>

        {/* ---- 우 콘텐츠 ---- */}
        <div className="min-w-0 flex-1">
          {tab === "account" ? (
            <div className="flex flex-col gap-5">
              {meError && <p className={errBannerCls}>{meError}</p>}
              <ProfileCard me={displayMe} onSaved={handleMeSaved} />
              <NotificationsCard me={me} onSaved={handleMeSaved} />
              <IdentitiesCard
                identities={identities}
                loading={identitiesLoading}
                error={identitiesError}
              />
              <PasswordCard
                identities={identities}
                loading={identitiesLoading}
                onPasswordSet={loadIdentities}
              />
              <DangerCard
                email={displayMe.email}
                identities={identities}
                loading={identitiesLoading}
              />
            </div>
          ) : (
            <ActivityTab />
          )}
        </div>
      </div>
    </div>
  );
}
