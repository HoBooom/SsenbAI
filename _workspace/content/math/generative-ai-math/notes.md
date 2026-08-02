# 저작 노트 — math.generative-ai-math (개념 전용 레슨, 신규)

- **개념 전용 레슨**(content-schema §3): notebook.json·binds_cells 미사용. 섹션 6개는 curriculum.json의 sub_topics를 그대로 승격(id 케밥, title 동일).
- **신규 저작**: 레거시 body_md 없이 처음부터 `body.flow` [시각→설명] 표준으로 저작(math-track.md).

## 6/6 섹션 완료 (2026-07-07)

- **§1 distribution-and-latent-variable(8블록)**: 생성=$p(x)$ 흉내+샘플링, latent variable $z$=저차원 요약. $p(x)=\int p(x|z)p(z)dz$ marginal 적분 불가 ↔ 코드는 sampling으로 근사(확률 챕터 회수). **frames `latent-to-data-mapping-states`**(2상태: latent(단순 구름)/data(초승달)).
- **§2 vae-and-elbo(9블록)**: 인코더 $q(z|x)$·디코더 $p(x|z)$, ELBO=재구성−KL(정보이론 챕터 KL divergence 재사용). reparameterization trick $z=\mu+\sigma\odot\epsilon$이 미분 가능한 샘플링을 만듦(최적화 챕터 경사하강과 연결). **frames `vae-reparam-states`**(2상태: dist-only/reparam-samples).
- **§3 gan-overview(8블록)**: 생성자 G(위조범) vs 판별자 D(감별사) minimax 게임, 균형=가짜분포=진짜분포. "동시 최적화"(수식) ↔ "번갈아 최적화"(코드). mode collapse 언급, diffusion(§4)이 현재 주류임을 시대적으로 위치. **frames `gan-convergence-states`**(3상태: early(gap 3.4)/mid(gap 1.5)/late(gap 0.01)).
- **§4 diffusion-and-noise-schedule(7블록)**: forward $x_t=\sqrt{\bar\alpha_t}x_0+\sqrt{1-\bar\alpha_t}\epsilon$ 스케줄 테이블 사전계산+인덱싱, reverse=학습 대상. linear vs cosine schedule. **frames `diffusion-forward-noising-states`**(3상태: clean/mid(SNR≈4)/noise(SNR≈0)).
- **§5 score-matching-and-sde-ode(8블록)**: score=$\nabla_x\log p(x)$ — 최적화 챕터 경사하강의 정반대 방향(경사 상승)으로 명시 연결. SDE(확률적)/ODE(결정론적, DDIM) 샘플링 트레이드오프. **frames `score-field-states`**(2상태: single(중심 수렴)/mixture(봉우리 분기)).
- **§6 ai-link-generation-common-math(5블록, 종합)**: 1~5절 인용 회수, "분포 학습+잠재공간+샘플링" 공통 뼈대로 이미지(Stable Diffusion)·텍스트(LLM sampling — 확률 챕터와 연결)·음성·영상 생성을 조망. 수학 트랙 9챕터 전체를 마무리. 시각자료 미부착(종합 섹션 원칙).

모든 code 블록 static_output은 실제 python3 실행 결과와 바이트 일치 확인(일부 섹션은 결정론 요건상 고정 시드 사용). 프론트 미러 동기화는 sync-viz-assets.py로 완료 예정.

## 가독성 리듬 표준 확산 적용 (2026-07-09)

- **적용 표준**: math-track.md §2b "가독성 리듬 표준"(2026-07-09 확정, 챕터1 readability-pilot 정본). 도입 훅 콜아웃 + `### 소제목` 독립 블록 분할 + `> **한 줄 정리**` 콜아웃 + 비유 원칙(정의 선행·섹션당 1개·1:1 대응 명시·수학 용어 착지).
- **바이트 보존**: visual/formula/code 블록 전 필드(viz·caption·body_md / katex·note·plain·vars / code·explanation_md·static_output)를 원본에서 그대로 이식(자산 지문 6/6 섹션 일치 검증). text(산문)만 재구성. 섹션 top 필드(id·title·citations·katex)·schema_version 무변경.
- **블록 분리 하드 규칙 준수**: 소제목·콜아웃은 독립 text 블록, 일반 산문 블록에 `###`/`>` 혼입 0건(검증 통과).

| 섹션 | 블록 | 소제목 | 정리 | 도입 훅 | 대표 비유(1개) |
|------|------|--------|------|---------|----------------|
| §1 distribution-and-latent-variable | 8→15 | 4 | 2 | O | 손잡이 = latent 성분 |
| §2 vae-and-elbo | 9→16 | 4 | 2 | O | 바닥(ELBO)/천장($\log p(x)$) |
| §3 gan-overview | 8→15 | 4 | 2 | O | 위조범/감별사 = G/D |
| §4 diffusion-and-noise-schedule | 7→13 | 3 | 2 | O | 다이얼 = noise schedule |
| §5 score-matching-and-sde-ode | 8→15 | 4 | 2 | O | 나침반 = score 방향 |
| §6 ai-link-generation-common-math(종합) | 5→11 | 4 | 1 | O | (없음 — 종합 섹션) |

- 훅 라벨은 `<span data-color="emphasis">` 강조색 스팬 고정. 종합 섹션(§6)은 정리 콜아웃 1개(0~1 원칙). 각 섹션 대표 비유는 정의 선행 + 1:1 대응 명시 + 수학 용어 착지 문장으로 재작성(기존 산문의 이중 비유·이야기 확장은 정확한 서술로 대체 — 예: §1 '제비뽑기'·§4 'TV 지지직'·§5 '안개 낀 벌판 시장' 제거, §2 '주사위'·'벽' 축소).
- 분량 원칙 준수: 훅 추가분만큼 중복 서술 정리(각 섹션 말미 '기억할 한 문장'은 종결 정리 콜아웃으로 흡수).

## 2026-07-18 §9.1~9.6 개선본 이관 (ssenbai_학습자료)

conversion-spec(2026-07-18 리더 배포)에 따라 6개 절 전체를 개선 md 기반 flow로 재저작하고, md 설계 메모 16개를 frames 시각자료로 렌더했다. 섹션 id·katex·citations 보존, title은 md `#` 제목 기준으로 교체.

### 섹션별 콘텐츠 축 ①~⑤
- **§1 distribution-and-latent-variable(28블록)**: ①생성=분포 학습 도입 ②훅(Stable Diffusion/LLM)+보간·편집 장면 ③"수학의 적분 vs 코드의 샘플링" 산문 ④decode 샘플링 코드 ⑤잠재표현 편집 실무.
- **§2 vae-and-elbo(33블록)**: ①인코더/디코더 구조 ②Stable Diffusion latent 압축 ③"최대화(수식) vs 손실 최소화(코드)" 부호 반전 서술 ④reparam+KL closed-form 코드 ⑤복원-KL 균형 실무 포인트.
- **§3 gan-overview(33블록)**: ①두 신경망 경쟁 구조 ②이미지 생성 역사·diffusion 전환 ③"동시 최적화(수식) vs 번갈아 업데이트(코드)" ④toy 수렴 코드 ⑤학습률·정규화 튜닝 실무.
- **§4 diffusion-and-noise-schedule(34블록)**: ①forward/reverse ②Stable Diffusion·DALL·E·프롬프트 조건 ③"수학의 ∏ vs 코드의 cumprod 테이블" ④스케줄 테이블 코드 ⑤배치 임의 t 학습 관행.
- **§5 score-matching-and-sde-ode(34블록)**: ①score 정의 ②DDIM·sampler/solver ③"연속 방향장 vs 격자·신경망 근사" ④가우시안 score 코드 ⑤스텝 수·sampler 선택 실무.
- **§6 ai-link-generation-common-math(32블록, 종합)**: ①두 질문 뼈대 ②모달리티별 연결 ③표기 차이 축은 별도 소제목 없음(종합 섹션 — $p(x_t\mid x_{<t})$ ↔ `rng.choice(p=probs)` 대응을 code explanation에서 처리) ④next-token 샘플링 코드 ⑤"분해 질문 먼저" 실무 루틴.

### viz별 §4.0 (난점 → 표현 선택 → 상태 구성) — 16개
1. `data-manifold-states`(신규, 3상태): "생성=아무 픽셀 조합" 오해 → 2D 산점으로 공간 전체 vs 얇은 띠 대비 → random/manifold/sample.
2. `latent-to-data-mapping-states`(재렌더, 2상태): 저차원 점→복잡 데이터 변환 추적 → 색 유지 산점 → latent/data. 내용·상태 기존과 동일, 고정 캔버스로만 재렌더.
3. `vae-pipeline-states`(신규, 3상태): "인코더 출력=점" 오해 → data/latent 2패널 다이어그램 요소 누적 → encode/sample/decode.
4. `vae-reparam-states`(재렌더, 2상태): "직접 뽑기=노이즈 옮기기" 동치 심상 → 원점 ε 구름 + μ+σ⊙ε 이동 화살표(메모 ② 요구 반영해 상태 2 내용 교체) → dist-only/reparam-samples.
5. `gan-two-player-states`(신규, 3상태): GAN을 단일 모델로 보는 오해 → 박스-화살표 다이어그램, 상태별 경로 강조 → generator/discriminator/loop.
6. `gan-convergence-states`(재렌더, 3상태): 목표=분포 겹침 → 1D 밀도 곡선 + 최적 판별자 D*(x) 곡선·D=0.5선·판별 경계 추가(메모 ② "판별 경계와 D≈0.5 표시" 반영) → early(μ_g=0.0)/mid(2.5)/late(3.95).
7. `gan-mode-collapse-states`(신규, 2상태): "속이면 항상 좋은 생성" 오해 → 3-mode 밀도 vs 생성 샘플 히스토그램 → healthy/collapse.
8. `diffusion-forward-noising-states`(재렌더, 4상태): 단계별 분포 변화·원본 비중 감소 → ring 산점에 forward 공식 실측 적용, 본문 코드와 같은 스케줄·같은 t → t0/t200/t600/t999 (기존 3상태 t=0/144/999에서 md 메모의 4상태로 확장).
9. `noise-schedule-curves-states`(신규, 2상태): schedule=속도표 의미 → ᾱ_t 곡선 두 개 같은 축 + t=200/600 실측 마커(linear 0.66/0.03, cosine 0.90/0.34) → linear/cosine.
10. `diffusion-reverse-denoise-states`(신규, 4상태): forward/reverse 방향 혼동·"원본 암기 복원" 오해 → 이상적 denoiser 가정의 결정론 시뮬(잡음→ring 라디얼 투영) + 예측 노이즈 빼기 화살표 → t999/t600/t200/t0.
11. `score-field-states`(**기존 재사용**, 2상태): 메모 ①과 상태·내용이 사실상 일치(단일 가우시안 수렴 / 혼합 분기) — 실제 프레임 Read로 확인 후 재사용. 두 상태 픽셀 크기 동일(632×627)이라 재렌더 불요. index의 aspect_ratio를 실측 "1:1"로 정정하고 라벨만 한국어로 교체.
12. `score-noise-levels-states`(신규, 3상태): score가 노이즈 시간 t마다 다름 → 노이즈 합성 혼합분포(분산 σ²+σ_t²)의 해석적 score 벡터장 + 등고선 → low/mid/high.
13. `sde-ode-paths-states`(신규, 2상태): SDE/ODE를 방정식 이름으로만 아는 문제 → 같은 방향장(비등방 가우시안 score) 위 경로 비교: Langevin 3경로(시드 21/22/23) vs ODE 단일 곡선 → sde/ode.
14. `generative-common-map`(신규, 1상태): 모델 이름 파편화 → learn→sample 중심 흐름 + 위(VAE/GAN/DIFFUSION)·아래(TEXT/AUDIO/VIDEO) 가지 지도.
15. `next-token-temperature-states`(신규, 3상태): "LLM 생성=정답 맞히기" 오해 → 다음 토큰 확률 막대(실측: T=1.0 [0.60,0.30,0.10] / T=0.5 [0.78,0.20,0.02] / T=2.0 [0.47,0.33,0.19]) → base/sharp/soft.
16. `modality-shapes`(신규, 1상태): "형식이 다르면 수학도 다르다" 오해 → 토큰열·픽셀 격자·파형·프레임 스택 4모양 + 중앙 x~p(x) 허브.

모든 다중 상태 viz는 고정 캔버스 1280×720(bbox_inches 미사용 — conversion-spec §6.1), 프레임 내 한글 0건, vizstyle 팔레트(보조 accent ORANGE는 DESIGN.md 정의 범위 내). 전 프레임 Read 자가 검수 완료(겹침 3건 발견·수정 후 재렌더: vae-reparam μ 라벨/화살표, gan-two-player loop 화살표, generative-common-map·modality-shapes 캡션 겹침).

### code static_output 재검증
6개 code 블록 전부 `tools/viz/.venv/bin/python` 실행 출력과 **문자 단위 일치(PASS)** — c1(z/x 샘플링), c2(sigma/z/KL=0.7643), c3(1.6→3.689 수렴), c4(ᾱ 테이블 1.0/0.81/0.16/0.006), c5(score 3점), c6(토큰 샘플 5개). md의 코드가 이미 전부 결정론(시드 42/0/7 고정, c3·c4·c5는 난수 없음)이라 추가 손질 불요.

### md 원문과 달리한 점
- 훅 콜아웃을 첫 블록으로 이동(md는 학습목표가 앞 — spec §6.5), 산문형 학습목표를 무손실 불릿으로 변환(spec §6.3).
- 대표 display 수식을 formula 블록으로 이관하고 본문 중복 제거: §1 marginal 적분, §2 ELBO+reparam(2개), §3 minimax, §4 forward, §5 score 정의, §6 learn→sample. 나머지 display 수식($\bar\alpha_t=\prod$, loss 분해, 가우시안 score 유도, $p(x_t\mid x_{<t})$ 등)은 text 블록에 유지.
- §2 `vae-reparam-states` 프레임의 분포 파라미터(μ=(2.4,1.0), σ=(1.2,0.6))는 코드 블록(μ=(1.0,0.5), σ=(1.2,0.7))과 다름 — 원점 ε 구름과 타원의 시각적 분리를 위해 μ를 멀리 배치. 본문 산문이 특정 수치를 지정하지 않으므로 결속 위반 아님(body_md도 수치 미인용).
- §6 temperature 프레임: 프레임 내 한글 금지로 문맥·토큰을 영어("today the weather is …", nice/cloudy/cold)로 표기하고 body_md에서 그 사실을 명시. 확률 수치는 본문 코드의 [0.6,0.3,0.1]과 결속.
- 기존 index.json 엔트리 5개는 삭제 없이 갱신(재렌더 프레임·라벨·alt 반영). `diffusion-forward-noising-states`의 구 프레임 파일(clean/mid/noise.webp)은 새 상태 파일로 대체되어 제거.
- title 케이스: §4 "Diffusion과 …", §5 "Score matching과 …" (md `#` 제목 그대로).
- citations 내용 어긋남 없음(§6의 temperature/top-p 서술 ↔ Holtzman2020-nucleus-sampling 정합).
- 프론트 미러 동기화(`scripts/sync-viz-assets.py`)·DB 시드는 리더가 일괄 수행(담당 디렉토리 밖 수정 금지).

## 2026-07-19 "스스로 확인하기" 섹션 폐지

사용자 결정. 개선본 이관 때 md에서 따라온 `### 스스로 확인하기`(자가 점검 질문 목록)를 전 섹션에서 제거했다. 소제목 블록 + 질문 목록 블록 + 앞선 구분선을 함께 지워 구분선 중복 없이 [본문 → 흔한 오해 → 마무리] 리듬을 유지한다. 개념 본문은 읽기 흐름 중심으로 두고, 확인 문항은 별도 assessment(문항 뱅크) 소관으로 분리한다는 방침.

## 2026-08-01 챕터 9 개선·frames → HTML 이관

- canonical `concept.json`은 수정하지 않고 `_workspace/refine/math-generative-ai-math/sections/`의 6개 staging에서만 본문을 개선했습니다.
- 기존 webp와 frame 생성 소스는 보존했습니다. 각 구 소스는 같은 이름의 `.v2-frames.py.bak`에 남기고, 현행 `.py`는 공통 결정론 생성기 `_v31.py`를 호출해 같은 ID의 HTML을 재생성합니다.
- 플롯 12개는 경로 C(`mplsvg`), 자유 배치 도식 4개는 경로 A(직접 HTML)입니다. 정사각 데이터 좌표가 필요한 플롯은 16:9 안에 축소하지 않고 자산 자체를 세로가 충분한 비율로 구성했습니다.

### 설계-우선 4질문과 보존 fixture

| viz | 경로 | 막히는 지점 | 비교·관찰 | 관찰 뒤 판단 | 보존 fixture·상태 |
|---|---|---|---|---|---|
| `data-manifold-states` | C | 생성=무작위 조합 오해 | 전체 산점→얇은 띠→새 별 | 분포 위에서 뽑아야 함 | seed 1, 380점, 3상태 |
| `latent-to-data-mapping-states` | C | 같은 점의 비선형 이동 추적 | 잠재 구름↔decode 결과 | 단순 $z$를 복잡한 $x$로 펼침 | seed 0, 400점, 2상태 |
| `vae-pipeline-states` | A | 인코더 출력=점 오해 | encode→sample→decode 요소 누적 | 인코더는 분포를 출력 | 고정 배치, 3상태 |
| `vae-reparam-states` | C | 직접 샘플과 노이즈 이동 관계 | 분포만↔$\epsilon$ 이동 | 무작위성 분리 뒤 미분 가능 | $\mu=(2.4,1.0)$, $\sigma=(1.2,0.6)$, seed 0, 2상태 |
| `gan-two-player-states` | A | GAN을 단일 모델로 봄 | G 경로→D 채점→교대 루프 | 두 네트워크를 번갈아 업데이트 | 고정 배치, 3상태 |
| `gan-convergence-states` | C | 한 샘플 품질과 분포 겹침 혼동 | early→mid→late 밀도·$D^*$ | 목표는 분포 겹침과 $D=0.5$ | 실제 $N(4,1)$, 생성 평균 0/2.5/3.95, 3상태 |
| `gan-mode-collapse-states` | C | 그럴듯한 한 종류=좋은 생성 오해 | 세 mode 덮기↔가운데만 반복 | 다양성까지 확인 | mode -3/0/3, seed 9, 2상태 |
| `diffusion-forward-noising-states` | C | 시간별 원본·노이즈 비중 | t 0/200/600/999 | $t$마다 다른 학습 문제 | linear beta, seed 0, 500점, 4상태 |
| `noise-schedule-curves-states` | C | schedule을 이름으로만 암기 | linear↔cosine $\bar\alpha_t$ | 정보 소실 속도를 비교 | T=1000, s=.008, 2상태 |
| `diffusion-reverse-denoise-states` | C | 예측 노이즈와 상태 이동 혼동 | t 999→600→200→0 | 화살표는 예측값 자체가 아닌 다음 표시 상태까지 순이동 | linear beta, seed 11, 500점, 4상태 |
| `score-field-states` | C | score를 숫자 하나로 봄 | 단일↔혼합 가우시안 방향 | 정규화 화살표는 방향만 읽음 | $\sigma=1$, 봉우리 0 또는 ±1.8, 2상태 |
| `score-noise-levels-states` | C | score를 고정 지도라 봄 | $\sigma_t$ .2/1.0/2.2 | 모델에 시간 입력이 필요 | $\sigma_0=.7$, 봉우리 ±1.8, 3상태 |
| `sde-ode-paths-states` | C | SDE/ODE=노이즈 on/off 오해 | 역시간 SDE 경로 3개↔probability-flow ODE 1개 | score 계수와 무작위항을 함께 확인 | $\mu=(1.2,-.3)$, $\sigma=(1.15,.62)$, seed 21/22/23, 2상태 |
| `generative-common-map` | A | 모델 이름이 파편화됨 | learn→model distribution→sample | 새 모델을 학습/샘플링 변화로 분해 | 고정 지도, 1상태 |
| `next-token-temperature-states` | C | LLM=정답 토큰 고르기 오해 | T 1/.5/2 확률 막대 | 일관성·다양성 균형 판단 | p=.6/.3/.1, 3상태 |
| `modality-shapes` | A | 데이터 형식마다 수학도 별개라 봄 | 토큰·픽셀·파형·프레임 | 모두 $x\sim p(x)$ 표본 | 고정 4패널, 1상태 |

### 본문 개선 보호 기록

- §9.4: reverse 그림 화살표를 sampler가 만든 **상태 간 순이동**으로 바로잡고 `t=200` 해설을 독립 문단으로 분리했습니다. forward 제곱근의 두 번째 계산은 `왜 계수에 제곱근이 붙나요? — 분산을 나누는 계산` 접기로 이동했습니다.
- §9.5: `score-field-states`가 정규화 화살표임을 명시해 길이 해석을 금지했습니다. 역시간 SDE와 probability-flow ODE의 score 계수·무작위항 차이를 본문과 식으로 복원하고, 가우시안 미분 유도는 구체적 제목의 접기로 이동했습니다.
- §9.6: 고정 출력은 `흐립니다` 3회, `좋습니다` 2회라고 정확히 읽습니다. 원래 확률 0.6과 작은 표본 빈도가 다를 수 있음을 설명했습니다.
- 6개 code 블록은 학습 포인트 주석만 추가했고 `static_output`은 바꾸지 않았습니다. 전부 실제 실행 결과와 문자 단위로 일치합니다.

## 2026-08-01 모델 구조 시각자료 개선 — 최종 검수 PASS

- `vae-pipeline-states`를 인코딩→샘플링→디코딩→학습 피드백 4상태로 확장하고, 재구성·KL 손실의 갱신 대상을 분리했습니다.
- `gan-two-player-states`에서 real/fake 두 항의 결합 D loss와 G/D trainable·frozen 경로를 명시했습니다.
- 신규 `diffusion-denoiser-train-sample`은 학습의 $x_t,t,$ 조건→U-Net→$\hat\epsilon$→MSE→gradient와 생성의 반복 sampler를 비교합니다.
- `generative-common-map`은 VAE·GAN·Diffusion·Autoregressive를 학습/생성 구조로 비교하며, 공통 색 문법을 입력·중간표현·출력 역할에 맞췄습니다.
- 구조도는 기본적으로 좁은 폭에서 세로형 SVG를 사용합니다. 다만 `diffusion-denoiser-train-sample`은 레슨 iframe 실폭에 맞춰 mobile/tablet/desktop 3중 반응형 SVG를 사용하고, `modality-shapes`는 모바일 대체가 없는 단일 SVG로 유지해 공유 생성기 회귀를 막았습니다.
- §9.4는 text 1개를 visual 1개로 교체해 표준식 14.41분입니다. 저작자 R4↔독립 검증자 R4에서 최종 PASS, 사람 검수 전 `in_review` 상태를 유지합니다.

## 2026-08-02 §9.4 엄격 실제 렌더 재검수

- `diffusion-denoiser-train-sample`은 브라우저 772px에서 실제 iframe 실폭이 647px이 되는 경계를 별도 처리합니다. 전용 `tablet-viz`로 document를 1,257px→520px, stage를 1,116px→379px로 줄여 입력→U-Net→예측→MSE/다음 상태가 한 시야에 닫힙니다. 360px은 순차 mobile, 넓은 폭은 가로 desktop 구조를 유지합니다.
- forward 네 상태와 $\sqrt{\bar\alpha_t}$ 수치, schedule의 linear/cosine fixture, 학습·샘플링 경로, DDIM 상태 이동과 숨은 $x_0$ 검증 경계를 모두 보존합니다.
- 보호: 중간 폭을 세로 장축 SVG로 되돌리거나, mobile/tablet/desktop 중 둘 이상을 동시에 표시해 높이·중복을 다시 늘리지 않습니다. 세 반응형 자산은 실폭별로 정확히 하나만 보여야 합니다.

## 2026-08-02 §9.2·§9.3 구조도 중간 폭 압축 — 설계 기록

- **목표·난점 스캔**: 약 647px 폭에서 VAE/GAN 주 구조도가 360×650 mobile SVG를 사용해 지나치게 길어집니다. 글자를 줄이지 않고 중간 폭의 가로 여유를 써서 한 상태의 연산·손실·gradient 관계를 한 화면에 닫습니다.
- **표현 선택**: 두 자산 모두 Path A box-arrow를 유지하고, 360px mobile과 1040-unit desktop 사이에 720-unit tablet SVG를 추가합니다. 분포나 수치 변화가 아니라 모듈·tensor·gradient 귀속이 학습 포인트이므로 플롯으로 바꾸지 않습니다.
- **스토리보드**: VAE 4상태는 `x→Encoder→μ/logσ²`, `μ/σ/ε→재매개변수화→z`, `z→Decoder→x̂`, 전체 forward+KL/reconstruction feedback 순서입니다. GAN 3상태는 G-step, real+fake D-step, 두 step 교대 비교 순서입니다.
- **관찰 뒤 판단**: VAE에서는 인코더 출력이 분포 파라미터이고 KL과 재구성 손실의 갱신 대상이 다름을, GAN에서는 D loss가 real+fake 두 항이고 fixed D를 통과한 G gradient와 교대 업데이트가 필요함을 판단합니다.
- **보호**: 상태 수·버튼 라벨·shape·재매개변수화·복원/KL 귀속·GAN 결합 loss·fixed D·교대 관계를 바꾸지 않습니다. 360px에서는 기존 mobile, 중간 폭에서는 tablet, 넓은 폭에서는 desktop 중 정확히 하나만 표시합니다.
- **보조 플롯 감사 대상**: §9.2 `vae-reparam-states`, §9.3 `gan-convergence-states`·`gan-mode-collapse-states`는 실제 렌더 비율과 공백을 측정합니다. 이미 compact하면 재생성하지 않습니다.

### 렌더·보조 플롯 감사 결과

- 647px 실측에서 두 주 구조도 모두 기존 `body 1,092px / stage 956.9px`에서 `body 455px / stage 320.5px`로 줄었습니다. 4·3개 전 상태의 높이가 각각 같고, 표시 SVG 1개·가로 overflow 0건입니다.
- 360px은 기존 mobile(`body 747px / stage 609.4px`), 1200px은 desktop(`body 532px / stage 397.6px`)입니다. 559/560/720/721px 경계에서 mobile/tablet/tablet/desktop만 하나씩 표시됩니다.
- 보조 플롯 3개는 647px에서 `vae-reparam 451.1px`, `gan-convergence 312.3px`, `gan-mode-collapse 327.0px`의 stage 높이였습니다. SVG viewBox 비율대로 축·분포·범례가 canvas를 사용하고 외부 공백·overflow·상태 높이 변화가 없어 수정·재생성하지 않았습니다.
- index의 두 target `max_height_px: 560`은 초기 로딩 hint로서 개선 후 body 455px과 크게 어긋나지 않아 변경하지 않았습니다. 실제 재생성은 VAE/GAN 주 구조도 2개만 수행했습니다.

## 2026-08-02 §9.2·§9.3 구조도 경계 보완 — R2

- R1의 mobile/tablet/desktop 관계는 유지하되 VAE·GAN 두 target의 tablet 구간을 **560–1080px**, desktop 구간을 **1081px 이상**으로 조정했습니다. 720→721에서 서로 다른 SVG로 바뀌지 않으므로 중간 폭 글자 축소가 사라집니다. §9.4 `diffusion-denoiser-train-sample`의 기존 560–720/721+ 규칙은 소스에서 별도 분기로 보존했고 재생성하지 않았습니다.
- 실제 Chrome에서 SVG `<text>`의 `getBoundingClientRect().height` 최솟값을 전 상태로 측정했습니다. 559→560은 19→19px, 720→721은 19→19px, 새 경계 1080→1081도 19→19px입니다. CSS 명목 크기가 아닌 최종 축척 후 bbox를 기준으로 판단했습니다.
- 360/559/560/647/720/721/1080/1081/1200px에서 VAE 4상태와 GAN 3상태, 총 63상태를 다시 전환했습니다. 모든 상태에서 visible SVG=1, page/SVG overflow=0, SVG 밖 text=0이며 같은 폭 안에서 body/stage 높이 변화가 없습니다.
- 647px은 두 자산 모두 `body 413px / stage 278px`입니다. 360px은 `747px / 609.4px`, tablet 상한 1080px은 `413px / 278px`, desktop 시작 1081px과 1200px은 `532px / 397.6px`입니다. R1의 핵심 높이 압축을 더 강화하면서 1081px desktop에서는 기존 넓은 구조 관계를 복원합니다.
- tablet 긴 라벨은 의미를 삭제하지 않고 역할·귀속 중심으로 정리했습니다. VAE의 `[B,1,28,28]`·`[B,d_z]`, μ/log σ²/ε/z 재매개변수화, KL→Encoder와 reconstruction→Encoder+Decoder, GAN의 real+fake D loss, fixed D를 통과한 G gradient, D-step↔G-step 교대 계약을 모두 유지합니다.
- 실제 재생성·mathcheck 대상은 VAE/GAN 주 구조도 2개뿐입니다. `vae-reparam-states`, `gan-convergence-states`, `gan-mode-collapse-states` 및 다른 Chapter 9 산출물·index hint는 R2에서 수정·재생성하지 않았습니다.
