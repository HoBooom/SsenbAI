# 저작 노트 — math.optimization (개념 전용 레슨)

- **개념 전용**: 수학 트랙 규칙(content-schema §3)에 따라 notebook.json·블록 셀 없음. concept.json 6개 섹션 = curriculum.json sub_topics 6개와 1:1(제목 동일, id 케밥).
- **깊이 설계**: easy는 안개 낀 산/보폭(학습률) 비유를 6개 절에서 일관되게 재사용해 서사 연속성 확보. master는 같은 친절 톤으로 테일러 1차 유도(§1)→불편추정량·Robbins-Monro(§2)→Momentum/Adam/AdamW 갱신식 항별 해설(§3)→cosine/warmup/clip-by-norm 수식(§4)→L2≡decay(SGD) 유도와 Adam에서의 붕괴(§5)→실전 레시피 해석(§6)으로 누적.
- **손계산 검증(§1 master)**: f(w)=w², f'(w)=2w, w₀=1.0, η=0.1 → w₁=1.0−0.1·2.0=0.8 (f=0.64), w₂=0.8−0.1·1.6=0.64 (f=0.4096). 일반형 w_{t+1}=(1−2η)w_t=0.8w_t, η=1.0 진동·η>1 발산까지 재계산 확인 완료.
- **횡적 연결**: §3 AdamW 예고→§5에서 L2 vs decoupled decay 본격 유도, §2 Robbins-Monro→§4 schedule 근거, §3 EMA(기울기)→§6 diffusion EMA(가중치) 대비 — 검수 시 상호참조 정합 확인 요망.
- **검수 포인트**: (1) LLM 레시피 수치(β₂=0.95, wd 0.1, clip 1.0, GPT-3 lr 대역)의 현실성, (2) PPO ratio clipping ≠ gradient clipping 구분 서술, (3) flat minima·implicit regularization은 '가설/연구 중'으로 한정 표기했는지.
- citations는 식별자만 기재(Kingma2015-adam, Loshchilov2019-adamw, RobbinsMonro1951, Pascanu2013, Ho2020-ddpm, Schulman2017-ppo, Hu2022-lora 등) — 참고문헌 DB 연동은 파이프라인 몫.
