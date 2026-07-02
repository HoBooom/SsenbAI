import type { ReactNode } from "react";

/** Small uppercase eyebrow label above section headings. */
export function SectionEyebrow({ children }: { children: ReactNode }) {
  return (
    <span className="text-[12px] font-bold tracking-[1.5px] text-primary">
      {children}
    </span>
  );
}

/** macOS traffic-light window dots. size/gap accept any CSS length (px, cqw). */
export function WindowDots({
  size = 9,
  gap = 6,
}: {
  size?: number | string;
  gap?: number | string;
}) {
  const style = { width: size, height: size };
  return (
    <div className="flex items-center" style={{ gap }}>
      <span className="win-r inline-block rounded-full" style={style} />
      <span className="win-y inline-block rounded-full" style={style} />
      <span className="win-g inline-block rounded-full" style={style} />
    </div>
  );
}

/** Floating white "code window" card used in the hero.
    Internals are sized in cqw of the hero's 560px stage container
    (1cqw = 5.6px at full width) so the card scales with the mascot
    composition as one image. Hero-only — don't reuse outside a container. */
export function FloatingCodeCard({
  title,
  className = "",
  style,
}: {
  title: string;
  className?: string;
  style?: React.CSSProperties;
}) {
  return (
    <div
      className={`rounded-[2.85cqw] bg-canvas p-[2.85cqw] shadow-float ${className}`}
      style={style}
    >
      <div className="mb-[2.15cqw]">
        <WindowDots size="1.6cqw" gap="1.05cqw" />
      </div>
      <div className="text-[2.7cqw] font-semibold leading-snug text-ink">
        {title}
      </div>
    </div>
  );
}
