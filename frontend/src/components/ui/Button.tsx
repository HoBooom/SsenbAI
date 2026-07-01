import Link from "next/link";
import type { ReactNode } from "react";

type Variant = "primary" | "secondary" | "dark" | "black" | "onCta";

const base =
  "inline-flex items-center justify-center font-bold transition-transform duration-100 active:scale-95 disabled:opacity-40 disabled:active:scale-100 cursor-pointer";

const variants: Record<Variant, string> = {
  // signature action-blue button
  primary: "bg-primary text-on-dark rounded-[11px] px-6 py-3.5 text-[16px]",
  // white outline button
  secondary:
    "bg-canvas text-ink border border-border-input rounded-[11px] px-6 py-3.5 text-[16px]",
  // small dark utility rect
  dark: "bg-ink text-on-dark rounded-sm px-[15px] py-2 text-[13px]",
  // nav "내 정보" black pill
  black: "bg-black text-on-dark rounded-md px-5 py-[11px] text-[15px]",
  // white button on the blue CTA banner
  onCta: "bg-canvas text-primary rounded-[11px] px-6 py-3.5 text-[16px]",
};

interface CommonProps {
  variant?: Variant;
  className?: string;
  children: ReactNode;
}

export function Button({
  variant = "primary",
  className = "",
  children,
  ...rest
}: CommonProps & React.ButtonHTMLAttributes<HTMLButtonElement>) {
  return (
    <button className={`${base} ${variants[variant]} ${className}`} {...rest}>
      {children}
    </button>
  );
}

export function ButtonLink({
  variant = "primary",
  className = "",
  href,
  children,
}: CommonProps & { href: string }) {
  return (
    <Link href={href} className={`${base} ${variants[variant]} ${className}`}>
      {children}
    </Link>
  );
}
