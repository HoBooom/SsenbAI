# 저작 노트 — cv.image-classifier-cnn (검수자용)

레퍼런스 레슨. [MVP] **블록 배치형 빈칸 채우기**(Parsons)로 재저작됨. 한 레슨에서 이중 깊이 개념 · 3프레임워크(numpy/pytorch/tensorflow) × 3난이도(easy/medium/hard) 블록 셀 · 의도적 에러 · 구조화 아키텍처 · 샌드박스 viz를 시연한다. AI 컴파일러(classification·골든·VKS)는 [향후 고도화]로 이동했고 MVP는 사용하지 않는다.

## 블록 배치형 설계 (셀 variant 필드)
- 모든 코드 셀의 모든 variant는 **항상** `full_solution`(기존 `solution` 재사용) + `slots`(빈칸 id+정답 토큰) + `block_split.blocks`(배치 가능한 정답 블록) + `static_output` + `reveal_on_complete`를 갖는다. `distractors`(오답 블록)는 **medium에만** 존재한다.
- 검증 = 결정론적 슬롯 매칭(실행·LLM 불필요). 출력 = `static_output`(LLM 0).
- 졸업 가능(graduation-ready): `full_solution`+`slots`+`block_split`이 항상 있어, 향후 AI 컴파일러 연동 시 추가 제작 없이 '블록 배치 → 빈칸 타이핑 → 셀 전체 작성'으로 무비용 확장된다.

## 2축 난이도 + 순차 졸업
- (a) 재구성량=빈칸 수, (b) 변별=오답 블록 유무. 시스템이 easy→medium→hard로 순차 졸업시킨다(유저 토글 아님).
- **easy**: 일부 슬롯만 빈칸 / 오답 없음(정답 블록만) / 각 빈칸 주석 힌트 / `reveal_on_complete=false`(기대 출력 항상 표시).
- **medium**: 빈칸 증가 / 오답 포함(정답 N + 오답 N = 2N) / 힌트 1개로 축소 / `reveal_on_complete=true`.
- **hard**: 셀 전체가 단일 슬롯(`full_solution` 전체) + `block_split.blocks`로 전체 재구성 / 오답 없음 / 힌트 없음 / `reveal_on_complete=true`.
- **주의(오해 방지):** easy·hard에 오답 블록이 없는 것은 누락이 아니라 의도된 설계다. 변별 축(b)은 medium에서만 작동하고, hard의 난이도는 재구성량 축(a)에서 온다.
- 3프레임워크는 코스메틱이 아닌 진짜 다른 구현(numpy 수동 로더·SGD / pytorch torchvision·nn.Module·Adam / tf tf.data·keras). numpy 학습/추론 셀은 선행 레슨 `cv.cnn-fundamentals`의 `cnn_ops` 헬퍼 import 전제 — 점증성 유지.

## static_output 출처
- **SIMULATE였던 4개 셀(cell-train / cell-shape-bug / cell-eval / cell-onnx)**: `static_output`을 기존 `golden/` 파일의 기대 출력에서 그대로 이전했다(생성 스크립트가 `{cell}__{fw}__easy__seed42__v1.json`의 stream stdout / error traceback을 추출). 골든 content가 난이도 불변이므로 한 셀×프레임워크의 3난이도 static_output은 동일하다.
  - train: epoch별 loss 곡선 stdout. eval: test accuracy + 혼동행렬 stdout. onnx: ONNX 변환/지연(ms) stdout.
  - **cell-shape-bug**: 기존 골든의 reshape/view/Reshape 트레이스백을 static_output에 정적 에러로 넣었다(numpy ValueError / torch RuntimeError / tf ValueError, 모두 실제 원소 수 524288 대조).
- **REAL/DETERMINISTIC였던 4개 셀(cell-data-load / cell-sample-plot / cell-define-model / cell-summary)**: 골든이 없어 코드의 print/구조에서 기대 출력을 저작했다 — shape/dtype/min·max, 모델 repr, 층별·총 파라미터(1,070,794 = numpy 무편향 합산과 pytorch/tf 편향 포함 합산 모두 일치), keras/torchinfo summary 표. cell-sample-plot은 matplotlib 그림이라 정적 figure 설명 문자열로 대체.

## 의도적 에러 셀의 교육 가치 (`cell-shape-bug`)
- 가장 흔한 입문 버그: 풀링 2회(32→16→8) 후 평탄화 차원을 8·8·64=4096 대신 16·16·64=16384로 적는 실수.
- 블록 배치 적용: **버그를 재현하는 것이 학습 목표**이므로 정답 슬롯=잘못된 차원 블록(numpy `16 * 16 * 64`, torch `64 * 16 * 16`, tf `16 * 16 * 64`)이다. medium 오답 블록은 *올바른* 차원(`8 * 8 * 64` 등) — 이걸 가려내며 "둘 중 어느 게 버그를 만드는가"를 사고하게 한다. 배치 완료 시 `static_output`의 트레이스백이 공개된다.
- 원인·수정은 바로 다음 마크다운 셀 `cell-shape-bug-fix`에서 다룬다(에러 메시지의 524288 대조 + Flatten/-1/torch.flatten 권장). 에러를 방치하지 않는다.

## 깊이(easy/master) 의도 (개념 — 별개 축)
- easy: 비유·직관(숫자 격자, 패턴 도장, 요약/축소, 틀린 만큼 고치기), 수식 최소, viz 바인딩으로 체험 유도.
- master: 실제 유도(출력크기 공식, 파라미터 공유 #params, cross-entropy ∂L/∂z=p−y, max-pool 불변성)와 citations. 4섹션 모두 양 깊이 비어있지 않음(depth_parity 예외 없음). 이 개념 깊이 토글은 실습 난이도(블록 배치 2축)와 **별개 축**이다.

## 기대값/현실성
- `applied.expected_outcome.test_accuracy = [0.78, 0.85]` — 정칙화 약한 소형 CNN의 CIFAR-10 현실 범위. static_output의 test accuracy(numpy 0.803 / pytorch 0.809 / tf 0.812)가 이 범위 안.

## golden/ 보존 사유
- `golden/`(36 파일)은 **[향후 고도화 — AI 컴파일러]용으로 보존**한다. **MVP는 사용하지 않으며**(검증=결정론 슬롯 매칭, 출력=static_output), 이번 재저작에서 static_output 이전의 출처로만 활용했다. 삭제하지 않음 — AI 컴파일러 게이트 착수 시 캐시 축(framework×difficulty×seed)으로 재활성화 예정.
- `architecture.svg_cache`(architecture.svg)는 선택 사전렌더로 아직 미생성.

## implementations[] 이관 (2026-07-19)
계약: `_workspace/contracts/notebook-implementations-migration.md` §4. `frameworks{numpy,pytorch,tensorflow}` 3키 맵을 `implementations[]` 배열로 기계 변환했다. **`variants` 페이로드는 한 글자도 바뀌지 않았다**(코드 셀 8개 × 스택 3 × 난이도 3 = 72 변형 전건 바이트 동일 확인).

- `implementations[0] = {stack:"numpy", role:"scratch"}` — 이 셀들의 numpy 구현은 실제로 수동 forward/backward·SGD 원리 재현이므로 §4.0 이관 규칙("numpy면 scratch")과 내용이 일치한다.
- `implementations[1] = {stack:"pytorch", role:"practice"}` — 실무 기본 구현.
- `archived_implementations[0] = {stack:"tensorflow", role:"practice"}` — **보존·미렌더**. 파일에서 삭제하면 §4.0의 보존 요구가 깨지고, `implementations[]`에 남기면 3-way 탭이 렌더되어 "TF는 MVP 기본 탭 제외"를 위반한다. 별도 배열이 두 요구를 동시에 만족하는 유일한 배치다. 렌더러·검증 프록시는 이 배열을 읽지 않는다(`stack:"tensorflow"`로 validate 요청 시 404).

### 탭 병기 사유
남는 2구현(numpy scratch ↔ pytorch practice)은 §4.0이 탭 병기 예시로 직접 든 조합(원리↔실무 1:1 대응)이며, 셀 단위로 동일 학습 목표를 두 관점에서 다룬다. 구현 개수가 2이므로 렌더러가 자동으로 탭을 노출한다(모드 플래그 없음).

### 콘텐츠 부채 — 순차 배치 재저작 검토
§4.0은 원리(scratch)/실무(practice)를 **별도 셀로 순차 배치**하는 것을 기본으로 삼는다. 이 레슨은 탭 병기로 유지했으나, 장기적으로 "numpy 원리 셀 → pytorch 실무 셀" 순차 구조로 재저작할지 검토가 필요하다. **이관 범위 밖이며 차단 요소가 아니다.**
