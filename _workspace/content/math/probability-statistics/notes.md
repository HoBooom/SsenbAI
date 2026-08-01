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

## 2026-07-18 §5.1~§5.6 개선본 이관 (ssenbai_학습자료)

소스: `ssenbai_학습자료/수학 for 인공지능/05_확률과_통계/5.1.md~5.6.md` → sections[0..5] 전면 재저작(conversion-spec 준수: 훅→학습목표→소제목 전개, 소제목 앞 구분선, formula 블록 섹션당 1~2개, 나머지 display 수식은 text 유지).

### 섹션별 콘텐츠 축 ①~⑤
- §1 random-variables-and-distributions: ①확률변수/분포 도입 ②softmax·드롭아웃·초기화 훅+실무 소제목 ③N(μ,σ²) vs normal(mu,sigma)(분산/표준편차) ④rng 3분포 샘플 코드 ⑤초기화·드롭아웃·확률출력 실무 소제목.
- §2 expectation-and-variance: ①기대값/분산 두 요약 숫자 ②손실=평균·분산=불확실성 훅+AI 소제목 ③E[X] 참값 vs np.mean 추정치 소제목 ④두 σ 표본 추정 코드 ⑤배치 손실·앙상블 불확실성.
- §3 conditional-probability-and-bayes: ①조건부확률=기준 집합 좁히기 ②나이브 베이즈·베이지안 추론 ③확률 곱셈 공식 vs 자연빈도 개수 세기(코드 explanation에서 대응) ④자연빈도+Bayes 검산 코드 ⑤base rate 함정(의료·사기 탐지).
- §4 mle-and-map: ①MLE/likelihood/MAP ②cross-entropy=MLE·weight decay=MAP ③수학 ∏ vs 코드 log 합(`log_like + log_prior`) ④격자 argmax 코드 ⑤딥러닝 정규화 강도 해석.
- §5 sampling: ①샘플링=규칙에서 값 꺼내기 ②LLM·디퓨전·RL 생성 ③X~p(x) 선언 vs rng 호출+시드 ④standard_normal 수렴 코드 ⑤temperature·top-k·top-p 설계.
- §6 ai-link(종합): ①~⑤를 파이프라인 순서로 종합. ③은 ∑→exp.sum() 벡터화(코드 explanation). 코드 1개(softmax) — 종합 섹션이지만 md에 코드가 있어 유지.

### viz 설계 (난점→표현→상태, §4.0)
- random-variable-mapping-states(신규 3상태): 난점="확률변수=랜덤 숫자 자체" 오해 → 결과→숫자 매핑 다이어그램(계산 구조) → [주사위 1~6]/[동전 1/0]/[라벨 인덱스].
- pmf-pdf-states(신규 3상태): 난점=PMF 높이와 PDF 넓이를 같은 방식으로 읽는 혼동 → 막대 높이 짚는 화살표 vs 구간 [-1,1] 넓이 0.683 음영 → [주사위 PMF]/[베르누이 PMF]/[정규 PDF]. 기존 distribution-shapes-states는 정규 상태에 구간 넓이 표시가 없어 재사용 불가(신규 제작).
- mean-spread-overlay-states(신규 2상태): 난점="평균만 알면 충분" 오해 → md 요구대로 두 곡선을 **겹쳐** 그리고 공통 평균선+±1σ 화살표, 상태는 강조 전환 → [σ=0.7]/[σ=2.1]. 기존 mean-variance-states는 상태별 단일 곡선(겹침 없음)이라 재사용 불가.
- variance-squared-deviations(신규 1상태): 난점=왜 제곱인가(부호 상쇄) → 수직선 편차 화살표(음수 주황/양수 파랑, 합 0) + 제곱 막대(9,1,1,9→평균 5) 계산 구조. 데이터 [2,4,6,8]은 합이 정확히 0이 되도록 선택.
- bayes-natural-frequency-states(**재사용**): md 설계 메모(전체 1000 막대→무료 강조→360 재정규화)와 기존 3상태(prior/evidence/posterior, 400/600·300/60·83%)가 상태·수치까지 일치 — 프레임 Read 확인 후 재사용.
- bayes-four-boxes(신규 1상태): 난점=공식 암기로 항 역할 망각 → 네 박스(likelihood 0.75 × prior 0.40 / evidence 0.36 → posterior 0.833) 흐름 다이어그램.
- mle-map-peak-states(**재사용**): md 메모(likelihood 봉우리 0.7 / prior 곱해 0.667로 당겨짐)와 기존 2상태가 일치(Beta(2,2)·점선 비교까지) — 프레임 Read 확인 후 재사용.
- log-likelihood-transform-states(신규 3상태): 난점=로그·마이너스의 갑작스러움 → [0.9^n 붕괴(언더플로)]/[n·log0.9 직선(합·안정)]/[로그가능도 봉우리 vs NLL 골짜기, 같은 θ=0.7].
- sampling-convergence-states(**재사용**): md 메모(10/100/1000 히스토그램 수렴)와 기존 3상태 일치, 표본평균(-0.202/-0.173/-0.072)이 코드(시드 7)와 결속 — 프레임 Read 확인 후 재사용.
- temperature-topk-topp-states(신규 4상태): 난점=temperature="창의성 버튼" 암기 → 같은 logit 8개 고정, [T=0.5]/[T=1.0]/[T=2.0]+[top-k=3/top-p=0.9 절단]. 수치는 렌더 소스에서 결정론 계산(top-p 0.9→누적 0.930, 5개 유지).
- softmax-steps-states(신규 3상태): 난점=양수화·정규화 두 단계 망각 → [logit 4.5/1.5/1.0]/[e^z 90.02/4.48/2.72]/[÷97.22 → 0.926/0.046/0.028].
- cross-entropy-training-states(신규 3상태): 난점=CE를 별도 공식으로 암기 → [학습 전 0.40, loss 0.916]/[학습 후 0.92, loss 0.083]/[-log p 곡선 위 감소 화살표].
- ai-probability-pipeline(신규 1상태): 난점=절들이 독립 공식으로 기억됨 → 입력→logit→softmax→P(y|x)→(training/generation/uncertainty) 갈래 다이어그램(절 번호 병기).
- 다중 상태 viz 전부 고정 캔버스 1280×720 저장(bbox_inches 미사용 — spec §6.1), 단일 상태 3종만 tight. 전 프레임 Read 자가 검수 완료(겹침·잘림·치우침 수정 3회 반복).

### code static_output 재검증 (tools/viz/.venv/bin/python)
- §1 rng(0) 3분포 / §2 rng(42) 두 σ / §3 자연빈도+Bayes / §4 격자 MLE·MAP / §5 rng(7) 수렴 / §6 softmax — 6/6 실제 실행 출력과 문자 단위 일치(PASS). md의 "정적 출력"과도 전부 일치(불일치 0건).

### md 원문과 달리한 점
- md 코드가 모두 시드 고정/결정론이라 코드 손질 없음.
- 5.4 md의 4개 display 수식 중 MLE·MAP argmax 2개만 formula 블록화, 로그 항등식·NLL은 text 내 display 유지(formula 블록 1~2개 규칙). 5.6은 softmax·NLL을 formula 블록화.
- 5.1 md에서 정규분포 표기 display($X \sim \mathcal{N}(\mu,\sigma^2)$)를 formula 블록으로 옮기며 기호 풀이 문단을 vars로 이관, σ vs σ² 주의 문단은 text로 유지.
- 학습목표(산문형)를 내용 무손실 불릿으로 변환(spec §6.3). 훅은 emphasis 스팬 형식으로 변환(§2.1).
- 기존 index.json 엔트리 5개는 보존(신규 flow가 참조하지 않는 distribution-shapes-states·mean-variance-states는 자동 미노출).
- 기존 citations 유지. 내용상 어긋남 없음(§3 Sahami1998 나이브 베이즈, §5 Holtzman2020 nucleus 등 부합).

## 2026-07-19 "스스로 확인하기" 섹션 폐지

사용자 결정. 개선본 이관 때 md에서 따라온 `### 스스로 확인하기`(자가 점검 질문 목록)를 전 섹션에서 제거했다. 소제목 블록 + 질문 목록 블록 + 앞선 구분선을 함께 지워 구분선 중복 없이 [본문 → 흔한 오해 → 마무리] 리듬을 유지한다. 개념 본문은 읽기 흐름 중심으로 두고, 확인 문항은 별도 assessment(문항 뱅크) 소관으로 분리한다는 방침.

## 2026-07-31 챕터 5 개선·시각자료 v3.1 이관

- 6개 절을 선채점해 예측 분산의 해석 범위, 검사 성능의 민감도·특이도·거짓양성률, 범주형 엔트로피·calibration·대표 확률 파이프라인의 범위를 교정했습니다.
- 노출 시각자료 13개를 자체완결 HTML로 이관했습니다. 분포·수렴·softmax·손실은 matplotlib→토큰 SVG, Bayes·확률변수·파이프라인은 직접 저작 경로입니다.
- 핵심 판단 도형 복원, 모바일 높이, 단일 viewBox, Bayes posterior 막대의 실제 83:17 외곽 기하를 네 라운드에서 검증했고 최종 `critic-round4.md` PASS입니다. frontend 미러는 author 결함이 아니라 장 마감 리더 동기화 항목으로 분리했습니다.
