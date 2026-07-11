# 저작 노트 — math.generalization-high-dim (개념 전용 레슨, 신규)

- **개념 전용 레슨**(content-schema §3): notebook.json·binds_cells 미사용. 섹션 6개는 curriculum.json의 sub_topics를 그대로 승격(id 케밥, title 동일).
- **신규 저작**: 레거시 body_md 없이 처음부터 `body.flow` [시각→설명] 표준으로 저작(math-track.md).
- **수학 트랙 마지막 레슨(11/11)**: §6이 트랙 전체를 마무리하는 성격.

## 6/6 섹션 완료 (2026-07-07)

- **§1 overfitting(7블록)**: 훈련/검증 손실 곡선, "시험 범위만 외운 학생" 비유, 일반화 격차 $\text{gap}=L_{val}-L_{train}$. early stopping. **frames `overfitting-curves-states`**(3상태: curves/sweet-spot/overfit, 차수 1~9 다항식 fit).
- **§2 bias-variance-tradeoff(7블록)**: 오차 분해 $=\text{bias}^2+\text{variance}+\sigma^2$. overfitting=high variance, underfitting=high bias로 §1 재해석. E[·] 기댓값 ↔ 코드 리샘플 측정. **frames `bias-variance-fits-states`**(2상태: high-bias(degree1)/high-variance(degree9), sin(2πx) 리샘플 18벌).
- **§3 regularization-and-normalization(6블록)**: weight decay·dropout=variance 감소(최적화 챕터 재조명) vs batch/layer norm=학습 안정화(트랜스포머 챕터 재조명) — 목적 구분 명시. §2 리샘플 실험 확장(9차 고정, weight decay로 fit variance 0.032→0.004). **frames `regularization-variance-states`**(2상태: no-reg/with-reg).
- **§4 curse-of-dimensionality-and-concentration(8블록)**: 고차원에서 거리 대비 상실·집중 현상, 임베딩 512~4096차원 실무 연결(RAG·ANN). 집중부등식은 이름만(리서치 깊이 배제). **frames `high-dim-concentration-states`**(2상태: low-dim(d=3)/high-dim(d=1000) 코사인 유사도 히스토그램).
- **§5 scaling-law-intuition(9블록)**: 거듭제곱 법칙 $L\approx aN^{-\alpha}$, log-log 축에서 직선. GPT/Chinchilla 크기가 외삽으로 계산됨. `np.polyfit` 지수 복원. **frames `scaling-law-loglog-states`**(2상태: linear-axes/loglog-axes — 같은 데이터, 축 스케일만 다름).
- **§6 ai-link-evaluation-and-deployment(7블록, 종합·트랙 전체 대미)**: 1~5절을 배포 판단 5근거(검증곡선·모델크기·정칙화·임베딩차원·컴퓨팅예산)로 회수. 마지막 문단에서 수학 트랙 11챕터(1~2/3~4/5~6/7~8/9~10/11장) 전체를 관통하는 마무리 문구 배치. 시각자료 미부착(종합 섹션 원칙, §1 시각과 중복 회피).

모든 code 블록 static_output은 실제 python3 실행 결과와 바이트 일치 확인(고정 시드 결정론). 프론트 미러 동기화는 sync-viz-assets.py로 완료 예정.

## 가독성 리듬 표준 확산 적용 (2026-07-09, math-track §2b)

챕터1(data-representation) 사용자 검수 2회로 확정된 가독성 리듬 표준을 전체 6개 섹션에 확산. **visual/formula/code 블록은 바이트 보존**(자산 지문 6/6 MATCH, 코드로 검증), text(산문) 블록만 재구성. 섹션 최상위 필드(id·title·katex·citations) 무변경.

- 각 섹션 첫 블록 = 도입 훅 콜아웃(`왜 배우나요?`/`AI 어디에 쓰이나요?`, emphasis 스팬 라벨) — **6/6**.
- 본문을 `### 소제목` 독립 text 블록으로 분할(개념 중심), 핵심 단위 끝 `> **한 줄 정리**` 독립 콜아웃. 소제목/콜아웃-산문 블록 분리(산문 블록에 `###`/`>` 혼입 0건, 코드로 검증).
- 볼드 무색화(강조색은 훅 라벨의 emphasis 스팬만), 섹션별 도입부 bold 라벨("실무에서는…" 등)은 소제목으로 흡수해 중복 제거.
- 비유 원칙(2026-07-09): 섹션당 1개·정의 선행·1:1 대응 명시·수학 용어 착지.

| 섹션 | 블록수 | 소제목 | 정리 | 비유(1개 이하) | 훅 |
|---|---|---|---|---|---|
| §1 overfitting | 7→15 | 5 | 2 | '시험 범위만 외운 학생'(기출=훈련·새문제=검증 1:1) | O |
| §2 bias-variance-tradeoff | 7→16 | 5 | 2 | 없음('줄다리기'는 단어 수준 관용) | O |
| §3 regularization-and-normalization | 6→14 | 5 | 2 | '고무줄'(0으로 당기는 벌점항=고무줄, λ=당김세기) — '다림질' 은유는 제거하고 평서로 대체 | O |
| §4 curse-of-dimensionality | 8→16 | 5 | 2 | 없음 | O |
| §5 scaling-law-intuition | 9→17 | 5 | 2 | 없음 | O |
| §6 ai-link-eval-and-deployment(종합) | 7→14 | 5 | 1 | 없음 | O |

- §6는 종합 섹션이라 정리 콜아웃 1개(체크리스트)로 남발 억제, 트랙 전체 마무리 문단 유지.
- 콘텐츠 축(①~⑤)은 흐름 속 유지: 훅이 ①②를 압축, 각 섹션 '수학 vs 코드' 소제목이 ③, code 블록이 ④, '실무 —' 소제목이 ⑤.
