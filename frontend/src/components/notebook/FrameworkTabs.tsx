"use client";

import type { Framework } from "@/lib/types";

const FRAMEWORKS: { id: Framework; label: string }[] = [
  { id: "numpy", label: "NumPy" },
  { id: "pytorch", label: "PyTorch" },
  { id: "tensorflow", label: "TensorFlow" },
];

export function FrameworkTabs({
  framework,
  onChange,
}: {
  framework: Framework;
  onChange: (f: Framework) => void;
}) {
  return (
    <div className="inline-flex rounded-pill border border-hairline p-[3px]">
      {FRAMEWORKS.map((f) => {
        const active = f.id === framework;
        return (
          <button
            key={f.id}
            onClick={() => onChange(f.id)}
            aria-pressed={active}
            className={`rounded-pill px-3 py-1.5 text-[12px] transition-transform duration-100 active:scale-95 ${
              active ? "bg-primary text-on-dark" : "text-faint"
            }`}
          >
            {f.label}
          </button>
        );
      })}
    </div>
  );
}
