/**
 * 클릭/탭 유도 아이콘(MousePointerClick 계열, 인라인 SVG).
 * 코드 미니 사전 힌트·시각자료 상태 버튼 등 "클릭 가능"을 알리는 곳에 공용으로 쓴다.
 */
export function ClickIcon({ className = "h-3.5 w-3.5" }: { className?: string }) {
  return (
    <svg
      className={className}
      viewBox="0 0 24 24"
      fill="none"
      stroke="currentColor"
      strokeWidth={2}
      strokeLinecap="round"
      strokeLinejoin="round"
      aria-hidden="true"
    >
      <path d="M9 9l5 12 1.8-5.2L21 14 9 9z" />
      <path d="M7.2 2.2 8 5.1" />
      <path d="M5.1 8l-2.9-.8" />
      <path d="M14 4.1 12 6" />
      <path d="M6 12l-1.9 2" />
    </svg>
  );
}
