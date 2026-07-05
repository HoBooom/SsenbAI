import { ButtonLink } from "@/components/ui/Button";

/**
 * Admin/instructor console stub (F-AUTH-001). Linked from GlobalNav only for
 * instructor/org_admin/super_admin roles in api mode. Full console (learning
 * analytics, content CMS, class management — 명세 §9) is a follow-up feature.
 */
export default function AdminPage() {
  return (
    <div className="mx-auto max-w-[680px] px-6 py-24 text-center">
      <span className="inline-flex items-center rounded-pill border border-hairline bg-canvas px-3 py-1 text-[12px] text-faint">
        교수자 · 관리자 전용
      </span>
      <h1 className="mt-4 text-[30px] text-ink">관리 콘솔 (준비 중)</h1>
      <p className="mt-3 text-[15px] text-muted">
        학습 분석·리텐션 대시보드, 콘텐츠 CMS, 반 관리가 이곳에 제공될
        예정입니다.
      </p>
      <div className="mt-8 flex justify-center">
        <ButtonLink href="/" variant="secondary">
          홈으로
        </ButtonLink>
      </div>
    </div>
  );
}
