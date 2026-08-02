# Paper 경향 선정·순위 정책 (`paper-rank.v1` · 출처/출판 메타데이터 v2)

## 목적과 범위

- 2026-01-01 이후 공개된 AI 핵심 논문을 매주 정확히 5편 선정합니다.
- 주간 선정순과 월간·연간 주요 논문 순위는 서로 독립적으로 관리합니다.
- 후보군은 OpenAlex와 Crossref에서 독립적으로 수집하고, 인용수는 OpenAlex CC0 메타데이터를 기준으로 조회 시점을 함께 저장합니다.
- 최신 논문은 인용이 쌓이지 않았다는 이유만으로 배제하지 않고, 학회 수준·기술적 파급·재현성을 함께 봅니다.
- arXiv 등재 여부는 선정 조건이 아닙니다. 학회·저널에만 공개된 논문도 동일한 편집 후보가 됩니다.

출처/출판 메타데이터 v2는 후보 수집과 링크·심사 근거를 확장하며, 이미 발행된 월간·연간
`paper-rank.v1` 점수 스냅샷을 소급해 다시 계산하지 않습니다.

## 후보군·출판 상태

- OpenAlex와 Crossref의 날짜·AI 주제 조건으로 `Journal`, `Conference`, `Preprint` 후보를 각각 수집합니다.
- DOI, OpenAlex ID, arXiv ID처럼 제공자가 바뀌어도 유지되는 강한 식별자로 동일 논문을 병합합니다.
  제목·저자 유사도만으로는 자동 병합하지 않고 편집 검토 제안으로 남깁니다.
- 대표 출판물은 검증된 저널·학회 출판본을 우선합니다. 공식 출판처 landing URL을 대표 링크로 사용하고,
  없으면 DOI resolver를 사용합니다. arXiv 원문이 있으면 무료 보조 링크로 별도 보존합니다.
- 공식 proceedings 또는 저널 landing에서 출판 사실을 확인한 경우에만 `Peer-reviewed`로 표시합니다.
  arXiv 단독은 `Preprint`, 근거가 충분하지 않은 외부 레코드는 `검증되지 않음`으로 보수적으로 표시합니다.
- `Journal`·`Conference`는 출판 형태이고 `Peer-reviewed`는 심사 상태이므로 서로 독립된 필드로 관리합니다.

## 주간 Top 5

주간 순위는 다음 근거를 편집자가 함께 판단합니다.

1. 기술적 영향: 새 문제를 열거나 기존 비용·성능·안전 한계를 의미 있게 바꿨는가.
2. 검증 강도: 비교 기준, 실험 범위, 재현 가능한 코드·모델·데이터가 충분한가.
3. 연구 무게: 동료평가 학회·저널 수준 또는 저자·기관·후속 채택 신호가 강한가.
4. 교육·실무 가치: AI 엔지니어가 현재 흐름을 이해하는 데 도움이 되는가.
5. 주제 다양성: 한 주의 5편이 동일 분야·기관·모델 계열에 과도하게 몰리지 않는가.

인용수가 거의 없는 최신 주차는 1·2·4의 비중을 높입니다. 오래된 논문의 재업로드·메타데이터 병합 오류, 단순 응용 사례, 근거가 약한 성능 주장, 원문 확인이 어려운 항목은 제외합니다.

## 월간·연간 별도 순위

월간과 연간은 해당 기간에 주간 Top 5로 선정된 모든 논문을 각각 다시 평가합니다. 점수는 0~100이며 순위 스냅샷에 구성요소를 보존합니다.

| 기준 | 월간 | 연간 | 산정 방식 |
|---|---:|---:|---|
| 인용 점수 | 35% | 45% | 같은 기간 후보 안에서 `log1p(citation_count)` 백분위 |
| 학회·저널 점수 | 25% | 20% | 내부 venue tier 표의 0~100 점수 |
| 영향도 점수 | 25% | 25% | 후속 연구·오픈소스·산업 채택, 문제 설정의 새로움, 결과의 범용성 |
| 편집 점수 | 15% | 10% | SsenbAI 교육·실무 연관성, 설명 가능성, 주제 대표성 |

- 월간 총점 = `0.35*citation + 0.25*venue + 0.25*influence + 0.15*editorial`.
- 연간 총점 = `0.45*citation + 0.20*venue + 0.25*influence + 0.10*editorial`.
- 동점은 `citation_count DESC → paper_published_at DESC → paper_id ASC`로 결정합니다.
- 진행 중인 월·년은 `ranking_as_of` 시점의 잠정 스냅샷이며, 종료 후 사람 검수한 새 버전을 발행합니다.

## Venue tier 기본값

| tier | 점수 | 예시 원칙 |
|---|---:|---|
| `A*` | 95 | AI/ML/NLP/CV/로보틱스 분야 최상위 학회·저널 |
| `A` | 85 | 분야 대표 상위 학회·저널 |
| `B` | 72 | 검증된 전문 학회·저널 |
| `C` | 60 | 동료평가 출판처이나 영향 범위가 제한적 |
| `unranked` | 45 | arXiv 단독 또는 출판처 확인 전 |

학회명만으로 자동 승격하지 않습니다. 워크숍·산업 트랙·findings·저널 특집호는 실제 트랙을 확인해 조정합니다.
OpenAlex location 병합이 출판처를 제시하더라도 canonical landing과 출판 DOI로 확인되지 않으면
arXiv 단독 `unranked`로 보수적으로 기록합니다.

## 출처·저작권 게이트

- 제목·저자·식별자·인용 지표·출판처 같은 서지 메타데이터와 원문 링크만 저장합니다.
- DOI는 `identifiers.doi`와 대표 출판물에 동일하게 보존합니다. arXiv 식별자를 DOI 형태로 해석하는
  `10.48550/arXiv.*` 등록값은 출판 학회·저널 DOI로 오인되지 않도록 arXiv ID로만 관리합니다.
- 메타데이터를 제공한 OpenAlex·Crossref·arXiv와 실제 화면에 표시할 대표 출판처를 구분해 기록합니다.
- 대표·보조 링크별 접근 상태, 라이선스와 권리 확인 시점을 기록하고 알 수 없는 값은 추정하지 않습니다.
- 원문 제목은 그대로 보존하고, 학습자가 주제를 바로 파악할 수 있는 자체 한국어 제목을 함께 작성합니다.
- TL;DR은 원문 초록을 번역·축약해 복제하지 않고 `문제·배경 → 핵심 접근 → 실험·결과 → 의미·활용`의
  정확히 4단으로 다시 씁니다. 각 단락은 1~2개의 연결된 한국어 문장으로 작성합니다.
- PDF·표·그림·원문 장문을 저장하거나 재호스팅하지 않습니다.
- `license_code`, `license_url`, `license_checked_at`, `metrics_source`, `citation_checked_at`을 발행 근거로 보존합니다.
- 자동 게이트와 사전 심사를 통과해도 사람 승인 전에는 `published`로 전환하지 않습니다.

점수와 순위는 선정 재현성 및 버전 관리 목적으로 내부에 보존합니다. 학습자 화면에는 숫자 순번,
`n위`, 인용·영향력·편집 점수 배지를 표시하지 않고 논문 목록과 텍스트 선정 맥락만 제공합니다.

검토 근거는 대한민국 저작권법의 [공표 저작물 인용 조항](https://law.go.kr/lsLinkCommonInfo.do?chrClsCd=010202&lsJoLnkSeq=1025203557)과
[공정 이용 조항](https://law.go.kr/lsLinkCommonInfo.do?lsJoLnkSeq=1020155981),
[arXiv API 이용약관](https://info.arxiv.org/help/api/tou.html),
[OpenAlex CC0 안내](https://help.openalex.org/hc/en-us/articles/24397762024087-Pricing),
[Crossref 메타데이터 안내](https://www.crossref.org/documentation/retrieve-metadata/)입니다.
이는 법률 자문이 아니며 원문·이미지 이용 범위를 넓힐 때는 별도 권리 검토가 필요합니다.

## 운영 순서

1. `backend/scripts/papers_openalex.py candidates`로 OpenAlex·Crossref의 출처 중립 편집 후보를 수집합니다.
   CVPR/WACV처럼 공식 CVF Open Access proceedings가 별도 landing을 제공하는 학회는
   `scripts/collect-cvf-openaccess.py`로 보강합니다. arXiv 전용 수집은 비교·진단 옵션일 뿐
   기본 발행 경로가 아닙니다.
2. `backend/scripts/papers_openalex.py enrich`가 기존 논문의 OpenAlex ID·DOI·공식 출판처·대표 링크 후보를 만들고,
   식별자와 공식 landing 근거를 모두 확인한 항목만 적용합니다.
3. 편집자가 `_workspace/content/papers/{year}/{year}-W{ww}.json`에 주간 5편과 자체 TL;DR을 작성하고,
   발행 전 저자 전체 목록·순서·식별자·출판 상태를 공식 학회·저널 또는 원 저장소와 전수 대조합니다.
4. 편집자가 논문별 월간·연간 영향도·교육/실무 가치와 고유 근거를
   `ranking-evaluations.v{N}.json`에 별도로 기록합니다. `scripts/build-paper-rankings.py`는 이 평가와
   명시한 인용 스냅샷을 바탕으로 월간·연간 `in_review` 순위를
   `{period_key}.v{ranking_version}.json`에 만듭니다. 새 버전은 기존 파일을 덮어쓰지 않습니다.
5. 백엔드 `load_paper_content` 게이트와 콘텐츠 사전 심사 후 사람이 승인·발행합니다.
6. `scripts/compile-paper-fixture.py`는 같은 문서를 로컬 mock 미리보기용 API 응답으로만 변환합니다.
   CI에서는 `scripts/compile-paper-fixture.py --check`로 생성 파일이 source와 같은지 확인합니다.

학습자 `/papers` 요청 경로에서는 OpenAlex·원문 서버·LLM을 호출하지 않습니다. 발행된 DB 스냅샷만 읽습니다.
