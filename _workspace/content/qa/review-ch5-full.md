# 사전 검수 — math.probability-statistics (챕터5, 신규 6섹션 flow)

- 대상: `_workspace/content/math/probability-statistics/` (lesson.json·concept.json·visualizations·notes.md)
- 검수일: 2026-07-07 · 상태: **조건부 통과(사람 검수 준비됨)** · 반려 0
- 기준: quality-gates §1(flow·frames)·§5, math-track.md, content-schema §3.2·§6.1·§8-13~16

## 1. 스켈레톤 정합 — PASS
- lesson_id `math.probability-statistics`, track `math`, slug `probability-statistics` 정합. lesson.json title = curriculum title(`확률과 통계`).
- concept.json 6섹션이 curriculum.json `tracks[0].levels[0].lessons[4].sub_topics` 6개와 title·순서 1:1 대응(id는 케밥 승격). 순서: 확률변수·분포 / 기대값·분산 / 조건부확률·Bayes / MLE·MAP / sampling / AI연결 종합.

## 2. 형식 게이트(자동) — PASS (warning 1)
- 블록 수 7/8/9/9/7/6 = notes.md 기재와 일치. 모든 블록 type ∈ {text,visual,formula,code}.
- text/visual `body_md` 전부 비어있지 않음. visual.viz 5개 모두 index.json 실재.
- formula.katex 6종 전부 순수식($ 없음). note/plain/vars.meaning 산문 수식 조각 `$...$` 래핑 확인(생짜 TeX 0).
- code 6블록 전부 python AST 파싱 OK + explanation_md 존재 + static_output 문자열.
- flow-레거시 배타 OK(body_md/media/summary/code_illustration 직속 0). GIF 0. interactive/animation/plot HTML viz 0.
- **warning**: §6(ai-link-probability-everywhere) visual 0개 — notes.md "종합 섹션 시각자료 미부착 원칙" 사유와 일치. text가 formula·code로 끊겨 글 벽 아님. 검수 승인 가능한 예외.

## 3. code static_output 실측 — 6/6 MATCH (바이트 일치)
| 섹션 | 시드 | 결과 |
|---|---|---|
| §1 distributions | default_rng(0) | MATCH |
| §2 expectation-variance | default_rng(42) | MATCH |
| §3 bayes | 결정론(카운트) | MATCH |
| §4 mle-map | 결정론(격자) | MATCH |
| §5 sampling | default_rng(7) | MATCH |
| §6 softmax | 결정론 | MATCH |
- §1·§2·§5는 `default_rng` 고정 시드 예외(표본 뽑기가 학습 핵심) — 재현성 확인됨. §5 코드 표본평균(-0.202/-0.173/-0.072)이 sampling frames 3상태 및 alt와 정확히 일치.

## 4. frames 육안 검증 — 13/13 PASS
- **§1 distribution-shapes(3)**: uniform 6막대 균등 0.167 / normal 종형 peak 0.4@0 / bernoulli 0→0.7·1→0.3. 라벨·alt 일치.
- **§2 mean-variance(2)**: low σ=0.7 peak≈0.57·spread±0.7 / high σ=2.1 peak≈0.19·spread±2.1, 같은 μ=0. 폭 3배 벌어짐이 body_md 서술과 일치.
- **§3 bayes(3)**: prior 폭비 400:600=0.40 / evidence 스팸열 300:100(0.75)·정상열 60:540(0.10)·word total 360 / posterior 재정규화 83%:17%. **넓이 비율 전부 실제 확률과 정합 — 이전 보고된 비율 반전 결함 없음.**
- **§4 mle-map(2)**: likelihood 봉우리 정확히 θ=0.70 / posterior MAP=0.667로 prior 0.5 방향 좌측 이동, MLE 0.70 점선 비교 유지, "pulled toward prior" 화살표. **봉우리 위치·라벨 겹침 결함 없음.**
- **§5 sampling(3)**: n10 들쭉/n100 종형 발현/n1000 참곡선과 거의 포개짐. 표본평균 라벨 코드와 일치.
- 화이트 캔버스·단일 블루 계열 팔레트 준수(히스토그램/면적은 블루 틴트 — 타 색상 도입 없음). 인-이미지 텍스트 전부 영문·수식이라 한글 tofu 위험 없음. src 5개 실재·팔레트 상수·핵심 수치(0.667/0.70/Beta, 300/360/400/600) 소스 내 확인.

## 5. 교육 품질 — PASS
- [시각→설명] 교차 리듬 양호: 각 섹션 visual 직후 body_md가 "위 그림…"으로 실제 해설. text 블록 2~4문단(글 벽 없음).
- 깊이 적정: MLE/MAP은 Beta(2,2) prior·MAP 폐형만 제시(엄밀 유도·켤레성 증명 없음), weight decay=MAP·cross-entropy=MLE는 직관+결과로 서술. mutual information·측도론 등 리서치 심화 미혼입. → 실무/엔지니어 깊이 유지.
- 콘텐츠 축(①개념 ②AI연결 ③수학vs코드 표기 ④코드 ⑤실무): 5개 섹션 모두 자연스럽게 커버(§1 dropout/weight init, §2 batch loss/불확실성, §3 나이브베이즈/PPV, §4 CE·weight decay, §5 temperature/top-p).
- 어체: 학습자 산문 body_md·explanation_md 전부 ~습니다체. 제목·formula note/plain은 명사형/짧은 구(허용).
- 오개념 위험 없음(PMF/PDF·base rate·CE=MLE 정확).

## 6. 챕터 일관성 — PASS
- §6 도입이 1~5절을 순서대로 정확히 회수(확률변수·분포→기대값·분산→Bayes→MLE·MAP→sampling). concept.json sections 실제 순서와 대조 일치.
- "cross-entropy = MLE" 서술이 §4(formula note·마지막 text)와 §6(text·code explanation)에서 모순 없이 연결. weight decay=MAP도 일관.

## 7. 반려 / warning / 사람 검수 포인트
- **반려: 0**
- **warning(경미, 반려 아님)**:
  1. §6 visual 0 — 종합 섹션 사유 명시됨(승인 가능).
  2. notes.md가 섹션별 콘텐츠 축 커버리지/생략 사유를 명시 열거하지 않고 앵커·viz 위주 1줄. 실제 축은 충족되나 math-track §3 "축 기록" 취지상 보강 권장.
  3. §4 frames alt 2건이 "~이다"체(다른 frames alt는 명사형 종결). alt는 ~습니다 강제 범위 밖이나 챕터 내 alt 어체 통일 관점의 경미 불일치.
  4. 히스토그램/면적 채움이 #0066cc 순색이 아닌 블루 틴트 — 단일 블루 원칙 위반 아님(타 색상 없음), 참고용.
- **사람 검수 판단 필요**: (a) §2 `np.var` 기본 ddof=0을 "표본분산"으로 지칭 — 도입 깊이상 N-1 미언급은 의도된 단순화로 판단, 최종 확인 권장. (b) §6 visual 미부착 예외 최종 승인.
