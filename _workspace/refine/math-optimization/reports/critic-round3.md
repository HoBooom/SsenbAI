# 수학 for 인공지능 4장 개선 검증 — Round 3

## 판정: PASS

Round 2의 유일 결함인 Momentum 관성 계수의 JSON escape 회귀가 해소됐습니다. 반려 형태의 단일 역슬래시는 독립 mutation에서 다시 U+0008 BACKSPACE를 만들었고, 현재 원시 JSON의 이중 역슬래시는 파싱 뒤 정상 LaTeX `\beta=0.9`로 왕복됩니다. R1·R2에서 해소한 핵심 결함과 보호 항목도 모두 유지됐으며, 이번 변경이 만든 새 학습 훼손은 찾지 못했습니다.

## 이전 아쉬운 점 해소·회귀표

| 이전 아쉬운 점 | R3 판정 | 직접 확인한 근거 |
|---|---|---|
| R2: §3 Momentum의 `\beta`가 JSON `\b`로 해석돼 U+0008+`eta`가 됨 | **해소** | 현재 원시 bytes는 `$\\beta=0.9$`, JSON 파싱 결과는 `$\beta=0.9$`이며 비허용 제어문자가 없습니다. 반려 mutation은 `$\x08eta=0.9$`를 재현해 검사가 결함을 실제로 가릅니다. |
| R1: §2 표본 처리량을 실제 속도로 확정함 | **해소 유지** | TL;DR·두 visual 해설·흔한 오해·마무리가 표본 수와 벽시계 시간을 구분합니다. `더 빠릅니다` 단정은 0건입니다. |
| R1: Momentum fixture 변경·최저점 표식 소실 | **해소 유지** | 시작 `(4.5,1.0)`, `lr=0.009`, `beta=0.9`, 15스텝, 최저점 별·minimum·끝점·손실이 유지됩니다. 독립 결과 `(-0.0249740947,-0.0948956561)`, 손실 `0.2257533443`이 본문·화면과 일치합니다. |
| R1: §5 TL;DR이 `decoupled L2 penalty`를 제3의 계산으로 만듦 | **해소 유지** | 첫 요약·중심 본문·자산이 L2 penalty와 AdamW decoupled weight decay라는 두 계산으로 일치합니다. 금지 문구는 0건입니다. |
| R1: Diffusion 격자의 역할·갈림 변수가 화면에 없음 | **해소 유지** | `x₀`, 정답 `ε`, 입력 `xₜ`, 예측 `ε̂`와 fixture `0.8/-0.4/0.64/0.4`가 생성물 DOM에 유지됩니다. |

## 직전 확정본 대비 diff 요약 (직접 확인한 것)

- 대조 자료는 `critic-round2.md`, `author-round3.md`, 현재 staging 6개와 visible 자산 13개입니다. 별도 R2 snapshot은 없으므로 R2 보고서가 기록한 원시·파싱 문면과 현재 §3 flow 3을 직접 대조했습니다.
- R2의 원시 `... $\beta=0.9$ ...`는 현재 `... $\\beta=0.9$ ...`이며, 파싱 결과는 U+0008+`eta`에서 정상 `\beta`로 바뀌었습니다. 현재 6개 staging의 `body_md`·`explanation_md`·`note`·`plain`에는 줄바꿈·탭·캐리지리턴 외 U+0000~U+001F 제어문자가 0건입니다.
- 저자 보고가 수정하지 않았다고 한 나머지 보호 상태는 현재 파일에서 유지됩니다. §1·§4는 `concept.json` section 객체와 완전 동일하고, 블록 수는 24/30/30/30/28/32, visible visual은 2/2/2/2/2/3, collapse는 0/0/0/0/0/0입니다.
- visible 자산은 13개, 상태 수는 `3/3/3/3/2/3/2/3/2/2/4/3/1`입니다. index는 17항목(`interactive=14, frames=1, animation=1, plot=1`), visible 항목의 `sandbox.max_height_px`는 모두 600입니다. 기존 frames 37개와 `.v2-frames.py.bak` 13개도 남아 있습니다.
- R2와 같은 측정 관례에서 §3의 주 흐름은 정상 `\beta`의 역슬래시 한 글자가 복구돼 5,894자이고, 나머지는 4,614/5,565/5,215/5,237/6,023자입니다. visual 2/2/2/2/2/3을 포함한 추정은 약 9.7/11.3/11.8/10.7/10.7/13.0분, 장 평균 11.2분입니다.

## 접힘 통독 검사 (접힌 내용 없이 학습 목표에 도달하는가)

- 6개 절 모두 collapse가 0개라 접기를 열지 않는 경로와 전체 경로가 같습니다.
- §3의 첫 Momentum visual 해설에서 학습률 `0.009`, 관성 계수 `\beta=0.9`, 15스텝이 서로 다른 역할로 정상 표기되고, 바로 뒤 formula 블록의 `\beta` 정의와 이어집니다.
- §2의 표본 수/실제 시간 구분, §3의 Momentum/AdamW, §5의 L2/AdamW, §6의 optimizer/scheduler/epoch 구분이 주 흐름만으로 완결됩니다. 접기 없이 장의 학습 목표에 도달합니다.

## 하류 인용 보존 확인

- §2가 부르는 §1의 gradient 반대 방향, §3이 부르는 현재 gradient만 보는 기본 경사하강, §5가 부르는 최적화와 일반화의 차이, §6이 회수하는 mini-batch·AdamW·schedule·clipping·regularization 앵커가 모두 남아 있습니다.
- §3의 decoupled weight decay 예고는 §5의 L2 penalty/AdamW 구분으로 이어지고, §6의 `2절의 iteration/epoch 정의` 역참조도 §2의 바깥 epoch/안쪽 iteration 설명과 일치합니다.
- R1·R2에서 제거한 속도 단정·기계적 중복·잘못된 제3항·중복된 다음 장 문장을 하류 절이 호출하는 사례는 없습니다.
- §6의 확률·통계 장 연결은 한 번만 남았고 mini-batch 추정·diffusion sampling·정책 선택의 세 앵커가 보존됐습니다.

## 시각자료 게이트 (13개 HTML 전 상태)

- **수학·결정론**: `mathcheck`를 12개 `*-states.html`과 `config-to-loop-map.html`에 실행해 합계 13/13 통과했습니다. 경로 C 8개와 경로 A 5개를 `/private/tmp`에 독립 재생성한 뒤 현재 HTML과 SHA-256을 대조해 13/13 동일했습니다.
- **핵심 재계산**: Momentum recurrence와 diffusion 산술을 생성 함수와 별도로 계산해 각각 끝점·손실과 `0.4`를 확인했습니다.
- **상태·본문 라벨**: 12개 다상태 자산은 `visual.body_md`의 `**[라벨]**`과 버튼 문면이 전건 문자 일치합니다. 단일 상태 config map도 버튼과 화면이 같은 상태입니다.
- **상태 격리·접근성**: 13개 모두 비활성 `.frame`을 `display:none`으로 감추고 활성 frame만 노출합니다. 모든 버튼에 `data-en`·`aria-pressed`, 모든 frame에 `role=img`·상태별 `aria-label`이 있습니다. `Math.random`, `Date.now`, range/free input은 없습니다.
- **스케일·색**: 경로 C 자산은 자산별 전 상태 viewBox가 동일하고 Momentum·gradient clipping은 equal aspect입니다. 두 §6 자산의 `scheduler.step()`은 같은 primary blue입니다.
- **13자산 쌍 검사**: 78쌍을 fixture·seed·라벨·색·본문 결론 선공개 기준으로 다시 대조했습니다. 새 극성·색·fixture 충돌은 찾지 못했습니다.
- **360/tablet/desktop·잘림·레이아웃 점프**: R1에서 로컬 `file://` 렌더가 브라우저 보안 정책에 막혔고 리더 지시에 따라 우회하지 않았습니다. 실제 폭별 `scrollHeight`, 스크린샷, 전환 전후 픽셀 위치는 **렌더 미확인**입니다. 정적 확인상 index 높이 600, 경로 A flex-wrap·좁은 폭 min-height, 경로 C 동일 viewBox가 유지돼 소스에서 확정되는 잘림·점프는 찾지 못했습니다.

## 결함 10유형 재검사

1. **본문 주장이 그림에서 거짓 — 해소 유지**: Momentum의 fixture·경로·끝점·손실과 이를 설명하는 정상 `\beta=0.9` 문면이 일치합니다.
2. **목록 판본 어긋남 — 없음**: §5의 첫 요약·중심 본문·자산은 같은 두 계산을 구분합니다.
3. **인용 문자열이 화면에 없음 — 없음**: Momentum minimum과 diffusion `x₀/ε/xₜ/ε̂`가 화면 DOM에 있습니다.
4. **결론을 가르는 변수가 화면에 없음 — 없음**: Momentum 끝점·손실과 diffusion fixture가 화면에 노출됩니다.
5. **고정 높이 잘림 — 렌더 미확인**: 정적 선언에서 새 위험은 찾지 못했지만 실제 폭별 브라우저 측정은 수행하지 못했습니다.
6. **같은 문자열의 색 충돌 — 없음**: 두 §6 자산의 scheduler가 같은 색 문법을 유지합니다.
7. **무출처 빈도·최상급 — 새 재발 없음**: R3는 수식 escape 한 곳만 바꿨고 기존 범위 제한 문면을 건드리지 않았습니다.
8. **순서 없는 것에 순서 주장 — 없음**: 실제 계산 순서와 비교 상태의 구분이 유지됩니다.
9. **자산 간 상호작용 — 없음**: 13개 자산 78쌍과 body↔자산 연결에서 새 충돌이 없습니다.
10. **“반영했다”가 실제로 반영됐는가 — 일치**: 원시 bytes·파싱 문자열·반려 mutation·현재 전수 제어문자 검사에서 R3 보고가 성립합니다. mathcheck·보호 항목 보고도 현재 파일과 일치합니다.

## 아쉬운 점

학습을 실제로 망가뜨리는 새 결함은 찾지 못했습니다.

## 남은 관찰 (PASS 사유 아님)

- visible 13개 버튼의 영어 원문 `data-en`은 유지됐지만 index의 `label_en`·`alt_en`은 0건입니다. 현재 한국어 학습 경로를 직접 망가뜨리지는 않아 판정 근거로 세지 않았습니다.
- §2·§3·§5·§6의 주 흐름 문자 수는 권장 5,000자를 넘지만 장 평균 추정은 11.2분으로 목표 대역입니다.
- 360/tablet/desktop 실제 렌더는 미확인입니다. 이 미확인은 PASS 사유가 아닙니다.

## 자가신고 11건에 대한 판단

| # | 자가신고 | 판단 |
|---:|---|---|
| 1 | §3 flow 3의 JSON 문자열 한 곳만 수정 | **현재 결과 일치** — R2 보고서의 반려 문면과 현재 문면 사이에서 해당 escape만 달라짐; 별도 R2 snapshot 부재는 위에 명시 |
| 2 | 원시 `$\\beta=0.9$`가 파싱 뒤 `$\beta=0.9$` | **일치** — bytes와 `json.loads` 결과 확인 |
| 3 | staging 다른 블록·자산·index·생성 소스 무변경 | **보호 결과 일치** — 블록·상태·index 불변식과 독립 재생성 해시 확인 |
| 4 | 비허용 U+0000~U+001F 제어문자 0건 | **일치** — 6개 staging의 대상 문자열 전수 검사 |
| 5 | 반려 단일 역슬래시 mutation은 U+0008, 현재는 정상 왕복 | **일치** — 두 입력을 독립 파싱해 상반 결과 확인 |
| 6 | §1·§4 객체 exact | **일치** — `concept.json`과 객체 비교 |
| 7 | `mathcheck` 13/13 | **일치** — 12/12와 config 1/1로 독립 실행 |
| 8 | Momentum fixture·끝점·손실 유지 | **일치** — 소스·화면·본문·독립 recurrence 대조 |
| 9 | R1/R2 해소한 여섯 축 유지 | **일치** — 속도, Adam, L2/AdamW, 루프 위치, diffusion 라벨, beta escape 전건 확인 |
| 10 | visible 상태 수와 index 17항목 유지 | **일치** — 상태 수와 type 분포 재계산 |
| 11 | frames/webp/백업 보존 | **일치** — frames 37개와 `.v2-frames.py.bak` 13개 존재 확인 |

## 잘 된 점 (되돌리지 말 것)

- §3 Momentum visual 해설의 원시 JSON `$\\beta=0.9$`와 파싱 뒤 정상 LaTeX `$\beta=0.9$`; 비허용 제어문자 0건.
- §1·§4 PASS 객체와 GD `2.000/0.800/0.320/0.128`, lr `0.1/0.3/1.1`, clipping `[0.6,-0.8]`·`[6,-8]`·`max_norm=1.0` 보호 판본.
- §2의 TL;DR·두 자산·흔한 오해·마무리 전 구간에서 `표본 처리량 ≠ 갱신 빈도·벽시계 속도`를 일관되게 유지한 수정분.
- Momentum의 `lr=0.009`, `beta=0.9`, 15스텝, 최저점 별·minimum, 실제 끝점·손실, 4×4 상태전이행렬 reference.
- §3의 실제 Adam EMA·bias correction·epsilon·전체 학습률 식과 §3→§5의 decoupled weight decay 연결.
- §5 첫 요약·중심 본문·ridge 자산의 L2 penalty/AdamW decoupled weight decay 구분.
- Diffusion 화면의 `x₀`, 정답 `ε`, 입력 `xₜ`, 예측 `ε̂`, fixture 값과 “정답 노이즈를 직접 만들었기 때문에 안다”는 결론.
- §6의 optimizer/scheduler 별도 호출, clipping 위치, epoch 범위, scheduler primary 색 문법.
- 상태 버튼과 본문 라벨 전건 일치, 비활성 상태 `display:none`, 전 상태의 `data-en`·`aria-pressed`·`role=img`·`aria-label`.
- 수학 선언 13/13 통과, 재생성 SHA-256 13/13 일치, 기존 frames·webp·v2 소스의 이력 보존.
- §3·§6의 기계적 중복 제거와 절 사이 연결·확률통계 장 다리의 단일 보존.
