---
name: learner-web-frontend
description: "SsenbAI 프론트엔드 구현 표준. Next.js/TypeScript 프로젝트 구조, 개념+실습 통합 학습 페이지, CodeMirror/Monaco 주피터 노트북 UI, 셀 실행 WebSocket 스트리밍 렌더, 블록코딩 아키텍처 빌더(DAG), 관리/교수자 콘솔. Next.js·노트북 UI·셀 렌더·블록빌더·대시보드 구현 시 반드시 이 스킬을 사용. frontend-engineer 전용."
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
│   ├── notebook/           # 셀 에디터·출력 렌더·스트리밍
│   ├── builder/            # 블록 캔버스·노드·shape 검증
│   └── ui/                 # 디자인 시스템 컴포넌트 (apple-design-system)
├── hooks/                  # use*.ts — API 호출. 응답 타입은 계약과 일치
├── lib/                    # api client, ws client, types(계약 미러)
└── types/                  # shared-types.md 미러
```

## 2. API 연동 정합성 (경계면 버그 예방 — 최우선)

`backend-engineer`·`ai-compiler-engineer`가 통지한 **실제 응답 shape**에 정확히 맞춘다.

- 훅의 `fetchJson<T>` 제네릭은 실제 응답을 보장하지 않는다. 계약(`_workspace/contracts/api-spec.md`)의 케이스(snake/camel)·래핑(`{items,total}`)을 확인하고, 래핑되면 훅에서 **unwrap**한다.
- 타입 정의(`types/`)는 계약을 미러링한다. 필드명 케이스가 API와 어긋나면 런타임에 `undefined`가 된다(컴파일은 통과) — 이것이 가장 흔한 버그.
- 즉시 응답(202 + `run_id`)과 WSS 최종 결과를 구분한다. 즉시 응답에서 비동기 결과 필드(`metrics` 등)에 접근하지 않는다.

## 3. 통합 학습 페이지 (명세 §4, 기획 F1)

좌측 개념 / 우측 실습 2-pane. 난이도 토글(Easy/Medium/Hard)이 가이드 양·빈칸 코드량을 조절한다.

- 좌: 마크다운/수식(KaTeX)/다이어그램 렌더. 관련 논문 바로가기.
- 우: 노트북(아래 §4). 진행률·북마크 상태는 `user_cell_state` API와 동기화.
- 난이도 토글은 콘텐츠 변형(`difficulty`)을 요청에 실어 셀 실행 캐시 키에 반영되게 한다.

## 4. 노트북 UI + 셀 실행 스트리밍 (명세 §4.1, §4.3)

- **에디터**: CodeMirror 6(권장) 또는 Monaco로 셀 단위 편집. 셀 모델: `id, type(code/markdown), source, outputs[], exec_count, classification`.
- **실행**: `POST /notebooks/{id}/cells/{cid}/execute` → 즉시 `run_id` 수신 → `WSS /ws/exec/{run_id}` 구독.
- **스트리밍 렌더**: 최종 응답을 기다리지 않고 WSS 이벤트를 점진 렌더한다(실제 학습 느낌). 출력 타입별 컴포넌트:
  - `stream` → 터미널형 stdout(에폭 진행 로그 점진 append)
  - `chart` → loss/acc 곡선(`data` 배열을 차트 라이브러리에 전달)
  - `table` → 표(성능 비교 등)
  - `error` → PyTorch 트레이스백 스타일 렌더(디버깅 학습 — 가독성 있게)
- 셀 상태: 대기/실행중/완료/에러 + `meta.cache_hit`·`meta.llm_cost_usd` 표시(옵션). "학습용 시뮬레이션" 표식 노출(설정 가능, 명세 §3.8).

## 5. 블록코딩 아키텍처 빌더 (명세 §5)

- 레이어 블록(Conv/Pool/Norm/Activation/FC/Attention) 드래그·연결. 내부 표현 = 계산 그래프(DAG): 노드(레이어+하이퍼파라미터), 엣지(텐서 흐름).
- **실시간 유효성 검사**: 차원 적합성·누락 연결·shape 전파를 즉시 표시. shape 전파는 `ai-compiler-engine`의 결정론 공식과 **동일 로직**을 공유한다(중복 구현 금지 — 공용 모듈/계약으로). 불일치 노드를 시각적으로 강조.
- **양방향 변환**: 블록 그래프 ↔ PyTorch 코드(생성/역파싱).
- `POST /architectures/predict`로 예상 정확도·param·FLOPs·추론지연을 받아 "내 모델 vs 기준 모델" 비교 표시. 변경 시 예측 즉시 갱신.

## 6. 관리/교수자 콘솔 (명세 §9)

권한 분기 대시보드(React/Next). 모듈:
- **LLM 비용 모니터링**(★): 실행당 원가·캐시 적중률·모델 티어별·코스별 비용(`/admin/llm-usage`). 실시간 지표 차트.
- **콘텐츠 CMS**: 코스/레슨/셀 작성·버전관리, 골든 출력 생성·검수, 난이도 분기.
- **학습 분석**: 단원 통과율·이탈 지점·코호트 리텐션.
- **교수자**: 반 개설·학생 초대·과제 배정·자동채점+수동검토·진도 대시보드.

권한 분기는 역할(learner/instructor/org_admin/super_admin)에 따라 라우트·메뉴를 가드한다.

## 7. 라우팅·상태 정합성

- 모든 `href`/`router.push()`/`redirect()`가 실제 존재하는 App Router 경로를 가리키도록 파일 구조와 교차 확인한다. route group `(group)`은 URL에서 제거됨에 유의.
- 모든 데이터 화면에 로딩·에러·빈 상태를 둔다. 셀 실행 대기·실패·골든미스를 명시적으로 처리.

## 출력

모듈 완성 시 새 라우트·소비 응답 shape을 `qa-integration`에 통지한다. 응답 shape이 렌더에 부적합하면 추측으로 굳히지 말고 해당 엔지니어에게 SendMessage로 조정 요청한다.
