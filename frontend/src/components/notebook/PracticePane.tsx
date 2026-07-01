"use client";

import { useState } from "react";
import type { Framework, Notebook } from "@/lib/types";
import { FrameworkTabs } from "./FrameworkTabs";
import { StudyView } from "./StudyView";
import { ProblemView } from "./ProblemView";

type Mode = "study" | "problem";

/**
 * Right pane (v2): framework tabs + Study ↔ Problem mode switch.
 * Study = read full_solution + static_output; Problem = block placement.
 */
export function PracticePane({
  notebookId,
  notebook,
}: {
  notebookId: string;
  notebook: Notebook;
}) {
  const [framework, setFramework] = useState<Framework>("pytorch");
  const [mode, setMode] = useState<Mode>("study");

  return (
    <div>
      <div className="sticky top-0 z-[2] flex items-center justify-between gap-3 border-b-2 border-ink bg-canvas px-0 pb-2.5 pt-0.5">
        <h2 className="m-0 text-[18px] font-bold text-ink">
          실습 · {mode === "study" ? "코드 학습" : "문제 풀기"}
        </h2>
        <FrameworkTabs framework={framework} onChange={setFramework} />
      </div>

      {mode === "study" ? (
        <StudyView
          notebook={notebook}
          framework={framework}
          onGoProblem={() => setMode("problem")}
        />
      ) : (
        <ProblemView
          notebookId={notebookId}
          notebook={notebook}
          framework={framework}
          onGoStudy={() => setMode("study")}
        />
      )}
    </div>
  );
}
