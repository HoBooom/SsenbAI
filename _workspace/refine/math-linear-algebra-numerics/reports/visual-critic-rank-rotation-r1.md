# 챕터 2 `rank-collapse-states` 3D 회전 독립 검증 — Round 1

- 개선본: 현재 `visualizations/src/rank-collapse-states.py`, `visualizations/rank-collapse-states.html`
- 저자 자기 보고: `visual-author-rank-rotation-r5.md` (Round 4 반려 뒤 보정본)
- 대조군: 저장소 `HEAD`의 동명 소스, 이전 확정 리포트 `visual-critic-route-a-r3.md`, `notes.md`, 현재 `concept.json`·staging 02·`visualizations/index.json`
- 직접 확인: 소스·생성 HTML·수학 선언, 실제 Chrome 360px 렌더와 상태 전환, `prefers-reduced-motion=true`의 명시적 Play, 8.4초 자동 정지, `mathcheck`, 48개 WebP 전수 구조 검사, `/tmp` 독립 재생성 바이트 대조

## 판정: PASS

Round 4에서 명시적 `재생`까지 막던 reduced-motion 조기 종료가 제거됐고, 현재 최종 HTML은 실제 `prefers-reduced-motion=true` Chrome에서도 사용자가 누른 Play를 8초짜리 360° 한 바퀴로 수행한 뒤 시작 프레임에서 자동 정지합니다. 기존 3상태의 기하·점진 공개·fixture·수학 claim·초기 정지 화면과 360px 배치를 훼손한 새 결함은 확인되지 않았습니다.

## 이전 지적 해소 확인

| 직전 반려 지점 | 직접 확인 결과 | 판정 |
|---|---|---|
| reduced-motion에서 명시적 Play가 회전을 시작하지 않음 | 실제 Chrome이 `matchMedia("(prefers-reduced-motion: reduce)").matches=true`인 상태에서 Play 0.65초 뒤 object frame `0→1`, `재생=true`, `정지=false`가 됐습니다. | 해소 |
| reduced-motion에서도 Stop·자동 정지가 같은 계약을 지켜야 함 | frame 1에서 Stop 직후와 0.30초 뒤 모두 frame 1을 유지했습니다. 다시 Play한 뒤 8.40초에는 시작 frame 1로 돌아와 `정지=true`와 자동 정지 안내를 보였습니다. | 해소 |

## 직전 확정본 대비 diff 요약 (직접 확인한 것)

- `HEAD`의 동명 소스는 현재 개선 전의 2상태 matplotlib 판본이라 이번 회전 라운드의 정밀 대조군으로는 과도하게 오래됐습니다. 따라서 R4 파일을 보정 전 직접 읽어 확인한 내용, 이전 PASS인 `visual-critic-route-a-r3.md`, 현재 concept/index 계약을 함께 대조했습니다. 이 기준선 한계는 아래 남은 관찰에도 명시합니다.
- R4→R5의 의미 변경은 런타임 JS에서 `matchMedia` 변수와 reduced-motion 조기 종료 분기를 제거한 것입니다. `prefers-reduced-motion` CSS는 남아 비본질적 transition·scroll motion을 끄고, 자동재생은 추가되지 않았습니다.
- 상태 `object/shadow/collapse`, 버튼 `3D 물체/그림자/겹침`, `A=(1,1,3)`, `B=(1,1,1.5)`, 16프레임×3상태, `ROTATION_MS=8000`, story·alt·readout·색 배정은 보존됐습니다.
- `concept.json`의 rank visual 블록은 staging `02-rank-inverse.json`과 exact이고, index는 `type=interactive`, `allow-scripts`, data 이미지 전용 CSP, `max_height_px=660`을 선언합니다. 이번 회전 변경은 본문·실습 셀·index 계약을 바꾸지 않습니다.
- 최종 HTML은 `992,707 bytes`, SHA-256 `de056aed2f00944577240962481fe75b76d40ae9274fed3754616b2bf9e5cb22`입니다. 동일 현재 소스를 `/tmp`에 독립 재생성한 결과 크기·SHA·바이트가 저장 HTML과 exact였습니다.

## 접힘 통독 검사 (접힌 내용 없이 학습 목표에 도달하는가)

- `rank-inverse`는 collapse 0개라 접힘 통독과 전체 통독이 같습니다. 주 흐름 5,007자, visual 1개, 실습 셀 1개로 추정 시간은 `5007/600 + 1 + 2.5 = 11.85분`입니다.
- 초기 화면은 자동재생 없이 object frame 0·`정지=true`로 머뭅니다. 같은 바닥 좌표 위의 A/B, `x=1, y=1 같음`, `Δz=1.5 다름`, 깊이 z축과 story만으로 서로 다른 3D 입력이라는 첫 판단이 성립합니다.
- `[그림자]`는 공통 중심의 두 테두리와 투영선을 보여 주되 출력 이름·복원 결론을 붙이지 않고, `[겹침]`에서만 주황 S와 “A인지 B인지 구별할 수 없음”을 도입합니다. 회전을 쓰지 않아도 입력 차이→투영 중첩→복원 불가의 목표에 도달합니다.

## 하류 인용 보존 확인

- 같은 절 뒤쪽의 “3D 그림에서 깊이가 다른 A와 B가 같은 그림자 S로 겹친 것과 같은 정보 손실” 역참조를 현재 세 상태가 그대로 뒷받침합니다.
- 2.5의 `σmin→0이면 앞 절의 rank 붕괴`, 2.6의 낮은 rank·LoRA 회수 문면도 유지됐습니다.
- 이번 R4→R5에서 본문 문장·상태 story·alt·readout을 삭제하지 않았으므로 사라진 문장을 호출하는 하류 인용은 없습니다.

## 결함 10유형 재검사

1. **본문 주장이 그림에서 거짓 — 없음.** `A=(1,1,3)`, `B=(1,1,1.5)`를 직접 재계산해 `same_xy=1`, `depth_gap=1.5`, `projected_gap=0`이 HTML claim과 일치했고, 세 정지 화면에서 수직 정렬·공통 투영점·S가 순서대로 보입니다.
2. **목록 판본 어긋남 — 없음.** concept의 `[3D 물체]→[그림자]→[겹침]`, DOM 버튼, `STORIES`, `ALTS`, 프레임 키의 수·순서·극성이 일치합니다.
3. **인용 문자열 화면 미노출 — 없음.** 실제 DOM/렌더에서 세 버튼, `x=1, y=1`, `Δz=1.5`, `xy 투영 거리=0`, 상태별 story를 확인했습니다.
4. **결론 변수 미노출 — 없음.** x·y·깊이 z, A/B의 서로 다른 높이, 바닥 투영선, 공통 중심, 마지막 S가 결론이 필요한 단계에서 보입니다.
5. **좁은 폭 잘림 — 없음.** 360px Chrome에서 `inner/html/body scrollWidth=360`, 제어 right=351, stage right=351, body 높이=469였습니다. 세 상태 모두 index 고정 높이 660 안에 들고 가로 overflow가 없습니다.
6. **같은 문자열·개념 색 충돌 — 없음.** A=primary blue, B=ink, 결과 S=orange가 세 상태에서 같은 역할로 유지되고, 이 절에는 충돌할 다른 시각자료가 없습니다.
7. **무출처 빈도·최상급 — 새 결함 없음.** 회전 제어가 세계에 대한 빈도·최상급 주장을 추가하지 않았습니다.
8. **순서 없는 것에 순서 주장 — 없음.** 입력의 깊이 차 확인→z 투영→공통 출력의 복원 불가에는 화면과 본문 양쪽의 인과가 있습니다.
9. **자산 간 상호작용 — 충돌 없음.** 대상 절의 노출 자산은 1개라 자산 쌍은 0개입니다. 내부 3상태의 3쌍을 추가 대조했고, object에는 투영 결과가, shadow에는 출력 이름·복원 결론이 선노출되지 않습니다. 48개 프레임도 상태별 trace를 분리해 유지합니다.
10. **“반영했다”가 실제 반영됐는가 — 일치.** 소스와 저장 HTML에서 reduced-motion 조기 종료가 모두 사라졌고, 실제 reduced-motion Chrome·수치 검사·독립 재생성이 저자 보고의 최종 해시·크기·동작을 재현했습니다.

추가 게이트에서 `mathcheck.py`는 1/1 PASS였습니다. HTML은 3상태×16장=48개의 서로 다른 1120×700 WebP를 포함하고, 외부 `http(s)`·`Math.random`·날짜 기반 상태는 0건입니다. DOM은 이미지 노드 하나만 유지하며, 실제 최종 스크립트의 8초 한 바퀴 모형 실행에서 `src` 변경 16회·남은 rAF 0회를 확인했습니다. 브라우저의 해당 페이지 resource entry도 0건으로, data URI 밖의 자원 요청이 없었습니다.

## 아쉬운 점

없음.

## 남은 관찰 (PASS 사유 아님)

- 고정 제목과 readout의 `한 그림자로 겹치기`, `xy 투영 거리=0`은 첫 상태부터 투영 관계를 예고합니다. 다만 이는 이전 PASS 라운드에도 있던 관찰이고, object 프레임에는 투영선·공통 그림자·S·복원 결론이 없으며 shadow에도 S와 복원 결론이 없어 이번 회전 변경이 다음 상태의 답을 새로 선노출하지는 않았습니다.
- `HEAD`는 2상태 구판이라 이번 라운드 직전 3D 정지판의 파일 단위 exact diff는 복원할 수 없었습니다. 이전 PASS 리포트의 해시·보호 목록, R4 보정 전 실물 확인, 현재 contract·fixture 직접 계산으로 보완했습니다.
- 브라우저 검증은 최종 독립 HTML을 localhost에서 수행했습니다. 제품 레슨 iframe의 통합 CSP·라우팅은 이번 단일 자산 회전 판정 범위 밖입니다.

## 자가신고 8건에 대한 판단

1. **R4 반려 원인과 JS 조기 종료 제거** — 일치. 소스·HTML·실제 reduced-motion Play에서 모두 확인했습니다.
2. **자동재생 0, 명시적 Play만 8초 한 바퀴** — 일치. 초기 정지와 8.40초 자동 정지를 실제 브라우저에서 확인했습니다.
3. **Stop 즉시 중단·현재 프레임 유지** — 일치. frame 1에서 정지 뒤 0.30초에도 frame 1이었습니다.
4. **상태 전환이 회전을 취소하고 기준 frame 0으로 이동** — 일치. object frame 2 재생 중 `[그림자]` 클릭 뒤 shadow frame 0·`정지=true`가 유지됐습니다.
5. **3상태·fixture·claim·story/readout/alt/색 보존** — 일치. 소스·HTML·concept를 전량 대조하고 수치를 재계산했습니다.
6. **360px overflow 0과 우상단 제어** — 일치. 저자 보고와 같은 `right=351`, scrollWidth 360을 독립 계측했습니다.
7. **파일 크기·해시·mathcheck·외부 요청 0** — 일치. 현재 파일에서 직접 재측정했습니다.
8. **결정론과 수정 범위** — 현재 소스의 `/tmp` 독립 재생성이 저장 HTML과 바이트 exact여서 결정론은 확인됐습니다. 공유 worktree의 concept/index는 다른 병행 작업으로 이미 수정 상태라 “이 저자가 수정하지 않았다”는 소유권 자체는 git만으로 확정할 수 없지만, rank 항목·본문 계약에는 R5 변경이 없습니다.

## 잘 된 점 (되돌리지 말 것)

- `prefers-reduced-motion`에서는 자동 모션을 만들지 않으면서도 사용자가 명시적으로 누른 Play는 실행하는 경계를 유지해야 합니다.
- Play는 현재 상태·현재 프레임에서 시작해 8초 동안 정확히 16개 유한 프레임을 한 번 순환하고 시작 프레임으로 돌아와 rAF 0개로 끝나는 계약을 유지해야 합니다.
- Stop의 즉시 취소·현재 각도 유지와 상태 버튼의 회전 취소·상태별 frame 0 복귀를 유지해야 합니다.
- 초기 정지 화면만으로 같은 `(x,y)`·다른 `z`를 읽게 하는 바닥 격자·깊이축·수직 정렬, shadow의 공통 중심, collapse에서만 도입되는 S·복원 불가 결론을 유지해야 합니다.
- `A=(1,1,3)`, `B=(1,1,1.5)`, `same_xy=1`, `depth_gap=1.5`, `projected_gap=0`, 3상태 순서와 본문 하류 앵커를 유지해야 합니다.
- 360px에서 우상단 제어·전체 본문이 660px 프레임 안에 들어가는 배치, 단일 `<img>` 교체, 외부 네트워크 0, 독립 재생성 exact 결정을 유지해야 합니다.
