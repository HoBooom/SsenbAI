"use client";

import type { Depth } from "@/lib/types";

/**
 * Easy / Master explanation-depth toggle. Render-only toggle; a SEPARATE axis
 * from exercise difficulty (which is system-graduated). v2 labels: Easy / Master.
 */
export function DepthToggle({
  depth,
  onChange,
}: {
  depth: Depth;
  onChange: (d: Depth) => void;
}) {
  const opts: { value: Depth; label: string }[] = [
    { value: "easy", label: "Easy" },
    { value: "master", label: "Master" },
  ];
  return (
    <div className="inline-flex rounded-pill border border-hairline p-[3px]">
      {opts.map((o) => {
        const active = o.value === depth;
        return (
          <button
            key={o.value}
            onClick={() => onChange(o.value)}
            aria-pressed={active}
            className={`rounded-pill px-3.5 py-1.5 text-[12px] transition-transform duration-100 active:scale-95 ${
              active ? "bg-primary text-on-dark" : "text-faint"
            }`}
          >
            {o.label}
          </button>
        );
      })}
    </div>
  );
}
