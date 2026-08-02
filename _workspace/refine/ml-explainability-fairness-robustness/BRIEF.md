# ML 15장 개선 브리프 — 책임 있는 ML과 AI 시스템 통합

- 대상: AI 엔지니어 지망 성인 입문~초중급자.
- 목표: 36개 영문 HTML을 한국어 DESIGN v3.1로 고치고, 1~6절 12개 코드 셀에 문제 해결 서사를 붙이며, 7~11절은 실습 필요성을 판단해 억지 셀 없이 개념 흐름을 다듬습니다.
- 정본: `_workspace/content/ml/explainability-fairness-robustness/`와 원자료 `chapters/15_책임있는_ML과_AI_시스템_통합/`.
- 분량: 1~6절은 6 visuals+2 cells=11분 고정이므로 main prose 약 2,400자 이하를 목표로 합니다. 7~11절은 3.3~8.2분이라 핵심을 접어 인위적으로 줄이지 않습니다.

## 절 연결

1. `global-local-explanations`: 전역·국소·예측≠인과 경계를 세워 도구 비교로 넘깁니다.
2. `permutation-pdp-ale`: 중요도·평균 효과·support 경계를 세워 SHAP로 넘깁니다.
3. `shap-correlated-features`: background·masker·상관 특성 책임을 세워 집단 audit로 넘깁니다.
4. `sensitive-attributes-slice`: sensitive/proxy·support·구간을 세워 공정성 선택으로 넘깁니다.
5. `fairness-metrics-tradeoff`: 지표 상충과 threshold 심의를 세워 robustness/model card로 넘깁니다.
6. `robustness-model-card`: stress test·근거 링크·use gate를 세워 시스템 통합으로 넘깁니다.
7. `ml-as-tool-in-ai-systems`: ML을 AI 시스템의 한 도구로 재배치합니다.
8. `ops-harness-repo-structure`: 운영 하네스·저장소 경계를 세웁니다.
9. `case-support-routing-llm`: 지원 라우팅 사례로 ML+LLM 역할을 나눕니다.
10. `case-vision-defect-risk`: 비전 결함 사례의 risk gate를 세웁니다.
11. `case-rag-answer-risk`: RAG 응답의 검색·생성·검증 경계로 종장을 닫습니다.

## 되돌리지 말 것

- Adult/WDBC 출처·라이선스·역사적/비진단 경계와 권리 결정 사용 금지.
- SHAP/Fairlearn 미설치·명시적 deterministic simulation이라는 실행 경계.
- 12 code cells의 id·payload·실측 outputs·block 계약.
- 36 assets의 fixture·상태 수·결정론·illustrative 대 실측 수치 구분.
- 생성 도구가 evidence·사람 서명·책임 결정을 대신하지 않는 종장 논지.

## 이번 라운드 규칙

- staging만 편집하고 concept 병합은 리더가 합니다. 이 장 notebook·visualizations·notes는 편집 가능합니다.
- 1~6절은 표준 코드 이해 그룹을 저작합니다. 7~11절은 실제 연습이 학습 목표에 필요한 경우만 기존 code flow를 활용하고 새 notebook code cell은 만들지 않습니다.
- 프롬프트만 실제 사용자 어체, 나머지는 한국어 ~습니다체. 코드 payload는 변경하지 않습니다.
- 접기 0개 통독에서 핵심 위험 판단·사람 승인 경계가 남아야 합니다.
- 결함 10유형, 특히 illustrative 수치 표기·같은 공정성 문자열 색·asset pair를 자가검사합니다.

## 미결

- notes의 과거 `ml.production-ml` 판단은 현재 삭제된 related lesson을 복원하지 않습니다.

## 2026-08-02 후속 라운드 — 학습 서사·현업형 출력 전면 재구성

- 최신 사용자 목표가 위의 "코드 payload 유지" 규칙을 덮어씁니다. 셀 ID·Adult/WDBC 사용 금지 경계·SHAP/Fairlearn 미설치 선언·사람 승인 책임은 지키되, 코드 주석과 typed `outputs[]`를 수정할 수 있습니다.
- 1~11절 모두 목록 요약 중심 문체를 걷어내고, "설명을 왜 요구하는가 → 무엇을 설명이라 부를 수 없는가 → 집단 위험과 강건성 → AI 시스템 안의 역할 분리"가 문단 사이에서 이어지도록 전면 재구성합니다.
- 첫 절에는 장의 목적·설명→공정성→강건성→운영 하네스→세 사례 순서와 그 이유를 설명하는 깊이 1 collapse를 추가합니다.
- 기존 12개 코드 셀은 모두 측정된 typed output을 가집니다. feature/slice/model-card 표는 table, 중요도 분포·PDP/ALE·SHAP·집단별 지표·stress 결과는 필요할 때 결정론적 image, 사용 금지·승인 경계는 stream으로 제공합니다.
- 7~11절은 억지 코드 셀을 만들지 않지만, 실제 사례가 왜 앞의 설명·공정성·강건성 판단을 다시 요구하는지 충분한 서술형 연결을 제공합니다.
- 출력 변경 시 프롬프트·하네스·bridge·읽는 법을 함께 갱신하고, illustrative 값과 실측값의 경계를 모든 표면에서 일치시킵니다.

## 2026-08-02 후속 라운드 — 파일 로딩과 상위 5행 확인

- 최신 사용자 목표가 코드 payload 보존 규칙을 다시 덮어씁니다. 사례 행·집단 label·stress 평가 표본은 코드 안의 `np.array`·생성기 결과로 시작하지 않고 레슨에 커밋한 CSV에서 읽습니다.
- coefficient·background·threshold·model-card gate처럼 모델/정책 상수는 코드에 남깁니다. Adult/WDBC 실제 자료 경계와 deterministic simulation을 섞지 않습니다.
- 실습이 있는 1~6절의 모든 `-situation`은 데이터 상황 표 바로 뒤에 코드가 읽는 자료의 상위 5행 표를 보여 줍니다. 민감 특성은 교육용 코드 화면에 필요한 범위만 표시하고 권리 결정 금지를 유지합니다.
- 파일 존재·정확한 열 순서·dtype·결측·유한값 검사를 코드 앞부분에 두고 `inf/-inf`도 계산 전에 fail-closed합니다. 프롬프트·하네스·구조·bridge·읽는 법이 이 로딩 계약과 상충하지 않게 갱신합니다.
- 상황의 `head(5)`는 반올림·열 생략 없이 CSV 헤더와 첫 5개 raw row 문자열을 그대로 사용합니다. 작은 fixture는 실제 전체 행만 표시합니다.
- SHAP/Fairlearn 미실행, 사람 승인 책임, 기존 실측 수치·typed outputs·이미지 fixture·block 정답을 보존하고 변경 코드를 실제 실행합니다.
