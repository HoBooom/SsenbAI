# 챕터 9 `math.generative-ai-math` 개선 저자 보고 — Round 2

## 결과

Round 1 독립 재검증에서 반려된 중대 결함 5건을 해당 본문·시각자료 source에서 해소했습니다. canonical `concept.json`, frontend mirror, 다른 챕터는 수정하지 않았습니다.

| 반려 항목 | Round 2 수정 | 확인 결과 |
|---|---|---|
| 잠재→데이터 표본 추적 채널 소실 | seed 0의 같은 400개 점을 유지하고, $z_1$ 순위에 따른 6단계 단일 파란색 밝기를 표본별로 고정했습니다. 두 상태의 축 범위도 동일하게 고정했습니다. | fill opacity 6단계, viewBox 2개가 완전히 동일합니다. 왼쪽 표본은 연하고 오른쪽 표본은 진한 채 두 상태에서 밝기를 유지합니다. |
| GAN 세 상태가 동일 | `generator`는 $z\to G(z)$만 강조하고, `discriminator`는 진짜·가짜 입력과 0~1 점수를, `loop`는 `D 업데이트/G 고정`과 `G 업데이트/D 고정`을 별도 도식으로 작성했습니다. | 세 상태 SVG payload SHA가 3/3 서로 다르고, 360px 클릭 때 눌린 상태와 활성 상태가 모두 일치합니다. |
| GAN 판별 확률·경계 불일치 | 밀도는 왼쪽 축, $D^*(x)$는 독립된 오른쪽 0~1 축에 그렸습니다. 각 상태에서 $p_r$와 $p_g$가 만나는 지점을 계산해 검은 세로 점선으로 표시하고 $D=0.5$ 수평선을 오른쪽 축에 표시했습니다. | `판별 경계`, `D*(x) (0~1)`, `D = 0.5`가 세 상태 모두 존재하며 mathcheck의 equal-density claim이 통과합니다. |
| reverse 화살표가 sampler 계산이 아님 | 숨은 $x_0$ fixture로 이상적 noise predictor를 합성한 뒤, $\hat\epsilon\to\hat x_0\to x_s$의 결정론적 DDIM coarse sampler를 999→600→200→0 순서로 실제 계산합니다. 화살표는 연속 sampler 상태의 차이입니다. 본문에는 숨은 fixture가 교육용 검증 장치이며 실제 모델은 $x_0$를 입력받지 않는다고 명시했습니다. | mathcheck에 첫 표본의 $t=600$ DDIM 좌표를 source 식으로 재유도하는 numeric claim을 추가했고 통과했습니다. $t=200$ 독립 문단과 “화살표는 예측 노이즈 자체가 아님” 구분을 보존했습니다. |
| 한국어 자산의 영어 언어 선언 | mplsvg 후처리에서 최상위 문서 언어를 `ko`, 상태 그룹 ARIA를 `시각자료 상태`로 고정했습니다. | HTML 16/16 `lang="ko"`; 상태형 자산 14/14 한국어 그룹 label입니다. |

## 실제 변경 범위

- staging 본문: §9.4 `diffusion-reverse-denoise-states` 해설 1블록만 수정했습니다. 이상적 predictor fixture와 실제 모델의 차이, DDIM 갱신 순서를 설명했습니다.
- 시각자료 공통 source: `_v31.py`의 `_postprocess`, `plot_latent`, `plot_gan_convergence`, `plot_reverse`, `gan-two-player-states` 직접 SVG 분기만 수정했습니다.
- 생성 HTML: 같은 source와 기존 fixture로 16개 전부 재생성했습니다. index의 ID·순서·bound section·`interactive` 등록은 변경하지 않았습니다.
- 보호 항목: 6개 section ID·title, visual ID, 상태 수·순서, code와 `static_output`, VAE/GAN/diffusion 핵심 흐름, §9.5 SDE/ODE 구분, §9.6 출력 빈도 해설을 유지했습니다.

§9.4의 현재 주 흐름은 공백 제외 산문 5,168자, visual 3개, code 1개이며 기존 추정식으로 **14.1분**입니다. collapse 273자는 주 흐름에서 제외했습니다. 10~15분 예산 안입니다.

## 검증 증거

- staging JSON 6/6 로드 성공.
- canonical 메타와 staging 6절을 메모리 병합한 `validate_concept` 위반 **0건**.
- code 셀 **6/6 exit 0**, stdout과 `static_output` 문자 일치 **6/6**.
- `backend/.venv/bin/python tools/viz/mathcheck.py .../*.html` → **16/16 PASS**.
- 현행 wrapper source 16개 재실행 전·후 HTML SHA-256 → **16/16 byte-identical**.
- index → 항목 16, unique 자산 16, `interactive` 16. 기존 ID·순서·bound section 보존.
- 접근성 → HTML 16/16 `lang="ko"`; 상태형 14/14 `aria-label="시각자료 상태"`; 기존 버튼의 `aria-pressed`·`data-en` 보존.
- 잠재 매핑 → opacity 6단계; 2개 상태 viewBox 모두 `0 0 259.526205 267.438809`.
- GAN 두 플레이어 → 상태 payload 3개/unique 3개. GAN 수렴 → 판별 경계·0~1 축·0.5선 각각 3상태 전부 존재.
- `git diff --check` → PASS.

## 실제 360px 브라우저 QA

로컬 HTTP로 16개 HTML을 Chrome에 열고 viewport를 **360×900px**로 고정한 뒤 38개 버튼을 실제 클릭해 전체 40상태를 검사했습니다.

- 자산 **16/16**, 상태 **40/40** 렌더 성공.
- `documentElement.scrollWidth`와 `body.scrollWidth`가 모든 상태에서 360px 이하: **40/40 PASS**.
- 누른 버튼의 `data-s`와 활성 `.frame.on`/`.state.on`의 `data-s` 일치: 상태형 **38/38 PASS**. 단일 상태 자산 2개도 활성 SVG를 확인했습니다.
- 같은 자산 안에서 상태 전환 전후 stage 높이 동일: **16/16 PASS**.
- 활성 SVG 높이 0 초과: **40/40 PASS**.
- 잠재 매핑 두 상태의 stage 높이는 341.3px, SVG 높이는 315.3px로 동일했습니다. GAN 세 상태는 stage 149.5px/SVG 137.5px, GAN 수렴 세 상태는 stage 173.7px/SVG 147.7px로 동일했습니다.
- 페이지 자체의 console error는 0건입니다. Chrome 확장 프로그램이 남긴 별도 warning은 자산 소유 로그가 아니어서 제외했습니다.

검증 뒤 임시 viewport를 원래 값으로 되돌리고 QA 탭과 localhost 서버를 종료했습니다.

## 저자 자가신고

- 잠재 매핑의 밝기는 연속 colormap 대신 Paper & Ink 단일 의미색을 유지한 6단계 opacity입니다. 개별 표본의 등급은 두 상태에서 고정되므로 추적 계약은 충족하지만, 인접한 두 표본의 미세한 순위 차이까지 구분하는 채널은 아닙니다.
- reverse 그림은 실제 학습된 신경망의 오차나 품질을 재현하지 않습니다. 숨은 정답 fixture로 완벽한 예측을 합성한 교육용 sampler 시연이며, 이 제한을 본문에 노출했습니다.
- 산점 SVG의 파일 크기 관찰은 Round 1과 같습니다. 이번 수정은 fixture·표본 수를 보존하는 범위라 성능 최적화를 함께 수행하지 않았습니다.
