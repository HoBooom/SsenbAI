"use client";

import type { Difficulty } from "@/lib/types";

const ORDER: Difficulty[] = ["easy", "medium", "hard"];
const LABEL: Record<Difficulty, string> = {
  easy: "Easy",
  medium: "Medium",
  hard: "Hard",
};

/**
 * System-driven sequential graduation (easy -> medium -> hard). Locked levels
 * are disabled and unlock only after the current level is cleared.
 */
export function GraduationBar({
  active,
  unlocked,
  solvedCount,
  totalCount,
  onSelect,
}: {
  active: Difficulty;
  unlocked: Set<Difficulty>;
  solvedCount: number;
  totalCount: number;
  onSelect: (d: Difficulty) => void;
}) {
  const cleared = solvedCount >= totalCount && totalCount > 0;

  return (
    <div className="flex flex-wrap items-center gap-2.5">
      <span className="mr-1 text-[13px] text-faint">난이도 졸업</span>
      {ORDER.map((d, i) => {
        const isUnlocked = unlocked.has(d);
        const isActive = d === active;
        return (
          <div key={d} className="flex items-center gap-2.5">
            <button
              disabled={!isUnlocked}
              onClick={() => isUnlocked && onSelect(d)}
              className={`rounded-pill border px-[15px] py-[7px] text-[13px] transition-transform duration-100 active:scale-95 ${
                isActive
                  ? "border-primary bg-primary text-on-dark"
                  : isUnlocked
                    ? "border-primary text-primary"
                    : "border-hairline text-faint"
              }`}
            >
              {LABEL[d]}
              {!isUnlocked && " · 잠김"}
            </button>
            {i < ORDER.length - 1 && (
              <span className="text-faint" aria-hidden>
                →
              </span>
            )}
          </div>
        );
      })}
      <span className="ml-auto text-[13px] text-faint">
        {LABEL[active]} 진행 {solvedCount}/{totalCount}
        {cleared ? " · 다음 난이도 해제" : ""}
      </span>
    </div>
  );
}
