# 9장 모델 구조 시각자료 개선 — 저작 라운드 4

## R3 FAIL 해결표

| 결함 | 해결 위치 | 해결 근거 |
|---|---|---|
| 공용 source로 `modality-shapes`를 재생성하면 1080px 이하에서 SVG가 숨겨짐 | `_workspace/content/math/generative-ai-math/visualizations/src/_v31.py`의 `write_direct()` | `_direct_svg()` 결과에 `desktop-viz` class를 붙이는 처리를 모바일 대체 SVG가 실제로 존재하는 `mobile_ids` 4개에만 제한했습니다. `modality-shapes` 같은 단일 반응형 SVG는 class 없이 출력되므로 `max-width:1080px`의 구조도 전용 숨김 규칙에 걸리지 않습니다. |
| source와 저장소 artifact가 서로 달라 현재 화면만으로 회귀를 찾기 어려움 | `visualizations/src/modality-shapes.py` → `visualizations/modality-shapes.html` 재생성 | 수정된 공용 source로 artifact를 실제 재생성했습니다. 결과 HTML은 일반 SVG 1개, `desktop-viz` 0개, `mobile-viz` 0개이며 source 재실행 SHA-256이 동일합니다. |

## 브라우저 검증

- Chrome에서 재생성된 `modality-shapes.html`을 360·420·421·768·1080·1081px로 직접 계측했습니다.
- 전 구간에서 일반 SVG의 computed `display`는 `block`, 텍스트 5개가 모두 DOM에 존재했고 가로 overflow는 0건이었습니다.
- 렌더 폭은 차례로 332·392·379·726·1038·1039px였습니다.
- 360px full-page screenshot으로 TEXT·IMAGE·AUDIO·VIDEO 네 카드가 모두 보이는 것을 확인했습니다.
- 1080px 최종 reload에서도 `display:block`, class 없음, overflow 없음, console error 0건이었습니다.

## 회귀·생성 검증

- `py_compile`: `_v31.py`, `modality-shapes.py` PASS.
- `mathcheck`: VAE pipeline, GAN, diffusion architecture, common map, modality shapes 총 5/5 PASS.
- 5개 DIRECT 생성기를 연속 2회 실행한 SHA-256은 5/5 byte-identical이었습니다.
  - VAE pipeline `84e8e766043b30e64353048f891a8dec843fd26c7b7cefbd1beef0195a4a4cd9`
  - GAN `dc5356b019588a5210984469ef27633ceaad2426aa7d221cc89780d6e94abf89`
  - diffusion architecture `72f390b253864de07f9176e824323bf659ec8f1af35c17c8312bf8e7829fd0ce`
  - common map `e4729c0f11fb2a6aa736e181c3fe0e172ef82e2ec6f3cd5ee31da347055ae405`
  - modality shapes `b66b3b703b1007c060910e966875c913a1c2fd7e06668f1c04a6b8f82d43fbd1`
- `modality-shapes.html`의 외부 `src`/`href`, `Math.random`, `Date.now`, `new Date`: 0건.

## 기존 해소 항목 보호

- R3의 1080px 구조도 breakpoint와 4개 구조 자산의 mobile/desktop SVG 전환은 그대로 유지했습니다.
- R3의 diffusion 연산·손실·gradient 연결, VAE 색 설명 동기화를 변경하지 않았습니다.
- 구조 자산 4개의 SHA-256은 R3 값과 동일해 생성 결과 회귀가 없습니다.
- canonical `concept.json`, `visualizations/index.json`, frontend mirror, staging 본문, `notes.md`는 수정하지 않았습니다.

## 남은 위험

- `modality-shapes`는 기존과 같은 2×2 단일 SVG를 폭에 맞춰 축소합니다. 이번 결함의 원인이던 완전 비표시와 source/artifact 불일치는 해소됐으며, 별도 세로형 재설계는 현재 라운드 범위에 포함하지 않았습니다.
