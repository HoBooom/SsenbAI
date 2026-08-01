# 7장 수식 설명·시각자료 개선 R1 — 저자 자기점검

## 범위와 결과

- 본문 변경은 FAIL 지점인 §7.3 `svd`, §7.4 `pca`에만 적용했습니다.
- 시각자료는 기준선에서 지적된 matplotlib 기반 8개 HTML의 문서 언어·상태 그룹 접근성을 수정했습니다.
- section id·title·citations, SVD 3×2 fixture와 출력, PCA 6점 fixture와 출력, index 17개(16 interactive + 숨김 frames 1)의 항목 수·연결은 보존했습니다.
- 저자 자기점검 기준으로 기준선 88/78점의 §7.3/§7.4 결함을 닫았으며, 독립 검증에 제출할 상태입니다.

## 실제 변경

### §7.3 SVD

- reduced SVD shape를 부르기 전에 rank $r$를 “0이 아닌 크기로 전달되는 서로 독립인 방향 수 = 0이 아닌 특이값 수”로 정의했습니다.
- $r\le\min(m,n)$과 현재 3×2 fixture의 두 특이값 `[9.5255, 0.5143]`이 모두 0이어서 $r=2$라는 수치 근거를 주 흐름에 넣었습니다.
- code 주석도 같은 이유를 사용하도록 맞췄습니다. 실행 코드와 `static_output`은 바꾸지 않았습니다.

### §7.4 PCA

- $X_c^TX_c$의 $(i,j)$칸이 샘플별 `중심화 특성 i × 중심화 특성 j`를 더한 값이라는 항별 의미를 설명했습니다.
- 대각선이 분산, 비대각선이 함께 변하는 정도가 되는 이유와 `np.cov` 기본값이 같은 $n-1$ 표본 공분산 기준을 사용한다는 연결을 접기 밖에 두었습니다.
- $\mathrm{EVR}_i$의 `plain`을 “$i$번째 축 하나의 분산 몫”으로 바로잡았습니다. 누적 EVR은 $\sum_{i=1}^{k}\mathrm{EVR}_i$로 별도 정의하고, PC1 하나를 남기는 현재 예에서만 개별·누적 값이 모두 99.3%임을 명시했습니다.

### 접근성·시각자료

- 다음 8개 HTML의 루트 언어를 `ko`로 생성하도록 장 로컬 matplotlib source를 수정했습니다: `basis-change-states`, `basis-coordinates-path`, `eigenvector-direction-states`, `eigen-scale-arrows`, `singular-value-ranking`, `pca-principal-axes-states`, `pca-covariance-eigen`, `low-rank-reconstruction-states`.
- 다상태 matplotlib 자산의 group accessible name을 `그림 상태 선택`으로 맞췄습니다.
- PCA 두 상태의 SVG accessible name을 각각 `중심화된 같은 여섯 점과 PC1·PC2 주성분 축`, `여섯 점에서 PC1 위 투영점으로 내린 선과 1차원 좌표`로 바꿨습니다.
- PCA wrapper가 별도 3D/93.6% fixture가 아니라 현재 본문과 같은 6점·EVR 99.3% builder를 직접 재실행하도록 source 경로를 바로잡았습니다.

## 자동·실행 검증

- 두 staging JSON 파싱: PASS.
- staging §7.3·§7.4를 canonical 문서에 메모리상 대입한 `validate_concept`: violations 0.
- code stdout == `static_output`: §7.3·§7.4 모두 exact.
- `mathcheck.py`: 변경 HTML 8/8 PASS.
- source 재실행 전후 SHA-256: 8/8 동일, 결정론 PASS.
- 접근성 문자열 검사: 대상 8개에서 `lang="en"` 0건, `aria-label="figure state"` 0건, PCA 영어 상태 accessible name 0건.
- 실제 Chrome 360×640: 대상 8개 모두 `scrollWidth=360`, 가로 overflow 0, `scrollHeight=640` 이내, `lang=ko`; PCA 두 상태 전환 뒤 SVG 크기 330×227.6px로 동일하고 console error 0.
- index 불변식: 17개 = interactive 16개 + 숨김 frames 1개.

## 보호·남은 경계

- SVD의 공간 fixture 2.32/1.04와 코드 fixture 9.5255/0.5143을 합치지 않았습니다.
- PCA의 본문·code·주 시각자료는 같은 6점 fixture를 유지했습니다. EVR을 정보·레이블·거리 보존율로 읽지 않는 경계도 유지했습니다.
- canonical `concept.json`, PASS 절 본문, frontend mirror는 이 작업에서 수정하지 않았습니다.
