import type { ReactNode } from "react";

type Tone = "neutral" | "accent" | "muted" | "level" | "outline";

const tones: Record<Tone, string> = {
  // faint gray tag
  neutral: "bg-surface-muted text-strong",
  // solid action-blue
  accent: "bg-primary text-on-dark",
  // faint outlined
  muted: "bg-canvas text-faint border border-hairline",
  // level tag: accent text on accent surface
  level: "bg-accent-surface text-primary font-semibold",
  // white with ink border
  outline: "bg-canvas text-ink border border-ink",
};

/** Small pill-shaped label / tag (not interactive). */
export function Pill({
  tone = "neutral",
  className = "",
  children,
}: {
  tone?: Tone;
  className?: string;
  children: ReactNode;
}) {
  return (
    <span
      className={`inline-flex items-center rounded-pill px-3 py-1 text-[12px] ${tones[tone]} ${className}`}
    >
      {children}
    </span>
  );
}
