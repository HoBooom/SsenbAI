import Image from "next/image";
import { BRAND } from "@/lib/assets";

/** PNG brand icon + SsenbAI wordmark (nav + footer). */
export function Logo({ onDark = false }: { onDark?: boolean }) {
  return (
    <span className="flex items-center gap-2.5">
      <Image
        src={BRAND.icon}
        alt="SsenbAI"
        width={34}
        height={34}
        priority
        className="h-[34px] w-[34px] rounded-md object-contain"
      />
      <span
        className={`font-heading text-[21px] ${onDark ? "text-on-dark" : "text-ink"}`}
      >
        SsenbAI
      </span>
    </span>
  );
}
