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
