# 저작 노트 — math.information-theory-loss (개념 전용 레슨, 신규)

- **개념 전용 레슨**(content-schema §3): notebook.json·binds_cells 미사용. 섹션 6개는 curriculum.json의 sub_topics를 그대로 승격(id 케밥, title 동일).
- **신규 저작**: 레거시 body_md 없이 처음부터 `body.flow` [시각→설명] 표준으로 저작(math-track.md).

## 6/6 섹션 완료 (2026-07-07)

- **§1 entropy(8블록)**: 놀라움 비유($I(x)=-\log p(x)$), $H(p)=-\sum p\log p$. 수학 $0\log 0=0$ 약속 vs 코드 `log(0)=-inf`·`nan` 함정(마스킹). **frames `entropy-shape-states`**(2상태: peaked H=0.45/uniform H=1.61=ln5).
- **§2 cross-entropy(8블록)**: one-hot 정답 분포 도입, $H(p,q)=-\sum p\log q$가 one-hot에서 $-\log q(y)$ 한 항으로 축약(코드 `CrossEntropyLoss`가 정수 인덱스 받는 이유). MLE와 등가(음의 로그우도). **frames `cross-entropy-penalty-states`**(3상태: good/mixed/bad, CE 0.22→0.92→2.30).
- **§3 kl-divergence-and-mutual-information(9블록)**: $D_{KL}(p\|q)=H(p,q)-H(p)$ 관계로 §1·§2 회수, VAE/distillation/RLHF KL penalty. mutual information=$D_{KL}(p(x,y)\|p(x)p(y))$로 KL의 특수경우. `torch.nn.functional.kl_div` API 함정(log_q 입력·순서) 명시. **frames `kl-divergence-states`**(2상태: similar KL=0.12/different KL=1.52) — 비대칭성 code로 실증($D_{KL}(p\|q)\ne D_{KL}(q\|p)$).
- **§4 softmax-and-log-sum-exp(8블록)**: $\text{softmax}(z)_i=e^{z_i}/\sum e^{z_j}$, 순위 보존·지수 부풀림. 안정화 트릭은 linear-algebra-numerics의 floating-point-stability를 "재사용"으로 짧게만 언급(중복 회피). temperature scaling 코드 포함. **frames `softmax-transform-states`**(2상태: raw-scores/probabilities).
- **§5 calibration(8블록)**: 확신도 vs 실제 정답률 구분, ECE 정의(연속 조건부기대값→bin 근사). temperature scaling으로 사후 보정. **frames `calibration-reliability-states`**(2상태: well-calibrated ECE=0.011/overconfident ECE=0.174) — reliability diagram, seed 7 시뮬레이션과 code가 동일 계산 공유.
- **§6 ai-link-loss-family(6블록, 종합)**: 1~5절 인용 회수(entropy/cross-entropy/KL·MI/softmax·LSE/calibration), $H(p,q)=H(p)+D_{KL}(p\|q)$ 항등식으로 분류 손실=distillation=RLHF가 entropy 가족의 변주임을 조망. code로 항등식 numpy 검증. 시각자료 미부착(종합 섹션 원칙).

모든 code 블록 static_output은 실제 python3 실행 결과와 바이트 일치 확인. §4가 §의 linear-algebra-numerics 부동소수점 섹션과 중복 없이 역할 분담(그쪽=수치 안정화 상세, 이쪽=softmax 의미). 프론트 미러 동기화는 sync-viz-assets.py로 완료 예정.

## 가독성 리듬 표준 확산 적용 (2026-07-09)

- **적용 표준**: math-track.md §2b(2026-07-09 확정) — 도입 훅 콜아웃(`왜 배우나요?`/`AI 어디에 쓰이나요?` emphasis 라벨)·`### 소제목` 독립 블록 분할(2~5)·`> **한 줄 정리**` 콜아웃(섹션당 2 내외, 종합 0~1)·소제목/콜아웃-산문 블록 분리·비유 원칙(섹션당 1 이하, 정의 선행). 챕터1(data-representation) 확정본과 동일 리듬.
- **작업 범위**: text(산문) 블록만 재구성 — 훅 신설, 소제목 삽입, 종결부 "기억할 한 문장" 산문을 `한 줄 정리` 콜아웃으로 이관(§1·§2·§3), §3의 긴 mutual-info/API 함정 블록을 소제목 경계로 2분할. **visual/formula/code 블록은 바이트 보존**(자산 지문 6/6 일치 검증 — viz/caption/body_md, katex/note/plain/vars, code/explanation_md/static_output 전 필드).
- **섹션별 요약**(수정전 블록수 → 수정후, 소제목 N, 정리 콜아웃 M, 훅):
  - §1 entropy: 8→15, 소제목 4(드문 일일수록 정보/평균 놀라움=entropy/∑ vs 마스킹/실무 헷갈림 게이지), 정리 2, 훅 O. 비유 0(놀라움은 직접 예시).
  - §2 cross-entropy: 8→15, 소제목 4(두 분포의 벌점/one-hot 한 항/왜 cross-entropy=최대우도/실무 기본 손실), 정리 2, 훅 O.
  - §3 kl-and-mutual-info: 9→18(2주제 밀도로 최장), 소제목 5(entropy 빼면/거리 아님/AI 속 KL/mutual info/수학 순서 vs API 규약), 정리 2, 훅 O.
  - §4 softmax-log-sum-exp: 8→15, 소제목 4(로짓→확률/어디에 있나/등식 vs 안전한 계산 순서/온도 조절), 정리 2, 훅 O.
  - §5 calibration: 8→15, 소제목 4(확신도 vs 정답률/왜 과신/연속 정의→bin 근사/temperature scaling), 정리 2, 훅 O.
  - §6 ai-link(종합): 6→11, 소제목 4(다섯 도구/분류·언어 손실=CE/CE=entropy+KL/RLHF와 전체 그림), 정리 0(종합 남발 금지·마지막 산문이 이미 종합 recap), 훅 O.
- **검증**: 훅 6/6, 소제목 4·4·5·4·4·4, 정리 2·2·2·2·2·0, 산문 블록 `###`/`>` 혼입 0건, 섹션별 비유 0(외부 도메인 은유 없이 직접 예시 유지), emphasis 스팬 12(훅 2×6), 자산 지문 6/6 일치.
