# 과목 가이드 ④: 딥러닝 (subject.v1 — 2026-07-12 확정)

> 이 과목 레슨 저작 시 필독. 공통 규격은 curriculum-authoring SKILL.md §2a·`docs/content-schema.md` 정본.

## 1. 과목 목표·독자

신경망의 원리(역전파·최적화)와 PyTorch 실무 능력을 하나로 — "수식이 프레임워크로 추상화되는 과정"을 이해하는 엔지니어.

## 2. 스택 프로파일

| 항목 | 값 |
|------|-----|
| 실무 스택 | `pytorch` |
| 원리 셀(소유) | **역전파·학습 루프·활성화/손실(④ 소유, numpy)** + **어텐션(④ 소유 — ⑤LLM이 참조)** |
| 탭 병기 | **허용 본진** — 핵심 개념 챕터(학습 루프·역전파·어텐션)에서 numpy 구현 ↔ pytorch 구현(셀 단위 1:1: 같은 "한 스텝 학습" 셀의 두 표현). 응용 챕터(CNN·전이학습)는 pytorch 단일 순차 |
| 실행 계층 | 전면 STATIC |

## 3. 셀 구성 표준 + 대표 셀

- 탭 셀(핵심 챕터): 학습 루프 — numpy 탭(`grad 계산 → w -= lr*grad` 조립) / pytorch 탭(`optimizer.zero_grad() → loss.backward() → optimizer.step()` 순서 조립). 각 탭은 독립 블록 문제로 성립해야 함.
- 단일 셀(응용): CNN 아키텍처 조립(Conv→Pool→FC 순서 + shape 정합), 전이학습(freeze → head 교체 → fine-tune), DataLoader 구성.
- 변형 정책: pytorch 구현 3변형 / numpy(원리) 구현 easy·medium 2변형 허용.

## 4. 출력 규격

학습 로그(stream — loss 단조 감소 경향, 현실 범위 게이트: CIFAR-10 계열 ~80%대 상한 등 기존 correction-formulas 정합), loss 곡선 = chart, shape 출력 = stream. 수치는 실측 재현 규칙(시드 고정).

## 5. 오답 블록 소재 (medium distractors)

`zero_grad()` 누락/위치 오류, `model.eval()`·`torch.no_grad()` 누락, 잘못된 dim의 softmax(콘텐츠 그래프 기존 예시), 옵티마이저에 등록 안 된 파라미터, backward 전에 step.

## 6. 판단 문제 포인트

- `code_reading`: 레이어 통과 shape 추적, forward 결과 예측.
- `data_eval_judgment`: loss 곡선 해석(overfitting/발산/학습률 과대), train/val 곡선 격차 진단.
- `ai_code_verification`: GPT 코드의 train/eval 모드 누락, 손실-활성화 불일치(BCE에 softmax 등).

## 7. Production Lens

**CNN 전이학습 + ONNX 변환 원리 + TensorRT/C++ 추론**(전략 명시) — 최적화 전후 지연시간·처리량 비교표(table). ④는 "변환의 원리", ⑥CV는 "실전 적용"으로 분담. `cpp`는 PL 전용 스택.

## 8. 개념 그래프 연결

역전파 → 수학(미분·연쇄법칙) 참조. **어텐션 원리는 이 과목이 소유** — ⑤LLM·⑥CV(ViT)는 참조(멀티뷰 1차 대상). 합성곱 → ⑥이 참조.

## 9. 검수 체크(반려 사유)

탭 두 구현의 학습 목표 불일치 · numpy 탭이 형식적 복붙(실제로 다른 코드여야) · 비현실 지표 · dim/shape가 안 맞는 full_solution(치명) · 응용 챕터의 불필요한 탭.

## 10. 시점

**MVP Beta(2026.08) 범위** — MVP 15개 중 ⑭(PyTorch 학습 루프)·⑮(CNN과 ResNet). 어텐션 챕터는 v1(LLM 코어 전제).
