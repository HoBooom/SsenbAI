# 과목 가이드 ⑥: CV·멀티모달 (subject.v1 — 2026-07-12 확정)

> 이 과목 레슨 저작 시 필독. 공통 규격은 curriculum-authoring SKILL.md §2a·`docs/content-schema.md` 정본.

## 1. 과목 목표·독자

이미지 딥러닝의 실전 적용(증강·전이학습·평가) + 이미지-텍스트 멀티모달의 기초 감각(임베딩 정렬).

## 2. 스택 프로파일

| 항목 | 값 |
|------|-----|
| 실무 스택 | `pytorch` · `torchvision` (CLIP 계열은 `transformers` 재사용) |
| 원리 셀 | **자체 소유 없음** — 합성곱 연산 원리는 ④DL 소유·참조(멀티뷰). **중복 저작 금지** |
| 탭 병기 | 금지 |
| 실행 계층 | 전면 STATIC |

## 3. 셀 구성 표준 + 대표 셀

- 증강 파이프라인 조립: `transforms.Compose` 순서(resize → crop → flip → normalize — 순서가 곧 문제).
- 전이학습: 사전학습 로드 → freeze → head 교체 → fine-tune 루프.
- 평가: 클래스별 지표 산출, confusion matrix 해석.
- **멀티모달**: 이미지·텍스트 임베딩 추출 → 유사도 행렬 계산 → 최근접 매칭 조립(CLIP).

## 4. 출력 규격

- **`image` 타입 본격 사용**: 증강 전후 비교(before/after 각각 커밋, `.webp/.png`, 재현 소스 필수), 예측 시각화.
- 예측 라벨+confidence = table, 유사도 행렬 = table, 학습 로그 = stream(현실 범위 게이트).

## 5. 오답 블록 소재 (medium distractors)

라벨을 깨는 증강(숫자·문자 이미지의 수직 flip), test 통계로 normalize(train 통계여야), resize/crop 순서 오류, freeze 없이 전체 fine-tune(소데이터에서).

## 6. 판단 문제 포인트

- `data_eval_judgment`: 이 증강이 이 데이터에 적합한가, 클래스 불균형에서의 지표 선택.
- `ai_code_verification`: GPT 코드의 normalize 통계 오류, 증강을 val/test에도 적용하는 실수.
- `pipeline_judgment`: 데이터 적은 상황에서 전이학습 vs 스크래치 학습 선택.

## 7. Production Lens

전이학습 모델의 **ONNX/TensorRT 추론 실전 적용** — ④와 분담(④=변환 원리, ⑥=적용). 최적화 전후 비교표.

## 8. 개념 그래프 연결

합성곱·수용영역 → ④ 참조(멀티뷰). 임베딩 유사도 → 수학(내적) 참조. CLIP 임베딩 정렬 → ⑤와 상호 참조.

## 9. 검수 체크(반려 사유)

합성곱 원리 중복 저작 · 재현 소스 없는 image 출력 · 라벨 파괴 증강이 정답 블록에(치명) · 비현실 지표.

## 10. 시점

v1 이후 전공 브랜치. 진단 태그 커버리지 제약 적용(발행 전 태그 금지).
