# 5장 확률과 통계 — 공식 경계 저자 개선 R1

## 저자 판정: 검증 요청 가능

기준선에서 FAIL로 지목된 네 절의 공식 언어만 수정했습니다. 확률변수와 실현값의 경계, 가우시안 prior와 L2 벌점의 연결 범위, NLL의 기호 읽기를 접기 밖의 주 흐름에서 완결했습니다. 독립 검증자의 PASS 전이므로 이 판정은 최종 승인 주장이 아닙니다.

## 기준선 지적 해소

| 절 | 기준선 결함 | R1 반영 |
|---|---|---|
| 5.1 | `$X$`를 본문에서는 함수, 정규분포 공식 카드에서는 뽑힌 값으로 설명 | 공식 카드의 `$X$`를 “무작위 결과를 숫자로 읽는 함수”로 통일하고, 실제 관측값은 소문자 `$x$`라고 명시 |
| 5.4 | `$\lambda\lVert w\rVert^2$`의 기호가 무정의이고 일반 weight decay까지 MAP으로 묶음 | `$\mathcal L_{\mathrm{MAP}}(w)=\mathcal L_{\mathrm{data}}(w)+\lambda\lVert w\rVert_2^2$` 공식 카드를 추가해 다섯 기호를 정의하고, 손실의 L2 항·기본 SGD의 같은 모양·AdamW의 decoupled weight decay를 구분 |
| 5.5 | `$X\sim p(x)$` 카드가 확률변수와 뽑힌 값을 다시 혼합 | 대문자 `$X$`는 확률변수, 소문자 `$x$`는 한 번의 실현값, `$x_1,x_2,\dots$`는 표본이라는 경계를 공식 카드와 바로 다음 설명에서 일치시킴 |
| 5.6 | NLL 공식의 `$\theta$`, `$i$`, `$\log$` 역할이 빠짐 | 세 기호를 `vars`에 추가하고, 데이터 순회·학습 파라미터·로그의 계산/벌점 역할을 공식 직후 산문에서 한 번에 읽게 함 |

5.6의 정규화 문장도 5.4와 같은 적용 범위로 좁혔습니다. 데이터 손실은 likelihood, 손실에 직접 넣은 L2 항은 특정 가우시안 prior, decoupled weight decay는 별도 optimizer 규칙이라고 구분했습니다.

## 실제 변경 범위

- `01-random-variables-and-distributions.json`: 정규분포 formula의 `plain`, `vars[X]`만 수정했습니다.
- `04-mle-and-map.json`: 도입의 적용 범위를 좁히고, 딥러닝 연결부에 L2-MAP 공식 카드 1개와 범위 설명을 추가했습니다. 같은 결론이 흐려지지 않도록 한 줄 정리·흔한 오해·마무리도 같은 경계로 맞췄습니다.
- `05-sampling.json`: `$X\sim p(x)$` formula의 `plain`, `vars`와 바로 다음 설명만 수정했습니다.
- `06-ai-link-probability-everywhere.json`: NLL formula의 `vars`와 바로 다음 설명만 수정했습니다.
- staging의 실제 파일명은 브리프의 축약명과 달리 `04-mle-and-map.json`, `06-ai-link-probability-everywhere.json`이며, 해당 절 ID에 맞는 이 두 파일을 수정했습니다.
- canonical `concept.json`, 나머지 두 절, notebook, 시각자료 HTML/source/index는 수정하지 않았습니다.

## 보호 항목과 회귀 확인

- 수정 네 절의 `id`·`title`·`binds_cells`: canonical 기준 4/4 동일
- code 블록: canonical 기준 4/4 절의 배열 전체가 정확히 동일하며 `static_output`과 주석도 변경 없음
- visual 블록: canonical 기준 4/4 절의 배열 전체가 정확히 동일
- 5장 전체 노출 visual 참조: 13개 / unique 13개 유지
- formula 수: 10개 → 11개. 증가 1개는 5.4의 L2-MAP 기호 경계를 밖에서 닫기 위한 대표 공식입니다.
- collapse: 0개 유지. 이번에 고친 세 판단은 모두 핵심이므로 접기에 넣지 않았습니다.
- 동전 `7/10`, MLE `0.700`, MAP `0.667`, seed 7, top-p `0.930`, softmax·CE 등 기존 fixture는 손대지 않았습니다.

## 자동·구조 검증

- 수정 staging JSON parse: 4/4 PASS
- canonical을 메모리에서 수정 staging 4개로 치환한 `validate_concept`: 위반 0건
- section identity 필드 비교: PASS
- code 블록 exact 비교: PASS
- visual 블록 exact 비교: PASS
- formula의 새 기호 설명 수동 대조:
  - 5.4: `$\mathcal L_{\mathrm{MAP}}(w)$`, `$\mathcal L_{\mathrm{data}}(w)$`, `$w$`, `$\lVert w\rVert_2^2$`, `$\lambda$` 정의 확인
  - 5.6: `$\theta$`, `$i$`, `$p_\theta(y_i\mid x_i)$`, `$\log$`, `$\mathcal L(\theta)$` 정의 확인

## 분량 재측정

추정식은 `주 흐름 문자수 / 600 + visual × 1.0 + code × 2.5`이며 collapse 문자는 별도입니다.

| 절 | 주 흐름 문자수 | visual | code | 추정 시간 |
|---|---:|---:|---:|---:|
| 5.1 | 5,434 | 2 | 1 | 13.56분 |
| 5.2 | 5,109 | 2 | 1 | 13.02분 |
| 5.3 | 5,318 | 2 | 1 | 13.36분 |
| 5.4 | 6,605 | 2 | 1 | 15.51분 |
| 5.5 | 5,208 | 2 | 1 | 13.18분 |
| 5.6 | 6,231 | 3 | 1 | 15.88분 |
| **장 평균** | — | — | — | **14.08분** |

5.4와 종합 절 5.6은 개별 상단을 조금 넘지만, 새로 추가한 내용은 기준선의 중대 결함인 적용 범위와 기호 정의입니다. 이를 접거나 삭제하면 첫 통독 경로가 다시 앞 절 기억에 의존합니다. 장 평균은 목표 범위 안입니다.

## 남은 관찰

- `$X\sim p(x)$`는 입문서에서 널리 쓰는 축약 표기라 보존했습니다. 엄밀히는 “`$X$`가 유도하는 분포를 `$p$`로 나타낸다”는 뜻이며, R1은 이 역할을 `plain`과 인접 산문에서 명시했습니다.
- 이번 라운드는 모든 시각자료를 보호하는 범위였으므로 기존 13개 자산의 렌더를 새 증거로 재검증하지 않았습니다. visual 블록과 참조가 canonical과 정확히 같다는 회귀 확인만 수행했습니다.
- 저자 자가검사에서 남은 차단 결함은 없습니다. 독립 검증자는 특히 5.4·5.6의 L2/decoupled weight decay 경계가 과도한 일반화를 실제로 막는지, 5.1→5.5의 `$X$`/`$x$` 용어가 첫 통독에서 일관적인지 확인해 주세요.
