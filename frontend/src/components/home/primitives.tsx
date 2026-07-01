import type { ReactNode } from "react";

/** Small uppercase eyebrow label above section headings. */
export function SectionEyebrow({ children }: { children: ReactNode }) {
  return (
    <span className="text-[12px] font-bold tracking-[1.5px] text-primary">
      {children}
    </span>
  );
}

/** macOS traffic-light window dots. */
export function WindowDots({ size = 9 }: { size?: number }) {
  const style = { width: size, height: size };
  return (
    <div className="flex items-center gap-1.5">
      <span className="win-r inline-block rounded-full" style={style} />
      <span className="win-y inline-block rounded-full" style={style} />
      <span className="win-g inline-block rounded-full" style={style} />
    </div>
  );
}

/** Floating white "code window" card used in the hero. */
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
      className={`rounded-2xl bg-canvas p-4 shadow-float ${className}`}
      style={style}
    >
      <div className="mb-3">
        <WindowDots />
      </div>
      <div className="text-[15px] font-semibold leading-snug text-ink">
        {title}
      </div>
    </div>
  );
}
