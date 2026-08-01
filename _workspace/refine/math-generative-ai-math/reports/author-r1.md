# 챕터 9 `math.generative-ai-math` 개선 저자 보고 — Round 1

## 결과

기준선 FAIL 세 건을 원문 위치에서 해소했습니다.

- §9.4: `diffusion-reverse-denoise-states`의 화살표를 신경망의 예측 노이즈 자체가 아니라 **예측을 sampler 식에 넣어 얻은 다음 표시 상태까지의 순이동**으로 바로잡았습니다. `t=600`과 `t=200` 해설을 각각 독립 문단으로 분리했습니다.
- §9.5: `score-field-states`는 방향 비교를 위해 화살표 길이를 정규화했다는 사실을 명시하고, 길이로 거리나 score 크기를 읽지 못하게 했습니다. 역시간 SDE와 probability-flow ODE는 같은 score를 재료로 쓰지만 score 계수와 무작위항이 다른 식임을 본문·formula·시각자료에 일치시켰습니다.
- §9.6: 고정 출력의 실제 빈도 `흐립니다` 3회, `좋습니다` 2회를 그대로 설명합니다. 원래 확률이 0.6이어도 표본 5개의 관측 빈도는 반대로 나올 수 있음을 분리했습니다.

수식은 본문에서 기호→연산 순서→AI 결과 의미를 먼저 설명했습니다. §9.4 제곱근 분산 계산과 §9.5 가우시안 score 미분은 구체적 제목의 collapse로 옮겼으며, 접기를 닫아도 핵심 정의와 판단에 도달합니다.

## 실제 diff

canonical `concept.json`은 수정하지 않았습니다. 최초 canonical section과 staging의 flow 구조 diff는 다음과 같습니다.

| 절 | before→after 블록 | 실제 변경 범위 |
|---|---:|---|
| §9.1 | 24→24 | 공식 직후 연산 순서·AI 의미 1블록, code 주석 1블록 |
| §9.2 | 29→29 | ELBO 계산 순서 1블록, code 주석 1블록 |
| §9.3 | 29→29 | GAN 목적함수 계산 순서 1블록, code 주석 1블록 |
| §9.4 | 30→31 | forward 설명+collapse, code 주석, reverse 해설 |
| §9.5 | 30→32 | TL;DR, score 기호, 정규화 해설, 가우시안 설명+collapse, SDE/ODE 6블록 구간, code 주석 |
| §9.6 | 28→28 | 9.5 회수 문단, code 주석·출력 해설 |

시각자료는 index ID·순서·bound section 16건을 보존한 채 `frames` 16건을 `interactive` HTML 16건으로 이관했습니다. 플롯 12건은 `mplsvg`, 자유 도식 4건은 직접 HTML입니다. 기존 webp는 삭제하지 않았고, 기존 source 16건은 `.v2-frames.py.bak`으로 보존했습니다. 현행 source 16건은 공통 생성기 `_v31.py`를 호출해 등록 HTML을 재생성합니다.

## 읽기시간 before/after

추정식은 `주 흐름 공백 제외 산문/600 + visible visual×1.0 + code×2.5`입니다. 산문은 `body_md`·formula `note/plain`·code `explanation_md`를 합쳤고 code source·static output·collapse는 주 흐름에서 제외했습니다.

| 절 | before 문자 / viz / code / 분 | after 문자 / 접기 / viz / code / 분 |
|---|---:|---:|
| §9.1 | 3,858 / 2 / 1 / 10.9 | 4,069 / 0 / 2 / 1 / 11.3 |
| §9.2 | 4,668 / 2 / 1 / 12.3 | 4,659 / 0 / 2 / 1 / 12.3 |
| §9.3 | 4,640 / 3 / 1 / 13.2 | 4,615 / 0 / 3 / 1 / 13.2 |
| §9.4 | 4,774 / 3 / 1 / 13.5 | 4,805 / 240 / 3 / 1 / 13.5 |
| §9.5 | 4,514 / 3 / 1 / 13.0 | 4,558 / 213 / 3 / 1 / 13.1 |
| §9.6 | 4,759 / 3 / 1 / 13.4 | 4,846 / 0 / 3 / 1 / 13.6 |

평균은 before 약 12.7분, after 약 12.8분으로 10~15분 목표 안입니다.

## 검증 증거

- staging clone: 착수 시 canonical 6 section과 staging 6 section 구조 SHA-256 **6/6 일치**.
- JSON: `backend/.venv/bin/python -m json.tool` staging 6건 → **6/6 PASS**.
- schema: canonical 메타에 staging 6절을 메모리 병합해 `validate_concept` 실행 → 위반 **0건**.
- code: staging의 6개 code를 `backend/.venv/bin/python`으로 실행 → **6/6 exit 0**, stdout과 `static_output` 문자 단위 **6/6 일치**.
- 시각자료: `backend/.venv/bin/python tools/viz/mathcheck.py .../visualizations/*.html` → **16/16 PASS**.
- source 결정론: 현행 source 16개를 재실행하기 전·후 HTML 16개 SHA-256 목록 → **16/16 동일**, 모든 source exit 0.
- index: 항목 **16**, unique ID **16**, `interactive` **16**, asset **16**, `sandbox="allow-scripts"` **16**. ID·순서·bound section을 보존했습니다.
- 레거시 보존: `.v2-frames.py.bak` **16개**, 기존 `frames/` webp는 삭제 0건.
- 모바일 소스 검증 **16/16 PASS**: viewport meta, 반응형 SVG `viewBox`, `html,body overflow:hidden`, 상태 버튼 2~4개 이내, 모든 버튼 `aria-pressed`·`data-en`, 토큰색, MathML, 결정론 금지어 0을 전건 검사했습니다. 플롯은 자산 자체가 5:4 또는 넓은 비율로 stage를 채우며, 정사각 축을 16:9 가운데 작게 배치하지 않았습니다.
- 접근성·보안: HTML 16건에 `<svg role="img" aria-label>`, 외부 네트워크 0, 인라인 토큰 밖 hex 0, `Math.random`·`Date.now` 0. 이 항목은 `mathcheck` 부수 게이트도 통과했습니다.

## 보호 계약

- 6개 section `id`·`title`, citations, visual ID, fixture, 상태 수·순서, code `static_output`을 보존했습니다.
- VAE 인코더→분포→샘플→디코더, GAN 생성자/판별자 역할·수렴·mode collapse, diffusion forward/reverse 대비를 되돌리지 않았습니다.
- canonical `_workspace/content/math/generative-ai-math/concept.json`, frontend mirror, 다른 챕터, 공용 도구는 수정하지 않았습니다.

## 저자 자가신고

- 실제 viewport 브라우저 클릭 QA는 이 저자 범위에서 수행하지 않았고, 소스 수준 360px 계약과 전 상태 구조를 검증했습니다. 리더의 통합 렌더 QA에서 제목·버튼·stage·note의 실제 높이와 상태 전환 후 레이아웃 점프를 한 번 더 보는 것이 안전합니다.
- `mplsvg` 산점 플롯은 SVG 점 개수가 많아 일부 HTML이 약 300~405KB입니다. 외부 요청 없는 벡터 자산이고 기능·모바일 폭에는 문제가 없지만, 이후 성능 최적화 시 fixture를 바꾸지 않는 범위에서 마커 병합을 검토할 수 있습니다.
- §9.5 경로 자산은 고정 가우시안 toy에서 **개별 경로 모양**을 비교합니다. 본문과 해설에 주변분포 동등성을 증명하는 그림이 아니라고 명시해 과잉 일반화를 막았습니다.
