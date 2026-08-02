# ML 13장 개선 브리프 — 차원축소와 표현 공간

- 대상: AI 엔지니어 지망 성인 입문~초중급자.
- 목표: 30개 영문 legacy frames를 한국어 DESIGN v3.1 HTML로 이관하고, 12개 코드 셀을 문제 해결 흐름에 넣으며, 보충 설명을 접어 절당 10~15분에 맞춥니다.
- 정본: `_workspace/content/ml/dimensionality-reduction/`와 원자료 `chapters/13_차원축소와_표현_공간/`.
- 분량: 현재 약 15.2~16.2분. 5 visuals+2 cells=10분이므로 main prose는 약 3,000자 이하를 목표로 합니다.

## 절 연결

1. `pca-axis`: 분산 최대 축·스케일·artifact 계약을 세우고 보존량 판단으로 넘깁니다.
2. `explained-variance-reconstruction`: 누적 분산과 복원 오차를 세우고 이웃 보존 지도로 넘깁니다.
3. `tsne-neighbor-map`: t-SNE의 이웃 지도·perplexity·축 무의미를 세우고 UMAP으로 넘깁니다.
4. `umap-neighborhoods`: 이웃 그래프 직관과 실행 경계를 세우고 시각 함정으로 넘깁니다.
5. `visual-cluster-traps`: seed·trustworthiness·겉보기 군집 함정을 세우고 검색/운영으로 넘깁니다.
6. `embedding-projection-search`: PCA 검색·중복·drift·artifact 계약으로 닫습니다.

## 되돌리지 말 것

- digits가 원시 사진이 아니라 8×8 block-count 표현이라는 provenance와 CC BY 4.0 맥락.
- umap-learn 미설치·UMAP 좌표를 실행했다고 주장하지 않는 경계.
- t-SNE 실측 좌표/trust와 seed overlap 보정값(0.925·0.995/0.994).
- 12 code cells의 id·payload·outputs·block 계약, 30 assets의 fixture·상태 수·순서.

## 이번 라운드 규칙

- staging만 편집하고 concept 병합은 리더가 합니다. 이 장 notebook·visualizations·notes는 편집 가능합니다.
- 각 절에 표준 코드 이해 그룹을 저작하되 두 셀의 fixture 변경은 bridge에서 명시합니다.
- 프롬프트만 실제 사용자 어체, 나머지는 한국어 ~습니다체. 코드 payload는 변경하지 않습니다.
- 접기 0개 통독에서 핵심 판단이 남아야 합니다. 유도·두 번째 예시·심화 구현만 접습니다.
- 결함 10유형과 자산 간 이웃/색/수치 규칙을 자가검사합니다.

## 미결

- easy `reveal_on_complete=true`는 기존 판단 지점으로 유지합니다.

## 2026-08-02 후속 라운드 — 학습 서사·현업형 출력 전면 재구성

- 최신 사용자 목표가 위의 "코드 payload 유지" 규칙을 덮어씁니다. 셀 ID·digits provenance·UMAP 미실행 경계·동결된 실측값은 지키되, 코드 주석과 typed `outputs[]`를 수정할 수 있습니다.
- 각 절은 "차원을 왜 줄이려는가"에서 시작해 보존해야 할 구조를 먼저 세우고, 그림이 예쁘다는 이유만으로 승인하면 왜 위험한지까지 문단 사이의 원인과 결과로 연결합니다.
- 첫 절에는 장의 목적·PCA→보존량→비선형 지도→왜곡 검증→검색 운영 순서와 그 이유를 설명하는 깊이 1 collapse를 추가합니다.
- 12개 코드 셀 전부 측정된 typed output을 가집니다. 분산표·이웃 비교는 table, scree·복원오차·2D 투영·검색 거리·drift는 판단에 필요할 때 결정론적 image, 경계 표시는 stream으로 제공합니다.
- 이미지 재현 source·고정 seed·실제 크기·alt·caption을 남기고, 프롬프트·하네스·읽는 법이 새 그래프의 축과 수치를 정확히 설명하도록 함께 고칩니다.

## 2026-08-02 후속 라운드 — 파일 로딩과 상위 5행 확인

- 최신 사용자 목표가 코드 payload 보존 규칙을 다시 덮어씁니다. 관측 행·학습 표본은 코드 안의 `np.array` 리터럴 대신 레슨에 커밋한 CSV 또는 `sklearn`의 검증된 dataset loader로 읽습니다.
- digits는 loader가 제공하는 실제 1,797행을 유지하고 `as_frame=True`로 열·target을 확인합니다. UMAP 직관용 점·왜곡 반례처럼 교육용 fixture는 CSV로 물질화하고 그 경계를 표시합니다.
- 모든 6개 `-situation`은 데이터 상황 표 바로 뒤에 해당 절 입력의 상위 5행 표를 보여 줍니다. 64열 자료는 판단에 필요한 식별자·target·대표 픽셀 열만 발췌하고 생략 사실을 적습니다.
- 파일 경로·필수 열·dtype/결측 검사를 코드 앞부분에 두고, 프롬프트·하네스·구조·bridge·읽는 법이 새 로딩 계약과 상충하지 않게 갱신합니다.
- digits provenance, t-SNE 보호 수치, UMAP 미설치 경계, typed outputs·이미지 fixture·block 정답을 보존하고 변경 코드는 실행 검증합니다.

### 이번 라운드 완료 기록

- digits 입력 셀 9개는 `load_digits(as_frame=True)`의 실제 1,797행, 64개 feature 열과 `target` DataFrame을 검사합니다. feature float·target integer dtype, 열 순서, 결측 0건을 확인한 뒤에만 배열로 변환합니다.
- 13.4 교육용 점 5행과 13.5 시각 함정 100행은 레슨 CSV로 물질화했습니다. t-SNE 보호 출력 source도 2행·2행·1행 CSV를 읽되 새 재학습값으로 주장하지 않습니다.
- 여섯 situation은 데이터 상황 표 직후 코드 입력의 `head(5)`를 보여 줍니다. digits는 대표 pixel 5열·target만 표시하고 나머지 59 feature 열 생략을 명시합니다.
- 프롬프트·하네스·구조·bridge·reading을 새 loader/CSV 계약과 동기화했습니다. 모델·알고리즘 상수는 코드에 유지했습니다.
- 보호 계약 재검증: 셀 12개 ID·학습목표·typed/static output·이미지 의미 불변, slot answer 1회·`blocks == answers` 12/12, 정본 환경 실제 실행 stdout 12/12 일치, source 12/12 일치, WebP 8/8 byte-identical, backend notebook 위반 0건입니다.
- 리더가 `outputs/tuning/umap-neighborhoods.py` 한 파일의 좁은 범위 수정을 승인했습니다. 같은 CSV로 k=2·3·4를 재계산했고 반경 1·2·3, 선택 k=3, UMAP 미실행 경계를 유지했습니다.
