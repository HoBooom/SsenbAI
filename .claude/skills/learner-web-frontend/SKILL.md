---
name: learner-web-frontend
description: "SsenbAI 프론트엔드 구현 표준. Next.js/TypeScript 프로젝트 구조, 개념+실습 통합 학습 페이지, [MVP] 블록 배치형 빈칸 채우기 캔버스(슬롯+하단 블록 팔레트, 클릭/드래그 배치, 슬롯 매칭 검증), static_output 표시(reveal_on_complete), 블록코딩 아키텍처 빌더(DAG), 관리/교수자 콘솔. WSS 셀 실행 스트리밍·코드 타이핑은 [향후 고도화]. Next.js·노트북 UI·블록 배치 캔버스·블록빌더·대시보드 구현 시 반드시 이 스킬을 사용. frontend-engineer 전용."
---

# Learner Web Frontend — Next.js 구현 표준

SsenbAI의 학습자 웹 + 관리/교수자 콘솔을 Next.js/TypeScript로 구현하는 표준. 모든 시각 스타일은 `apple-design-system` 스킬을 따른다(이 스킬은 구조·동작 담당).

## 1. 프로젝트 구조

```
src/
├── app/                    # Next.js App Router
│   ├── (learner)/          # 학습자 웹: 코스·레슨·노트북·빌더·뉴스
│   │   ├── courses/ lessons/[id]/ notebooks/[id]/ builder/ news/
│   ├── (console)/          # 관리/교수자: 권한 분기 대시보드
│   │   ├── admin/llm-usage/ admin/cms/ instructor/classes/
│   └── (auth)/             # 로그인·구독
├── components/
│   ├── notebook/           # [MVP] 블록 배치 캔버스(슬롯+블록 팔레트)·슬롯 매칭·static_output 렌더
│   ├── builder/            # 블록 캔버스·노드·shape 검증 (아키텍처 빌더)
│   └── ui/                 # 디자인 시스템 컴포넌트 (apple-design-system)
├── hooks/                  # use*.ts — API 호출. 응답 타입은 계약과 일치
├── lib/                    # api client, ws client, types(계약 미러)
└── types/                  # shared-types.md 미러
```

## 2. API 연동 정합성 (경계면 버그 예방 — 최우선)

`backend-engineer`·`ai-compiler-engineer`가 통지한 **실제 응답 shape**에 정확히 맞춘다.

- 훅의 `fetchJson<T>` 제네릭은 실제 응답을 보장하지 않는다. 계약(`_workspace/contracts/api-spec.md`)의 케이스(snake/camel)·래핑(`{items,total}`)을 확인하고, 래핑되면 훅에서 **unwrap**한다.
- 타입 정의(`types/`)는 계약을 미러링한다. 필드명 케이스가 API와 어긋나면 런타임에 `undefined`가 된다(컴파일은 통과) — 이것이 가장 흔한 버그.
- [MVP] 블록 검증은 **동기 응답**(슬롯 매칭 결과 + `static_output`)이다. [향후 고도화 — AI 컴파일러] LLM 시뮬레이션 셀은 즉시 응답(202 + `run_id`)과 WSS 최종 결과를 구분한다 — 즉시 응답에서 비동기 결과 필드(`metrics` 등)에 접근하지 않는다.

## 3. 통합 학습 페이지 (명세 §4, 기획 F1)

좌측 개념 / 우측 실습 2-pane.

- 좌: 마크다운/수식(KaTeX)/다이어그램 렌더. 관련 논문 바로가기. 설명 깊이 토글(Easy/Master) — 실행 없는 렌더 토글(별개 축).
- 우: 블록 배치형 실습(아래 §4). 진행률·북마크 상태는 `user_cell_state` API와 동기화.
- **연습 난이도 = 시스템 순차 졸업**(easy → medium → hard, 단일 학습 경로). 유저가 임의로 고르는 토글이 아니라 시스템이 졸업시킨다. easy는 가볍게 통과하도록 설계해 초반 이탈을 줄인다. (이는 좌측 설명 깊이 Easy/Master 토글과 **별개 축**이다.)

## 4. 블록 배치형 빈칸 채우기 캔버스 (명세 §4.1) [변경됨]

[MVP] 실습은 **블록 배치형 빈칸 채우기(Parsons)**다. 셀 코드에 빈칸(슬롯)을 두고, 셀 하단의 코드 **블록 팔레트**에서 블록을 **클릭/드래그로 슬롯에 배치**한다('객관식/보기 중 택1'이 아니라 블록을 올바른 위치·순서로 배치하는 방식 — 이 표현을 쓰지 말 것).

- **캔버스**: 셀 코드 골격(빈칸 표시) + 하단 블록 팔레트. CodeMirror는 읽기 전용 코드 렌더에만 쓰고, 슬롯/블록은 별도 인터랙션 레이어로 구현. 셀 변형 데이터: `full_solution, slots, block_split.blocks, distractors(medium만), static_output, reveal_on_complete, hints`.
- **블록 팔레트**: `block_split.blocks`(정답 블록) + medium이면 `distractors`(오답 블록)를 섞어 제시. easy/hard는 정답 블록만. easy는 `hints`(빈칸별 주석)를 표시, medium은 축소, hard는 없음.
- **검증**: `POST`로 배치 결과(슬롯→블록 매핑)를 보내 **슬롯 매칭(결정론)** 결과를 동기로 받는다. 실행이 아니다. 틀린 슬롯을 시각적으로 표시.
- **출력 표시(static_output)**: 검증 결과에 포함된 `static_output`을 출력 영역에 렌더. 노출 타이밍은 `reveal_on_complete`: easy=`false`(항상 표시), medium/hard=`true`(정답 블록 구성 완료 시 공개). 출력 타입별 컴포넌트(`stream`/`chart`/`table`/`error`)는 `static_output`을 동일하게 렌더한다 — `error`는 정적 트레이스백을 가독성 있게.
- 셀 상태: 대기/배치중/정답/오답.

> **[향후 고도화 — AI 컴파일러]** LLM 시뮬레이션 셀이 도입되면: 코드 직접 **타이핑 모드**(`full_solution`+`slots`로 무비용 졸업 확장) + `POST /notebooks/{id}/cells/{cid}/execute` → `run_id` → `WSS /ws/exec/{run_id}` 점진 스트리밍 렌더(에폭 로그 append, loss 곡선) + `meta.cache_hit`·`meta.llm_cost_usd`·"학습용 시뮬레이션" 표식(명세 §3.8, §4.3). MVP는 블록 배치 모드만 제공한다.

## 5. 블록코딩 아키텍처 빌더 (명세 §5)

- 레이어 블록(Conv/Pool/Norm/Activation/FC/Attention) 드래그·연결. 내부 표현 = 계산 그래프(DAG): 노드(레이어+하이퍼파라미터), 엣지(텐서 흐름).
- **실시간 유효성 검사**: 차원 적합성·누락 연결·shape 전파를 즉시 표시. shape 전파는 `ai-compiler-engine`의 결정론 공식과 **동일 로직**을 공유한다(중복 구현 금지 — 공용 모듈/계약으로). 불일치 노드를 시각적으로 강조.
- **양방향 변환**: 블록 그래프 ↔ PyTorch 코드(생성/역파싱).
- `POST /architectures/predict`로 예상 정확도·param·FLOPs·추론지연을 받아 "내 모델 vs 기준 모델" 비교 표시. 변경 시 예측 즉시 갱신.

## 6. 관리/교수자 콘솔 (명세 §9)

권한 분기 대시보드(React/Next). 모듈:
- **학습 분석 + 리텐션**(★ MVP): 단원 통과율·이탈 지점 + **리텐션 두 지표 분리**(D1/D7 달력 재방문 · 난이도 진행 깊이). 순차 졸업(easy→medium→hard) 진행 코호트.
- **콘텐츠 CMS**: 코스/레슨/셀 작성·버전관리, 블록 배치형 셀 저작(`full_solution`/`block_split`/`distractors`(medium)/`static_output`), 2축 난이도 변형.
- **교수자**: 반 개설·학생 초대·과제 배정·자동채점+수동검토·진도 대시보드.
- **[향후 고도화 — AI 컴파일러] LLM 비용 모니터링**: 실행당 원가·캐시 적중률·모델 티어별·코스별 비용(`/admin/llm-usage`). MVP는 런타임 LLM 0이므로 축소(향후 게이트 착수 시 활성화).

권한 분기는 역할(learner/instructor/org_admin/super_admin)에 따라 라우트·메뉴를 가드한다.

## 7. 라우팅·상태 정합성

- 모든 `href`/`router.push()`/`redirect()`가 실제 존재하는 App Router 경로를 가리키도록 파일 구조와 교차 확인한다. route group `(group)`은 URL에서 제거됨에 유의.
- 모든 데이터 화면에 로딩·에러·빈 상태를 둔다. [MVP] 블록 검증 대기·오답 배치를 명시적으로 처리. [향후 고도화] 셀 실행 대기·실패·골든미스 처리.

## 출력

모듈 완성 시 새 라우트·소비 응답 shape을 `qa-integration`에 통지한다. 응답 shape이 렌더에 부적합하면 추측으로 굳히지 말고 해당 엔지니어에게 SendMessage로 조정 요청한다.
