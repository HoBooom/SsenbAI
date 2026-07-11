# 사전 검수 — math.information-theory-loss (챕터6 전체 6섹션, flow 신규 저작)

- 검수일: 2026-07-07
- 대상: `_workspace/content/math/information-theory-loss/` (lesson.json·concept.json 6섹션·visualizations/index.json 5 frames·notes.md)
- 판정: **조건부 통과** (하드 반려 0 / 재렌더 요청 2 / 검수 플래그 1)

## 1. 레슨 스켈레톤
- lesson.json: `lesson_id=math.information-theory-loss` · `track=math` · `slug=information-theory-loss` 정합. status `in_review`.
- curriculum.json(`tracks[0].levels[0].lessons[5]`) sub_topics 6개 ↔ concept.json sections 6개 title 1:1 대응 확인.
  1 entropy / 2 cross-entropy / 3 kl-divergence-and-mutual-information / 4 softmax-and-log-sum-exp / 5 calibration / 6 ai-link-loss-family.

## 2. 형식 게이트 (스크립트)
- 블록 type 전부 text|visual|formula|code. text/visual `body_md` 비어있음 0. visual.viz 5개 전부 index 실재.
- formula `katex`에 `$` 혼입 0(순수식). note/plain/vars.meaning 산문 수식 조각 `$...$` 래핑 위반 0.
- flow-레거시 배타: body 직속 `body_md`/`media`/`summary`/`code_illustration` 0.
- frames: states/default_state/webp/alt/label/source 전부 실재·정합. GIF 0.
- **WARNING**: §6 ai-link-loss-family visual 블록 0개 → 종합 섹션 예외(math-track §2 허용, notes.md에 "종합 섹션 원칙 시각자료 미부착" 문서화). 검수 확인 사항.

## 3. code static_output 실측 (python3 바이트 비교)
7개 code 블록 전부 **MATCH** (stderr 없음):
- entropy: peaked 0.4531 / uniform 1.6094 / with_zero 0.6730 / scipy 일치 True
- cross-entropy: CE good 0.2231 / bad 2.3026 / one-hot 항 0.2231
- kl: D_KL(p||q) 1.5166 / D_KL(q||p) 3.3413 / same? False (비대칭 실증)
- softmax: [0.6249 0.2299 0.1142 0.0311] / 1.0 / argmax 0 0
- softmax temperature: T=0.5/1.0/2.0 3행 일치
- **calibration(seed 7 예외)**: `default_rng(7)` 재현성 확인 — 5구간 gap + ECE 0.174 바이트 일치
- ai-link 항등식: H(p)=0.8018 / H(p,q)=0.8869 / D_KL=0.0851 / H(p)+D_KL=0.8869 (항등식 수치 검증)

## 4. frames 육안 검증 (11프레임 전수)
- 팔레트: 화이트 캔버스·잉크 블랙 곡선/축·단일 블루 강조·무채색 보조(gray) — 단일 블루 원칙 준수. 한글 tofu 0.
- entropy peaked/uniform: H 0.45 / 1.61(=ln5) 라벨↔alt↔본문 일치. 깨끗함.
- cross-entropy good/mixed/bad: one-hot 회색 빗금 p + 블루 q, "-log(q)=…" 화살표가 정답 class2 항만 지목 — 본문 서술과 정확 일치(0.2231/0.9163/2.3026).
- softmax raw-scores/probabilities: sum 2.3(음수 포함)→sum 1.00, 순위 보존·0.62/0.23/0.11/0.03 본문 일치.
- calibration well-calibrated/overconfident: ECE 0.011 / 0.174, 대각선 대비 처짐 명확.

### 4-1. §3 KL "p (fixed)" 라벨 겹침 — 실측 결과 (저자 자체 보고 확인)
**실제로 겹침 있음. 두 프레임(similar.webp·different.webp) 모두** 곡선 라벨 **"p (fixed)"** 가 좌상단 주석 **"D_KL(p || q) = 0.12/1.52 nats"** 의 `nats` 글자 위에 포개져 렌더됨. `nats`가 부분 가려지고, "p (fixed)"가 검은 p곡선 꼭대기(x=0)가 아니라 블루 q봉우리 위쪽에 떠 있어 위치도 부적절.
- 학습 지장도: **경미** — KL 수치(0.12/1.52) 판독 가능, 검은 곡선=p는 visual body_md("검은 곡선이 기준 분포 p")로 식별됨 → 학습 차단 아님. 그러나 육안상 명백한 폴리시 결함.
- 조치: `src/kl-divergence-states.py` 텍스트 배치 수정 후 재렌더 요청(검수 전 처리 권장).

### 4-2. §5 overconfident 프레임 y축 클립 — 신규 발견
`overconfident.webp` y축 하한이 0.5라, seed7 코드의 하위 2구간 점(conf 0.55→acc 0.38, conf 0.65→acc 0.466)이 축 아래로 잘려 **점 3개만 표시**됨(수직 gap선 5개는 보임). 그런데 code `explanation_md`가 "출력의 **다섯 줄이 곧 위 diagram의 다섯 점**"이라고 단언 → 시각-서술 불일치.
- 조치: y축 하한을 ~0.35로 낮춰 5점 노출하거나, explanation 문구를 "상위 구간의 점들"로 완화. (well-calibrated는 5점 모두 노출되어 무관.)

## 5. 교육 품질 (quality-gates §5)
- [시각→설명] 리듬: 섹션당 visual 1개(2~3상태 유사 인터랙션) + text/formula/code 교차. text 블록 각 ~2문단으로 글 벽 없음. **경미**: §3 KL의 mutual-information+`kl_div` API 함정 통합 text 블록이 다소 길어 분할 여지(반려 아님).
- visual.body_md 전부 해당 시각자료를 실제 해설("위 그림의 두 버튼으로…", "회색 빗금 막대가 정답…"). 무관 산문 0.
- 깊이: MLE/음의 로그우도·VAE/distillation/RLHF를 직관·연결로 서술, 엄밀 증명·논문 세부 없음 → 리서치 배제·실무 깊이 적정.
- 콘텐츠 축 vs notes.md: ①개념 ②AI연결 ③수학vs코드 표기(각 섹션 code 직전 text에서 $\sum$↔벡터화·one-hot↔정수인덱스·kl_div API·z-z.max 등) ④code 시연 ⑤실무(active learning·OOD·distillation·RLHF·calibration) 커버, 사유 있는 생략만.
- 어체: 학습자 산문 전부 ~습니다체. formula note/plain은 짧은 명사형 종결(허용).

## 6. 챕터 일관성
- §6 회수: 1절 entropy→2절 cross-entropy→3절 KL·MI→4절 softmax·LSE→5절 calibration 순서로 실제 sections 순서와 정확히 대응.
- 항등식 $H(p,q)=H(p)+D_{KL}(p\|q)$: §3은 $D_{KL}=H(p,q)-H(p)$(이항 형), §6은 $H(p,q)=H(p)+D_{KL}$(합 형)로 대수 동치·일관. §6 code가 0.8869로 수치 검증. §2는 항등식 미언급이나 cross-entropy 정의만 담당(역할 분담 적절).
- KL 방향: §3 distillation=$D_{KL}(p\|q)$, VAE/RLHF=$D_{KL}(q\|p)$ 비대칭 명시 → §6 distillation $D_{KL}(p\|q)$와 일관.
- §4 softmax LSE 재사용: linear-algebra-numerics `floating-point-stability`(오버플로 위험을 "설명으로만" 다룸)를 "이미 배운 log-sum-exp 요령을 그대로 재사용"으로 명시, 재유도 없이 `z-z.max()`만 확인 → 중복 없음·역할 분담(그쪽=수치 안정화 상세, 이쪽=softmax 의미) 적절.
- mutual information $I(X;Y)=D_{KL}(p(x,y)\|p(x)p(y))$ 정합.

## 7. 반려/경고 요약
- **하드 반려: 0**
- **재렌더 요청(검수 전 처리 권장): 2**
  1. §3 KL similar/different — "p (fixed)" 라벨↔"…nats" 주석 겹침 (src/kl-divergence-states.py 재배치)
  2. §5 overconfident — y축 클립으로 5점 중 3점만 노출, code explanation "다섯 점" 단언과 불일치 (y축 확장 또는 문구 완화)
- **검수 플래그(사람 확인): 1**
  - §6 visual 0개(종합 섹션 예외) 승인 확인. + §3 장문 text 블록 분할 여부는 사람 판단.

## 8. 사람 검수 포인트
- KL 라벨 겹침 수용 가능성 최종 판단(재렌더 대기 vs 현상 통과).
- overconfident 축 클립 vs "다섯 점" 문구 정정.
- §6 무-visual 종합 섹션 정책 확인.
