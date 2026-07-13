import Image from "next/image";
import { BRAND } from "@/lib/assets";

/** PNG brand icon + SsenbAI wordmark — 시안 전역 내비 스펙(28px 아이콘 + 19px 워드마크). */
export function Logo({ onDark = false }: { onDark?: boolean }) {
  return (
    <span className="flex items-center gap-[9px]">
      <Image
        src={BRAND.icon}
        alt="SsenbAI"
        width={28}
        height={28}
        priority
        className="h-[28px] w-[28px] rounded-[6px] object-contain"
      />
      <span
        className={`text-[19px] font-bold tracking-[-0.4px] ${onDark ? "text-on-dark" : "text-ink"}`}
      >
        SsenbAI
      </span>
    </span>
  );
}
