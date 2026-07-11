# 사전 검수 — math.generalization-high-dim (챕터 11, 수학 트랙 마지막 레슨)

- 대상: `_workspace/content/math/generalization-high-dim/` (lesson.json·concept.json 6섹션 flow·visualizations 5 frames·notes.md)
- 검수일: 2026-07-07
- 판정: **조건부 통과 (반려 0)** — 사람 검수 준비됨. 아래 warning 3건은 사람 판단 플래그(하드 반려 아님).

## 1. 레슨 스켈레톤
- lesson_id `math.generalization-high-dim` / track `math` / slug `generalization-high-dim` 정합. status `in_review`.
- concept 6섹션 ↔ curriculum.json sub_topics 6개 title **1:1 완전 일치**(overfitting / bias-variance / regularization·normalization / 고차원의 저주 / scaling law / AI연결 배포판단).

## 2. 형식 게이트(스크립트) — PASS
- flow 블록 type(text/visual/formula/code) 전부 유효, text/visual body_md 비어있지 않음.
- 모든 visual.viz가 index.json 실재, formula.katex 순수식($ 없음), var.meaning 존재, note/plain 생짜 TeX 없음.
- code 6개 전부 AST 파싱 OK, framework=numpy, explanation_md 존재, static_output=str.
- flow-레거시 배타 OK(summary/code_illustration/body_md직속/media 혼입 0).
- frames: states/default_state/webp/alt/label/source 전부 실재(11프레임 + 5 src 전부 존재). **GIF 0**. HTML viz 0.
- **ISSUES 0 / WARNINGS 1**(§6 visual 0개 — 종합 섹션 의도, notes.md 사유 명시, math-track §2 허용).

## 3. code static_output 실측 (python3 바이트 비교)
- **6개 전부 MATCH: True**(과제 전제 "§6 코드 없음·총 5개"는 오류 — §6에도 early stopping code 블록 존재, 총 6개. 전부 일치).
- 고정 시드 결정론 확인(polyfit·default_rng·linspace/logspace). stderr 없음.

## 4. frames 육안 검증 (11프레임)
- 전 프레임 화이트 캔버스 + 단일 블루(#0066cc) + ink/gray, 다색 액센트 없음. 라벨·수식 전부 영문/수식 → **한글 tofu 위험 없음**. src 팔레트 상수(#ffffff/#1d1d1f/#0066cc) 확인.
- §1(3): curves(U자)/sweet-spot(degree=6 강조)/overfit(gap 화살표) — alt·label·body_md 일치. sweet spot degree 6 = body_md "차수 6 부근" 일치.
- §2(2): high-bias(degree1 직선 촘촘·봉우리/골짜기 빗나감)/high-variance(degree9 양끝 폭발) — x0=0.7 안내선, truth≈-0.95 일치.
- §3(2): no-reg(fit variance=0.032 넓은 띠)/with-reg(0.004 좁은 띠·양끝 완만=내준 bias) — 라벨 수치가 code·body_md와 일치.
- §4(2): low-dim d=3(std 0.574 넓게 퍼짐)/high-dim d=1000(std 0.032 0근처 스파이크) — body_md·frame 수치 일치. 4000쌍.
- §5(2): linear-axes(좌측 몰림·평평)/loglog-axes(완벽 우하향 직선) — body_md와 일치.
- src↔frame 정합: 각 src의 시드·상수·계산 로직이 frame에 새겨진 수치(0.574/0.032, 0.032/0.004, degree=6)를 재현. Manim 미실행(게이트 규정대로 산출물 정합만).

## 5. §2→§3 리샘플 실험 연속성 (집중 확인)
- **방법론 연속성: 성립.** 두 섹션 모두 [참 곡선 고정 → 노이즈만 바꿔 리샘플 → 다항식 fit → 파란 띠 두께=variance 측정]의 동일 패러다임. §3은 §2의 degree-9 high-variance 상태를 그대로 이어받아 "복잡도 9차 고정 + 벌점(weight decay) 추가"라는 **단일 변인 통제 확장**을 수행 → "확장" 주장 근거 있음. src 주석에도 "§2의 '복잡한 모델' 상태와 같은 그림" 명시.
- **단, 리터럴 "똑같은"은 과장(warning).** 실제 실험 설정은 다름: 참 함수 sin(2πx)[0,1] → sin(1.5x)[-1,1], 리샘플 수 18 → 40, 노이즈 0.3 → 0.18, 점수 20 → 12. §3 visual body_md "앞 절과 **똑같은** 리샘플 실험"은 방법(같은 방식)이지 같은 데이터·함수가 아님. 주의 깊은 학습자가 두 프레임의 검은 곡선 모양 차이(완전 사인파 vs 완만한 S)를 눈치챌 수 있음.
- **권고**: "앞 절과 똑같은 리샘플 실험" → "앞 절과 **같은 방식의** 리샘플 실험"으로 완화(정밀도↑). 단 with-reg 설명의 "9차 그대로·같은 40벌"은 §3 내부(no-reg↔with-reg) 통제 비교를 가리키며 정확함.
- 도표는 연속성을 뒷받침: §2 high-variance 넓은 띠 → §3 no-reg 넓은 띠(0.032) → §3 with-reg 좁은 띠(0.004). 서사 일관.

## 6. 챕터/트랙 일관성
- **§1→§2 gap 연속: 정확.** §1이 gap=L_val−L_train 도입, §2 도입부가 이를 회수하며 overfitting=high variance / underfitting=high bias로 재해석.
- **§3 "재조명" 중복 없음: 확인.** optimization 챕터가 weight decay(17회)·"고무줄"·"0쪽" 메타포·dropout을 실제 보유, transformer-math가 layer norm(15)·residual(25)·"다림질"·"평균 0"을 실제 보유 → §3는 두 챕터의 **기존 메타포를 그대로 재사용**해 bias-variance 렌즈로 다시 읽음("새 공식 유도 아님" 자기선언). 재교육/중복 아님. regularization(일반화용)↔normalization(안정화용) 목적 구분 명확, 흔한 오개념 방지.
- **§6 1~5절 회수: 정확.** 배포 5근거 = ①검증곡선(1절) ②모델크기(2절) ③정칙화(3절) ④임베딩차원(4절) ⑤컴퓨팅예산(5절), concept sections 순서와 1:1.
- **§6 트랙 전체 마무리 문구 사실관계: 정합(과장/오류 없음).** curriculum.json math 11개 레슨 title 대조:
  1 데이터의 수학적 표현 / 2 선형대수 기초와 수치계산 → "데이터를 벡터와 행렬로 표현(1~2장)" ✓
  3 함수와 미분 / 4 최적화 → "함수의 기울기를 따라 손실을 최적화(3~4장)" ✓
  5 확률과 통계 / 6 정보이론과 손실함수 → "확률과 정보이론으로 불확실성과 손실(5~6장)" ✓
  7 고급 선형대수와 차원축소 / 8 트랜스포머 수학 → "차원을 줄이고 트랜스포머로 관계 계산(7~8장)" ✓
  9 생성형 AI 수학 / 10 강화학습과 선호 최적화 → "생성 모델로 분포를 빚고 강화학습으로 정책(9~10장)" ✓
  11 일반화와 고차원 데이터 → "일반화라는 잣대로 검증(11장)" ✓ — **11개 전부 정확 매핑**.

## 7. 교육 품질 (quality-gates §5)
- **깊이 적정**: §4 집중부등식 "증명·확률경계 다루지 않음" 명시적 배제, §5 Chinchilla 최적배분 "세부계산 불필요·감만" 명시적 배제 → 리서치 깊이 회피 기준 충족.
- **[시각→설명] 리듬**: §1·§2·§4·§5 교차 양호(visual body_md가 해당 프레임을 실제 해설). §5 formula 2개도 산문과 맞물림.
- **콘텐츠 축 vs notes.md**: ①개념 ②AI연결 ④code ⑤실무 전 섹션 커버, ③수학vs코드 표기차이는 §1(train/test split)·§2(E[·]↔리샘플)·§4(∑↔axis=1 벡터화)·§5(polyfit)에서 다룸, §3은 조건부 축이라 생략 정당.
- **어체**: 전 섹션 ~습니다체 통일.

## 8. Warning (사람 판단 플래그, 하드 반려 아님)
- **W1** §6 visual 0개 — 종합/트랙 대미 섹션, notes.md 사유 명시, §1 시각과 중복 회피 의도. 허용 판단.
- **W2** §3 "앞 절과 똑같은 리샘플 실험" 리터럴 과장 — 방법 동일·데이터/함수 상이. "같은 방식의"로 완화 권고(§5 참조). 정밀도 이슈이며 오개념은 아님.
- **W3** §3 시각 리듬 경량 — 6블록 중 visual 1개, 시작·끝 text 연속쌍. 각 블록은 2~5문단 이내로 경계 내(글벽 아님), 유일 visual이 학습 크럭스(variance 감소)에 위치 → 컴플라이언스는 통과하나 시각 밀도 최저.

## 9. 사람 검수 필요 포인트
- W2 문구("똑같은")의 교육적 단순화 vs 사실 정밀도 트레이드오프 최종 판단.
- §1 프레임(sin1.6x·[-3,3]·val 피크 ~1.85)과 §1 code(하드코딩 점·val=4.098)가 서로 다른 데이터셋 사용 — body_md가 분리 서술해 모순은 없으나, 프레임·코드의 수치 통일 여부는 편집 취향(현 상태 수용 가능).
- citations(Geman1992·Kaplan2020·Hoffmann2022-chinchilla·Srivastava2014-dropout·Ba2016-layer-norm 등) 실존·정확 귀속으로 보이나 서지 대조는 사람 최종.
