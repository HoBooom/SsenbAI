# 저작 노트 — math.probability-statistics (개념 전용 레슨, 신규)

- **개념 전용 레슨**(content-schema §3): notebook.json·binds_cells 미사용. 섹션 6개는 curriculum.json의 sub_topics를 그대로 승격(id 케밥, title 동일).
- **신규 저작**: 레거시 body_md 없이 처음부터 `body.flow` [시각→설명] 표준으로 저작(math-track.md).

## 6/6 섹션 완료 (2026-07-07)

- **§1 random-variables-and-distributions(7블록)**: 주사위 비유로 확률변수·분포 도입, PMF/PDF 구분. $X\sim\mathcal{N}(\mu,\sigma^2)$ ↔ `rng.normal(mu, sigma, size=N)`(분산 vs 표준편차 함정 명시). **frames `distribution-shapes-states`**(3상태: uniform/normal/bernoulli).
- **§2 expectation-and-variance(8블록)**: 무게중심/퍼짐 비유. $E[X]=\sum x\,p(x)$(참값) ↔ `np.mean`(표본 추정치). **frames `mean-variance-states`**(2상태: low/high-variance, 같은 평균 다른 분산).
- **§3 conditional-probability-and-bayes(9블록)**: 스팸필터 앵커. Bayes 정리 유도 + 자연빈도(natural frequency) 표 실무 대안. **frames `bayes-natural-frequency-states`**(3상태: prior/evidence/posterior, 0.40→0.83 갱신).
- **§4 mle-and-map(9블록)**: 동전 7/10 앵커. MLE=$\arg\max\prod p(x_i|\theta)$, MAP=여기에 prior 곱, cross-entropy=MLE 연결. **frames `mle-map-peak-states`**(2상태: likelihood/posterior, 봉우리 0.70→0.667).
- **§5 sampling(7블록)**: $X\sim p(x)$ 선언 vs `rng.standard_normal()` 표본 생성. 대수의 법칙. **frames `sampling-convergence-states`**(3상태: n10/n100/n1000, 표본평균 -0.202→-0.072 수렴).
- **§6 ai-link-probability-everywhere(6블록, 종합)**: 1~5절 인용 회수(확률변수·분포/기대값·분산/조건부확률·Bayes/MLE·MAP/sampling), 분류 확률·LM 다음 토큰·RL 정책 행동이 전부 확률분포임을 조망. softmax 코드로 마무리(4절 MLE 회수). 시각자료 미부착(종합 섹션 원칙).

모든 code 블록 static_output은 실제 python3 실행 결과와 바이트 일치 확인(일부 섹션은 결정론 요건상 고정 시드 사용 명시). 프론트 미러 동기화는 sync-viz-assets.py로 완료 예정.

## 가독성 리듬 표준 확산 (2026-07-09)

- **적용 표준**: math-track.md §2b 가독성 리듬 표준(2026-07-09 확정, readability-pilot). 챕터1(data-representation) 사용자 검수 2회 통과분을 이 챕터 6개 섹션 전체로 확산.
- **방식**: 각 섹션 `body.flow`만 재구성 — 도입 훅 콜아웃(첫 블록) + `### 소제목` 독립 text 블록 분할 + `> **한 줄 정리**` 콜아웃(독립 블록) 추가. 소제목/콜아웃은 모두 독립 text 블록(산문 오염 0). visual/formula/code 자산은 위치만 유지, 전 필드 바이트 보존(자체 검증 6/6 지문 일치). 종합 섹션(§6)은 정리 콜아웃 1개로 남발 방지.
- **분량**: 훅 추가분만큼 각 섹션 실무 블록의 중복 마무리 문장(원래 프로즈 말미의 '기억할 한 문장'류)을 콜아웃으로 흡수·제거해 프로즈 볼륨 유지. 블록 수 증가는 소제목/콜아웃 분리에 따른 것(프로즈 증가 아님).

| 섹션 | 블록 | 소제목 | 정리 | 훅 | 비유 |
|---|---|---|---|---|---|
| §1 random-variables-and-distributions | 7→14 | 4 (확률변수·분포 / PMF·PDF / 수학은 선언·코드는 뽑기 / 실무) | 2 | O | 지형도 1개 |
| §2 expectation-and-variance | 8→15 | 4 (두 숫자 요약 / 분산 / 참값 vs 추정치 / 실무) | 2 | O | 무게중심 1개(물리 직관) |
| §3 conditional-probability-and-bayes | 9→17 | 5 (조건부 / Bayes 뒤집기 / 곱셈 vs 개수 / 나이브베이즈 / base rate) | 2 | O | 없음(스팸·의료 워크드 예시) |
| §4 mle-and-map | 9→16 | 4 (MLE / 로그→cross-entropy / MAP / 딥러닝) | 2 | O | 없음(동전 워크드 예시) |
| §5 sampling | 7→14 | 4 (샘플링 / 대수의 법칙 / 수학은 선언·코드는 난수 / temperature) | 2 | O | 주사위 굴리기 1개 |
| §6 ai-link-probability-everywhere(종합) | 6→12 | 4 (확률 출력 / 세 장면·softmax / 다섯 도구 / 실무) | 1 | O | 없음 |

- **자산 보존 검증**: visual/formula/code 블록 JSON 지문(sort_keys 직렬화) 수정 전후 비교 — 6/6 섹션 일치. 산문 블록 `###`/`>` 혼입 0건.
