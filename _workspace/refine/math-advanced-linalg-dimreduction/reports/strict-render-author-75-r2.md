# §7.5 저랭크 복원 후속 개선 — 저작자 자기보고 R2

## 판정

- 저작자 자기점검: **독립 검수 요청 가능**
- 독립 PASS를 주장하지 않습니다. 실제 학습 화면의 최종 판정은 refinement critic에게 맡깁니다.

## 사용자 지적 재현과 원인

- 사용자 화면과 로컬 실제 렌더에서 `원본 (전체 rank)` 상태가 깨진 이미지처럼 보이는 현상을 재현했습니다.
- 로딩 실패는 아니었습니다. 외부 요청 없이 SVG 안의 `<image>`에 base64 PNG가 들어 있었고, 36×36 raster가 큰 학습 pane으로 확대됐습니다.
- 기존 fixture가 부드러운 덩어리 형태라서 확대된 PNG의 회색 가장자리·흰 대각·큰 색 덩어리가 깨진 썸네일처럼 읽혔습니다.

## 이번 변경

- 소유 source: `_workspace/content/math/advanced-linalg-dimreduction/visualizations/src/build-round1.py`
- 생성물: `_workspace/content/math/advanced-linalg-dimreduction/visualizations/low-rank-reconstruction-states.html`
- frontend mirror: `frontend/src/content/math/advanced-linalg-dimreduction/visualizations/assets.ts` (`scripts/sync-viz-assets.py`로 생성)
- `imshow`의 embedded PNG를 제거하고, 같은 36×36 수치를 토큰색 **벡터 등고선 면+경계선**으로 렌더했습니다.
- 세 상태 모두 같은 `lo/hi`와 같은 5단계 색 구간을 사용합니다.
- 원본에는 `36×36 원본 행렬 · full rank`, rank 상태에는 `상위 특이값 1개/3개 · rank 1/3` 표식을 넣었습니다.
- 행·열 위치를 즉시 행렬로 읽게 1·12·24·36 눈금과 6칸 간격 보조선을 넣었습니다.
- 결과선은 `1,296개 · 모든 행렬값`, `73개 · 상대 오차 37%`, `219개 · 상대 오차 6%`로 유지했습니다.
- 772px 실제 iframe에서 최소 SVG 글자가 12px가 되도록 저작 글자 크기를 12–13px로 올렸고, 360px 규칙은 14px를 유지했습니다.

## 보호 계약 확인

| 항목 | 결과 |
|---|---|
| fixture | `low_rank_fixture()` 바이트 의미·`default_rng(0)` 유지 |
| 행렬 크기 | 36×36 유지 |
| 상태 | original / rank-1 / rank-3, 3상태 유지 |
| SVD 근사 | 동일 `U,S,Vt`와 동일 행렬곱 유지 |
| 상대 오차 | `0.3669983256722604` / `0.061715449722541234` 유지 |
| 저장량 | 1,296 / 73 / 219 유지, `k(m+n)+k` 유지 |
| 색 비교 | 세 상태 동일 값 범위·동일 색 구간 |
| 저장량 두 번째 자산 | `low-rank-storage-blocks` 무수정 |

## 실제 앱 렌더 확인

URL: `http://127.0.0.1:3013/lessons/math.advanced-linalg-dimreduction/s/5`

| 브라우저 viewport | iframe 내부 | SVG | SVG 글자 | overflow |
|---:|---:|---:|---:|---:|
| 360×900 | 295×567 | 265×240.91 | 14px | `scrollWidth == clientWidth` |
| 772×900 | 647×699 | 580×527.27 | 12·13px | `scrollWidth == clientWidth` |
| 1200×900 | 770×699 | 580×527.27 | 12·13px | `scrollWidth == clientWidth` |

- 세 폭에서 원본을 실제 캡처로 확인했습니다.
- 1200px에서 rank-1·rank-3 전환 후 전체 구조와 결과선이 보이는 실제 캡처를 확인했습니다.
- 360px에서도 rank-1·rank-3 전환, 모바일 수식판과 오차·저장량 카드를 함께 확인했습니다.
- 상태 전환마다 버튼 `aria-pressed`가 이동하며 레이아웃 점프·가로 스크롤·잘림이 없었습니다.
- 앱 자체 콘솔 error는 없었습니다. 관찰된 warning은 브라우저 확장 프로그램 URL에서 발생한 것으로 이 자산과 무관합니다.

## 기계 검증

- `mathcheck.py`: **1/1 통과**
- source 재실행 두 번의 artifact: `cmp` 동일
- 최종 SHA-256: `938752448ce3a72ed30bed32aac5c2884456185d6c0fbdf4464bd34f12b83f6f`
- 최종 artifact의 `<image>`: **0개**
- 외부 네트워크·비결정 함수 추가: **0개**
- 대상 파일 `git diff --check`: **PASS**
- `python3 scripts/sync-viz-assets.py`: frontend mirror 반영 완료

## 10개 결함 유형 자기점검

1. 본문/화면 관계: 원본·rank-1·rank-3 구조 설명과 실제 상태가 일치합니다.
2. fixture/상태 목록: 36×36, 3상태, 오차·저장량 정의가 일치합니다.
3. 인용 화면 문자열: 본문의 세 상태 라벨이 버튼에 그대로 있습니다.
4. 판단 변수: 남긴 특이값 수·rank·오차·저장량이 화면에 직접 보입니다.
5. responsive: 세 목표 폭에서 내부·페이지 가로 overflow와 잘림이 없습니다.
6. 색 문법: 동일 수치 범위를 primary 단색 농도로 표시하고 결과만 accent를 씁니다.
7. 무근거 빈도 표현: 새로 추가하지 않았습니다.
8. 순서 오인: 상태 버튼은 임의 점프·복귀가 가능합니다.
9. 자산 쌍: 정확 저장량 자산과 73/219 정의가 계속 일치합니다.
10. 적용 확인: source·artifact·frontend mirror·실제 렌더를 모두 확인했습니다.

## 검수자에게 특히 확인 요청

- 기존 raster의 흐림을 없앤 벡터 등고선 표현이 학습자에게 `정상적인 36×36 행렬 구조 지도`로 즉시 읽히는지 확인해 주세요.
- 원본과 rank-3이 모두 두 덩어리를 보이더라도, 원본의 세부 경계와 rank-3의 단순화된 경계를 비교해 `k가 커질수록 구조가 복원된다`는 판단이 성립하는지 확인해 주세요.
- 360px의 구조 지도는 더 작지만, 14px 내부 글자·별도 수식/지표 카드 덕분에 확대 없이 학습 판단이 가능한지 확인해 주세요.
