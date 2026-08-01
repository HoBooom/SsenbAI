# 5장 확률과 통계 개선 저자 보고 — round 1

## 판정 대상 개선

- §2: 반복 예측 분산을 `모델이 모른다`는 완전한 척도로 해석하던 문장을 제거했습니다. 앙상블·dropout 방식 안의 **모델 간 변동 신호**이며, 작은 분산도 정답·안전·보정을 보증하지 않는다고 경계를 명시했습니다.
- §3: `99% 정확`의 모호함을 민감도·특이도·거짓양성률·전체 정확도로 분해했습니다. 유병률 1%, 민감도 99%, 특이도 95%인 1만 명 자연빈도 예시에서 양성 594명 중 실제 환자 99명, 사후확률 약 16.7%를 계산했습니다. 기존 이메일 Bayes fixture `1000/400/600/300/60/83.3%`는 보존했습니다.
- §6: 범주형 분포에 라벨 번호의 수치형 분산을 적용하는 설명을 제거하고, 순서에 무관한 엔트로피와 확률 보정을 구분했습니다. 뾰족한 softmax가 신뢰도 보증이 아니며 calibration·base rate·오류 비용을 함께 확인해야 한다고 명시했습니다. 파이프라인은 모든 AI가 아니라 **범주형 확률 모델의 대표 경로**로 한정했습니다.

PASS §1·§4·§5 staging 본문은 수정하지 않았습니다. SHA-256은 각각 `8109e096...35d85`, `4e6f25c2...ec73`, `f51a7d6...d9ac5`입니다.

## 시각자료

- 노출 13개 전부 자체완결 HTML로 전환했습니다.
- 경로 C 9종: `pmf-pdf-states`, `mean-spread-overlay-states`, `variance-squared-deviations`, `mle-map-peak-states`, `log-likelihood-transform-states`, `sampling-convergence-states`, `temperature-topk-topp-states`, `softmax-steps-states`, `cross-entropy-training-states`.
- 경로 A 4종: `random-variable-mapping-states`, `bayes-natural-frequency-states`, `bayes-four-boxes`, `ai-probability-pipeline`.
- 기존 상태 수를 유지하고 슬라이더는 사용하지 않았습니다. 기존 WebP/frames는 삭제하지 않았으며 13개 원본 source를 각각 `.v2-frames.py.bak`로 보존했습니다.
- sampling은 seed 7의 중첩 표본, temperature는 고정 logits `[3,2.4,2,1.2,.8,.4,.1,-.3]`, MLE/MAP은 `0.700/0.667`, softmax와 cross-entropy는 기존 fixture를 유지했습니다.

## index·검증

- index 15개와 순서·고유 id를 유지했습니다. 본문 노출 13개만 `interactive`로 바뀌었고, 미노출 레거시 2개는 `frames`로 남았습니다.
- `mathcheck.py`: HTML **13/13 통과, exit 0**.
- 13개 전체를 연속 2회 생성한 SHA-256 목록 diff가 없었습니다.
- 6개 staging JSON 파싱, index JSON 파싱, 15개 id 유일성, `git diff --check`를 통과했습니다.

## 독립 검증 초점

1. §2에서 예측 분산의 측정 범위가 불확실성 전체로 다시 과장되지 않는지 확인해 주십시오.
2. §3의 의료 자연빈도에서 조건 방향과 99/495/594/16.7% 계산이 학습자에게 명확한지 확인해 주십시오.
3. §6에서 엔트로피·calibration·모델 간 변동이 서로 다른 판단 도구로 분리되는지 확인해 주십시오.
4. `ai-probability-pipeline`이 대표 경로라는 범위와 세 갈래의 서로 다른 목적을 충분히 드러내는지 확인해 주십시오.
