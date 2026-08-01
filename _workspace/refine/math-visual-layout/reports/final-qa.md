# 수학 for 인공지능 9~11장 개선 및 1~11장 시각자료 레이아웃 QA

## 최종 판정

- 9장: 기준선 61/100 FAIL → Round 2 독립 검증 96/100 PASS
- 10장: 기준선 63/100 FAIL → Round 2 섹션 평균 90.7/100 PASS
- 11장: 기준선 58/100 FAIL → Round 2 PASS, 아쉬운 점 0건
- 정본 반영: 18개 섹션, 노출 HTML 시각자료 46개. 9~11장 전체 상태는 109개입니다.

## 콘텐츠·수치 검증

- 1~11장 67개 섹션 `validate_concept`: 위반 0건
- 본문 visual 참조 161건: ID, `bound_section`, asset 존재 오류 0건
- 9~11장 코드 17개: 실제 실행 stdout과 `static_output` 17/17 문자 일치
- 9~11장 `mathcheck`: 47/47 PASS
- 저자 source 재생성: 9장 16/16, 10장 14/14, 11장 16/16 byte-identical
- 11장 계산 자산: numeric 13개, diagram 3개, 수치 claims 41개. 표시값·선언값 변조본이 각각 정상 실패함

## 반응형·시각자료 검증

- `VisualizationFrame`은 `max_height_px`를 초기 힌트로만 쓰고, sandbox 자식의 실제 body 높이를 받아 iframe을 자동 축소·확장합니다.
- 1~8장 49개 섹션·115개 시각자료의 기본 상태를 360px에서 검사했습니다. 외부 빈 높이와 내부 세로 스크롤은 0건입니다.
- 1.3 `shape-label`의 24px 가로 넘침을 발견해 모바일 전용 격자 치수로 교정했고, `shape`·`reshape` 전 상태 재검사에서 overflow와 높이 점프가 0건입니다.
- 2장 8개 시각자료·20상태 전환을 360px에서 재검사해 overflow·높이 점프 0건을 확인했습니다.
- 9장 16개·40상태, 10장 14개·37상태, 11장 16개·32상태를 360px 실제 페이지에서 전환했습니다. 문서/iframe 가로 overflow, 내부 스크롤, 상태 높이 점프는 모두 0건입니다.
- 10.4의 긴 PPO KaTeX 공식이 문서 폭을 345→437px로 밀던 문제를 발견했습니다. 공식 래퍼 내부 스크롤로 격리한 뒤 문서 폭 345/345로 재검사 PASS했습니다.
- 태블릿 768px 대표 검사(9.4): 세 iframe 높이 `783/490/783`, body 높이 `781/488/781`로 테두리 2px를 제외하고 일치하며 가로 overflow 0건입니다.
- 데스크톱 1280px 대표 검사(11.5): 세 iframe 높이 `587/577/611`, body 높이 `585/575/609`로 일치하며 문서 폭 1265/1265입니다.

## 통합 검증

- `npm run build`: PASS, 정적 페이지 15/15
- backend seed: `roundtrip deep-diff=0`
- 하네스 미러: `scripts/sync-agent-harness.py --check` PASS
- `git diff --check`: PASS

## 비차단 관찰

- iframe은 `loading="lazy"`이므로 화면 밖 자산은 실제로 가까이 스크롤됐을 때 로드되고 그 직후 실제 높이로 수렴합니다. 로드 전에는 `max_height_px` 초기 힌트가 보입니다.
- 3002 API의 공개 GET은 `in_review` 수학 레슨을 `LESSON_NOT_FOUND`로 숨기는 현재 상태 가드가 적용됩니다. DB seed와 로컬 mock 프론트 반영은 정상입니다.
