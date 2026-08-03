# 딥러닝 문항 저작 노트 — `mvp-deep-learning-v1` (2026-08-04)

출제 근거: `frontend/src/content/roadmap.ts` 118~133행 `id: "deep-learning"` 과목의
`chapters[].title` + `hint` + `subs[]`. 본문(concept.json)이 없으므로 목차 밖 소재는 넣지 않았습니다.

- 산출: `_workspace/content/assessments/mvp-subjects/deep-learning.json`
- 20문항 / `usage: ["lesson_quiz"]` / `status: "draft"` / `binds_lesson` 접두 `dl.`
- **개정 2회차 (2026-08-04)** — 사전 심사 `_workspace/content/qa/review-mvp-deep-learning.md` 판정 FAIL 대응. 상세는 §7.

---

## 1. 문항 ↔ 장·절 매핑표

| # | id | 장(장번호·slug) | 절 | `bound_section` | `item_type` | `answer_format` | 난이도 | 정답 |
|---|---|---|---|---|---|---|---|---|
| 1 | `quiz-dl-perceptron-to-nn-2-001` | 1 `perceptron-to-nn` | 2 XOR 문제 | `xor-problem` | concept_check | single_choice | easy | c |
| 2 | `quiz-dl-perceptron-to-nn-4-002` | 1 `perceptron-to-nn` | 4 한계와 계승 | `limits-and-succession` | concept_check | true_false | medium | x |
| 3 | `quiz-dl-mlp-4-003` | 2 `mlp` | 4 활성화 함수 | `activation-function` | concept_check | true_false | easy | o |
| 4 | `quiz-dl-mlp-6-004` | 2 `mlp` | 6 실무: 모든 모델의 마지막 층 | `final-layer-in-practice` | code_reading | block_placement | medium | — |
| 5 | `quiz-dl-pytorch-training-loop-1-005` | 3 `pytorch-training-loop` | 1 텐서와 autograd | `tensors-and-autograd` | concept_check | true_false | medium | o |
| 6 | `quiz-dl-pytorch-training-loop-4-006` | 3 `pytorch-training-loop` | 4 학습 루프 조립 | `training-loop-assembly` | code_reading | block_placement | medium | — |
| 7 | `quiz-dl-pytorch-training-loop-5-007` | 3 `pytorch-training-loop` | 5 실무: AI가 쓴 학습 코드 검증 | `verifying-ai-training-code` | ai_code_verification | block_placement | medium | — |
| 8 | `quiz-dl-training-stabilization-2-008` | 4 `training-stabilization` | 2 배치 정규화 | `batch-normalization` | next_prompt_choice | single_choice | hard | c |
| 9 | `quiz-dl-training-stabilization-3-009` | 4 `training-stabilization` | 3 드롭아웃 | `dropout` | ai_code_verification | block_placement | medium | — |
| 10 | `quiz-dl-training-stabilization-4-010` | 4 `training-stabilization` | 4 learning rate와 스케줄 | `learning-rate-and-schedule` | next_prompt_choice | single_choice | medium | a |
| 11 | `quiz-dl-cnn-resnet-1-011` | 5 `cnn-resnet` | 1 합성곱 | `convolution` | concept_check | single_choice | easy | b |
| 12 | `quiz-dl-cnn-resnet-5-012` | 5 `cnn-resnet` | 5 잔차 연결(ResNet) | `residual-connection` | concept_check | single_choice | medium | a |
| 13 | `quiz-dl-cnn-resnet-6-013` | 5 `cnn-resnet` | 6 실무: 전이학습·백본 선택 | `transfer-learning-and-backbone` | next_prompt_choice | single_choice | hard | d |
| 14 | `quiz-dl-rnn-lstm-3-014` | 6 `rnn-lstm` | 3 LSTM 게이트 | `lstm-gates` | concept_check | single_choice | medium | d |
| 15 | `quiz-dl-rnn-lstm-4-015` | 6 `rnn-lstm` | 4 한계와 계승 — 그래서 어텐션으로 | `limits-and-succession-to-attention` | concept_check | single_choice | medium | b |
| 16 | `quiz-dl-transformer-2-016` | 7 `transformer` | 2 Q·K·V | `query-key-value` | code_reading | block_placement | medium | — |
| 17 | `quiz-dl-transformer-3-017` | 7 `transformer` | 3 scaled dot-product attention | `scaled-dot-product-attention` | code_reading | block_placement | medium | — |
| 18 | `quiz-dl-transformer-6-018` | 7 `transformer` | 6 residual과 layer norm | `residual-and-layer-norm` | ai_code_verification | block_placement | medium | — |
| 19 | `quiz-dl-tokenizer-embedding-3-019` | 8 `tokenizer-embedding` | 3 사전학습→파인튜닝 | `pretraining-to-finetuning` | next_prompt_choice | single_choice | hard | b |
| 20 | `quiz-dl-capstone-mini-lm-1-020` | 9 `capstone-mini-lm` | (통합 — subs 없음) | `mini-lm-pipeline` | next_prompt_choice | single_choice | hard | c |

### 장별 커버리지

| 장 | 문항 수 | 덮은 절 |
|---|---|---|
| 1 퍼셉트론에서 신경망으로 (계보) | 2 | 2, 4 |
| 2 MLP | 2 | 4, 6 |
| 3 PyTorch 학습 루프 | 3 | 1, 4, 5 |
| 4 학습 안정화 | 3 | 2, 3, 4 |
| 5 CNN과 ResNet | 3 | 1, 5, 6 |
| 6 RNN·LSTM (계보) | 2 | 3, 4 |
| 7 Transformer | 3 | 2, 3, 6 |
| 8 토크나이저·임베딩 | 1 | 3 |
| 9 통합: 미니 언어모델 | 1 | 통합 |

9개 장 전부 최소 1문항, 한 장 최대 3문항(사양서 상한 준수), 통합 장 1문항(상한 준수).
**2회차 개정에서 장 배분·절 배정은 바뀌지 않았습니다.**

---

## 2. 유형·난이도·정답 분포

| 축 | 분포 | 사양서 요구 | 판정 |
|---|---|---|---|
| `item_type` | concept_check 8 · code_reading 4 · ai_code_verification 3 · next_prompt_choice 5 | 8 / 4 / 3 / 5 | 일치 |
| `answer_format` | single_choice 10 · true_false 3 · block_placement 7 | CC = SC 5 + TF 3, BP 7, NP 5 | 일치 |
| 난이도 | easy 3 · medium 13 · hard 4 | 명시 없음(BP는 전부 medium 고정) | 준수 |
| 정답 위치(4지선다 10) | a 2 · b 3 · c 3 · d 2 | 고르게 분산 | 준수 |
| OX 정답(3) | o 2 · x 1 | — | 참·거짓 혼재 |
| **정답이 최장 선택지인 문항** | **5 / 10** (1회차 10 / 10) | 형태 축 분산 | §7-R2 참조 |

`concept_check` 8문항의 `single_choice` 5 = 001·011·012·014·015, `true_false` 3 = 002·003·005.

### 블록배치 길이 스펙트럼 (사양서 3 / 2 / 2)

| 구간 | 사양 | 해당 문항 | 실제 |
|---|---|---|---|
| 1~2줄 · 빈칸 1 | 3문항 | 004 · 009 · 016 | 각 2줄 / 슬롯 1 |
| 3~5줄 · 빈칸 2 | 2문항 | 017 · 018 | 3줄·4줄 / 슬롯 2 |
| 5~8줄 · 빈칸 2~3 | 2문항 | 006 · 007 | 7줄·6줄 / 슬롯 3·2 |

---

## 3. 사용한 `concept_tags` 전체 목록 (53개)

레슨·`curriculum.json` 미등록 상태이므로 향후 `key_concepts` 승격 입력으로 씁니다.
괄호 안은 태그를 쓴 문항 번호입니다.

**1장 계보** — `dl.perceptron`(1) · `dl.linear-separability`(1) · `dl.xor-problem`(1) ·
`dl.multilayer-perceptron`(2,3) · `dl.model-genealogy`(2,15) · `dl.credit-assignment`(2)

**2장 MLP** — `dl.activation-function`(3) · `dl.nonlinearity`(3) · `dl.classification-head`(4) ·
`dl.cross-entropy-loss`(4) · `dl.logits`(4)

**3장 PyTorch 학습 루프** — `dl.autograd`(5) · `dl.gradient-accumulation`(5) · `dl.zero-grad`(5,6) ·
`dl.training-loop`(6) · `dl.backpropagation`(6) · `dl.optimizer-step`(6) ·
`dl.no-grad-inference`(7) · `dl.evaluation-loop`(7) · `dl.tensor-accumulation`(7)

**4장 학습 안정화** — `dl.batch-normalization`(8) · `dl.training-stabilization`(8) ·
`dl.dropout`(9) · `dl.train-eval-mode`(9) · `dl.inference`(9) ·
`dl.learning-rate`(10) · `dl.training-divergence`(10,20)

**5장 CNN·ResNet** — `dl.convolution`(11) · `dl.weight-sharing`(11) · `dl.translation-equivariance`(11) ·
`dl.residual-connection`(12,18) · `dl.degradation-problem`(12) · `dl.deep-network-optimization`(12) ·
`dl.transfer-learning`(13) · `dl.fine-tuning`(13,19) · `dl.backbone-selection`(13)

**6장 RNN·LSTM** — `dl.lstm-gate`(14) · `dl.cell-state`(14) · `dl.rnn`(14) ·
`dl.long-range-dependency`(15) · `dl.parallelization`(15)

**7장 Transformer** — `dl.attention`(15,16,17) · `dl.self-attention`(16) · `dl.query-key-value`(16) ·
`dl.scaled-dot-product-attention`(17) · `dl.softmax-axis`(17) · `dl.layer-norm`(18) ·
`dl.transformer-block`(18)

**8장 토크나이저·임베딩** — `dl.pretraining`(19) · `dl.memorization`(19)

**9장 통합** — `dl.numerical-stability`(20) · `dl.mini-language-model`(20)

**교차(AI 협업 판단)** — `dl.ai-collaboration`(8,10,13,19,20) — `next_prompt_choice` 5문항 공통 태그.

> 승격 시 주의:
> - `dl.fine-tuning`이 5장(전이학습)과 8장(사전학습→파인튜닝)에 걸쳐 있습니다. 두 장 중 어디를 추천 시작 챕터로 삼을지는 `binds_lesson`이 이미 문항별로 고정합니다.
> - **2회차 변경**: `dl.credit-assignment`(002 신규) · `dl.tensor-accumulation`(007 신규) 추가,
>   `dl.train-eval-mode`는 007에서 빠져 009 단독 태그가 되었습니다(§7-H2).

---

## 4. 설계 의도

### 계산 문제 배제 (이 과목의 최대 반려 위험)

목차에 shape 추적(5장 3절)·수용영역(5장 2절)·스케일링 법칙(8장 4절)이 있지만,
**손으로 수치를 굴리는 문항은 하나도 만들지 않았습니다.** 5장은 3절 대신 1·5·6절에서
"합성곱을 왜 쓰는가 / 잔차 연결이 무엇을 해결했는가 / 전이학습이 왜 뒤집혔는가"를 물었고,
8장은 4절 대신 3절의 사전학습→파인튜닝 실패 판단으로 갔습니다.
softmax 축(017)은 값 계산이 아니라 `dim` 선택이 갖는 **의미**를 묻습니다.
사전 심사에서 계산 문제 혼입 0건·위장 사례 0건으로 확인되었습니다.

### 계보 장(1·6)의 축 = "왜 갈아탔는가"

- 001 — 퍼셉트론이 XOR을 못 푸는 것은 데이터·학습률이 아니라 **결정 경계가 직선 하나**여서.
- 002(OX) — **[2회차 개정]** 층을 쌓아 표현력의 벽을 넘자 드러난 **두 번째 벽**, 즉 정답이 없는
  은닉층에 책임을 배분하는 문제(credit assignment)를 묻습니다. 001과 겹치지 않는 각도이며,
  2장 3절 역전파로 이어지는 계보의 다음 마디입니다.
- 014 — LSTM 게이트가 셀 상태에 무엇을 남기고(망각) 무엇을 더하고(입력) 무엇을 내보낼지(출력)를
  **학습한다**는 점. 오답은 "고정 감쇠 규칙"·"토큰 삭제"·"게이트가 학습률을 조절"이라는 실제 오해입니다.
- 015 — LSTM에서 막힌 두 가지(상태 벡터 병목 + 순차 계산 강제)를 어텐션이 함께 푼 구조.
  오답은 "파라미터가 많아서"·"길어지면 발산해서"·"양방향을 못 읽어서"라는 잘못된 병목 진단입니다.

### 블록배치 오답 = AI가 실제로 내는 실수

| 문항 | 정답 블록 | 오답 블록과 그 실수 |
|---|---|---|
| 004 | `F.cross_entropy(logits, labels)` | `F.softmax` 이중 적용(조용히 나빠짐) · `argmax` 전달(즉시 RuntimeError) |
| 006 | `zero_grad` / `backward` / `step` | 존재하지 않는 `optimizer.reset_grad()` 환각 · 습관적 `retain_graph=True` · `loss.step()` 혼동 |
| 007 | `with torch.no_grad():` / `criterion(...).item()` | `torch.enable_grad()` · 예측·정답 인자 순서 뒤바꿈 |
| 009 | `model.eval()` | `model.dropout.eval()`(드롭아웃만 끄는 절반 수정) · `model.requires_grad_(False)`(추론 모드↔기울기 차단 혼동) |
| 016 | `k.transpose(-2, -1)` | 전치 누락 · `transpose(0, 1)`(배치 축 착오) |
| 017 | `/ math.sqrt(d_k)` / `softmax(..., dim=-1)` | `* math.sqrt(d_k)`(부호 반대) · `dim=0`(축 뒤집기) |
| 018 | `x + attn(norm1(x))` / `h + ffn(norm2(h))` | `x + attn(x)`(잔차만 붙인 절반 수정) · `norm2(x)`(복붙 변수 착오) |

`ai_code_verification` 3문항(007·009·018)은 전부 `stimulus.intentional_error: true`입니다.
**2회차 개정 원칙: 오답 블록은 stimulus 결함 줄의 복사가 아니라, "고쳤다고 착각하기 쉬운
절반의 수정"으로 둡니다**(§7-R4). 결함 줄을 그대로 오답으로 쓰면 개념 판단 없이 배제되기 때문입니다.
`stimulus.code`·`full_solution` 전부 `ast.parse` 통과를 스크립트로 확인했습니다.

### 다음 프롬프트 5문항 = 학습 실패 상황

| 문항 | 실패 상황 | 정답 프롬프트의 성격 | 오답 3종의 실패 방식 |
|---|---|---|---|
| 008 | BN 넣었더니 val 정확도 하락(배치 4) | 배치 통계 ↔ 평가 모드 두 가설 분리 검증 | 되돌리며 다른 변수 동시 변경 · 목표 숫자만 · **원인 단정 + 정교한 실험** |
| 010 | 학습률 0.1 → loss `inf` 발산 | 학습률만 바꾼 대조 실험 + 기울기 노름 관측 | 증상 가리기 · **원인 단정 + 처방 3종 동시** · 전면 재설계 |
| 013 | 전체 파인튜닝(82%→68%) | 층별 학습률·단계적 해동 + 기준선 동일 조건 | 되돌리며 무관한 변경 · 목표 숫자만 · **원인 단정 + 정교한 계획** |
| 019 | 파인튜닝 train/val 격차 반전 + 문장 복창 | 중복·누수 점검 + 조기 종료 + 설정 축소 비교 | 에폭 증가 · 프롬프트 손질 · **원인 반대 단정 + 비교표** |
| 020 | 미니 LM loss `nan`(통합 장) | nan 최초 발생 지점 특정 → 원인 후보 순차 확인 | 증상 지우기 · **검증 순서 뒤집힘 + 관측 포기** · 전면 재작성 |

굵게 표시한 오답이 정답과 **같은 길이·같은 형식**(가설/전제 + 실험 나열)으로 쓰인 대등 오답입니다(§7-R2).
020은 통합 장의 유일한 문항이며 토크나이저·임베딩·블록·학습 루프를 잇는 판단 문항입니다.

### 세 과목 간 소재 중복 회피

어텐션·Q·K·V·scaled dot-product·잔차·layer norm은 이 파일(dl) 전담입니다.
RAG·시맨틱 캐시는 8장 5절에 목차상 존재하지만 **llm-agent 전담 소재**이므로 출제하지 않았고,
LoRA·QLoRA는 `llm-agent` 독립 장 소재이므로 2회차 개정에서 019 정답 선택지에서 제거했습니다(§7-R3).
드리프트·지연 급증·배포 후 회귀는 mlops 전담이므로 019·020의 실패 상황에서 배제했습니다.

---

## 5. 사양서 대비 편차와 근거

**(1) 단일 슬롯 문항의 `distractors` 2개 — 사양서가 지시한 의도적 편차**
004·009·016은 슬롯 1개이므로 게이트 단언 7(`오답 수 = 정답 블록 수`)과
백엔드 `_validate_variant` V14(`len(distractors) == len(blocks)`)를 따르면 오답이 1개가 되어
2지선다로 변별이 죽습니다. 사양서 §2에 따라 **2개**를 두었습니다.
나머지 4문항(006 3개, 007 2개, 017 2개, 018 2개)은 N과 정확히 일치합니다.
→ 검수 시 이 3문항은 게이트 예외로 처리하거나, 게이트 쪽에 "슬롯 1개 = 오답 2개" 규칙을 추가해야 합니다.

**(2) `block_split` 모드 = inline (blocks == slots[].answer)**
사양서 §2는 "blocks를 결합하면 full_solution이 재구성된다"고 적었으나, 이는 백엔드
`_is_whole_cell` **whole 모드**(슬롯 1개 + 답 == 전체 코드)의 규칙입니다.
빈칸을 코드 중간에 뚫는 이번 7문항은 전부 **inline 모드**이며, 이 모드의 불변식은
V10 `blocks == slots[].answer`(순서까지 동일) + V12 슬롯 앵커 순차 탐색입니다.
기존 콘텐츠(`_workspace/_ml_v1_archive/*/notebook.json`) 전량이 이 관례를 씁니다.
20문항 전부에 대해 V10·V12를 스크립트로 검증했습니다.

**(3) `block_placement` 안에 `static_output`·`reveal_on_complete` 미포함**
사양서 §2의 `block_placement` 객체 형태(4필드)를 그대로 따랐습니다.
문항은 실행되지 않고 채점이 슬롯 매칭이라 출력이 존재하지 않습니다.
게이트 18이 notebook 단언 8을 그대로 재사용한다면 이 7문항이 걸리므로,
**문항용 재사용 범위는 단언 5·6·7·9·10으로 한정**해야 합니다(검수 확인 필요).

**(4) `answer_format: "block_placement"` 문항의 `options`는 빈 배열**
`options`는 스키마상 필수 필드지만 블록배치에는 선택지가 없습니다.
필드 존재만 만족시키기 위해 `[]`로 두었습니다.

**(5) `next_prompt_choice` 선택지의 반말 — §10 ~습니다체 규칙의 의도적 예외 [리더 유지 확정]**
008·010·013·019·020의 `options[].body_md`는 "~해줘 / ~고 싶어" 반말입니다.
이 필드는 **학습자가 AI에게 보낼 프롬프트 문면 그 자체**이므로 실제 사용 장면과 어체가 일치해야 하고,
~습니다체로 바꾸면 "AI에게 보내는 요청"이 아니라 "학습자에게 하는 설명"으로 읽혀 유형의 학습 목표가 흐려집니다.
`stem_md`·option별 `explanation_md`·종합 `explanation_md`는 전부 ~습니다체이며,
세 과목(dl·llm·mlops)이 동일하게 처리했습니다.
사전 심사 H5로 명시 승인 요청된 항목이고 리더 판단으로 **유지**가 확정되었습니다.
→ `docs/content-schema.md` §10 산문 규칙에 "프롬프트 문면(`next_prompt_choice`의 `options[].body_md`)은
예외" 조항을 남기는 것이 이후 저작에 안전합니다.

**(6) 장별 문항 수 불균형 — 8장 1문항**
유형 배분(8/7/5)과 "한 장 3문항 상한"을 동시에 만족시키면서 3~5·7장(핵심·다절 장)에
3문항씩을 배정하면 8장 몫이 1문항으로 남습니다. 8장에는 목차 5개 절 중
가장 판단형으로 쓸 수 있는 3절(사전학습→파인튜닝)을 배정했고,
1절(BPE)·2절(임베딩 공간)·4절(스케일링 법칙)은 계산·암기 문항이 되기 쉬워 제외했습니다.
5절(RAG·시맨틱 캐시)은 llm-agent 전담 소재라 배제했습니다.
→ 8장 본문 저작 시 1·2절용 문항 보강을 권합니다.

**(7) 9장 `bound_section`은 예약 slug**
9장은 roadmap에 `subs[]`가 없어 절 번호를 1로 두고 `hint`("토크나이저→임베딩→블록→헤드→샘플링")에서
`mini-lm-pipeline`을 유도했습니다. 레슨 저작 시 `concept.json`의 첫 섹션 id를 이 slug로 맞춰야
게이트 20(`bound_section` 실존)을 통과합니다.

**(8) 게이트 19·20 미충족은 설계상 정상**
`binds_lesson`·`bound_section`이 가리키는 레슨이 아직 없으므로 실존 검사를 통과할 수 없습니다.
그래서 시드 스캔 경로 밖인 `assessments/mvp-subjects/`에 두었습니다
(`discover_assessment_banks()`는 `assessments/*.json` 비재귀 스캔).
레슨 저작 후 각 레슨 디렉토리 `assessment.json`으로 이관합니다.

**(9) OX 3문항의 배정 소재 — 사양서 원칙과 불일치 [미처리, 검수 판단 대기]**
사양서는 `true_false`를 "목차에서 얕게 스치는 소재"에 두라고 했으나,
002는 1장 4절(한계와 계승), 003은 2장 4절(활성화 함수), 005는 3장 1절(autograd)로 모두 장의 본절입니다.
얕은 소재로 옮기려면 8장 4절(스케일링 법칙)이나 7장 5절(positional encoding)로 이동해야 하는데,
그러면 장별 문항 수 상한(3)이나 최소 배정이 깨집니다. 사전 심사 H6으로 검수자 판단에 넘겨진 항목이고
리더의 2회차 처리 목록에 없어 **이번 개정에서 손대지 않았습니다.**

---

## 6. 검증 기록

`ast.parse` + 스키마 단언 스크립트로 다음을 확인했습니다(전부 통과).

- `id` 전역 유일 20개 · `usage`/`item_type`/`answer_format`/`difficulty` enum 실재
- `concept_tags` 1개 이상 + 전부 `dl.` 접두 · `binds_lesson` 전부 `dl.` 접두
- single_choice/true_false: `correct:true` 정확히 1개 · **모든 option에 `explanation_md` 존재** ·
  종합 `explanation_md` 존재 · true_false option id는 `o`·`x` 2개(게이트 21)
- block_placement 7문항: `full_solution` AST 파싱 통과 · `blocks == slots[].answer`(V10) ·
  슬롯 앵커가 `full_solution`에 등장 순서대로 존재(V12) · 오답이 정답 블록과 겹치지 않음 ·
  오답 수 = 슬롯 수(단, 슬롯 1개는 2개 — §5-(1)) · 전부 `difficulty: medium`
- `stimulus.code` 3건 AST 파싱 통과 + `intentional_error: true`
- **[2회차 신설] 오답 블록이 stimulus 결함 줄·표현식의 복사가 아님** — 007·009·018 스크립트 검사, 0건
- **[2회차 신설] 반려 지정 어휘 스캔** — `LoRA`·`QLoRA`·`GroupNorm`·`마스크` 전건 0회
  (**주의**: 이 스캔은 심사에서 지목된 4개 어휘만 봅니다. 목차 밖 어휘 전체가 사라졌다는 뜻이 아닙니다 — §8.3 참조)
- **[2회차 신설] 4지선다 길이 텔레그래핑 측정** — §7.1-R2 표, 10/10 목표 충족

---

## 7. 사전 심사(FAIL) 대응 기록 — 2회차 개정

심사서: `_workspace/content/qa/review-mvp-deep-learning.md`
(판정 FAIL — 반려 5건 F1~F5, 사람 판단 6건 H1~H6, 사실 정정 4건 M1~M4).

### 7.1 반려 5건 — 전건 처리

**R1 (F1) `007` 사실 오류 — stimulus 자체를 교체.**
1회차 stem·해설이 "`torch.no_grad()`가 없어 그래프가 쌓여 메모리가 계속 늘어난다"고 했으나,
제시 코드는 `.item()`으로 파이썬 float만 누적해 **단조 증가하지 않았습니다.**
심사 수정 방향 (b)를 택해 `stimulus.code`를 `total_loss += criterion(pred, yb)`
(그래프 달린 텐서 누적)로 바꿔 "계속 늘어난다"를 **참으로** 만들었습니다.
`concept_tags`에 `dl.tensor-accumulation`을 추가했습니다.
> **rev2 재심사에서 이 항목의 해설이 다시 반려되었습니다** — stimulus·슬롯은 통과했으나
> 해설이 두 결함을 "독립"으로 서술한 것이 사실과 달랐습니다. 3회차 처리는 §8.1 참조.

**R2 (F2 + 리더 확대 지적) 길이 텔레그래핑 — 4지선다 10문항 전부 재작성.**
심사서는 `next_prompt_choice` 5문항만 지적했으나, 리더 측정 결과 `concept_check` 4지선다
5문항(001·011·012·014·015)도 동일한 상태였습니다(정답이 최장 = 10/10).
**정답을 줄이지 않고 오답을 끌어올리는 방향**으로 처리했습니다 —
1회차에 `explanation_md`에만 있던 근거를 `body_md`로 끌어올려, 오답이 정답과 같은 층위의
구체적 주장이 되게 다시 썼습니다. `next_prompt_choice`는 심사 지시대로 오답 최소 1개를
정답과 같은 "가설/전제 + 실험 나열" 형식으로 쓰되 내용에서 갈리게 했습니다
(008-d 원인 단정 + 정교한 배치 실험 / 010-c 원인 단정 + 처방 3종 동시 / 013-c 원인 단정 + 수집 계획 /
019-d 원인 반대 단정 + 비교표 / 020-b 검증 순서 뒤집힘 + 관측 포기).

측정 결과(선택지 `body_md` 문자 수, 굵게 = 정답):

| 문항 | 정답 | a | b | c | d | 최대/최소 | 정답=최장? | 판정 |
|---|---|---:|---:|---:|---:|---:|---|---|
| 001 | c | 77 | 73 | **86** | 86 | 1.18 | 공동 1위 | OK |
| 008 | c | 106 | 96 | **107** | 129 | 1.34 | 아니오 | OK |
| 010 | a | **122** | 84 | 115 | 85 | 1.45 | 예 | OK(비율) |
| 011 | b | 94 | **76** | 100 | 75 | 1.33 | 아니오 | OK |
| 012 | a | **89** | 88 | 90 | 96 | 1.09 | 아니오 | OK |
| 013 | d | 88 | 101 | 109 | **128** | 1.45 | 예 | OK(비율) |
| 014 | d | 79 | 79 | 82 | **87** | 1.10 | 예 | OK(비율) |
| 015 | b | 98 | **98** | 109 | 97 | 1.12 | 아니오 | OK |
| 019 | b | 121 | **152** | 124 | 150 | 1.26 | 예 | OK(비율) |
| 020 | c | 86 | 140 | **136** | 90 | 1.63 | 아니오 | OK |

목표("정답이 최댓값이 아니거나, 최대·최소 차이 1.5배 이내") **10/10 충족**.
정답이 최장인 문항은 10 → **5**로 줄었고, 그 5문항은 전부 비율 1.5배 이내입니다.
"가장 긴 것 고르기" 전략의 기대 정답률은 10/10 → **3/10**(001은 86자 공동 1위라 절반 확률)입니다.

**R3 (F3) `019` 목차 밖 소재(LoRA) 제거.**
정답 선택지 b의 "LoRA 랭크"를 **"학습 대상 층 범위"**로 교체했습니다.
층 범위 동결은 5장 6절(전이학습 — 백본 동결)에서 이미 다루는 어휘라 학습 순서상 안전합니다.
종합 `explanation_md`의 대응 문면("에폭·학습 대상 층 범위·조기 종료")도 함께 고쳤습니다.
파일 전체를 `LoRA`·`QLoRA`로 스캔해 0건을 확인했습니다.

**R4 (F4) `009`·`018` 오답 블록 — stimulus 복사 제거.**
- `009`: `["model.train()", "torch.no_grad()"]` → **`["model.dropout.eval()", "model.requires_grad_(False)"]`**.
  전자는 드롭아웃 모듈 하나만 끄는 절반의 수정(배치 정규화는 학습 모드 유지),
  후자는 추론 모드와 기울기 차단을 혼동하는 실수입니다. 둘 다 stimulus에 없는 코드이고
  개념을 알아야만 배제됩니다. stem에 모델이 드롭아웃과 배치 정규화를 함께 갖는다는 조건과
  `model.dropout` 하위 모듈의 존재를 명시했습니다.
- `018`: s1 오답 `attn(norm1(x))`(stimulus 복사) → **`x + attn(x)`**.
  잔차는 붙였지만 정규화를 빠뜨린 형태로, 정답과 한 요소만 다릅니다.
  s2 오답 `h + ffn(norm2(x))`는 심사에서 좋게 평가되어 그대로 두었습니다.
- 스크립트로 007·009·018의 모든 오답 블록이 stimulus의 어떤 줄·표현식과도 일치하지 않음을 확인했습니다.

**R5 (F5) 허수 오답 4건 교체.**

| 위치 | 1회차(허수) | 2회차(실재 오개념) |
|---|---|---|
| `011-a` | "합성곱은 곱셈 없이 덧셈만 쓴다" | 풀링이 파라미터를 줄이고 합성곱은 완전연결과 파라미터 수가 같다 — **층 역할 혼동** |
| `014-c` | "시점마다 은닉층 개수를 조절한다" | 게이트가 시점마다 학습률을 조절해 기울기 소실을 막는다 — **게이트↔최적화 혼동** |
| `015-c` | "LSTM에는 비선형 활성화가 없다" | 길어지면 셀 상태가 포화해 학습이 발산한다 — **병목을 반대 방향으로 진단** |
| `015-d` | "어텐션은 학습 데이터가 필요 없다" | LSTM은 뒤쪽 문맥을 볼 수 없고 어텐션은 양방향이라서 — **BiLSTM·causal attention 무시** |

교체 오답은 모두 "방향은 그럴듯하지만 진단이 틀린" 유형이고, 각 `explanation_md`에
왜 틀렸는지의 인과를 적었습니다(015-c는 "발산이 아니라 희석", 015-d는 "BiLSTM은 양방향, GPT는 단방향").
011은 나머지 오답 c·d가 좋은 오개념이라는 심사 판단에 따라 a만 교체했습니다.

### 7.2 사실 정정 4건 (M1~M4) — 전건 처리

- **M1 `004`** — "`argmax`를 넘기면 기울기가 흐르지 않는다" → **"곧바로 RuntimeError"**로 정정.
  동시에 `F.softmax` 이중 적용은 "예외 없이 끝까지 돌면서 조용히 나빠진다"로 대비시켜,
  두 오답의 실패 방식 차이 자체를 학습 내용으로 만들었습니다.
- **M2 `016`** — "`transpose(0, 1)`은 조용히 문장을 뒤섞는다" → **"배치 차원이 어긋나 예외가 난다"**로 정정.
  전치 누락도 예외임을 함께 밝히고, "축 실수라고 다 조용히 지나가는 것은 아니다 — 다음 절의
  소프트맥스 `dim`은 터지지 않고 결과만 틀린다"로 017과 명시적으로 대비시켰습니다.
  017 해설도 "앞 절의 전치 실수와 달리 지표가 나빠질 때까지 드러나지 않는다"로 호응하게 고쳤습니다.
- **M3 `009`** — "추론에서 전부 켠 채 스케일을 맞춰 쓴다" → **inverted dropout**(스케일 보정은 학습 시점,
  추론은 항등)으로 정정.
- **M4 `016`** — stem에 입력 모양 $(B, T, d)$와 **"(스케일링은 다음 절에서 붙입니다.)"**를 명시해,
  017을 아직 안 푼 학습자가 이 코드를 완성된 어텐션 점수로 오해하지 않게 했습니다.

### 7.3 사람 판단 항목 — 리더 지시분만 처리

- **H1 `001`↔`002` 명제 중복 → 각도 분리(처리).** 1회차 002는 001과 같은 "XOR = 표현력의 벽"
  명제의 뒤집기였습니다. 2회차에서 **credit assignment**(정답이 없는 은닉층에 책임을 어떻게 배분할
  것인가)로 명제를 바꿨습니다. 001을 맞힌 학습자에게도 새로 재는 것이 생기고, `bound_section`
  (1장 4절 "한계와 계승")과의 정합도 유지되며, 2장 3절 역전파로 이어지는 계보 마디가 됩니다.
  절 이동 대신 각도 분리를 택한 이유는 002를 2장으로 옮기면 1장이 1문항으로 줄어
  계보 장 배정이 얇아지기 때문입니다.
- **H2 `007`↔`009` 정답 토큰 중복 → 해소(처리).** R1에서 007의 stimulus를 바꾸면서
  `model.eval()`을 **주어진 골격**으로 옮기고, 슬롯 정답을 `with torch.no_grad():` ·
  `criterion(model(xb), yb).item()`으로 바꿨습니다. 두 문항의 슬롯 정답과 `concept_tags`가
  더 이상 겹치지 않습니다(`dl.train-eval-mode`는 009 단독).
- **H5 반말 프롬프트 문면 → 유지(리더 확정).** 근거는 §5-(5)에 기록했습니다.
- **H3(`retain_graph=True` 오답의 지위) · H4(부수 어휘) · H6(OX 배정 소재)** — 리더의 2회차 처리
  목록에 없어 손대지 않았습니다. 다만 **H4는 R2 재작성 과정에서 부분적으로 해소**되었습니다:
  008의 `GroupNorm`이 "비교 실험"으로 일반화되었고, 020의 "어텐션 마스크로 전부 가려진 행"이
  "로짓 폭발"로 대체되었습니다. **잔존분은 §8.3에 정리했습니다**(이 절의 1·2회차 서술에 있던
  "목차 밖 어휘 0건"은 과한 주장이었고 rev2 재심사에서 정정 요구를 받았습니다).
  H3·H6은 여전히 검수자 판단 대기이며 H6의 미처리 사유는 §5-(9)에 있습니다.

### 7.4 유지 확인

장 커버리지(9개 장 전부, 상한 3, 통합 장 1) · 유형 배분 8/7/5 ·
블록배치 길이 스펙트럼 3/2/2 · 정답 위치 분포(a 2 · b 3 · c 3 · d 2) ·
난이도 분포(easy 3 · medium 13 · hard 4) 전부 1회차와 동일합니다.

---

## 8. rev2 재심사(FAIL) 대응 기록 — 3회차 개정

재심사 결과: 1차 반려 5건 중 **F2·F3·F4·F5 완전 해소**, M1~M4 전건 정확, H1·H2 해소.
오답 승격 부작용 0건(오답 본문 30개 전수 대조 — 부분적으로만 참인 오답 0건, 해설↔본문 불일치 0건).
**잔여 반려 1건(007 해설) + 사실 정정 1건(015-c 해설) + 노트 기술 정정 1건**만 남았고, 3회차는 이 셋만 처리했습니다.
**선택지 본문·슬롯·stem·유형 배분·길이 지표·게이트는 리더 지시대로 손대지 않았습니다.**

### 8.1 [반려] `007` 해설 — 두 결함의 관계를 포함 관계로 정정

2회차 해설이 텐서 누적 = 단조 증가 / `no_grad()` 누락 = peak 증가로 갈라 놓고
"메모리 문제니까 `no_grad()`로 넘기면 진짜 누적은 그대로 남습니다"로 마무리했는데, 이것이 틀렸습니다.
`torch.no_grad()` 블록 안에서는 그래프가 **아예 만들어지지 않으므로** `criterion(...)`이 `grad_fn` 없는
텐서가 되고, 더해도 이어 붙을 그래프가 없어 이전 반복의 텐서가 그대로 해제됩니다.
**`no_grad()`만 넣어도 단조 증가는 완전히 사라집니다.** 1차 오류를 고치다 반대 방향으로 한 칸 넘어가,
"평가 루프에서 `no_grad()`만으로는 누수가 남는다"는 **틀린 규칙**을 심어 놓은 상태였습니다.

정확한 관계는 이렇습니다(심사서 표).

| 조치 | 단조 증가 | peak |
|---|---|---|
| 둘 다 없음(= 현재 stimulus) | 발생 | 높음 |
| `.item()`만 | 사라짐 | 여전히 높음 |
| `no_grad()`만 | **사라짐** | 낮아짐 |
| 둘 다 (= `full_solution`) | 사라짐 | 낮음 |

**3회차 처리 — 심사자 제시 방향(학습 루프 대비)을 그대로 채택했습니다.** 해설을 세 단으로 다시 썼습니다.

1. 단조 증가의 원인은 그래프 달린 텐서 누적이라는 사실(그대로 유지 — 참).
2. **두 자리는 독립이 아니라 포함 관계**임을 명시 — `no_grad()` 안에서는 그래프가 아예 만들어지지
   않으므로 그 한 줄만으로 단조 증가가 사라지고 peak도 함께 내려갑니다. 평가 루프에서 상위 조치는
   `no_grad()`이고 `.item()`은 그 안에서 `total_loss`를 GPU 텐서가 아닌 파이썬 float로 유지하는 마무리입니다.
3. **`.item()`이 독립적으로 값어치를 갖는 자리는 학습 루프**임을 새로 세웠습니다 — 학습 중에는
   기울기를 계산해야 하므로 `no_grad()`를 쓸 수 없고, 그 상태에서 `running_loss += loss`로 에폭 손실을
   쌓으면 같은 누적이 그대로 일어납니다. "평가 루프에서는 `no_grad()`가 가려 주지만 학습 루프에는
   가려 줄 것이 없다"는 대비로 원래 교육 목표(`.item()`을 왜 몸에 붙여야 하는가)를 살렸습니다.

`stem_md` · `stimulus.code` · 슬롯 · `block_split` · `distractors` · `hint_md` · `concept_tags`는
전부 그대로입니다(재심사에서 정확하다고 확인된 부분). 마지막 단의 오답 반박 문면도 유지했습니다.

**자체 검토 — 새 해설이 주장하는 명제 점검**

| 새 해설의 명제 | 사실 여부 |
|---|---|
| stimulus의 단조 증가 원인은 그래프 달린 텐서 누적이다 | 참 |
| `no_grad()` 안에서는 그래프가 아예 만들어지지 않는다 | 참 |
| `no_grad()` 한 줄만으로 단조 증가가 사라진다 | 참 |
| `no_grad()`가 peak도 함께 낮춘다 | 참 |
| 평가 루프에서 `no_grad()`가 상위 조치, `.item()`이 그 안의 마무리다 | 참(포함 관계) |
| `.item()`은 `total_loss`를 GPU 텐서가 아닌 파이썬 float로 유지한다 | 참 |
| 학습 루프에는 `no_grad()`를 쓸 수 없다 | 참(기울기 계산 필요) |
| 학습 루프의 `running_loss += loss`는 같은 누적을 일으킨다 | 참 |

**"`no_grad()`만으로는 누수가 남는다"는 취지의 문장은 새 해설에 존재하지 않습니다**(문자열 검색으로 확인).
반대로 "이 한 줄만 넣어도 … 단조 증가가 사라지고"로 명시했습니다.

### 8.2 [정정] `015-c` 오답 해설 — 셀 상태 크기 논거 완화

"셀 상태는 $0$과 $1$ 사이 비율을 곱해 가며 갱신되므로 **무한정 커지지 않습니다**"는 단정이 과했습니다.
$c_t = f_t \odot c_{t-1} + i_t \odot g_t$에서 곱해지는 것은 **남기는 부분**뿐이고 입력 항은 매 시점 **더해지므로**,
망각 게이트가 계속 열려 있으면 셀 상태는 길이에 따라 커질 수 있습니다.
심사 권고대로 "**이전 기억이 지수적으로 증폭되지는 않고, 밖으로 나갈 때 $\tanh$를 거쳐 크기가 눌린다**"로
문면을 바꿨습니다. 핵심 반박("발산이 아니라 희석")과 오답 판정은 그대로입니다.
선택지 `body_md`는 손대지 않았으므로 길이 지표에 영향이 없습니다.

### 8.3 [노트 정정] 목차 밖 어휘 — "0건" 주장 철회

2회차 §7.3의 "목차 밖 어휘가 어떤 선택지에도 남아 있지 않습니다(스캔 0건)"는 **과한 주장이었습니다.**
실제로 확인한 것은 심사에서 지목된 4개 어휘(`LoRA`·`QLoRA`·`GroupNorm`·어텐션 마스크)의 제거뿐입니다.

**잔존 부수 어휘(선택지 본문):**

| 어휘 | 위치 | 등급 |
|---|---|---|
| 기울기 클리핑 | 020-c | 부수 어휘 |
| 기울기 노름 | 010-a · 020-c | 부수 어휘 |
| 데이터 증강 | 008-b · 013-b | 부수 어휘 |

전부 1차 H4와 같은 **"정답 판별에 불필요한 부수 어휘"** 등급입니다 — 세 문항 모두
"가설을 세우고 검증 순서를 요청한다"는 형식만으로 정답을 고를 수 있고, 이 용어를 몰라도
오답이 탈락하는 이유(원인 단정·증상 가리기·관측 포기)가 문면 위에 그대로 드러납니다.
심사자가 반려가 아닌 **검수 이관**으로 처리했으므로 문항은 고치지 않았고, 노트 서술만 낮췄습니다.
미학습 용어를 선택지에 노출하는 허용 범위는 검수자 결정 사항입니다.

### 8.4 유지 확인 (3회차)

리더 확정 지표 전부 불변입니다 — 길이 지표(정답=최장 5/10, 최대 배율 1.63) ·
장 커버리지 9장(상한 3, 통합 1) · 유형 배분 8/7/5 · 블록배치 길이 스펙트럼 3/2/2 ·
정답 위치 분포(a 2 · b 3 · c 3 · d 2) · 난이도 분포(easy 3 · medium 13 · hard 4) ·
게이트 전건 통과. 3회차에서 바뀐 것은 `explanation_md` **2건**뿐이며,
선택지 `body_md`·슬롯·`stimulus`·`stem_md`는 한 글자도 건드리지 않았습니다.
