import { AdminV2 } from "@/components/admin/AdminV2";

/**
 * 관리 콘솔 (/admin) — Claude Design "Admin.dc.html" 충실 구현(Paper & Ink, Notion식 보드).
 * 콘솔 상단바 + 콘텐츠 검수 칸반(초안/검수 중/발행됨) + 최근 편집 표.
 *
 * 역할 가드(instructor/org_admin/super_admin)와 정적 대표 데이터 렌더는 AdminV2가 담당
 * (콘텐츠 상태 목록 API 연결 시 데이터만 교체 가능하도록 데이터/뷰 분리).
 */
export default function AdminPage() {
  return <AdminV2 />;
}
