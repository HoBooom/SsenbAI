import type { Metadata } from "next";
import DiagnosisFlow from "@/components/diagnosis/DiagnosisFlow";

export const metadata: Metadata = {
  title: "실력 진단 — SsenbAI",
  description:
    "AI 엔지니어 실력 진단 — 8문항으로 지금 뭘 모르는지 확인하세요. 무료, 가입 불필요.",
};

export default function DiagnosisPage() {
  return <DiagnosisFlow />;
}
