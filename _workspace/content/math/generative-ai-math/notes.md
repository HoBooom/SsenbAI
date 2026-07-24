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
