# 사전 검수 — math.generative-ai-math (챕터9, 6섹션 전부 flow 신규) 

- 검수일: 2026-07-07 · 상태: in_review · 판정: **통과(사람 검수 준비됨)** · 반려 0 · warning 1(설계상 허용)
- 수학 트랙 9챕터의 마지막 레슨. 개념 전용(concept-only), notebook/cells 없음 → 블록배치 실습 게이트 비적용.

## 1. 레슨 스켈레톤 — PASS
- lesson_id=`math.generative-ai-math`, track=`math`, slug=`generative-ai-math` 정합.
- concept 6섹션 ↔ curriculum sub_topics 6개 title **1:1 일치**(순서 동일).

## 2. 형식 게이트(자동 재확인) — PASS
- 전 블록 type∈{text,visual,formula,code}, text/visual body_md 비어있지 않음.
- 모든 visual.viz가 index.json 실재, formula.katex 순수식($ 없음), 산문 수식 조각 전부 $...$ 래핑(생짜 TeX 0).
- 5개 code 블록 전부 AST 파싱 OK, explanation_md 존재, static_output 문자열.
- flow-레거시 배타 OK(body_md/media/summary/code_illustration 직속 0).
- frames: 5 viz 전부 type=frames, default_state 실재, source(src/*.py) 5개 실재, 프레임 12개(.webp) 실재, 각 alt/label 존재, GIF 0.

## 3. code 실측(python3 실행, 바이트 비교) — 5/5 일치
- §1·§2·§3·§4·§5 static_output = 실제 실행 결과와 **내용 완전 일치**(유일 차이=말미 개행, static_output 관례상 무개행).
- §2 KL 검산: 코드 경로 `0.5*sum(mu²+exp(logvar)-1-logvar)` = **0.7643 nats**, 독립 닫힌형태(exact σ) = 0.7644 → 반올림 logvar 사용에 따른 4자리 말단 차이일 뿐, 공식·값 정확.

## 4. frames 육안 검증(12프레임) — PASS
- 공통: 화이트 캔버스, 단일 블루(+회색은 고정 목표/등고선 등 중립), 라벨 영문(한글 tofu 0), alt/label과 그림 일치.
- §4 diffusion(핵심): clean SNR=9999(선명한 ring) → mid t=144 α̅=0.80 SNR=4.01(테두리 흐려지되 **중앙 빈 채 ring 식별 가능**) → noise t=999 SNR=0.00(중앙 뭉친 가우시안 구름). body_md 서술("가운데 비어 있어 원 식별", SNR≈4)과 **정확 일치**. 실제 forward 공식 √α̅·x0+√(1-α̅)·ε로 계산된 진짜 붕괴.
- §5 score field(핵심): single = 모든 화살표가 중심 1점으로 수렴(-(x-μ)/σ²), mixture = 두 봉우리로 갈라져 향하고 원점 안장에서 등 돌림. 해석적 score(책임값 가중)로 계산 — **항상 밀도 높은 쪽을 향함** 확인. 억지 화살표 아님.
- §1 latent(round cloud)→data(∪형, "아래로 볼록") 점 색 대응 유지, §2 dist-only(타원)/reparam(200 샘플), §3 GAN gap 3.40/1.51/0.01 — 전부 body_md 수치와 일치.

## 5. 교육 품질(quality-gates §5) — PASS
- [시각→설명] 리듬: 각 섹션 visual 아래 body_md가 해당 그림의 상태·색·수치를 **실제로** 해설(무관 산문 0). 글벽/시각벽 없음.
- 콘텐츠 축: ①개념 ②AI연결 ③수학vs코드 표기차 ④코드 ⑤실무 — 5섹션 모두 커버(③은 각 섹션 "수학/코드가 갈라지는 지점" 명시: 적분↔샘플링/ELBO최대화↔loss최소화/동시최적화↔번갈아/재계산↔스케줄테이블/연속함수↔격자평가). notes.md 사유와 대조 일치.
- 어체: 전 산문 ~습니다체 통일, 제목 명사형.

## 6. 리서치 깊이 위반 — **없음(적정)**
- ELBO: 하한 직관("바닥을 밀어올리면 천장도 오른다")만, Jensen 유도 없음.
- SDE/ODE: 확률적/결정론 "걸음걸이" 트레이드오프만, reverse-time SDE·probability-flow ODE 수식 미도입.
- score matching: score=∇log p 정의 + "신경망이 흉내" 명명까지만, Hyvärinen 손실·denoising SM 목적함수 유도 없음.
- diffusion forward: x_t·누적곱 표준식까지만. → 전부 실무/직관 수준에 정확히 머무름.

## 7. 챕터 일관성 — PASS
- §6 종합: 1~5절을 절번호와 함께 정확히 회수(concept sections 순서와 1:1). "분포 표현+표본 추출" 두 질문 프레임으로 VAE/GAN/diffusion 통합. 이미지(latent diffusion)·텍스트(LLM sampling)·음성·영상 조망.
- §2 KL 재사용: "정보이론 절에서 배운 그 KL... 여기서는 어디 쓰이는지만" — 재유도 없이 참조(information-theory-loss `kl-divergence-and-mutual-information`와 정합). 중복 0.
- §5 경사하강 연결: "-∇L 내리막 ↔ +∇log p 오르막(gradient ascent), 거울상" — optimization `gradient-descent`와 정확한 부호반전 연결.
- §6·§1 sampling 연결: probability-statistics `sampling`(temperature/top-p)을 LLM 토큰 생성과 자연스럽게 연결, Holtzman2020(nucleus) 인용 적절.

## warning(설계상 허용, 반려 아님)
- §6 visual 0개 — 종합/개관 섹션. math-track §2 "순수 서사 섹션 허용" + notes.md 명시 사유("종합 섹션 원칙"). 게이트 warning이나 검수 승인.

## 사람 검수 포인트(경미)
1. §1 data-space 그림은 ∪형 포물선인데 body_md/alt가 "초승달(crescent)"로 묘사 — 수학적으론 "아래로 볼록"이 맞으나 'crescent' 비유는 느슨함. 표현 재량, 수정 강제 아님.
2. 각 섹션 visual이 1개씩 — 추상 개념 특성상 적정하나, 시각 밀도 상향 여지는 사람 판단.
