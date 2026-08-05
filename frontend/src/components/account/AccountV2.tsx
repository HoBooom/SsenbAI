"use client";

/**
 * 마이페이지 (/me) — Claude Design "Paper & Ink" 재설계 (design-ref/Account.dc.html).
 *
 * 레이아웃: max-w 760px 컨테이너 · 헤더(아바타 52px + 이름 + 역할칩 + 이메일)
 *   · 탭 2개(계정 관리 / 일일 활동 기록, active=border-bottom 2px #37352F).
 * 계정 탭 = 카드 5종(기본정보 / 알림 설정 / 연결된 로그인 / 비밀번호 / 계정 삭제).
 * 활동 탭 = 히트맵(4단 초록) + 나의 학습(요약·CTA).
 *
 * 실제 데이터·로직은 기존 app/me/page.tsx에서 전부 이관·보존:
 *   프로필 인라인 수정 · 알림 토글(낙관적 PATCH) · 연결된 로그인 · 비밀번호 변경/설정
 *   · 계정 삭제(+로그아웃) · 활동 히트맵. api 모드 전용, 비로그인 → /login.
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
import { getMyDiagnoses, getProgress } from "@/lib/api";
import { LEARN_FALLBACK_HREF, resumeHrefFrom } from "@/lib/resume";
import type { DiagnosisHistoryEntry, ProgressDoc } from "@/lib/types";
import { chapterIndex, type ChapterRef } from "@/lib/curriculum-progress";
import { TIER_STYLE, tierOf } from "@/lib/quiz-tier";
import { DATA_SOURCE } from "@/lib/config";
import { GoogleIcon, GitHubIcon, KakaoIcon, NaverIcon } from "@/components/site/BrandIcons";

/* ══════════════════ 공통 스타일 (Paper & Ink 스펙 hex) ══════════════════ */

const cardCls = "rounded-[8px] border border-[#E9E9E7] bg-white";
const cardHeadCls =
  "m-0 border-b border-[#E9E9E7] px-6 py-4 text-[17px] font-semibold text-[#37352F]";
const rowBase = "flex flex-wrap items-center gap-4 px-6";
/** 행 세로 여백 — 원본: 기본정보·연결된 로그인 = 14px, 알림·나의 학습 = 16px. */
const rowPadTight = "py-3.5"; // 14px
const rowPad = "py-4"; // 16px
const rowBorder = "border-b border-[#E9E9E7]";
const rowLabelCls = "w-24 shrink-0 text-[13px] font-semibold text-[#9B9A97]";
const inputCls =
  "w-full rounded-[4px] border border-[#D3D1CB] bg-white px-3 py-2 text-[14px] text-[#37352F] outline-none transition-colors focus:border-[#37352F]";
const smallBtnCls =
  "shrink-0 rounded-[4px] border border-[#D3D1CB] bg-white px-3 py-1.5 text-[13px] font-medium text-[#37352F] transition-colors hover:bg-[#F7F6F3] disabled:opacity-40";
const primaryBtnCls =
  "rounded-[4px] bg-[#37352F] px-4 py-2 text-[13px] font-semibold text-white transition-opacity hover:opacity-90 disabled:opacity-40";
const dangerBtnCls =
  "rounded-[4px] border border-[#E03E3E] bg-white px-3 py-1.5 text-[13px] font-medium text-[#E03E3E] transition-colors hover:bg-[#FDF0F0] disabled:opacity-40";
const errBannerCls =
  "m-0 rounded-[4px] border border-[#E03E3E]/40 bg-[#FDF0F0] px-3 py-2 text-[13px] text-[#E03E3E]";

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

function initialOf(me: { name: string; email: string }): string {
  const src = (me.name || me.email).trim();
  return src ? src.charAt(0).toUpperCase() : "?";
}

/* ══════════════════ 아이콘 ══════════════════ */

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

/* ══════════════════ 인라인 수정 행 (이름·학교·전화번호 공용) ══════════════════ */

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
  value: string | null;
  placeholder?: string;
  note?: string;
  inputType?: string;
  maxLength?: number;
  validate?: (v: string) => string | null;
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
    <div className={`${rowBase} ${rowPadTight} ${last ? "" : rowBorder} flex-col !items-stretch sm:!flex-row sm:!items-center`}>
      <div className="flex flex-wrap items-center gap-4">
        <span className={rowLabelCls}>{label}</span>
      </div>
      {editing ? (
        <form onSubmit={handleSave} className="flex min-w-0 flex-1 flex-wrap items-center gap-2">
          <input
            autoFocus
            type={inputType}
            value={draft}
            onChange={(e) => setDraft(e.target.value)}
            maxLength={maxLength}
            placeholder={placeholder}
            className={`${inputCls} max-w-[280px] flex-1`}
            aria-label={label}
          />
          <button type="submit" disabled={saving} className={primaryBtnCls}>
            {saving ? "저장 중…" : "저장"}
          </button>
          <button
            type="button"
            disabled={saving}
            onClick={() => {
              setEditing(false);
              setError(null);
            }}
            className={smallBtnCls}
          >
            취소
          </button>
        </form>
      ) : (
        <div className="flex min-w-0 flex-1 items-center justify-between gap-3">
          <span className="min-w-0">
            <span
              className={`block truncate text-[14px] ${value ? "text-[#37352F]" : "text-[#C4C3C0]"}`}
            >
              {value || "등록되지 않음"}
            </span>
            {note && <span className="mt-0.5 block text-[12px] text-[#9B9A97]">{note}</span>}
          </span>
          <button
            type="button"
            onClick={() => {
              setDraft(value ?? "");
              setEditing(true);
              setError(null);
            }}
            className={smallBtnCls}
          >
            {value ? "수정" : "추가"}
          </button>
        </div>
      )}
      {error && <p className={`${errBannerCls} w-full`}>{error}</p>}
    </div>
  );
}

/* ══════════════════ 카드1: 기본정보 ══════════════════ */

function StaticRow({
  label,
  children,
  last = false,
}: {
  label: string;
  children: ReactNode;
  last?: boolean;
}) {
  return (
    <div className={`${rowBase} ${rowPadTight} ${last ? "" : rowBorder}`}>
      <span className={rowLabelCls}>{label}</span>
      <div className="flex min-w-0 flex-1 items-center gap-2 text-[14px] text-[#37352F]">
        {children}
      </div>
    </div>
  );
}

function ProfileCard({ me, onSaved }: { me: MeOut; onSaved: (m: MeOut) => void }) {
  async function save(patch: ProfilePatch): Promise<void> {
    onSaved(await patchProfile(patch));
  }

  return (
    <section className={cardCls}>
      <h2 className={cardHeadCls}>기본정보</h2>

      <EditableRow
        label="이름"
        value={me.name}
        maxLength={120}
        validate={(v) =>
          !v ? "이름을 입력해주세요." : v.length > 120 ? "이름은 120자 이하여야 합니다." : null
        }
        onSave={(v) => save({ name: v })}
      />

      {/* 학교·소속은 가입 온보딩 프로필을 보여 준다(2026-08-05).
          이전에는 자유입력 `school` 필드를 읽어, 팝업·가입에서 저장한 대학 정보가
          여기 반영되지 않았다 — 같은 것을 두 군데에 따로 담고 있었던 셈이다. */}
      <StaticRow label="학교·소속">
        {me.is_university_student
          ? (
            <span className="truncate">
              {me.university}
              {me.major ? ` · ${me.major}` : ""}
              {me.academic_year ? ` · ${me.academic_year}학년` : ""}
            </span>
          )
          : me.is_university_student === false
            ? <span className="text-[#9B9A97]">대학생 아님</span>
            : <span className="text-[#9B9A97]">등록되지 않음</span>}
        {me.is_worker != null && (
          <span className="text-[12px] text-[#9B9A97]">
            {me.is_worker ? "직장인" : "비직장인"}
          </span>
        )}
      </StaticRow>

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

      <StaticRow label="이메일" last>
        <span className="truncate">{me.email}</span>
        <span className="text-[12px] text-[#9B9A97]">로그인 계정</span>
      </StaticRow>
    </section>
  );
}

/* ══════════════════ 카드2: 알림 설정 (토글 즉시 PATCH · 낙관적) ══════════════════ */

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

/** 토글 스위치 — track 40x22 radius 3px, on #2EAADC / off #D3D1CB, knob 16x16 radius 2px. */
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
      className={`relative h-[22px] w-10 shrink-0 rounded-[3px] transition-colors duration-150 ${
        checked ? "bg-[#2EAADC]" : "bg-[#D3D1CB]"
      } disabled:opacity-50`}
    >
      <span
        aria-hidden
        className={`absolute top-[3px] h-4 w-4 rounded-[2px] bg-white shadow-[0_1px_2px_rgba(15,15,15,0.1)] transition-[left] duration-150 ${
          checked ? "left-[21px]" : "left-[3px]"
        }`}
      />
    </button>
  );
}

function NotificationsCard({ me, onSaved }: { me: MeOut | null; onSaved: (m: MeOut) => void }) {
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
      <h2 className={cardHeadCls}>알림 설정</h2>
      {error && <p className={`${errBannerCls} mx-6 mt-4`}>{error}</p>}
      {!me && <p className="px-6 py-4 text-[14px] text-[#9B9A97]">불러오는 중…</p>}
      {me &&
        NOTIF_ROWS.map((row, i) => (
          <div
            key={row.key}
            className={`${rowBase} ${rowPad} ${i < NOTIF_ROWS.length - 1 ? rowBorder : ""}`}
          >
            <div className="min-w-0 flex-1">
              <div className="text-[14px] font-medium text-[#37352F]">{row.title}</div>
              <p className="m-0 mt-0.5 text-[13px] text-[#787774]">{row.desc}</p>
            </div>
            <ToggleSwitch
              checked={valueOf(row.key)}
              disabled={saving !== null}
              onToggle={() => toggle(row.key)}
              label={row.title}
            />
          </div>
        ))}
    </section>
  );
}

/* ══════════════════ 카드3: 연결된 로그인 (조회 전용) ══════════════════ */

const PROVIDER_META: { provider: string; label: string; tileCls: string; icon: ReactNode }[] = [
  {
    provider: "password",
    label: "이메일 로그인",
    tileCls: "border border-[#E9E9E7] bg-[#F7F6F3] text-[#787774]",
    icon: <LockIcon />,
  },
  { provider: "google", label: "Google", tileCls: "btn-google", icon: <GoogleIcon /> },
  { provider: "github", label: "GitHub", tileCls: "btn-github", icon: <GitHubIcon /> },
  { provider: "kakao", label: "카카오", tileCls: "btn-kakao", icon: <KakaoIcon /> },
  { provider: "naver", label: "네이버", tileCls: "btn-naver", icon: <NaverIcon /> },
];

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
      <h2 className={cardHeadCls}>연결된 로그인</h2>
      {error && <p className={`${errBannerCls} mx-6 mt-4`}>{error}</p>}
      {!error && loading && <p className="px-6 py-4 text-[14px] text-[#9B9A97]">불러오는 중…</p>}
      {!error &&
        !loading &&
        identities &&
        PROVIDER_META.map((meta, i) => {
          const found = identities.find((it) => it.provider === meta.provider);
          const connected = found?.connected === true;
          const since = fmtDate(found?.created_at);
          return (
            <div
              key={meta.provider}
              className={`${rowBase} ${rowPadTight} !gap-3.5 ${i < PROVIDER_META.length - 1 ? rowBorder : ""}`}
            >
              <span
                className={`${meta.tileCls} flex h-[30px] w-[30px] shrink-0 items-center justify-center rounded-[4px]`}
                aria-hidden
              >
                {meta.icon}
              </span>
              <div className="min-w-0 flex-1">
                <div className="text-[14px] font-medium text-[#37352F]">{meta.label}</div>
                {connected && since && <div className="text-[12px] text-[#9B9A97]">{since} 연결</div>}
              </div>
              {connected ? (
                <span className="shrink-0 rounded-[3px] bg-[#DDEDEA] px-2 py-0.5 text-[12px] font-medium text-[#0F7B6C]">
                  연결됨
                </span>
              ) : (
                <span className="shrink-0 rounded-[3px] bg-[#F1F0EE] px-2 py-0.5 text-[12px] font-medium text-[#9B9A97]">
                  미연결
                </span>
              )}
            </div>
          );
        })}
    </section>
  );
}

/* ══════════════════ 카드4: 비밀번호 ══════════════════ */

function PasswordCard({
  identities,
  loading,
  onPasswordSet,
}: {
  identities: IdentityOut[] | null;
  loading: boolean;
  onPasswordSet: () => void;
}) {
  const hasPassword = identities?.find((it) => it.provider === "password")?.connected === true;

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
        hasPassword ? { current_password: current, new_password: next } : { new_password: next }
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
  const fieldLabelCls = "flex flex-col gap-1.5 text-[13px] font-medium text-[#37352F]";

  return (
    <section className={cardCls}>
      <h2 className={cardHeadCls}>비밀번호</h2>
      <div className="px-6 py-5">
        {loading && <p className="text-[14px] text-[#9B9A97]">불러오는 중…</p>}
        {!loading && identities && (
          <>
            <p className="m-0 text-[13px] text-[#787774]">
              {hasPassword
                ? "이메일 로그인에 사용하는 비밀번호를 변경합니다."
                : "소셜 로그인 전용 계정입니다 — 비밀번호를 설정하면 이메일로도 로그인할 수 있습니다."}
            </p>

            {success && (
              <p className="m-0 mt-4 rounded-[4px] border border-[#DDEDEA] bg-[#EDF6F3] px-3 py-2 text-[13px] font-medium text-[#0F7B6C]">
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
                className={`${smallBtnCls} mt-4 !px-3.5 !py-2`}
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
                  <button type="submit" disabled={saving} className={primaryBtnCls}>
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
                      className={smallBtnCls}
                    >
                      취소
                    </button>
                  )}
                </div>
              </form>
            )}
          </>
        )}
      </div>
    </section>
  );
}

/* ══════════════════ 카드5: 계정 삭제 (위험 영역) ══════════════════ */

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
  const hasPassword = identities?.find((it) => it.provider === "password")?.connected === true;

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
      // 서버는 이미 삭제·세션 전체 revoke — logout()은 로컬 클리어가 핵심.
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
    <section className="rounded-[8px] border border-[#E9E9E7] bg-white">
      <h2 className="m-0 border-b border-[#E9E9E7] px-6 py-4 text-[17px] font-semibold text-[#E03E3E]">
        계정 삭제
      </h2>
      <div className="px-6 py-5">
        <p className="m-0 text-[13px] text-[#787774]">
          삭제하면 학습 기록과 계정 정보가 모두 사라지며 되돌릴 수 없습니다. 연결된 소셜 로그인도
          모두 해제됩니다.
        </p>

        {loading && <p className="mt-4 text-[14px] text-[#9B9A97]">불러오는 중…</p>}

        {!loading && !open && (
          <button
            type="button"
            onClick={() => {
              setOpen(true);
              setConfirmValue("");
              setError(null);
            }}
            className={`${dangerBtnCls} mt-4`}
          >
            계정 삭제
          </button>
        )}

        {!loading && open && (
          <form onSubmit={handleDelete} className="mt-4 flex max-w-[360px] flex-col gap-3">
            <p className="m-0 text-[13px] font-medium text-[#37352F]">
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
              <button
                type="submit"
                disabled={busy}
                className="rounded-[4px] bg-[#E03E3E] px-4 py-2 text-[13px] font-semibold text-white transition-opacity hover:opacity-90 disabled:opacity-40"
              >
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
                className={smallBtnCls}
              >
                취소
              </button>
            </div>
          </form>
        )}
      </div>
    </section>
  );
}

/* ══════════════════ 일일 활동 히트맵 (16주 · 4단 초록) ══════════════════ */

function isoOf(d: Date): string {
  const m = String(d.getMonth() + 1).padStart(2, "0");
  const day = String(d.getDate()).padStart(2, "0");
  return `${d.getFullYear()}-${m}-${day}`;
}

/** 레벨 색 4단: #EBECED(없음) → #DDEDEA → #8FC6BA → #0F7B6C (design-ref 스펙). */
const TIER_COLORS = ["#EBECED", "#DDEDEA", "#8FC6BA", "#0F7B6C"] as const;

function tierColor(count: number): string {
  if (count <= 0) return TIER_COLORS[0];
  if (count <= 2) return TIER_COLORS[1];
  if (count <= 4) return TIER_COLORS[2];
  return TIER_COLORS[3];
}

/** 연속 학습일 — 오늘(또는 오늘 미활동 시 어제)부터 뒤로 count>0 연속. */
function computeStreak(active: Set<string>): number {
  let streak = 0;
  const d = new Date();
  d.setHours(0, 0, 0, 0);
  if (!active.has(isoOf(d))) d.setDate(d.getDate() - 1);
  while (active.has(isoOf(d))) {
    streak++;
    d.setDate(d.getDate() - 1);
  }
  return streak;
}

function HeatmapCard({ daily }: { daily: DailyActivity[] }) {
  const counts = new Map(daily.map((d) => [d.date, d.count]));
  const active = new Set(daily.filter((d) => d.count > 0).map((d) => d.date));
  const streak = computeStreak(active);

  // 최근 16주 창을 주 시작(일요일)에 정렬 — 열=주, 행=요일 7.
  const today = new Date();
  today.setHours(0, 0, 0, 0);
  const start = new Date(today);
  start.setDate(start.getDate() - (16 * 7 - 1));
  start.setDate(start.getDate() - start.getDay());

  const weeks: { iso: string; count: number; inRange: boolean }[][] = [];
  const cursor = new Date(start);
  while (cursor.getTime() <= today.getTime()) {
    const week: (typeof weeks)[number] = [];
    for (let i = 0; i < 7; i++) {
      week.push({
        iso: isoOf(cursor),
        count: counts.get(isoOf(cursor)) ?? 0,
        inRange: cursor.getTime() <= today.getTime(),
      });
      cursor.setDate(cursor.getDate() + 1);
    }
    weeks.push(week);
  }

  const cellBase = "h-[11px] w-[11px] rounded-[2px]";

  return (
    <section className={`${cardCls} px-6 py-5`}>
      <div className="mb-4 flex flex-wrap items-baseline justify-between gap-2">
        <h2 className="m-0 text-[17px] font-semibold text-[#37352F]">일일 활동 기록</h2>
        <span className="text-[13px] text-[#9B9A97]">
          최근 16주 · {streak > 0 ? `연속 ${streak}일 학습 중` : "학습을 시작해 보세요"}
        </span>
      </div>

      <div className="ssb-scroll overflow-x-auto pb-1">
        <div className="flex w-max gap-[3px]">
          {weeks.map((week, wi) => (
            <div key={wi} className="flex flex-col gap-[3px]">
              {week.map((cell) =>
                cell.inRange ? (
                  <div
                    key={cell.iso}
                    title={`${cell.iso} · ${cell.count}개`}
                    className={cellBase}
                    style={{ background: tierColor(cell.count) }}
                  />
                ) : (
                  <div key={cell.iso} className={`${cellBase} opacity-0`} aria-hidden />
                )
              )}
            </div>
          ))}
        </div>
      </div>

      <div className="mt-3 flex items-center justify-end gap-[5px] text-[11px] text-[#9B9A97]">
        적음
        {TIER_COLORS.map((c) => (
          <span key={c} className={cellBase} style={{ background: c }} />
        ))}
        많음
      </div>
    </section>
  );
}

/* ══════════════════ 나의 학습 (요약 + CTA) ══════════════════ */

function LearningSummaryCard({ activity }: { activity: ActivityOut }) {
  const lastLearned = fmtDate(activity.last_learned_at);

  // [이어서 학습하기]는 내비의 같은 이름 버튼과 같은 곳으로 가야 한다 — 마지막에
  // 학습하던 절. 이름이 같은데 목적지가 다르면 어느 쪽이 진짜인지 알 수 없다.
  // 진도를 못 읽었거나 이력이 없으면 커리큘럼으로 보낸다(내비와 동일 규칙).
  const [resumeHref, setResumeHref] = useState<string | null>(null);
  useEffect(() => {
    let alive = true;
    void getProgress().then((p) => {
      if (alive) setResumeHref(resumeHrefFrom(p));
    });
    return () => {
      alive = false;
    };
  }, []);
  const rows: { label: string; value: string; muted?: boolean }[] = [
    { label: "완료 레슨", value: `${activity.completed_lessons}개` },
    { label: "진행 중", value: `${activity.in_progress_lessons}개` },
    {
      label: "최근 학습일",
      value: lastLearned ?? "아직 없음",
      muted: !lastLearned,
    },
  ];

  return (
    <section className={cardCls}>
      <h2 className={cardHeadCls}>나의 학습</h2>
      {rows.map((r, i) => (
        <div key={r.label} className={`${rowBase} ${rowPad} ${i < rows.length - 1 ? rowBorder : ""}`}>
          <span className={rowLabelCls}>{r.label}</span>
          <span className={`flex-1 text-[14px] ${r.muted ? "text-[#C4C3C0]" : "text-[#37352F]"}`}>
            {r.value}
          </span>
        </div>
      ))}
      {/* 안내 문구를 걷어낸 자리 — 버튼만 남으므로 justify-end로 오른쪽 정렬을 유지한다
          (justify-between이면 홀로 남은 버튼이 왼쪽으로 붙는다). */}
      <div className={`${rowBase} ${rowPad} justify-end`}>
        <Link
          href={resumeHref ?? LEARN_FALLBACK_HREF}
          className={`${primaryBtnCls} !px-4 !py-2.5 !text-[14px]`}
        >
          이어서 학습하기 →
        </Link>
      </div>
    </section>
  );
}

/* ══════════════════ 진단 이력 (F-DIAG-002 — api-spec §8.7.5) ══════════════════ */

function DiagnosisHistoryCard() {
  const [rows, setRows] = useState<DiagnosisHistoryEntry[] | null>(null);
  const [error, setError] = useState<string | null>(null);

  useEffect(() => {
    let alive = true;
    getMyDiagnoses()
      .then((r) => {
        if (alive) setRows(r);
      })
      .catch((err: unknown) => {
        if (alive) setError(errText(err, "진단 기록을 불러오지 못했습니다."));
      });
    return () => {
      alive = false;
    };
  }, []);

  return (
    <section className={cardCls}>
      <h2 className={cardHeadCls}>진단 기록</h2>
      {error && <p className={`${rowPad} m-0 text-[13.5px] text-[#D64545]`}>{error}</p>}
      {!error && rows === null && (
        <p className={`${rowPad} m-0 text-[14px] text-[#9B9A97]`}>불러오는 중…</p>
      )}
      {!error && rows !== null && rows.length === 0 && (
        <div className={`${rowBase} ${rowPad} justify-between`}>
          <p className="m-0 min-w-0 flex-1 text-[13.5px] leading-[1.6] text-[#787774]">
            아직 저장된 진단 결과가 없습니다 — 진단을 마치면 여기에 쌓이고, 다음 진단과
            점수를 비교할 수 있습니다.
          </p>
          <Link href="/diagnosis" className={`${primaryBtnCls} !px-4 !py-2.5 !text-[14px]`}>
            진단 시작하기 →
          </Link>
        </div>
      )}
      {/* 행 전체가 그 진단의 결과로 가는 링크다(2026-08-06). 예전에는 점수만 보이고
          **무엇을 틀렸는지**는 다시 볼 수 없었다 — 기록이 남아 있는데 열 수가 없었다. */}
      {!error &&
        rows?.map((h, i) => (
          <Link
            key={h.session_id}
            href={`/diagnosis/result?session=${encodeURIComponent(h.session_id)}`}
            className={`${rowBase} ${rowPad} ${i < rows.length - 1 ? rowBorder : ""} no-underline transition-colors hover:bg-[#F7F6F3]`}
          >
            <span className="w-[52px] shrink-0 text-[20px] font-bold leading-none tracking-[-0.4px] text-[#37352F]">
              {h.readiness_pct}%
            </span>
            <div className="min-w-0 flex-1">
              <div className="text-[14px] font-medium leading-[1.4] text-[#37352F]">
                {h.scope_label} · {h.item_count}문항
              </div>
              <div className="mt-0.5 text-[12.5px] text-[#9B9A97]">
                {fmtDate(h.completed_at) ?? "—"}
                {h.weakest_subject
                  ? ` · 가장 약한 과목 ${h.weakest_subject.label} ${h.weakest_subject.pct}%`
                  : ""}
              </div>
            </div>
            <span className="shrink-0 text-[13px] font-medium text-[#787774]">결과 보기 →</span>
          </Link>
        ))}
      {!error && rows !== null && rows.length > 0 && (
        <div className={`${rowBase} ${rowPad} justify-between`}>
          <p className="m-0 min-w-0 flex-1 text-[13px] text-[#787774]">
            같은 모드로 다시 응시하면 문항이 새로 뽑혀 점수 변화를 볼 수 있습니다.
          </p>
          <Link href="/diagnosis" className={`${primaryBtnCls} !px-4 !py-2.5 !text-[14px]`}>
            다시 진단하기 →
          </Link>
        </div>
      )}
    </section>
  );
}


/* ══════════ 장별 진단 기록 (F-QUIZ-002 — 2026-08-06) ══════════ */

/** 한 챕터에서 푼 절 점검을 모은 것 — 장 진단이 한 번에 남기는 모양 그대로다. */
interface ChapterRecord {
  ref: ChapterRef;
  rows: { no: number; title: string; correct: number; total: number }[];
  correct: number;
  total: number;
  /** 그 챕터에서 마지막으로 문제를 푼 시각(ISO) */
  at: string;
}

/**
 * 진도 문서의 `section_quiz`를 챕터로 묶는다.
 *
 * 장 진단과 절 점검이 같은 곳에 성적을 남기므로 여기 모이는 것은 "이 장에서 푼 점검"
 * 전체다. 굳이 둘을 갈라 놓지 않는다 — 학습자가 알고 싶은 것은 어느 경로로 풀었는지가
 * 아니라 **이 장의 어느 절이 약한가**이고, 그 답은 둘을 합쳐야 온전해진다.
 */
function groupByChapter(progress: ProgressDoc): ChapterRecord[] {
  const index = chapterIndex();
  const byLesson = new Map<string, ChapterRecord>();

  for (const [key, score] of Object.entries(progress.section_quiz ?? {})) {
    const sep = key.indexOf("::");
    if (sep < 0) continue;
    const lessonId = key.slice(0, sep);
    const sectionId = key.slice(sep + 2);
    const ref = index.get(lessonId);
    if (!ref) continue; // 커리큘럼에 없는 레슨(비공개·삭제) — 기록에 내지 않는다
    const section = ref.sections.find((x) => x.id === sectionId);
    if (!section) continue;

    let rec = byLesson.get(lessonId);
    if (!rec) {
      rec = { ref, rows: [], correct: 0, total: 0, at: score.updated_at };
      byLesson.set(lessonId, rec);
    }
    rec.rows.push({
      no: section.no,
      title: section.title,
      correct: score.correct,
      total: score.total,
    });
    rec.correct += score.correct;
    rec.total += score.total;
    if (score.updated_at > rec.at) rec.at = score.updated_at; // ISO는 사전순 = 시각순
  }

  const out = [...byLesson.values()];
  out.forEach((rec) => rec.rows.sort((a, b) => a.no - b.no));
  return out.sort((a, b) => (a.at < b.at ? 1 : -1)); // 최근 순
}

function ChapterQuizHistoryCard() {
  const [records, setRecords] = useState<ChapterRecord[] | null>(null);
  const [openId, setOpenId] = useState<string | null>(null);

  useEffect(() => {
    let alive = true;
    void getProgress().then((doc) => {
      if (alive) setRecords(groupByChapter(doc));
    });
    return () => {
      alive = false;
    };
  }, []);

  return (
    <section className={cardCls}>
      <h2 className={cardHeadCls}>장별 진단 기록</h2>
      {records === null && (
        <p className={`${rowPad} m-0 px-6 text-[14px] text-[#9B9A97]`}>불러오는 중…</p>
      )}
      {records !== null && records.length === 0 && (
        <div className={`${rowBase} ${rowPad} justify-between`}>
          <p className="m-0 min-w-0 flex-1 text-[13.5px] leading-[1.6] text-[#787774]">
            아직 장별 진단 기록이 없습니다 — 커리큘럼에서 챕터의 &ldquo;진단 문제 풀기&rdquo;를
            누르면 절마다 어디가 약한지 여기에 쌓입니다.
          </p>
          <Link href="/curriculum" className={`${primaryBtnCls} !px-4 !py-2.5 !text-[14px]`}>
            커리큘럼 →
          </Link>
        </div>
      )}
      {records?.map((rec, i) => {
        const pct = rec.total ? Math.round((rec.correct / rec.total) * 100) : 0;
        const solid = rec.rows.filter((r) => r.correct >= r.total).length;
        const open = openId === rec.ref.lessonId;
        return (
          <div
            key={rec.ref.lessonId}
            className={i < records.length - 1 ? rowBorder : ""}
          >
            <button
              type="button"
              onClick={() => setOpenId(open ? null : rec.ref.lessonId)}
              aria-expanded={open}
              className={`${rowBase} ${rowPad} w-full cursor-pointer border-none bg-transparent text-left transition-colors hover:bg-[#F7F6F3]`}
            >
              <span className="w-[52px] shrink-0 text-[20px] font-bold leading-none tracking-[-0.4px] text-[#37352F]">
                {pct}%
              </span>
              <span className="min-w-0 flex-1">
                <span className="block text-[14px] font-medium leading-[1.4] text-[#37352F]">
                  {rec.ref.subjectTitle} · {rec.ref.chapterNo}장 {rec.ref.chapterTitle}
                </span>
                <span className="mt-0.5 block text-[12.5px] text-[#9B9A97]">
                  {fmtDate(rec.at) ?? "—"} · 절 {rec.rows.length}개 중 {solid}개 탄탄 ·{" "}
                  {rec.total}문항 중 {rec.correct}문항 정답
                </span>
              </span>
              <span className="shrink-0 text-[13px] font-medium text-[#787774]">
                {open ? "접기 ▲" : "결과 보기 ▼"}
              </span>
            </button>

            {open && (
              <ul className="m-0 list-none px-6 pb-4 pt-0">
                {rec.rows.map((row) => {
                  const style = TIER_STYLE[tierOf(row.correct, row.total)];
                  return (
                    <li key={row.no}>
                      <Link
                        href={`/lessons/${rec.ref.lessonId}/s/${row.no}`}
                        className="flex items-center gap-3 rounded-[4px] px-3 py-2 no-underline transition-colors hover:bg-[#F7F6F3]"
                      >
                        <span className="w-[18px] shrink-0 text-[12px] font-semibold text-[#9B9A97]">
                          {row.no}
                        </span>
                        <span className="min-w-0 flex-1 text-[13.5px] leading-[1.5] text-[#37352F]">
                          {row.title}
                        </span>
                        <span className="shrink-0 text-[13px] font-medium tabular-nums text-[#787774]">
                          {row.correct}/{row.total}
                        </span>
                        <span
                          className="inline-block w-[62px] shrink-0 rounded-[3px] py-[3px] text-center text-[11.5px] font-medium leading-[1.2]"
                          style={{ background: style.bg, color: style.fg }}
                        >
                          {style.label}
                        </span>
                      </Link>
                    </li>
                  );
                })}
              </ul>
            )}
          </div>
        );
      })}
    </section>
  );
}

/* ══════════════════ 활동 탭 ══════════════════ */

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
  if (!activity) return <p className="m-0 text-[14px] text-[#9B9A97]">불러오는 중…</p>;

  return (
    <div className="flex flex-col gap-6">
      <HeatmapCard daily={activity.daily} />
      <LearningSummaryCard activity={activity} />
      <DiagnosisHistoryCard />
      <ChapterQuizHistoryCard />
    </div>
  );
}

/* ══════════════════ 페이지 본문 ══════════════════ */

type Tab = "account" | "activity";

const TABS: { id: Tab; label: string }[] = [
  { id: "account", label: "계정 관리" },
  { id: "activity", label: "일일 활동 기록" },
];

/** 딥링크 진입점 — 내비 [내 학습 진도]가 여는 자리(사용자 확정 2026-08-05). */
export const ACTIVITY_TAB_HREF = "/me?tab=activity";

export default function AccountV2() {
  const router = useRouter();
  const [tab, setTab] = useState<Tab>("account");

  // ?tab=activity 딥링크 — 내비 [내 학습 진도]가 활동 탭을 바로 연다.
  // SSR에서는 쿼리를 읽지 않고(정적 렌더 유지) 마운트 후 한 번만 반영한다.
  useEffect(() => {
    const q = new URLSearchParams(window.location.search).get("tab");
    if (TABS.some((t) => t.id === q)) setTab(q as Tab);
  }, []);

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

  // ---- 데이터: GET /me + GET /me/identities ----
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
    // eslint-disable-next-line react-hooks/exhaustive-deps
  }, [user?.id, loadIdentities]);

  const handleMeSaved = useCallback((m: MeOut) => {
    setMe((prev) => ({ ...(prev ?? m), ...m }));
  }, []);

  // ---- mock 모드: 계정 관리 미지원 안내 ----
  if (DATA_SOURCE !== "api") {
    return (
      <div className="mx-auto max-w-[760px] px-6 pb-24 pt-12">
        <h1 className="m-0 text-[28px] font-bold tracking-[-0.25px] text-[#37352F]">마이페이지</h1>
        <div className={`${cardCls} mt-8 px-6 py-8 text-center`}>
          <p className="m-0 text-[15px] font-semibold text-[#37352F]">
            mock 모드에서는 계정 관리를 사용할 수 없습니다
          </p>
          <p className="mt-2 text-[14px] text-[#9B9A97]">
            api 모드(
            <code className="rounded-[4px] bg-[#F1F0EE] px-1 font-mono text-[13px]">
              NEXT_PUBLIC_DATA_SOURCE=api
            </code>
            )에서 로그인 후 이용해주세요.
          </p>
        </div>
      </div>
    );
  }

  // 가드 판정 전/리다이렉트 중 — 콘텐츠 플래시 방지
  if (!checked || !user) {
    return (
      <div className="mx-auto max-w-[760px] px-6 pb-24 pt-12">
        <p className="m-0 text-[14px] text-[#9B9A97]">불러오는 중…</p>
      </div>
    );
  }

  const displayMe: MeOut = me ?? user;

  return (
    <div className="mx-auto max-w-[760px] px-6 pb-24 pt-12">
      {/* ---- 헤더: 아바타 + 이름 + 역할칩 + 이메일 ---- */}
      <header className="flex items-center gap-4">
        <span
          className="flex h-[52px] w-[52px] shrink-0 items-center justify-center rounded-full bg-[#DDEBF1] text-[20px] font-bold text-[#0B6E99]"
          aria-hidden
        >
          {initialOf(displayMe)}
        </span>
        <div className="min-w-0">
          <div className="flex flex-wrap items-center gap-2">
            <h1 className="m-0 truncate text-[28px] font-bold tracking-[-0.25px] text-[#37352F]">
              {displayMe.name}
            </h1>
            <span className="rounded-[3px] bg-[#DDEBF1] px-2 py-0.5 text-[12px] font-medium text-[#0B6E99]">
              {ROLE_LABELS[displayMe.role] ?? displayMe.role}
            </span>
          </div>
          <p className="m-0 mt-0.5 truncate text-[14px] text-[#9B9A97]">{displayMe.email}</p>
        </div>
      </header>

      {/* ---- 탭 ---- */}
      <div
        className="mb-7 mt-8 flex gap-1 border-b border-[#E9E9E7]"
        role="tablist"
        aria-label="마이페이지 메뉴"
      >
        {TABS.map((t) => {
          const active = tab === t.id;
          return (
            <button
              key={t.id}
              type="button"
              role="tab"
              aria-selected={active}
              onClick={() => setTab(t.id)}
              className={`-mb-px border-b-2 px-3.5 py-2.5 text-[14px] transition-colors ${
                active
                  ? "border-[#37352F] font-semibold text-[#37352F]"
                  : "border-transparent font-medium text-[#9B9A97] hover:text-[#37352F]"
              }`}
            >
              {t.label}
            </button>
          );
        })}
      </div>

      {/* ---- 탭 콘텐츠 ---- */}
      {tab === "account" ? (
        <div className="flex flex-col gap-6">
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
  );
}
