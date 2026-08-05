"use client";

import { useId } from "react";
import type { AcademicYear, OnboardingProfile } from "@/lib/auth";
import { UniversityMajorCombobox } from "@/components/auth/UniversityMajorCombobox";

export interface ProfileFieldState {
  isWorker: boolean | null;
  isUniversityStudent: boolean | null;
  university: string;
  major: string;
  academicYear: string;
}

interface ProfileFieldsProps extends ProfileFieldState {
  onWorkerChange: (value: boolean) => void;
  onUniversityStudentChange: (value: boolean) => void;
  onUniversityChange: (value: string) => void;
  onMajorChange: (value: string) => void;
  onAcademicYearChange: (value: string) => void;
  disabled?: boolean;
}

const inputCls =
  "w-full rounded-sm border border-border-input bg-canvas px-3 py-[9px] text-[14px] text-ink outline-none transition-colors placeholder:text-faint focus:border-ink disabled:bg-canvas-soft disabled:text-muted";

function Choice({
  name,
  value,
  selected,
  label,
  onChange,
  disabled,
}: {
  name: string;
  value: boolean;
  selected: boolean;
  label: string;
  onChange: (value: boolean) => void;
  disabled?: boolean;
}) {
  return (
    <label
      className={`flex min-h-11 cursor-pointer items-center gap-2.5 rounded-sm border px-3 py-2 text-[14px] transition-colors ${
        selected
          ? "border-ink bg-canvas-soft font-semibold text-ink"
          : "border-border-input bg-canvas text-secondary"
      } ${disabled ? "cursor-not-allowed opacity-60" : ""}`}
    >
      <input
        type="radio"
        name={name}
        value={value ? "yes" : "no"}
        checked={selected}
        onChange={() => onChange(value)}
        disabled={disabled}
        required
        className="h-4 w-4 shrink-0 accent-ink-solid"
      />
      <span>{label}</span>
    </label>
  );
}

export function validateProfileFields(state: ProfileFieldState): string | null {
  if (state.isWorker === null) return "직장인 여부를 선택해주세요.";
  if (state.isUniversityStudent === null) return "대학생 여부를 선택해주세요.";
  if (!state.isUniversityStudent) return null;
  if (!state.university.trim()) return "대학을 입력해주세요.";
  if (!state.major.trim()) return "학과를 입력해주세요.";
  const year = Number(state.academicYear);
  if (!Number.isInteger(year) || year < 1 || year > 6) {
    return "학년을 1~6 중에서 선택해주세요.";
  }
  return null;
}

export function toOnboardingProfile(state: ProfileFieldState): OnboardingProfile {
  const isWorker = state.isWorker === true;
  const isUniversityStudent = state.isUniversityStudent === true;
  return {
    is_worker: isWorker,
    is_university_student: isUniversityStudent,
    university: isUniversityStudent ? state.university.trim() : null,
    major: isUniversityStudent ? state.major.trim() : null,
    academic_year: isUniversityStudent ? (Number(state.academicYear) as AcademicYear) : null,
  };
}

export function ProfileFields({
  isWorker,
  isUniversityStudent,
  university,
  major,
  academicYear,
  onWorkerChange,
  onUniversityStudentChange,
  onUniversityChange,
  onMajorChange,
  onAcademicYearChange,
  disabled,
}: ProfileFieldsProps) {
  const baseId = useId();
  const workerName = `${baseId}-worker`;
  const studentName = `${baseId}-student`;
  const studentHintId = `${baseId}-student-hint`;

  return (
    <div className="flex flex-col gap-5">
      <div className="rounded-md border border-hairline bg-canvas-soft px-3 py-2.5 text-[13px] leading-[1.5] text-secondary">
        직장인과 대학생 여부는 서로 독립적입니다. 현재 상태에 맞게 두 항목을 각각
        선택해주세요.
      </div>

      <fieldset className="m-0 border-0 p-0">
        <legend className="mb-2 text-[14px] font-semibold text-ink">
          직장인이신가요? <span className="font-normal text-err">필수</span>
        </legend>
        <div className="grid grid-cols-2 gap-2">
          <Choice
            name={workerName}
            value
            selected={isWorker === true}
            label="예, 직장인입니다"
            onChange={onWorkerChange}
            disabled={disabled}
          />
          <Choice
            name={workerName}
            value={false}
            selected={isWorker === false}
            label="아니요"
            onChange={onWorkerChange}
            disabled={disabled}
          />
        </div>
      </fieldset>

      <fieldset className="m-0 border-0 p-0" aria-describedby={studentHintId}>
        <legend className="mb-2 text-[14px] font-semibold text-ink">
          대학생이신가요? <span className="font-normal text-err">필수</span>
        </legend>
        <div className="grid grid-cols-2 gap-2">
          <Choice
            name={studentName}
            value
            selected={isUniversityStudent === true}
            label="예, 대학생입니다"
            onChange={onUniversityStudentChange}
            disabled={disabled}
          />
          <Choice
            name={studentName}
            value={false}
            selected={isUniversityStudent === false}
            label="아니요"
            onChange={onUniversityStudentChange}
            disabled={disabled}
          />
        </div>
        <p id={studentHintId} className="mb-0 mt-1.5 text-[12px] text-muted">
          대학생을 선택하면 대학·학과·학년 정보가 필요합니다.
        </p>
      </fieldset>

      {isUniversityStudent === true && (
        <div className="grid gap-4 border-l-2 border-hairline pl-4" aria-label="대학생 정보">
          <UniversityMajorCombobox
            university={university}
            major={major}
            onUniversityChange={onUniversityChange}
            onMajorChange={onMajorChange}
            disabled={disabled}
          />
          <label className="flex flex-col gap-1.5 text-[14px] font-semibold text-ink">
            학년
            <select
              required
              value={academicYear}
              onChange={(event) => onAcademicYearChange(event.target.value)}
              disabled={disabled}
              className={inputCls}
            >
              <option value="">학년 선택</option>
              {[1, 2, 3, 4, 5, 6].map((year) => (
                <option key={year} value={year}>
                  {year}학년
                </option>
              ))}
            </select>
          </label>
        </div>
      )}
    </div>
  );
}
