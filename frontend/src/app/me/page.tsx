/**
 * 마이페이지 (/me, F-ACCOUNT-001·002) — Claude Design "Paper & Ink" 재설계.
 * 본문 UI·데이터 로직은 client 컴포넌트 AccountV2로 이관(design-ref/Account.dc.html).
 * 전역 nav/footer는 Chrome이 제공하므로 여기서 렌더하지 않는다.
 */
import AccountV2 from "@/components/account/AccountV2";

export default function MePage() {
  return <AccountV2 />;
}
