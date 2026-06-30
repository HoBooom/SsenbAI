# 사전 검수 — cv.image-classifier-cnn (레퍼런스 레슨)

- 검수자: content-reviewer (사전 심사 — 최종 사인오프는 사람, NFR 100%)
- 일시: 2026-06-26 (Round-1) / 2026-06-26 (Round-2 재심사)
- 대상: `_workspace/content/cv/image-classifier-cnn/` (content_version 1, status: draft)
- 기준: `docs/content-schema.md` v1 + `content-pipeline/references/quality-gates.md` (§1 신규 게이트 포함)
- **최종 판정 (Round-2 후): PASS — 사람 검수 큐(NFR 100%) 승격 준비 완료.** Round-1의 블로킹 2건(A 교육 정확성, B 골든 완전성)이 모두 해소됨. 검증 상세는 §7. 최종 사인오프는 사람.
- (이력) Round-1 판정: 조건부 REWORK FIRST — 검수 큐 승격 보류. (A) 에러셀 힌트/수정 마크다운이 실제 트레이스백과 불일치, (B) Stage 3 골든 완전성 공백(easy/hard 누락). 두 건 모두 Round-2에서 해소됨.

---

## 1. Stage 2 — Validate (신규 게이트)

| 게이트 | 결과 | 근거 |
|--------|------|------|
| 3프레임워크 완전성 | **PASS** | 모든 code 셀(7개)에 numpy/pytorch/tensorflow 3종 존재. 각 프레임워크 easy/medium/hard의 source/blanks/hints/solution 비어있지 않음(hard는 TODO 스캐폴드+full solution, 에러셀은 blanks=[] 의도적). |
| 프레임워크별 classification ↔ golden_required 정합 | **PASS** | golden_required=true ⇔ SIMULATE 정확히 성립. REAL(data-load·sample-plot·define-model[numpy])·DETERMINISTIC(define-model[pt/tf]·summary) 모두 golden_required=false. SIMULATE(train·shape-bug·eval·onnx) 모두 true. `cell-define-model` numpy=REAL 오버라이드(np.random 실할당), pt/tf=DETERMINISTIC(수식)도 일관. |
| 이중 깊이 완전성 | **PASS** | 개념 4섹션(image-as-tensor / conv-operation / pooling-and-hierarchy / training-and-loss) 모두 depth.easy·depth.master 비어있지 않음. depth_parity:false 예외 없음. easy=비유/직관, master=수식 유도+citations로 차별 적정. |
| viz 샌드박스 | **PASS (경미 1건 플래그)** | index.json의 두 에셋 모두 `sandbox.iframe_attrs="allow-scripts"`(allow-same-origin 없음), CSP `default-src 'none'`. 외부 http(s)/CDN/`<script src>`/`integrity` 참조 **0건**. 토큰은 `var(--color-*)` 사용. ▢ 경미: `feature-maps.html:31`의 `color:#fff`는 토큰 없는 인라인 hex(§6 "인라인 hex 금지" 위반). `var(--token, #hex)` 형태의 폴백 hex(양 파일)는 토큰-우선 graceful-degradation 패턴이라 허용 판단(사람 확인 권장). |
| 모델 레슨 정합 | **PASS** | is_model_lesson=true. applied.json에 applied_example + architecture(nodes 8 / edges 7) 존재. nodes shape(32→16→8, 4096→256→10)가 conv/pool 출력 공식과 일치. |
| 개념↔실습 바인딩(binds_cells/media/ref_cells) | **PASS** | concept binds_cells 8개 모두 실존 셀 id로 해소(data-load·sample-plot·define-model·summary·shape-bug·train·eval·onnx). media(conv-arithmetic·feature-maps)는 viz index와 bound_section 양방향 일치. applied.pipeline.ref_cells 전부 실존. (참고: pipeline의 `augment` 스텝은 대응 셀이 없음 — 정칙화 없는 ~80% 서사와 일관하므로 결함 아님, 사람 확인용 메모.) |

**Stage 2 종합: PASS** (viz 인라인 hex 1건은 경미·비차단).

---

## 2. Stage 4 — Auto-Verify 스폿체크 (현존 골든 18개)

| 항목 | 결과 | 근거 |
|------|------|------|
| final_acc ∈ [0.78,0.85], 전부 ≤0.90 | **PASS** | train: numpy 0.803 / pytorch 0.809 / tf 0.812. eval: 0.803 등 train val_acc와 일치. CIFAR-10 소형 CNN 현실 상한 내, 90% 초과 없음. |
| loss 단조 감소 | **PASS** | 전 골든 epoch loss 단조 감소(예 numpy 1.7486→0.638, pytorch→0.641, tf→0.6243). 무작위 급등 없음. |
| eval↔train 정합 (VKS 연속성) | **PASS** | eval test_acc = 해당 프레임워크 train 최종 val_acc(numpy 0.803). shape-bug/eval/onnx의 vks_digest가 train next_digest 끝점을 이어받음(점프 없음). onnx digest는 eval(test_acc) 계승. |
| confusion matrix 정합 | **PASS** | eval(numpy) 각 행 합=1000, 대각합=8030=0.803×10000. test_accuracy와 일치. |
| 에러 골든 — 날조 지표 없음 | **PASS** | shape-bug 3종 metrics={} (정확도 등 없음), is_intentional_error=true, detected_fault 명시. |
| 파일명 규약 {cell}__{fw}__{diff}__seed42__v1.json | **PASS** | 18파일 전부 규약 일치. |
| cache_key 존재·유일 | **PASS** | 18파일 18개 고유 sha256. |
| onnx latency 타당성 | **PASS** | pytorch ONNX 2.59ms vs eager 5.2ms(2.01x), FP32 정밀도 보존. 소형 CNN CPU 현실 범위. |

**Stage 4 종합: PASS (현존 골든 한정).** 단, 아래 §4-B 완전성 공백 있음.

---

## 3. 에러셀 힌트 finding (ai-compiler-engineer 지적) — **확인됨(CONFIRMED)**

ai-compiler-engineer의 반려가 옳다. 수치로 검증:

- `cell-shape-bug` numpy: `feat`는 `(128,8,8,64)` = **524288** 원소. `reshape(128, 16*16*64=16384)`는 128×16384 = **2,097,152** 원소를 요구 → numpy는 **reshape 단계에서** `ValueError: cannot reshape array of size 524288 into shape (128,16384)`. matmul(`@ W3`)은 **실행 자체가 안 됨**.
- pytorch: `x.view(128, 16384)` 입력 524288 → `RuntimeError: shape '[128, 16384]' is invalid for input of size 524288` (역시 `.view()`에서 실패, `fc1` Linear의 matmul 도달 안 함).
- tensorflow: `Reshape((16384,))`가 build 시점에 `ValueError: total size of new array must be unchanged, input_shape=[8,8,64], output_shape=[16384]`.

즉 실패 지점은 전부 **reshape/view 총크기 불일치(524288 ≠ 128×16384)**이며, **matmul `(128x16384 and 4096x256)`은 발생하지 않는다.** 발행된 에러 골든 3종은 이 올바른 트레이스백을 담고 있어 정확하다(Stage 4 통과 타당).

문제는 **저작물의 힌트/수정 마크다운이 여전히 발생하지 않는 matmul 에러를 가리킨다**는 것:

- `notebook.json` `cell-shape-bug` numpy **easy** hint: `"에러의 (128, 16384) vs (4096, 256) 숫자를 비교..."` → (4096,256)은 실제 에러에 **등장하지 않음**. 학습자가 못 찾음. → reshape 총크기(524288 vs 요구 2,097,152, 즉 표본당 4096 vs 16384) 대조로 수정 필요.
- numpy **medium** hint: `"행렬곱 A@B는 A의 마지막 축과 B의 첫 축이 같아야 한다"` → reshape가 먼저 실패하므로 위치 오인. 수정 필요.
- pytorch **easy** hint: `"'mat1 and mat2 shapes cannot be multiplied (128x16384 and 4096x256)'"` → **실제로 안 나는 메시지**. `.view()` size-mismatch 문구로 교체 필요.
- numpy **hard** hint(`"W3는 (4096,256)... flat의 열 수와 맞춰야 한다"`)는 개념적으로 타당(허용), tf 힌트 3종은 실제 메시지와 일치(정확).

**`cell-shape-bug-fix` 마크다운 근본원인(16384 vs 4096) 판단: 개념적으로 여전히 정확함(▢ 단, 부분 수정 필요).**
- 차원 추론(2×2 풀링 2회 32→16→8 → 8·8·64=4096 vs 오기 16·16·64=16384)은 **정확하며 핵심 학습목표로 유지**.
- 그러나 `"에러 메시지의 두 숫자를 항상 대조하라: (128, 16384) vs (4096, 256)"`는 **발행된 트레이스백과 불일치**(numpy/pytorch는 524288, tf는 [8,8,64]를 보여줌). 이 지시는 학습자에게 "에러에서 (4096,256)을 찾아라"는 잘못된 독해 습관을 심을 수 있음 → **오개념 위험**. 실제 에러(총크기/원소수 불일치) 읽는 법으로 재서술 필요. "FC1이 4096을 기대"는 *수정 근거*로는 유지하되 *에러 메시지에 나타난다*고 말하지 말 것.

---

## 4. 수정 목록 (file/cell:item + 수정 방향)

### A. 저작자(curriculum-author) — 교육 정확성 (블로킹)
1. `notebook.json` cell-shape-bug / numpy.easy.hints[0]: `(128,16384) vs (4096,256)` → reshape 총크기 불일치 프레이밍으로. 예: "`size 524288`(=128×8×8×64)을 `(128,16384)`로 reshape하려다 실패 — 표본당 4096이 와야 하는데 16384를 요구."
2. `notebook.json` cell-shape-bug / numpy.medium.hints: 행렬곱 A@B 설명 제거 또는 "reshape가 matmul 이전에 먼저 실패한다"로 정정. `feat.shape` 출력 유도는 유지(좋음).
3. `notebook.json` cell-shape-bug / pytorch.easy.hints[0]: `'mat1 and mat2 ... (128x16384 and 4096x256)'` → `"shape '[128, 16384]' is invalid for input of size 524288"`(.view 단계 실패) 문구로 교체.
4. `notebook.json` cell-shape-bug-fix(markdown): "두 숫자 대조 (128,16384) vs (4096,256)" 문장을 실제 트레이스백 기준으로 재서술(numpy/pytorch=524288 총크기, tf=[8,8,64]→16384). 근본원인 8·8·64=4096 vs 16·16·64=16384 및 수정책(-1/Flatten/torch.flatten)은 그대로 유지.
5. (경미) `visualizations/feature-maps.html:31` `color:#fff` → 토큰화(예: `var(--color-on-primary, #fff)`)로 §6 "인라인 hex 금지" 정합.

### B. ai-compiler-engineer — 골든 완전성 (블로킹, Stage 3)
6. **골든 누락**: SIMULATE 셀 중 `cell-eval`·`cell-onnx`·`cell-shape-bug`는 **medium 골든만 존재(각 3프레임워크)**, **easy·hard 누락**. `cell-train`만 3×3=9 완비. cache_key 공식이 difficulty를 포함하므로(§9), 학습자가 easy/hard를 선택하면 **영구 캐시 미스**. solution이 난이도 간 동일해 출력은 같더라도 difficulty별 별도 캐시 엔트리가 필요 → **easy/hard 골든 18개 생성**(3셀 × 3fw × 2난이도), 또는 캐시 계층에 난이도-디둡 규칙을 명문화. (notes.md도 "3프레임워크 × 3난이도"를 의도로 기재 — 현 산출물이 의도 미달.)

### C. 문서 정합 (비블로킹)
7. `notes.md` "SIMULATE 셀 5개(train/shape-bug/eval/onnx)" → 실제 4개. 표기 정정.

---

## 5. 교육 품질 사전 심사 (Stage 5)

- **오개념 위험**: 핵심 1건 = §3·§4-A의 에러 메시지 독해(수정 필요). 그 외 개념 서술은 양호 — cross-entropy ∂L/∂z=p−y, 'same' 패딩 해상도 보존, 풀링 불변성/위치정보 트레이드오프, 정칙화 부재 시 80% 정체까지 정직하게 서술. 과적합 서사(tf train_acc 0.86 > val 0.812)도 데이터와 일치.
- **난이도 비계 적정성**: PASS. easy=핵심 1빈칸+상세 힌트, medium=2~3 빈칸(로직), hard=TODO 주석만+full solution. 전 셀 일관·단계적. solution은 난이도 불변(정답 일관 원칙 준수).
- **easy/master 깊이 차별**: PASS. easy 비유(숫자 격자/패턴 도장/요약 축소/틀린 만큼 고치기)와 master 유도·citations 명확 분리. viz는 easy·master 양쪽 media로 체험 유도.
- **개념↔실습 체화**: PASS. 4개념이 각각 대응 셀에서 실제 구현으로 체화(텐서 shape 출력, 출력크기 공식↔define-model, 풀링 계층↔shape-bug, 학습/손실↔train/eval/onnx). 좌우 따로 놀지 않음.
- **에러셀 교육 가치**: 의도(가장 흔한 평탄화 차원 오기 재현)는 탁월. 발행 골든의 트레이스백은 진짜 형태로 정확. 단 힌트/수정 서술이 트레이스백과 어긋나 가치가 반감 → §4-A 수정 시 모범 사례가 됨.
- **서술 자연스러움**: PASS. train 로그(epoch별 loss/val_acc, tf의 `391/391 [===] - 7s 19ms/step` 형식), confusion matrix, onnx latency 비교표 모두 실제 학습 로그처럼 읽힘.

---

## 6. 검수 큐 요약 (review_tasks.notes 첨부용)

> **(Round-2 최종)** 레퍼런스 레슨. Stage 2 신규 게이트 4종 + 개념/applied 바인딩 PASS. 골든 36개(4 SIMULATE 셀 × 3프레임워크 × 3난이도) Stage 4 정합성 PASS(acc 0.80~0.81 현실범위, loss 단조, VKS 연속, CM 정합, 에러골든 무날조, cache_key 36/36 고유). Round-1 블로킹 2건 모두 해소: (A) shape-bug 힌트(numpy easy/medium·pytorch easy)와 fix 마크다운이 실제 트레이스백(reshape/view 총크기 524288≠128×16384)과 일치하도록 수정 완료, 4096-vs-16384 교육 포인트 유지; (B) eval/onnx/shape-bug의 easy/hard 골든 18개 생성 완료(난이도 칸 content 동일·difficulty/cache_key만 상이 — 캐시 미스 해소). 경미 2건도 처리(feature-maps.html `var(--canvas,#fff)` 토큰화, notes.md "4개"). 스키마 §4.1에 난이도-불변 골든/풀매트릭스 규칙 명문화. **사람 검수 큐 승격 준비 완료(NFR 100% 사인오프는 사람).**

---

## 7. Round-2 재심사 — 블로킹 항목 검증

| 블로킹 | 수정 내용 | 검증 | 결과 |
|--------|----------|------|------|
| **A. 에러셀 힌트/마크다운 정합** | numpy easy hint → `cannot reshape array of size 524288 into shape (128,16384)`; numpy medium → reshape 불일치(8×8 명시); pytorch easy → `shape '[128, 16384]' is invalid for input of size 524288`; tf 유지; fix 마크다운 → "reshape/view 단계에서 먼저, 524288 vs 128×16384 대조"로 재서술(4096 vs 16384 교육 유지) | 힌트 문구가 발행 골든 evalue와 **문자열 일치** 확인(numpy/pytorch). matmul `(128x16384 and 4096x256)` 오인 표현 제거 확인. fix 마크다운이 "에러에서 (4096,256) 찾기" 오개념 지시를 제거하고 reshape 총크기 독해로 교정됨 확인. | **CLEARED** |
| **B. 골든 완전성(난이도 축)** | eval/onnx/shape-bug easy+hard 18개 생성 → 총 36개 | `골든/`=36파일. cell-train/eval/onnx/shape-bug 각각 easy 3·medium 3·hard 3. cache_key 36/36 고유. 난이도 칸 byte-동일 검증: shape-bug pytorch evalue 3난이도 동일·metrics={}, eval numpy final_acc=0.803 3난이도 동일, cache_key만 상이 → 영구 캐시 미스 해소. 스키마 §4.1(line 182)에 난이도-불변/풀매트릭스 규칙 문서화 확인. | **CLEARED** |
| 경미: viz hex | feature-maps.html:31 → `color: var(--canvas, #fff)` | 토큰-우선 폴백 패턴으로 §6 정합. | CLEARED |
| 경미: notes 카운트 | "SIMULATE 셀 4개" | 확인. | CLEARED |

**Round-2 결론: 두 블로킹 모두 해소. 회귀(regression) 없음 — Round-1 PASS 항목(Stage 2 게이트·Stage 4 현존 골든·개념↔실습 바인딩) 영향 없음.** 신규 18골든은 medium과 동일 content이므로 Stage 4 단언(loss 단조·acc 범위·VKS 연속·에러 무날조)을 medium과 동일하게 통과. **사람 검수 큐(NFR 100%) 승격 준비 완료.**
