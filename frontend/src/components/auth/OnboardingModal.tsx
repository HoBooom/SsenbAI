"use client";

/**
 * 소셜 로그인 계정 프로필 채우기 팝업 (F-AUTH-003, 2026-08-05).
 *
 * 이메일 가입은 폼에서 프로필을 함께 받지만, Google·GitHub은 provider가 학교·직장
 * 정보를 주지 않는다. 그래서 로그인한 계정의 `onboarding_completed`가 false면
 * 이 팝업을 띄워 한 번만 받는다.
 *
 * 닫기 버튼을 두지 않았다 — 통계의 근간이 되는 값이고, 매번 물어보는 것보다
 * 한 번에 받는 편이 사용자에게도 덜 성가시다. 대신 저장 외 어떤 것도 요구하지 않는다.
 */

import { useCallback, useEffect, useState } from "react";
import { AUTH_EVENT, authFetch, getStoredUser } from "@/lib/auth";
import { API_BASE_URL, DATA_SOURCE } from "@/lib/config";
import {
  ProfileFields,
  toOnboardingProfile,
  validateProfileFields,
} from "@/components/auth/ProfileFields";

export function OnboardingModal() {
  const [open, setOpen] = useState(false);
  const [saving, setSaving] = useState(false);
  const [error, setError] = useState<string | null>(null);

  const [isWorker, setIsWorker] = useState<boolean | null>(null);
  const [isUniversityStudent, setIsUniversityStudent] = useState<boolean | null>(null);
  const [university, setUniversity] = useState("");
  const [major, setMajor] = useState("");
  const [academicYear, setAcademicYear] = useState("");

  /** 로그인 상태에서 /me를 읽어 미완료면 연다. 세션 변화(AUTH_EVENT)마다 다시 본다. */
  const check = useCallback(async () => {
    if (DATA_SOURCE !== "api" || !getStoredUser()) {
      setOpen(false);
      return;
    }
    try {
      const res = await authFetch(`${API_BASE_URL}/me`);
      if (!res.ok) return;
      const me = (await res.json()) as { onboarding_completed?: boolean };
      setOpen(me.onboarding_completed === false);
    } catch {
      /* 네트워크 실패로 팝업을 띄우지는 않는다 — 다음 진입에서 다시 본다 */
    }
  }, []);

  useEffect(() => {
    void check();
    const onAuth = () => void check();
    window.addEventListener(AUTH_EVENT, onAuth);
    return () => window.removeEventListener(AUTH_EVENT, onAuth);
  }, [check]);

  async function handleSave() {
    if (saving) return;
    const state = { isWorker, isUniversityStudent, university, major, academicYear };
    const invalid = validateProfileFields(state);
    if (invalid) {
      setError(invalid);
      return;
    }
    setError(null);
    setSaving(true);
    try {
      const res = await authFetch(`${API_BASE_URL}/me/onboarding`, {
        method: "PUT",
        headers: { "content-type": "application/json" },
        body: JSON.stringify(toOnboardingProfile(state)),
      });
      if (!res.ok) {
        const body = (await res.json().catch(() => null)) as
          | { error?: { message?: string } }
          | null;
        throw new Error(body?.error?.message ?? "저장에 실패했습니다.");
      }
      setOpen(false);
    } catch (err) {
      setError(err instanceof Error ? err.message : "저장에 실패했습니다.");
    } finally {
      setSaving(false);
    }
  }

  if (!open) return null;

  return (
    <div
      role="dialog"
      aria-modal="true"
      aria-labelledby="onboarding-title"
      className="fixed inset-0 z-[100] flex items-start justify-center overflow-y-auto bg-black/40 px-4 py-10"
    >
      <div className="w-full max-w-[460px] rounded-[8px] border border-hairline bg-canvas px-7 py-8">
        <h2 id="onboarding-title" className="m-0 text-[20px] font-bold text-ink">
          거의 다 됐습니다
        </h2>
        <p className="mb-6 mt-2 text-[14px] leading-[1.6] text-secondary">
          학습 경로를 맞추기 위해 두 가지만 알려주세요. 한 번만 입력하면 됩니다.
        </p>

        <ProfileFields
          isWorker={isWorker}
          isUniversityStudent={isUniversityStudent}
          university={university}
          major={major}
          academicYear={academicYear}
          onWorkerChange={setIsWorker}
          onUniversityStudentChange={setIsUniversityStudent}
          onUniversityChange={setUniversity}
          onMajorChange={setMajor}
          onAcademicYearChange={setAcademicYear}
          disabled={saving}
        />

        {error && (
          <p className="mt-4 rounded-[4px] border border-[#F0D9D9] bg-[#FCF3F3] px-3 py-2 text-[13px] text-[#D64545]">
            {error}
          </p>
        )}

        <button
          type="button"
          onClick={handleSave}
          disabled={saving}
          className="mt-6 block w-full rounded-[8px] bg-[#191919] py-[13px] text-center text-[15px] font-medium leading-none text-white transition-colors hover:bg-[#37352F] disabled:opacity-60"
        >
          {saving ? "저장 중…" : "시작하기"}
        </button>
      </div>
    </div>
  );
}
