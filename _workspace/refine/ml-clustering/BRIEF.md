# ML 12장 개선 브리프 — 군집 모델

- 대상: AI 엔지니어 지망 성인 입문~초중급자.
- 목표: 30개 시각자료를 한국어 DESIGN v3.1 HTML로 이관하고, 절별 2개 코드 셀에 문제 해결 서사를 붙이며, 과밀한 본문을 접기와 삭제로 10~15분에 맞춥니다.
- 정본: `_workspace/content/ml/clustering/`와 원자료 `chapters/12_군집_모델/`.
- 분량: `main chars/600 + visuals×1.0 + code cells×2.5`; 현재 6절 모두 약 19.8~22.3분입니다. 5 visuals+2 cells=10분이므로 main prose 약 3,000자 이하를 목표로 합니다.

## 절 연결

1. `unsupervised-success-criteria`: 레이블 없는 성공 기준과 scaling 계약을 세우고 K-means로 넘깁니다.
2. `kmeans-assignment-update`: 할당·중심 갱신과 초기화·스케일 비용을 세우고 soft cluster로 넘깁니다.
3. `gmm-soft-clusters`: responsibility·covariance·BIC를 세우고 밀도 군집으로 넘깁니다.
4. `dbscan-hdbscan-density`: core/border/noise·eps·계층 밀도를 세우고 안정성 심의로 넘깁니다.
5. `k-epsilon-stability`: k/eps 후보와 seed·subsample 안정성을 세우고 행동 계약으로 넘깁니다.
6. `segment-profile-review`: RFM lineage·중립 프로필·holdout·사람 심의로 닫습니다.

## 되돌리지 말 것

- notes의 Online Retail II·Palmer Penguins 출처/라이선스/규모/정제 계수와 실제 행 경계.
- species는 fit 입력이 아니라 post-hoc audit이라는 계약, cluster id 비서열·noise≠오류/저가치 규칙.
- 12 code cells의 id·payload·실측 출력·block 계약과 stack/role 매핑.
- 30 assets의 fixture·상태 수·순서·`production_approval=false`·human review 경계.

## 이번 라운드 규칙

- staging section만 편집하고 `concept.json` 병합은 리더가 합니다. 이 장 notebook·visualizations·notes는 편집 가능합니다.
- 각 절에 situation→approach→structure→prompt+harness→code→bridge→code→reading→optional tuning→pitfalls를 저작합니다.
- 프롬프트만 실제 사용자 어체, 나머지는 한국어 ~습니다체. 코드 payload는 변경하지 않습니다.
- 접기 없이도 목표가 완결되어야 하며 두 번째 예시·수식 유도·운영 엣지케이스만 접습니다.
- 결함 10유형과 asset pair 전 조합을 자가검사합니다.

## 미결

- easy `reveal_on_complete=true`는 기존 정본 충돌 기록이므로 이번에 임의 변경하지 않습니다.

## 2026-08-02 후속 라운드 — 학습 서사·현업형 출력 전면 재구성

- 최신 사용자 목표가 위의 "코드 payload 유지" 규칙을 덮어씁니다. 셀 ID·학습 목표·실데이터 경계·군집 라벨 비서열 계약은 지키되, 한국어 흐름 주석과 typed `outputs[]`를 고칠 수 있습니다.
- 모든 절은 업무 질문에서 출발해 "정답 라벨이 없으므로 무엇을 성공이라 부를지"를 먼저 설명하고, 앞 판단이 다음 알고리즘·검증 질문을 부르는 연결 문장을 둡니다. 목록은 정리용이며 본문 연결을 대체하지 않습니다.
- 첫 절에는 장의 목적·절 순서·그 순서가 필요한 이유를 설명하는 깊이 1 collapse를 추가합니다.
- 12개 코드 셀 모두 실제 측정 typed output을 가집니다. 할당·프로필은 table, 중심 이동·분포·안정성·이웃 구조는 필요할 때 결정론적 image, 핵심 판정문은 stream으로 제공합니다.
- 이미지 출력은 셀과 같은 fixture·seed를 쓰는 `outputs/src/{cell_id}.py`로 재현합니다. `static_output`·프롬프트·하네스·bridge·읽는 법은 새 출력과 서로 모순되지 않아야 합니다.

## 2026-08-02 후속 라운드 — 파일 로딩과 상위 5행 확인

- 최신 사용자 목표가 코드 payload 보존 규칙을 다시 덮어씁니다. 관측 행·학습 표본은 코드 안의 `np.array`·`DataFrame` 리터럴로 만들지 않고, 레슨에 커밋한 CSV 또는 검증된 데이터셋 loader로 읽습니다.
- 중심 초기값·eps·component 수처럼 데이터가 아닌 알고리즘 상수는 코드에 남깁니다. Palmer·Online Retail 실제 행과 교육용 합성 fixture를 명확히 구분합니다.
- 모든 6개 `-situation`은 데이터 상황 표 바로 뒤에 코드가 실제로 읽는 자료의 상위 5행 표를 보여 줍니다. 열 이름·단위·결측 표현이 코드와 정확히 일치해야 합니다.
- 파일 경로·필수 열·dtype/결측 검사를 코드 앞부분에 두고, 프롬프트·하네스·구조·bridge·읽는 법이 새 로딩 계약과 상충하지 않게 갱신합니다.
- 기존 실측 수치·typed outputs·이미지 fixture·block 정답은 동작이 같도록 보존하고, 변경된 `full_solution`·출력 source는 실제 실행해 확인합니다.

### 완료 기록

- 실제/파생 3개 CSV(Palmer 12행, Online Retail projection 14행, RFM 표본 15행)와 교육용 합성 fixture 7개 CSV(6·9·7·60·12·63·90행)를 `data/`에 커밋했습니다.
- 12/12 셀이 저장소 상대경로 CSV를 읽고 필수 열·행 수·dtype·결측·비유한값을 모델 호출 전에 검사합니다. 알고리즘 상수는 코드에 유지했습니다.
- 6개 situation에 두 셀의 head(5)를 각각 추가했고 structure·prompt/harness·bridge·reading을 파일 계약과 동기화했습니다.
- 지정 venv 실행에서 12/12 stdout이 기존 `static_output`과 문자 단위로 일치하고 stderr는 0입니다. 6개 출력 이미지는 이전 SHA-256를 6/6 보존했고 재실행 결과도 6/6 일치했습니다.
- 셀 ID·학습 목표·typed outputs·실측 수치·안전 계약을 보존했고, GMM s1만 데이터 생성에서 CSV→`X` 변환으로 전환했습니다. 모든 slot answer는 `full_solution`에 정확히 1회 나타나고 blocks와 일치합니다.
- critic 후속: Retail 단가를 `float()`로만 변환하던 경계에 `isfinite`를 추가했습니다. `nan`·`inf`·`-inf`는 감사 계수·RFM 집계 전에 거부되고, 전체 72건 음성 주입이 72/72 실패했습니다. 정상 stdout·typed output·slot/block·이미지 hash는 보존했습니다.
