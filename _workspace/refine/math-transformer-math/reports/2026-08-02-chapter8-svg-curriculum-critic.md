# 8장 stateful SVG·목차 계약 — 독립 검수

작성일: 2026-08-02
대상: `math.transformer-math` chapter 8

## 판정: PASS

§8.1의 세 stateful SVG는 선택 상태만 남기고 비선택 SVG `<g>`를 실제로 숨기는 속성 전환 계약을 source·생성 HTML·frontend asset에서 동일하게 갖습니다. 세 자산의 수학 claim은 3/3 통과했고, chapter 8의 여섯 제목과 순서는 concept·curriculum 표현 전반 및 실제 앱 목차에서 일치합니다. 루트의 전 상태 실제 클릭 증거에서도 그림 내용과 숫자가 버튼에 맞춰 교체됐습니다. 학습을 실제로 망가뜨리는 결함은 남아 있지 않습니다.

### 직전 지적 해소 표

| 직전 결함·계약 | 직접·루트 증거 | 판정 |
|---|---|---|
| 버튼의 `aria-pressed`만 바뀌고 SVG 그림은 겹쳐 남을 수 있음 | source와 생성물은 선택 `<g>`에 `removeAttribute('hidden')`, 비선택 `<g>`에 `setAttribute('hidden','')`를 사용하며 루트 실제 클릭에서 한 상태만 보임 | 해소 |
| 8장 목차가 현재 6개 concept 제목·순서와 어긋남 | concept, frontend concept, workspace/frontend curriculum, `sub_topics.json`, `curriculum-data.ts`가 같은 여섯 제목을 같은 순서로 가짐 | 해소 |
| 과거 기록이 실제 동기화를 과장함 | 저자 보고와 현재 notes는 이번 검증 범위를 분리하고 최종 PASS를 독립 검수에 맡김 | 해소 |

## 직전 확정본 대비 diff 요약 (직접 확인한 것)

- 공통 생성 helper인 `attention-foundations-v3.py`에서 SVG 상태 전환이 `.hidden = ...` 속성 대입이 아니라 `removeAttribute/setAttribute` 호출로 고정됐습니다.
- 생성된 세 HTML과 frontend asset에도 같은 전환 코드가 들어 있습니다. canonical HTML과 frontend asset 문자열은 세 자산 모두 일치했습니다.
- CSS는 세 자산 모두 `.state[hidden]{display:none}`을 사용합니다. 초기 DOM은 token 2상태 중 1개, QKV 3상태 중 2개, 네 조각 4상태 중 3개가 `hidden`이어서 정확히 첫 상태 하나만 보이도록 구성됩니다.
- `.hidden = ...` 형태의 과거 대입은 source·대상 생성 HTML에서 0건입니다.
- 상태 수, fixture, 상태 순서, viewBox와 교육 문장은 이번 런타임 수리에서 바뀌지 않았습니다.
- chapter 8의 concept은 6개 절이며 frontend concept과 제목·순서가 같습니다. workspace curriculum, frontend curriculum, workspace `sub_topics.json`, frontend `curriculum-data.ts`도 동일한 6개 제목을 같은 순서로 사용합니다.
- workspace와 frontend curriculum의 `transformer-math` 레슨 객체는 의미상 동일하고, workspace curriculum과 `sub_topics.json`의 여섯 summary도 일치했습니다.

## 실제 앱 상호작용 확인

- 독립 브라우저 DOM 확인에서 `/lessons/math.transformer-math/s/1`은 §8.1 제목과 다음 상태 버튼을 실제 iframe 안에 렌더했습니다.
  - token attention: `it에 집중`, `tired에 집중`
  - QKV: `질문 Q`, `열쇠 K`, `내용 V`
  - attention 네 조각: `쌍별 점수`, `크기 안정화`, `집중 비율`, `문맥 벡터`
- 초기 화면에는 각 자산의 첫 버튼만 pressed 상태이고, 첫 상태에 해당하는 실제 문자열·수치만 접근 가능한 그림 내용으로 나타났습니다.
- 루트의 공식 앱 실제 클릭 증거를 대조했습니다.
  - attention 네 조각은 4/4 상태에서 비선택 `<g>`가 hidden이고, 선택 상태의 제목과 숫자가 교체됐습니다.
  - token attention은 2/2, QKV는 3/3 상태 전환이 정상입니다.
  - 목차는 6개를 렌더했고 2번 클릭이 `/s/2`의 `multi-head attention — 여러 관점으로 동시에 보기`로 이동했습니다.
  - `/s/1`부터 `/s/6`까지 heading은 concept의 여섯 제목과 6/6 일치했습니다.

## 접힘 통독 검사 (접힌 내용 없이 학습 목표 도달 여부)

- 이번 변경은 본문이나 접기 배치를 바꾸지 않고 SVG 상태 표시와 목차 계약만 수리했습니다.
- 접기를 열지 않아도 §8.1 main flow는 RNN 병목 → vector similarity와 token attention → QKV 투영 → scaled dot-product attention → 위치 정보로 이어집니다.
- 세 stateful SVG의 비선택 상태가 제대로 숨겨지면서, 오히려 각 단계의 현재 설명과 현재 화면이 1:1로 대응합니다. 접힌 내용에 의존하는 새 논리 공백은 없습니다.

## 하류 인용 보존 확인

- QKV의 3상태와 attention의 4단계 순서는 뒤 본문의 `[질문 Q]/[열쇠 K]/[내용 V]`, `[쌍별 점수]/[크기 안정화]/[집중 비율]/[문맥 벡터]` 인용과 그대로 일치합니다.
- §8.2~§8.6 제목과 순서를 바꾸지 않고 현재 concept을 curriculum 표현에 동기화했으므로 이전/다음 절 탐색과 하류 장 요약이 가리키는 절이 어긋나지 않습니다.
- 실제 `/s/2` 이동과 `/s/1~6` heading 6/6 검증으로 라우팅 하류 계약도 보존됐습니다.

## 결함 10유형 재검사

1. **본문 주장과 그림 불일치:** 재발 없음. 실제 상태 문자열·숫자가 현재 버튼의 본문 설명과 일치합니다.
2. **목록·버전 불일치:** 재발 없음. SVG 상태 수는 2/3/4, chapter 목차는 6개로 모든 표현에서 일치합니다.
3. **화면에 없는 인용 문자열:** 재발 없음. 본문이 부르는 세 자산의 상태명이 실제 버튼에 존재합니다.
4. **판단 변수가 화면 밖에 있음:** 재발 없음. 선택한 상태의 Q/K/V 역할, query 가중치, 점수·스케일·softmax·문맥 숫자가 화면에서 함께 바뀝니다.
5. **반응형 높이·잘림·내부 스크롤:** 이번 수정은 상태 표시 코드만 바꾸고 viewBox·상태 geometry·레이아웃을 유지했습니다. 새 반응형 회귀를 일으키는 diff는 없습니다.
6. **같은 의미의 색 충돌:** 이번 수정에서 색 토큰·색 의미는 변경되지 않았습니다.
7. **무근거 빈도·최상급:** 이번 수정에서 추가되지 않았습니다.
8. **근거 없는 순서 주장:** attention 네 단계는 4상태와 실제 수치 변환으로 순서가 뒷받침되고, 목차 1~6은 concept 순서와 같습니다.
9. **자산 쌍 상호작용:** N=3이므로 3쌍을 확인했습니다. token 가중치 → QKV 역할 → 점수·softmax·V 가중합의 상태명과 역할이 서로 충돌하지 않습니다.
10. **적용했다고 했으나 미적용:** 재발 없음. source, 생성 HTML, frontend mirror, 앱 DOM과 루트 실제 클릭까지 적용을 확인했습니다.

## 아쉬운 점

없음.

## 남은 관찰 (PASS 사유 아님)

- 독립 검수자는 이번 라운드에서 360·772·1200px의 전 상태 스크린샷을 새로 반복 채점하지 않았습니다. 이번 diff는 hidden attribute 전환과 목차 문자열에 한정되고 기존 viewBox·수치·geometry·레이아웃이 불변이며, 루트의 실제 클릭·production build·diff 검사가 통과했으므로 이 한계는 PASS를 막지 않습니다.

## 자가신고 및 루트 증거에 대한 판단

1. **SVG hidden 속성 수리:** 확인. source·HTML 3개·frontend asset에 명시적 attribute 전환이 있고 과거 대입은 없습니다.
2. **수학 claim 불변:** 독립 `mathcheck.py` 실행에서 대상 3개 모두 통과했습니다.
3. **목차 6개 동기화:** 직접 파싱 결과 여섯 표현 모두 제목과 순서가 일치했습니다.
4. **frontend mirror:** 세 HTML이 frontend asset object의 해당 값과 일치했습니다.
5. **실제 상태 전환:** 루트의 4/4·2/2·3/3 클릭 증거와 독립 초기 DOM 확인이 일치합니다.
6. **결정론·통합 회귀:** 루트가 보고한 생성 hash 3/3, seed, production build, `git diff --check` PASS를 수용하되, 독립 검수의 직접 확인과 모순되는 신호는 없었습니다.

## 잘 된 점 (되돌리지 말 것)

- SVG `<g>` 상태에는 HTML 전용 property 대입 대신 명시적 `hidden` attribute 추가·제거를 유지합니다.
- 선택 상태 하나만 보이고 `aria-pressed`가 같은 인덱스로 이동하는 이중 계약을 유지합니다.
- token 2상태, QKV 3상태, attention 네 조각 4상태의 수·순서·fixture·교육 문구를 유지합니다.
- chapter 8의 여섯 제목과 순서를 concept, 양 curriculum JSON, `sub_topics.json`, `curriculum-data.ts`, 실제 라우팅에서 함께 유지합니다.
- 상태별 수학 claim과 화면 숫자를 생성 검산 대상으로 계속 보존합니다.
