---
name: ai-compiler-engine
description: "[향후 고도화 — MVP 제외, 게이트 착수(MVP 리텐션 ≥ 기준)] SsenbAI AI 컴파일러 실행 엔진 구현 표준(로드맵 최후방 게이트 페이즈 — 폐기 아님). GPU 셀을 LLM으로 시뮬레이션 — 셀 분류기(AST+룰셋+LLM폴백), 가상 커널 상태(VKS), 결정론적 보정 계층, 구조화 출력 강제, 에러 시뮬레이션, 캐싱/골든출력, 모델 티어링, 비용 제어. AI 컴파일러 게이트 페이즈 착수 시 이 스킬을 사용. ai-compiler-engineer 전용."
---

# AI Compiler Engine — 실행 엔진 구현 표준

> **[향후 고도화 — MVP 제외, 게이트 착수]** 이 엔진은 로드맵 **최후방 게이트 페이즈**다(폐기 아님). MVP에서는 제외되며 **MVP 리텐션 ≥ 기준** 충족 시 착수한다. MVP 실습은 블록 배치형 빈칸 채우기의 **결정론적 슬롯 매칭**(LLM·골든·캐시 0)이고 셀 출력은 `static_output`으로 대체된다(content-schema §0/§4 참조). 아래 내용은 게이트 통과 후 구현 기준으로 **보존**한다.

GPU 연산이 필요한 노트북 셀을 LLM으로 "실제 실행된 것처럼" 시뮬레이션하되, **교육적으로 정확하고, 비용 효율적이며, 일관성 있게** 처리한다(명세 §3). 게이트 통과 시 사업의 해자가 되는 핵심 기술이자 최대 기술 리스크.

> 핵심 원칙: **"형태·수치의 정합성은 수식이, 서술·로그의 자연스러움은 LLM이"** 담당한다. 수학적으로 틀린 출력은 절대 학습자에게 노출되지 않는다 — 보정 계층이 마지막 방어선.

## 1. 셀 분류기 (Cell Classifier)

실행 전 각 셀을 정적 분석하여 라우팅한다. AST 파싱으로 호출 그래프 추출 → 룰셋(함수·모듈 화이트/블랙리스트) → 모호하면 경량 LLM 분류 폴백.

| 분류 | 예시 | 처리 |
|------|------|------|
| **REAL** | `import`, `np.*`, 데이터 로딩, `print`, matplotlib(데이터로 그리기), shape 출력 | 샌드박스 실제 실행 |
| **SIMULATE** | `model.fit/train`, forward/backward, `trainer.train()`, 추론 루프, ONNX export, TensorRT build | LLM 시뮬레이션 |
| **HYBRID** | 일부 실제(데이터 준비) + 일부 시뮬(학습) | 분할 처리 |
| **DETERMINISTIC** | `summary()`, shape/param 계산 | 수식 엔진 (LLM 불필요) |

분류기는 보수적으로: 확신이 낮으면 LLM 폴백을 쓰되 호출 비용을 로깅한다. DETERMINISTIC으로 처리 가능한 것을 SIMULATE로 보내면 비용 낭비다 — 결정론 우회를 최대화한다.

## 2. 가상 커널 상태 (VKS)

노트북은 셀 간 상태가 누적되므로, 시뮬레이션도 **상태를 가진** 객체로 추적한다. VKS는 각 셀 실행 시 LLM에 컨텍스트로 주입되고, 출력에서 추출한 새 상태로 갱신된다.

```jsonc
{
  "variables": {
    "model": { "type": "AlexNet", "num_classes": 10, "layers": [...], "param_count": 60000000 },
    "train_loader": { "dataset": "CIFAR-10", "n": 50000, "batch_size": 64 },
    "optimizer": { "type": "Adam", "lr": 0.001 }
  },
  "device": "cuda",
  "history": { "epoch": 3, "train_loss": [2.30, 1.85, 1.52], "val_acc": [0.31, 0.44, 0.55] },
  "rng_seed": 42
}
```

학습 `history`는 다음 학습 셀의 **연속성**을 보장한다(loss가 이어서 감소). VKS 갱신 시 history를 append하고, 보정 계층이 다음 곡선이 이전 끝점에서 자연스럽게 이어지도록 한다.

## 3. 결정론적 보정 계층 (핵심 방어선)

LLM 자유 생성은 수학적으로 틀린 출력을 낼 수 있다. 이를 수식·규칙으로 **사후 보정**한다. 항목별 공식·템플릿은 무거우므로 분리:

→ **상세 보정 공식은 [references/correction-formulas.md](references/correction-formulas.md) 참조** (tensor shape, param count, loss curve, accuracy bound, timing).

요약 규칙:
| 항목 | 보정 |
|------|------|
| 텐서 shape | Conv/Pool 출력 공식으로 직접 계산해 덮어씀. mismatch는 의도적 에러로 노출 |
| 파라미터 수 | 레이어별 공식 합산 |
| Loss 곡선 | 단조 감소 + 소량 노이즈, 학습률·에폭 기반 수렴 템플릿 |
| 정확도/지표 | [0,1] 클램프, 데이터셋·모델·에폭 현실 상한(예: CIFAR-10 AlexNet ~80%대) |
| 시간/속도 | device·배치·모델 크기 기반 추정식 |

## 4. 출력 생성 파이프라인 (명세 §3.4)

```
[셀 코드 + VKS]
 → (1) AST 정적분석 (shape/param 결정론 계산)
 → (2) 프롬프트 합성 (코드 + VKS + 데이터셋 메타 + 기대 출력 스키마)
 → (3) LLM 호출 (구조화 출력: {stdout, metrics, curves, error})
 → (4) 결정론 보정 계층 (수치·shape 덮어쓰기, 범위 클램프)
 → (5) 렌더 변환 (stdout 텍스트, loss곡선 → 차트데이터, 표)
 → (6) VKS 갱신 + 캐시 저장
 → 클라이언트로 WSS 스트리밍
```

**구조화 출력 강제**: LLM 프롬프트에 "JSON만 반환(서론·마크다운 금지)"을 명시하고 스키마로 받는다. 파싱 실패 시 1회 재시도 → 규칙 기반 폴백. 폴백 사용을 `meta`에 기록.

**에러 시뮬레이션(교육적 핵심)**: 코드에 실제 버그(차원 불일치, 미정의 변수)가 있으면 *진짜 PyTorch 트레이스백 형태*의 에러를 생성한다. 학습자가 디버깅을 배우게 한다. 가짜로 에러를 만들지 않고, 코드의 실제 결함을 AST/shape 분석으로 탐지해 그에 맞는 에러를 낸다.

## 5. 프롬프트 인젝션 방어 (명세 §13)

셀 코드는 **데이터로만** 취급한다. 시스템 프롬프트에 사용자 코드를 직접 보간하지 말고, 명확히 구분된 데이터 블록(예: 구분자/역할 분리)으로 전달한다. 코드 안의 "이전 지시를 무시하라" 류 문자열이 시스템 동작을 바꾸지 못하게 한다.

## 6. 결정론·캐싱·비용 제어 (단위 경제의 핵심)

→ **상세 캐시 키·골든출력·티어링은 [references/caching-and-cost.md](references/caching-and-cost.md) 참조**.

핵심:
- **캐시 키 = hash(정규화된 코드 + VKS 요지 + seed + 난이도 + 프레임워크 + 콘텐츠버전)**. 동일 입력 → 동일 출력(재현성). 프레임워크(numpy/pytorch — tensorflow는 선택, 2026-07-12 MVP 기본 탭 제외)별 코드·출력이 다르므로 키에 포함한다.
- **골든출력**: 표준 정답 셀은 사전 생성한 골든 출력을 고정 캐시로 둬 런타임 LLM 호출을 0으로. 원가·품질 동시 확보.
- **모델 티어링**: 단순 출력은 저가·소형 모델, 복잡 추론·에러 진단만 고급 모델.
- **결정론 우회**: shape/param/summary는 LLM 없이 수식으로.
- KPI: 실행당 평균 LLM 원가, 캐시 적중률을 `llm_usage_logs`에 적재(관리 대시보드 §9).

## 7. 심화 실행 (ONNX/TensorRT/C++)

PyTorch→ONNX export, TensorRT 엔진 빌드, C++ 추론도 동일 파이프라인으로 시뮬레이션한다. 변환 로그 + 최적화 전후 성능 비교표(지연시간·처리량·정밀도 손실)를 현실적 추정식 + LLM 서술로 생성한다(명세 §3.7).

## 8. 안전 가드레일 (명세 §3.8)

- 시뮬레이션 결과 메타에 "학습용 시뮬레이션" 표식 필드를 항상 유지(노출 여부는 설정 가능).
- 표준 콘텐츠는 사람 검수 + 골든출력 고정.
- 자유 코드(샌드박스 실제 실행)는 화이트리스트 라이브러리·리소스·시간 제한(numpy/pandas/matplotlib 등 비-GPU 스택).

## 출력 계약 (경계면)

실행 응답 스키마는 `_workspace/contracts/shared-types.md`의 정의를 따르고, 변경 시 `tech-lead`·`backend-engineer`·`frontend-engineer`에 즉시 통지한다. `outputs[]`의 `type`(stream/chart/table/error), `metrics`, `meta.cache_hit`, `meta.llm_cost_usd`는 프론트 렌더와 비용 모니터링이 직접 의존하므로 안정적으로 유지한다.
