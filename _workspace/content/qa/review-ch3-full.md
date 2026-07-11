# 사전 검수 — math.functions-and-differentiation (챕터3 flow 전면 재저작)

- **검수일**: 2026-07-07 · **검수자**: content-reviewer(에이전트, 사전 심사) · **대상**: content_version 1 (status: in_review)
- **범위**: 6개 섹션 전부 `body.flow` 신규 저작(레거시 body_md → flow 전환) + 신규 frames viz 5종(15프레임) + notes.md
- **선행 검수 대비**: 2026-07-04 검수(레거시 easy/master 버전) 대상. 당시 사람판단 플래그 #1(평서체 vs 경어체 트랙 혼용)은 **해소** — 신규 flow는 전 구간 ~습니다체.

## 판정: **통과 (사람 검수 준비됨)** — 반려 0건 · warning 2건 · 사람 판단 플래그 2건

---

## 1. 형식 게이트 (재확인) — 통과
- 블록 type 전부 `text|visual|formula|code` 중 하나. 블록 수 6/7/7/8/7/5 = notes.md 명시와 일치.
- 모든 `text.body_md`·`visual.body_md` 비어있지 않음. flow-레거시 배타(§8-13-1): body 직속 `body_md`/`media`/`summary`/`code_illustration` **없음** ✓.
- `visual.viz` 5종 전부 index.json 실재. dangling 참조 0.
- `formula.katex` 4종 순수식(`$` 없음), note/plain/vars 산문 속 수식 `$...$` 래핑 확인, 생짜 TeX 0.
- `code.code` 6종 AST 파싱 가능 + `explanation_md` 존재 + `static_output` 문자열.
- frames 5종: states≥1(전부 3), default_state 실재, frame 확장자 `.webp`, alt 전부 존재, label 전부 존재(states≥2), source `src/*.py` 실재. clips 미사용.
- **GIF 0** (트리 전체) ✓.
- 제한 스타일 스팬 §8-16: 스팬 2개 — `<span data-color="emphasis">`(§2), `<span data-color="primary">`(§3). 둘 다 enum 실재, `style=`/`<font>`/원시 hex 0 ✓.
- 산문 ~습니다체 일관(정규식 스캔 결과 이다체/반말 종결 0).

## 2. code 블록 static_output 실측 — 6/6 바이트 일치
전체 6개 code 블록을 python3로 실행해 static_output과 바이트 비교, **전부 일치**:

| 섹션 | 핵심 출력 | 일치 |
|---|---|---|
| §1 model-is-a-function | `y=0.3x-0.6` 붕괴 + linear/relu 3점 대조 | ✓ |
| §2 chain-rule | `dy/dx=[6, 45.5625, 192]`(x=1에서 6) | ✓ |
| §3 partial/gradient | `f(2,3)=12.0`, `grad=[12. 4.]`, `approx=12.0003` | ✓ |
| §4 jacobian/hessian | `f(x)=[5. 6.]`, `J=[[4. 1.][3. 6.]]` | ✓ |
| §5 gradient-check | `analytic=[12. 4.]`, `numeric=[12.00003 4.]`, `diff=3.00e-05` | ✓ |
| §6 backprop | `forward h=2.0 y=6.0`, `backward grad_w1=3.0 grad_w2=2.0` | ✓ |

## 3. frames 육안 검증 (15프레임) — 통과
- 15프레임 전부 화이트 캔버스·단일 블루(#0066cc)·회색 보조만. 한글 tofu **없음**(도형 내 텍스트는 전부 영문/수식으로 처리 — Korean 미사용).
- 라벨·alt ↔ 실제 그림 일치:
  - `activation-necessity`: linear=직선 y=0.3x-0.6, relu=x∈{-2,0,2} 꺾임 봉우리, compare=회색점선+파란곡선 겹침. body_md의 꺾임 지점과 정합.
  - `chain-rule-relay`: 점 개수 1→2→6 증폭, 배지 g'(x)=2·f'(u)=3, total에 `dy/dx=f'(u)g'(x)=3×2=6`. 진행 배지 1/2·2/2.
  - `gradient-direction`: x²+y² 등고선, 점(1.5,1.0), east=3.0·north=2.0·gradient=(3.0,2.0) 대각(평행사변형), 등고선 수직 방향 정합.
  - `hessian-curvature`: convex(H=[[2,0],[0,2]], λ=+,+)·saddle(H=[[2,0],[0,-2]], λ=+,-)·concave(λ=-,-). 곡면 형태·부호 정합.
  - `secant-to-tangent`: 할선 기울기 3.5/2.6/2.15(h=1.5/0.6/0.15), 접선 2.0. h 축소에 따라 할선→접선 수렴 정합.
- src `.py` 소스 5종 팔레트 상수(CANVAS/INK/PRIMARY/MUTED) 정확, 수치(A=0.3,B=-0.6 / GX=3,GY=2 / tangent=2.0 등)가 프레임·body_md와 일치. 소스↔프레임 정합.
- (경미) saddle 프레임의 "saddle" 라벨이 곡면 임계점 마커와 살짝 겹쳐 가독성 약간 저하 — 반려 아님.

## 4. 손계산 앵커 일관성 대조 — 통과 (핵심 확인)
챕터 공통 앵커 **f(x,y)=x²y @(2,3), ∇f=(12,4)**:
- **§3**: grad=(12,4), 전방차분(h=1e-4) 12.0003 ✓
- **§5**: analytic=[12,4], numeric(h=1e-5)=[12.00003, 4], max diff 3.0000081e-05 ✓
- 두 절의 ∇f=(12,4)가 동일 함수·동일 점에서 일관. h만 다른 두 수치미분(12.0003 vs 12.00003)도 각각 정확.
- **§6**은 x²y가 아니라 §2 연쇄법칙 앵커(기어비 2×3=6)를 회수: y=w2·(w1·x), forward y=6, backward grad_w1=3·grad_w2=2 — §2 relay 프레임(3×2=6)과 결속 ✓.

## 5. §6 종합 섹션 절 번호 인용 — 통과
§6 두 번째 text 블록이 1~5절을 순서대로 인용, 실제 섹션 제목·순서와 1:1 일치:
1절 모델은 함수다 / 2절 합성함수와 연쇄법칙 / 3절 편미분과 gradient / 4절 Jacobian과 Hessian / 5절 gradient check. 오인용 0.

## 6. 교육 품질 (quality-gates §5 math flow) — 통과
- **[시각→설명] 교차 리듬**: 5개 섹션 각 visual 블록 아래 body_md가 그 시각자료를 실제로 해설("위 그림에서…", 버튼 상태별 지시). 무관 산문 0.
- **깊이 적정**: 리서치 전개(엄밀 증명·논문 세부) 잔존 없음. 선행 검수의 master 유도(극한 정의·코시–슈바르츠·Taylor 오차·레이아웃 유파)가 flow 재저작에서 실무 직관 수준으로 적절히 하향 — "쉽게 풀어주는 동영상" 톤 충족.
- **콘텐츠 축 ①~⑤ vs notes.md 대조**: 섹션별 사유와 실제 flow 일치. ③(수학 vs 코드 표기) 각 절에 전용 text 블록 존재(model(x)/nn.Sequential, autograd loss.backward(), .grad, jacobian(), 유한 h). §6 ③생략 사유("새 표기 없음") 타당.
- 오개념 위험 없음. 개념↔코드 정합(code 블록이 직전 formula/개념을 정직히 환원).

---

## warning (반려 아님)
1. **§6 visual 0개** (게이트 §8-13 warning): 종합/회수 섹션으로 의도된 순수 서사 — notes.md 명시. 검수 승인. 다만 §6 서두 3연속 text 블록(도입+5절 불릿 회수+효율 설명)은 "글 벽" 경계선 — 사람 검수자가 길이 체감 확인 권장.
2. **레거시 HTML viz 3종 warning** (게이트 §8-15): `tangent-slope`·`chain-rule-pipeline`·`gradient-field`가 index.json에 잔존(interactive/animation). flow에서 참조 해제됨(고아). 아래 사람 판단 플래그 참조.

## 사람 판단 필요 플래그
1. **레거시 HTML viz의 `bound_section` 잔존 — 이중 렌더 리스크(중요)**: 고아 3종이 여전히 `bound_section`으로 flow-이관 섹션(gradient-check·composite-…·partial-…)을 가리킴. **프론트가 flow의 `visual.viz`만으로 렌더하는지, 아니면 index.json `bound_section` 자동 바인딩으로도 렌더하는지 확인 필요** — 후자라면 같은 섹션에 frames와 레거시 HTML이 동시 노출됨. 안전 조치는 3종의 `bound_section` 제거 또는 index 항목 deprecated 표기. (frames 참조 자체는 dangling 0으로 정상.)
2. **§4 첫 visual 위치**: Jacobian 도입이 text→formula→text→code(4블록) 후에야 첫 visual(hessian-curvature) 등장. 글 벽은 아니나(formula·code가 분절) 챕터 내 유일하게 시각 진입이 늦음 — 리듬 체감 사람 확인 권장.

## notes.md 경미 불일치 (콘텐츠 결함 아님 — 문서만)
- notes.md line 5: 앵커가 "3·4·5절 관통 + Hessian=[[6,4],[4,0]]"이라 기술하나, **렌더 §4는 x²y 앵커를 쓰지 않음**(Jacobian은 [x0²+x1, 3x0x1], 곡률 viz는 z=x²±y²). 실제 앵커 공유는 §3·§5(∇f=(12,4))이고 §6은 §2 기어비 앵커. 중심차분 12도 §5 코드엔 없음(전방차분만). notes 서술만 소폭 갱신 권장 — 렌더 콘텐츠는 내부 일관.

## 사람 검수자 요약 (3줄)
1. 형식 게이트·code 6/6 바이트 실측·frames 15/15 육안 전부 통과, 앵커 수치 사슬(§3·§5 ∇f=(12,4), §6↔§2 6) 일관 — 반려 0.
2. flow 재저작으로 이전 검수의 어체 혼용 플래그 해소(전 구간 ~습니다체), 깊이·[시각→설명] 리듬·콘텐츠 축 커버리지 §5 기준 충족.
3. 확인 요청: (a) 레거시 HTML 3종 `bound_section` 잔존의 프론트 이중 렌더 여부, (b) §6/§4 리듬 체감, (c) notes.md line 5 앵커 서술 갱신.
