/** 라우트 전환마다 리마운트되는 템플릿 — 페이지 콘텐츠에 짧은 페이드 인을 준다. */
export default function Template({ children }: { children: React.ReactNode }) {
  return <div className="page-enter">{children}</div>;
}
