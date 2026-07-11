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
