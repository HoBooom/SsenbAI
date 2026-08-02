# 저작 노트 — math.advanced-linalg-dimreduction (개념 전용 레슨, 신규)

- **개념 전용 레슨**(content-schema §3): notebook.json·binds_cells 미사용. 섹션 6개는 curriculum.json의 sub_topics를 그대로 승격(id 케밥, title 동일).
- **신규 저작**: 레거시 body_md 없이 처음부터 `body.flow` [시각→설명] 표준으로 저작(math-track.md).

## 6/6 섹션 완료 (2026-07-07)

- **§1 vector-space-and-basis(7블록)**: basis=좌표축 세트, 벡터(실체) vs 좌표(그림자). $[v]_B=P^{-1}v$ ↔ `np.linalg.solve(P,v)`(역행렬 미생성, §2 rank-inverse 회수). **frames `basis-change-states`**(2상태: standard(3.00,1.00)/rotated(3.10,-0.63)).
- **§2 eigenvalue-and-eigenvector(8블록)**: $Av=\lambda v$, 특성방정식 $\det(A-\lambda I)=0$ ↔ `np.linalg.eig` 한 줄. PCA(§4)·PageRank·spectral clustering 예고. **frames `eigenvector-direction-states`**(2상태: general(방향 꺾임)/eigenvector(λ=3·λ=1 직선 유지)).
- **§3 svd(8블록)**: $A=U\Sigma V^T$ — 정사각형 무관, 특이값 내림차순. `np.linalg.svd(A)` 한 줄이 U,S,Vt 반환(Vt=V^T 주의). LSA·이미지/모델 압축 예고(§5). **frames `svd-circle-to-ellipse-states`**(3상태: input(단위원)/after-vt(회전만)/final(늘려진 타원, σ1=2.38·σ2=1.26)).
- **§4 pca(8블록)**: 공분산 고유분해=주성분(§2·§3 회수), `np.linalg.eigh(cov)` 또는 sklearn. explained variance ratio로 축 개수 판단. **frames `pca-principal-axes-states`**(2상태: axes(PC1·PC2 화살표)/projected(1차원 투영, 93.6% 보존)).
- **§5 low-rank-approximation(6블록)**: $A\approx U_k\Sigma_k V_k^T$ ↔ 배열 슬라이싱. **LoRA($\Delta W\approx BA$) §6 예고 명시**. **frames `low-rank-reconstruction-states`**(3상태: original/rank-1(37% 오차)/rank-3(6% 오차)).
- **§6 ai-link-recsys-lora-spectral(7블록, 종합)**: 1~5절 인용 회수, 추천시스템(SVD로 평점행렬 분해→잠재 취향 벡터, 코드로 코사인 유사도 0.991 vs 0.402 실증)·LoRA(ΔW=BA 200배 파라미터 절감)·그래프 spectral(라플라시안 고유벡터=구조 뼈대). 시각자료 미부착(종합 섹션 원칙).

모든 code 블록 static_output은 실제 python3 실행 결과와 바이트 일치 확인. 프론트 미러 동기화는 sync-viz-assets.py로 완료 예정.

## 가독성 리듬 표준 확산 적용 (2026-07-09, math-track §2b)

챕터1(data-representation) 파일럿에서 확정한 가독성 리듬 표준을 6개 섹션 전체에 확산. 스키마 무변경 — 기존 `body.flow` `text` 블록 안에서 훅 콜아웃·`###` 소제목·`> 한 줄 정리`를 독립 text 블록으로 배치. **visual/formula/code 자산 19개는 바이트 보존**(위치만 재배치, 내용·수치 무변경 — 지문 검증 6/6 일치). text 산문만 재구성.

- **§1 vector-space-and-basis** 7→13블록 · 소제목 3(벡터공간과 basis / 수학은 역행렬 vs solve / AI 임베딩 좌표) · 정리 2 · 비유 1(그림자: 벡터=실체·좌표=그림자) · 훅 O. intro의 지도 비유는 예시로 축소, 종결 '자(尺)' 비유는 정확 서술 콜아웃으로 대체.
- **§2 eigenvalue-and-eigenvector** 8→15블록 · 소제목 4(특별한 벡터 / AI 핵심 축 / 특성방정식 vs eig / 실무 성격) · 정리 2 · 비유 1(지문: 고유값·고유벡터=행렬 성격) · 훅 O.
- **§3 svd** 8→15블록 · 소제목 4(세 조각 회전·늘리기·회전 / AI 큰 특이값 / 구조 vs svd / 실무 순위) · 정리 2 · 비유 1(맥가이버칼) · 훅 O.
- **§4 pca** 8→15블록 · 소제목 4(분산 큰 방향 / AI 시각화·전처리 / 공분산 고유분해 vs SVD / 실무 축 개수) · 정리 2 · 비유 0 · 훅 O.
- **§5 low-rank-approximation** 6→12블록 · 소제목 3(rank-k 근사 / LoRA 뿌리 / 실무 k 다이얼) · 정리 2 · 비유 0 · 훅 O.
- **§6 ai-link-recsys-lora-spectral(종합)** 7→15블록 · 소제목 5(다섯 절 요약 / 추천 / LoRA / spectral / 렌즈) · 정리 1(종합 섹션 남발 금지 준수) · 비유 1(렌즈) · 훅 O. block4를 LoRA 수치/spectral 두 단위로 분할해 소제목 부여, recap의 '무대' 이디엄은 '공간'으로 정리.

각 섹션 종결의 '기억할 한 문장' 산문은 `> 한 줄 정리` 콜아웃으로 이관(중복 제거). 산문 블록에 `###`/`>` 혼입 0건, 훅 6/6.

## 2026-07-18 §7.1~7.6 개선본 이관 (ssenbai_학습자료)

개선 마크다운(`07_고급선형대수와_차원축소/7.1.md~7.6.md`)을 conversion-spec에 따라 6개 섹션 전체 `body.flow`로 재저작. 섹션 id·katex·citations 유지, title은 md h1(절 번호 제거)로 교체. md의 시각자료 설계 메모 13개를 전부 frames로 충족(기존 재사용 4 + 신규 렌더 9).

### 섹션별 콘텐츠 축 (①개념 ②AI 연결 ③표기 차이 ④코드 ⑤실무)

- **§1 vector-space-and-basis(30블록)**: ①벡터 공간·기저·좌표 구분 소제목 2개 ②훅+AI 사용 장면(임베딩 축 해석) ③$P^{-1}$ 공식 vs `np.linalg.solve`(역행렬 미생성 관례) ④solve 코드 1 ⑤PCA·whitening을 "축 갈아끼우기"로 연결. 비유 1(자/측정값 — md 원문 유지).
- **§2 eigenvalue-and-eigenvector(33블록)**: ①행렬=공간 규칙→고유벡터 정의 ②훅+PCA·PageRank·안정성 ③특성방정식 손풀이 vs `eig` 한 줄 + 고유벡터가 열(column)로 반환되는 관례 ④eig 검산 코드 1 ⑤gradient explosion/vanishing 해석. 비유 0.
- **§3 svd(35블록)**: ①세 조각 회전-늘리기-회전 ②훅+LSA·압축·잠재요인 ③"수학 표기와 코드 표기의 차이" 소제목(Σ 벡터 반환·`Vt` 관례·TruncatedSVD) ④svd 복원 코드 1 ⑤순위표→압축 판단. 비유 0.
- **§4 pca(35블록)**: ①분산 큰 방향 선택 원리 ②훅+시각화·전처리 ③개념은 고유분해 vs 구현은 SVD 기반 라이브러리(AI 사용 장면 내) ④eigh 기반 PCA 코드 1 ⑤EVR로 축 개수 결정 + 비지도 한계. 비유 1(키·몸무게 점구름 — md 원문 유지).
- **§5 low-rank-approximation(33블록)**: ①rank-k 근사 정의 ②훅+압축·추천·LoRA ③아래첨자 $k$ ↔ 배열 슬라이싱 대응(explanation_md) ④rank-1/2 비교 코드 1 ⑤저장량 $k(m+n)$ 계산·k 다이얼. 비유 0.
- **§6 ai-link-recsys-lora-spectral(34블록, 종합)**: ①다섯 절 회수 ②전체가 축② ③표기 차이 없음(생략) ④추천 코사인 유사도 코드 1 ⑤메모리·속도·해석 판단. 종합 섹션 정리 콜아웃 1개(남발 금지 준수).

### viz 설계 (난점→표현→상태) — md 설계 메모 13개 대응

- **basis-change-states [재사용]**: md 7.1 메모(a)와 상태·수치까지 일치(standard (3.00,1.00) / rotated 30° (3.10,-0.63)) — 프레임 Read로 실물 확인 후 재사용. body_md 신규 저작.
- **basis-coordinates-path [신규 1상태]**: 난점=음수 좌표를 "이상한 값"으로 오해 → 표현=b1 방향 +3.098 파란 다리 + b2 반대 방향 -0.634 주황 다리 경로도(각 다리 라벨) → v=(3,1) 도달. matplotlib, recenter+tight.
- **eigenvector-direction-states [재사용]**: md 7.2 메모(a)와 일치(일반 벡터 꺾임 / 고유벡터 직선 유지, 같은 행렬 [[2,1],[1,2]]·λ=3·λ=1) — 실물 확인 후 재사용.
- **eigen-scale-arrows [신규 1상태]**: 난점=고유값을 "행렬 전체의 한 숫자"로 오해 → 표현=두 고유방향을 좌우 패널로 분리, before(회색)/after(파랑) 화살표 수직 오프셋 병치로 λ=1(불변)도 가시화. 첫 렌더의 라벨 충돌로 단일 도면→2패널 재설계.
- **svd-rotate-stretch-rotate-states [신규 3상태]**: 기존 svd-circle-to-ellipse-states는 Σ 단독 단계(축 정렬 타원) 상태가 없어 md 메모(V^T→Σ→U 3단계)와 불일치 → 신규 렌더. A=[[2.0,1.0],[0.0,1.2]](비대칭 — U·V 회전이 다름), σ=2.32/1.04 실측 포맷. 고정 캔버스 1280×720 공통 limits. 기존 viz는 index.json 보존(미참조 자동 미노출).
- **singular-value-ranking [신규 1상태]**: 난점=특이값을 계산 결과로만 인식 → 표현=내림차순 막대 + keep k=2(파랑)/drop(흐림) 점선 경계.
- **pca-principal-axes-states [재사용]**: md 7.4 메모(a)와 일치(점구름+PC1/PC2 → PC1 투영). 프레임의 93.6% 수치를 body_md에 그대로 결속(도입용 별도 데이터셋 — 본문 6점 예시의 99.3%과 구분해 서술).
- **pca-covariance-eigen [신규 1상태]**: 난점=공분산 행렬 고유값↔축별 분산 연결 → 표현=본문 6점 데이터의 실제 C=[[3.50,4.15],[4.15,5.08]] 숫자 격자(대각 파랑/비대각 주황) + λ1=8.512·λ2=0.063 막대(스크립트가 동일 데이터에서 계산 — 코드 출력과 결속).
- **low-rank-reconstruction-states [재사용]**: md 7.5 메모(a)와 일치 — 원본/rank-1/rank-3 히트맵에 상대 오차(37%/6%)와 저장 숫자 수(1296/72/216)까지 이미 표기되어 있음을 실물 확인.
- **low-rank-storage-blocks [신규 1상태]**: 난점=저장 절약의 비용 구조 → 표현=본문 예시 m=n=1000, k=50의 면적 비례 블록(A 정사각 vs U_k·Σ_k·V_k^T 얇은 조각 + 합계 100,050).
- **chapter-flow-map [신규 1상태]**: 난점=절들을 따로 암기 → 표현=좌측 5도구 세로 체인 + 우측 3응용 상자, 교차 없는 연결(eigen→spectral, SVD→RecSys, low-rank→LoRA — 응용 상자 순서를 교차 제거 목적으로 spectral/RecSys/LoRA로 배열).
- **recsys-latent-factors-states [신규 2상태]**: 난점=추천을 "비슷한 사람 찾기"로만 이해 → 표현=상태1 평점 격자 R, 상태2 P(3×2)×Q^T(2×4)≈R̂ 구조에서 u1 행(파랑)·영화 C 열(주황)→예측 1.18 칸 강조. 수치는 스크립트가 본문 코드와 같은 SVD에서 계산. 고정 캔버스 공통 limits. (표시 반올림 값의 곱 1.21≠1.18 혼동을 피하려 산술식은 프레임에 넣지 않음.)
- **spectral-fiedler-graph [신규 1상태]**: 난점=그래프 고유벡터가 추상 계산으로 느껴짐 → 표현=두 K4 커뮤니티+약한 다리(8노드)의 라플라시안 Fiedler vector를 실제 계산해 노드 옆 성분값·부호 색(음=파랑/양=주황)으로 표시. 부호 임의성은 "노드 1 성분 < 0"으로 고정(결정론).

### code static_output 재검증 (tools/viz/.venv/bin/python, numpy 2.5.1)

6개 코드 블록 전부 추출-실행-문자 단위 비교 PASS (§1 solve / §2 eig / §3 svd / §4 pca / §5 rank-k / §6 recsys cos).

### md 원문과 달리한 점

1. **§2 eig 코드 수정**: numpy 2.5에서 `np.linalg.eig`가 항상 complex128을 반환해 md의 "예상 출력"(실수 표기)과 불일치 → `eigvals.real, eigvecs.real` 한 줄(주석 포함)을 추가해 결정론·가독 출력으로 손질하고 explanation_md에서 이유를 설명. 나머지 5개 코드는 md 그대로이며 출력도 md 예상과 일치.
2. md의 백틱 수식(`v = P [v]_B` 등)은 KaTeX `$...$`/display로 변환(코드 식별자 백틱은 유지). md 산문형 학습목표는 무손실 불릿 변환(spec §6.3).
3. 각 절 도입부(왜/AI 산문)를 훅 콜아웃으로 압축해 첫 블록에 배치하고 도입 산문의 구체 예시 문단은 유지(spec §6.5).
4. 대표 공식은 formula 블록으로 이동·text 중복 제거: §1 $[v]_B=P^{-1}v$ / §2 $Av=\lambda v$ / §3 $A=U\Sigma V^T$ / §4 $Cu_i=\lambda_iu_i$·EVR / §5 $A\approx U_k\Sigma_kV_k^T$ / §6 $\Delta W=BA$. 나머지 display 수식은 text 유지.
5. 구분선은 챕터 3 확립 리듬(첫 소제목 앞 제외, 이후 소제목 앞마다)을 그대로 적용 — 도입 시각자료가 훅·학습목표와 첫 소제목 사이에 있어도 첫 소제목 앞에는 넣지 않음(spec §2.4 문언대로).
6. citations 기존 값 유지 — 내용상 어긋남 없음(§4 Pearson/Hotelling, §5 Eckart-Young/LoRA 등 개선본 내용과 정합).

미해결/사람 판단 필요: 없음. (기존 svd-circle-to-ellipse-states는 삭제하지 않고 index.json에 보존 — 새 flow가 참조하지 않아 자동 미노출.)

## 2026-07-19 "스스로 확인하기" 섹션 폐지

사용자 결정. 개선본 이관 때 md에서 따라온 `### 스스로 확인하기`(자가 점검 질문 목록)를 전 섹션에서 제거했다. 소제목 블록 + 질문 목록 블록 + 앞선 구분선을 함께 지워 구분선 중복 없이 [본문 → 흔한 오해 → 마무리] 리듬을 유지한다. 개념 본문은 읽기 흐름 중심으로 두고, 확인 문항은 별도 assessment(문항 뱅크) 소관으로 분리한다는 방침.

## 2026-08-02 §7.5 엄격 실제 렌더 재검수

- `low-rank-reconstruction-states`는 같은 색척도와 상태별 오차·저장량 readout을 보강했고, `low-rank-storage-blocks`는 360px에서 $U_k,\Sigma_k,V_k^T$를 통째로 축소하지 않는 세로 행렬 블록을 사용합니다.
- $m=n=1000,k=50$, 원본 1,000,000개와 저랭크 100,050개, 그리고 $k(m+n)+k$의 $\Sigma_k$ 비용을 보존합니다. rank-1/3 저장량도 73/219개 정의를 유지합니다.
- 보호: 모바일에서 작은 라벨을 감수하며 데스크톱 SVG 전체를 축소하는 형태로 되돌리지 않습니다.
