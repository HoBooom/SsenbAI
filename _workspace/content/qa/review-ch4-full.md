# 사전 검수 — math/optimization (챕터4) flow 전체 재저작

- 대상: `_workspace/content/math/optimization/concept.json`(6섹션 전부 flow) + `visualizations/index.json`(신규 4 frames viz) + `notes.md`
- 심사일: 2026-07-07 · 검수 근거: quality-gates §1·§5, math-track.md, content-schema §3.2·§6.1·§8-13~16
- **판정: 조건부 통과(반려 0). 사람 검수 큐로 진행 가능** — 아래 warning 1건 + 사람 확인 포인트 3건 첨부.

---

## 1. 형식 게이트(자동 재확인) — PASS

- 블록 type 전부 `text|visual|formula|code` · text/visual `body_md` 비어있음 0 · code AST 파싱 6/6 OK · framework 전부 numpy.
- `formula.katex` 7개 전부 순수식(`$` 없음). `note`/`plain`/`vars[].meaning`·text/visual 산문의 수식 조각 `$...$` 래핑 확인 — 생짜 TeX 노출 0.
- flow-레거시 배타: 6섹션 모두 flow 존재, `body_md`(flow 밖)·`media`·`summary`·`code_illustration` 공존 0.
- frames 정합: 4 신규 viz의 `states`/`default_state`/`frame`(.webp 실재·비어있지 않음)/`alt`/`label`/`source`(`src/*.py` 실재) 전부 충족. 12개 프레임 파일 모두 존재(11~34KB). `.gif` 0.
- **WARNING 1건(반려 아님)**: `ai-connections`(§6) visual 블록 0개. 종합 섹션 원칙(notes.md line 18 명시) — 게이트 warning 규정에 부합, 검수 통과.

## 2. code 블록 static_output 실측 — 6/6 바이트 일치

실제 python3(numpy 2.2.6) 실행 결과가 `static_output`과 정확히 일치:

| 섹션 | 실측 = static_output |
|---|---|
| §1 gradient-descent | `step1..4: 2.000/0.800/0.320/0.128` ✓ |
| §2 sgd-and-mini-batch | `full-batch w=0.018, evals 6,000,000` / `mini-batch w=-0.019, evals 5,120` ✓ |
| §3 momentum-and-adam | `5: +3.03/+3.48, 10: +2.04/+1.64, 15: +1.37/-0.02` ✓ |
| §4 lr-schedule-and-clipping | `lr 0.0960/0.2880/0.4800/0.3142/0.0019` + `calm/cliff norm 1.0` ✓ |
| §5 regularization | `no decay 27.5 / with decay 0.3` ✓ |
| §6 ai-connections | `하강 0.320 / 상승 2.872` ✓ |

- **§2 고정 시드 재현성**: `np.random.default_rng(42)` — 연속 2회 실행 동일 결과, static_output과 일치. 결정론 확보됨(랜덤 사용은 notes.md line 14의 문서화된 예외 — SGD 노이즈가 개념 핵심).
- **§5 frame↔code 데이터 정합**: 소스가 `default_rng(0)`로 생성하는 10개 관측점이 concept 코드 블록의 하드코딩 y 배열과 4자리까지 동일(max diff 4.8e-5). 두 경로 모두 max|coef| 27.5/0.3 산출 — "완전히 똑같은 데이터" 서술 정직함.

## 3. frames 육안 검증 — 9프레임(신규 4 viz) PASS

- 팔레트: 4개 소스 전부 `#ffffff/#1d1d1f/#0066cc/#86868b` 상수 고정, 렌더 이미지 육안으로 화이트 캔버스·단일 블루·흑축·회색 보조 확인. 한글 tofu 0(프레임 내 텍스트는 영문 — §1 gd-lr-frames와 동일 관례, 챕터 일관).
- **sgd-noise-tradeoff-states**(3상태): full-batch 6걸음 매끈 / mini-batch 40걸음 지터 / compare 겹침 1,172× 절감 — 라벨·alt·본문 해설 일치, 학습포인트(걸음↑ 계산↓ 역설) 전달됨.
- **momentum-smoothing-states**(2상태): plain-gd 26걸음 지그재그(바닥 못 미침) / momentum 15걸음 매끄러운 가속(바닥 도착). **수치 안전성 확인** — 소스 주석대로 lr=0.038 < 2/50=0.04 경계, 경로 유계(발산·nan 없음).
- **lr-schedule-shape-states**(2상태): constant(좌 lr=0.98 평평, 우 지그재그 end w=1.32) / warmup-cosine(좌 웜업 상승→코사인 하강, 우 end w=0.00) — 좌우 2패널 병치, code peak=0.48·warmup=5와 정합.
- **regularization-smoothness-states**(2상태): no-decay 삐죽(max|coef|27.5, 10점 관통) / with-decay 매끄러움(0.3) — code·본문과 정합.

## 4. 교육 품질(§5) — PASS

- **[시각→설명] 교차 리듬**: 4개 개념 섹션 모두 visual 블록에 그 시각자료를 실제로 해설하는 `body_md`("위 그림의 버튼으로…", 상태별 수치 언급). 무관 산문 0. 글 벽 없음.
- **깊이 적정**: 리서치 깊이(엄밀 수렴 증명·논문 세부) 없음. Adam/AdamW·warmup·clipping·weight decay를 실무 감각+기하 직관("좁고 긴 계곡", "0쪽으로 당기는 고무줄") 수준으로 전개.
- **콘텐츠 축 커버리지**(notes.md 대조): 모든 섹션이 ①개념 ②AI연결 ③수학vs코드 표기차(특히 강조 축 — $\frac1N\sum$↔DataLoader, 재귀식↔옵티마이저 캡슐화, $\eta_t$함수↔scheduler 객체, $+\lambda\lVert w\rVert^2$↔`weight_decay=`) ④코드 시연 ⑤실무 활용을 자연스럽게 다룸. 억지 적용·사유 없는 누락 없음.
- **어체**: 학습자 노출 산문 전부 ~습니다체 통일.
- **오개念 위험**: 낮음. notes.md 검수포인트 3건 대조 — (1) LLM 레시피 수치(batch256/lr3e-4/AdamW/warmup2000/cosine/clip1.0/wd0.1) 현실적 ✓ (2) PPO ratio clipping과 gradient clipping 혼동 없음(§6은 RL을 부호 반전으로만 서술, ratio clipping 미언급) ✓ (3) 얕은 웅덩이 탈출은 '직관/보너스'로 한정, 형식 주장 아님 ✓.

## 5. 챕터 전체 일관성 — PASS

- **§6 종합 회수 정확**: 절 번호↔주제 대조 전부 일치 — batch_size→2절(sgd), lr→1절(gradient-descent), AdamW→3절(momentum-and-adam), warmup+cosine→4절(lr-schedule), grad_clip→4절, weight_decay→5절. 실제 섹션 id 순서와 정합.
- **§3↔§5 AdamW 중복 없음**: §3은 "위치 하나 고친 개선판(5절에서 배웁니다)"로 짧게 예고, §5가 decoupled weight decay 본격 설명(원조 Adam의 벌점 왜곡→갱신 시 직접 감쇠). 적절한 상호참조, 중복 아님.
- **레거시 HTML viz 3종 참조 해제 안전**: gd-simulator·momentum-adam-race·lr-schedule은 어떤 flow의 `visual.viz`도 참조하지 않는 고아(index.json에 유예 보존, bound_section 메타만 존재). 프론트 `ConceptFlow.tsx`는 viz를 `block.viz` id로만 해석하고 `bound_section`으로 자동 바인딩하지 않음(코드 확인) — 학습자 미노출 확정.

## 반려 항목: 0

## Warning: 1
- §6 ai-connections visual 0개 — 종합 섹션 원칙(문서화됨), 게이트 warning 규정 부합. 검수 통과.

## 사람 검수 필요 포인트(판단 요청)
1. **§3 momentum: viz(plain-gd 26걸음) vs code(15걸음) 지평선 불일치** — code explanation은 "위 그림의 두 경로가 그대로 숫자로 나타난 것"이라 서술. momentum은 15걸음으로 정확히 일치하나, plain-gd는 viz가 26걸음까지 연장(code는 15걸음 x=1.37에서 종료). 겹치는 15걸음 수치는 정직하게 일치하고 교육 포인트 훼손 없음 — 표현상 미세 느슨함(반려 아님). "첫 15걸음" 명시 문구 추가 여부는 사람 판단.
2. **§2 code의 랜덤 사용(문서화된 예외)** — math-track §2 code 규칙은 "랜덤 금지"이나 SGD 노이즈가 개념 핵심이라 고정 시드로 결정론 확보(재현성·출력 일치 검증됨). 예외 허용 여부 최종 확인.
3. **프론트 콘텐츠 사본 미동기화(파이프라인 이슈, 저작 결함 아님)** — `frontend/src/content/math/optimization/concept.json`은 §1만 flow, §2~§6은 여전히 레거시 body_md. `_workspace`(진실원천) 재저작분이 프론트 렌더 사본으로 아직 동기화되지 않음. viz index 사본에도 신규 4 frames viz 미반영 가능성. 발행 전 seed/sync 필요 — 사람 검수와 별개로 파이프라인에 플래그 요망.
