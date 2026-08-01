# 정보이론과 손실 함수 2차 개선 저자 보고서

## 판정 요청

Round 1 critic의 최종 FAIL 세 건만 수정했습니다. section JSON 6개, visual index, 원본 concept/notebook, frontend mirror는 Round 2에서 수정하지 않았습니다.

| critic 지적 | 원인 | Round 2 변경 | 재검증 결과 |
|---|---|---|---|
| 360px ECE 최저 5.66px, mplsvg 10개 `lang="en"` | 작은 matplotlib 글자가 SVG 전체 폭과 함께 축소되고 생성기 기본 언어가 영어였음 | route C HTML에 360px 전용 17px plot text 규칙과 430px desktop 높이 상한을 넣고, 생성 후 `lang="ko"`로 고정. ECE 가중 상태의 count는 막대 안 세로 표기, 기여값은 막대 위로 분리 | Chrome 360px ECE 3상태 최저 10.12/14/14px, 31상태 전체 최저 9.5px, 9px 미만 0건. 13/13 `lang="ko"` |
| `예` 화살표가 증류에만 연결 | 질문에서 가운데 x=380으로 내려가는 단일 화살표였음 | 질문→공유 branch 뒤 x=130/380/630의 세 화살표로 분기. 360px에서는 같은 위상을 세로 카드로 재배치 | desktop shared branch 1개 + 세 하향 화살표 3/3. 모바일은 `예 → 아래 세 계약` 아래 세 계약을 모두 노출 |
| p=1 정보량 `-0.00 nat` | `-math.log(1.0)`의 부호 있는 0을 그대로 포맷 | 절댓값이 `1e-12` 미만이면 표시값을 `0.0`으로 정규화 | 생성 HTML과 실제 첫 상태 모두 `0.00 nat`, `-0.00 nat` 0건 |

## 모바일 ECE 관찰 설계

가중 ECE의 fixture와 계산은 바꾸지 않았습니다. 다섯 bin count `781/834/773/792/820`, weighted ECE `0.1741356500…`, 화면 반올림 `0.174`를 유지합니다.

단순히 글자만 키우면 인접 막대의 세 줄 라벨이 겹쳤습니다. 그래서 count `n=…`는 각 막대 내부에 세로로 놓고, bin의 가중 기여값은 막대 위에 `0.0332/0.0383/0.0384/0.0291/0.0351`로 분리했습니다. 이전 상태의 gap과 현재 상태의 count·기여값, 아래 가중합 공식으로 `gap × n/N` 판단 계약을 그대로 수행할 수 있습니다.

## 실제 브라우저 재검증

Chrome에서 13개 HTML의 31개 상태를 모두 눌러 측정했습니다.

| viewport | 상태 | 최저 가시 텍스트 높이 | 9px 미만 | 가로 overflow | 세로 overflow | 비한국어 lang | 활성 frame 오류 |
|---:|---:|---:|---:|---:|---:|---:|---:|
| 360×760 | 31 | 9.5px | 0 | 0 | 0 | 0 | 0 |
| 768×760 | 31 | 13.19px | 0 | 0 | 0 | 0 | 0 |
| 1200×760 | 31 | 14.5px | 0 | 0 | 0 | 0 | 0 |

- 360px ECE 상태별 최저 높이: confidence/accuracy `10.12px`, gap `14px`, weighted sum `14px`.
- `loss-family-pipeline`: 360px에서는 반응형 카드, 768px 이상에서는 세 갈래 SVG를 사용합니다. 두 표현 모두 지도 밖/세 계약/calibration 조건을 보존합니다.
- browser console error 0건입니다.

## 수학·계약 회귀

- `backend/.venv/bin/python tools/viz/mathcheck.py _workspace/content/math/information-theory-loss/visualizations`: 13/13 통과
- 보호 계약: section id/title/code/static_output/binds 6/6 원본과 동일
- §5 ECE: 동일 seed 7, N=4000, 5 bins, count와 weighted ECE 유지
- §6 KL: CE `p||q`, distillation `p||q`, VAE/RLHF `q||p`의 Round 1 방향 문면과 fixture 유지
- 상태·이관: 13 assets, 31 states, legacy `.v2-frames.py.bak` 13개, WebP 31개 유지
- 보안: `eval`, `new Function`, `Math.random`, `Date.now`, `allow-same-origin`, 외부 script/link URL 0건

## 결정론과 판본

동일 생성기를 연속 실행해 13개 HTML의 SHA-256 목록이 13/13 동일했습니다.

- 생성기: `_workspace/content/math/information-theory-loss/visualizations/src/build_v3.py`
- 생성기 SHA-256: `292d15153a8b078ed477dbc426f07f0f931381237273524034b021f069034b07`
- `information-surprise-states.html`: `6e66a57c07e204ab4abc1a98153a2797ccb94b429caca8cac9297353c8ed2ede`
- `ece-binning-states.html`: `c26c3780a97c4abc9c619ff2d46a756b6f5647258e1b8b0f92c266d573993cc7`
- `loss-family-pipeline.html`: `eedc7a2bdc3ded78b95c3f5ccd5e82a945921c1e274cad4dad4e265eb9860042`

Round 1 보고서의 “visual title 13/13 보존” 주장은 정확하지 않았습니다. legacy 대비 title은 11/13 동일이고 두 title은 Round 1에서 의미를 명확히 하도록 바뀐 상태입니다. Round 2에서는 index와 title을 건드리지 않았습니다.

## 저자 셀프 체크

- ECE를 단순 gap 평균으로 되돌리지 않았습니다.
- 낮은 ECE를 개별 입력·하위집단·분포 이동의 안전 보증으로 확대하지 않았습니다.
- 손실 판단 지도의 세 갈래와 KL 방향을 모바일/desktop 양쪽에서 보존했습니다.
- p=1의 정보량을 음수로 보이게 하는 부호 있는 0을 제거했습니다.
- §1~§4 PASS 본문, §5·§6 Round 1 개선 문면, 7개 code/static output을 수정하지 않았습니다.

