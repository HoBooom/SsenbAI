import type { ReactNode } from "react";

/** Utility card: white surface, hairline border, lg radius, no shadow. */
export function Card({
  className = "",
  children,
}: {
  className?: string;
  children: ReactNode;
}) {
  return (
    <div
      className={`bg-canvas border border-hairline rounded-lg p-6 ${className}`}
    >
      {children}
    </div>
  );
}
