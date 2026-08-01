# 정보이론과 손실 함수 개선본 독립 검증 — Round 2

## 판정: FAIL

- **장 전체 진단 점수: 92/100**
- Round 1의 세 지적 중 `lang="ko"`, §6 손실 지도 세 갈래 위상, §1의 `0.00 nat`는 실제 source·생성물·렌더에서 해소되었습니다.
- 31개 상태는 360·768·1200px에서 잘림·상태 오류·콘솔 오류 없이 열리고, 360px 가시 텍스트 최솟값도 10.12px 이상입니다.
- 그러나 모바일 글자를 일괄 확대하는 과정에서 여러 플롯의 핵심 라벨끼리 겹치는 새 회귀가 생겼습니다. 특히 §3의 KL 인자 방향과 §6의 교차 엔트로피 분해·RLHF fixture 경계가 겹친 문자열로 보입니다. 시각자료가 맡은 판단을 화면에서 안정적으로 수행할 수 없으므로 이번 라운드도 FAIL입니다.

### 절별 진단

| 절 | 점수 | 판정 | 근거 |
|---|---:|---|---|
| §1 엔트로피 | 91 | FAIL | `0.00 nat` 자체는 정확해졌습니다. 다만 360px에서 `1.00`·`4.61 nat` 수치가 상단 단위 설명과 겹칩니다. |
| §2 교차 엔트로피 | 95 | PASS | 원-핫·CE 수치·상태 라벨과 계산 격자는 정확하며, Round 2 변경으로 학습을 막는 새 결함은 확인되지 않았습니다. |
| §3 KL·상호정보량 | 88 | FAIL | `비교 q`와 `D_KL(p∥q)=0.12 nat`, distillation의 `teacher p · 첫 인자`와 `D_KL(p∥q)`가 모바일에서 겹칩니다. 첫 인자 판정이 절의 핵심이라 차단 결함입니다. |
| §4 softmax·log-sum-exp | 95 | PASS | 두 code·두 visual의 수치와 상태 전환이 유지되고, 360px에서도 핵심 값과 순위를 읽을 수 있습니다. |
| §5 calibration | 96 | PASS | ECE 핵심 막대 값·bin count·기여값이 확대 후에도 판독 가능하고 가중 계산 계약이 유지됩니다. 일부 축 주변의 밀도는 남지만 핵심 판단을 막지는 않습니다. |
| §6 AI 손실 가족 | 88 | FAIL | desktop 세 갈래와 mobile 세 계약은 올바릅니다. 그러나 CE 분해의 항 이름·값과 RLHF의 기준 정책·fixture 경고가 모바일에서 서로 겹칩니다. |

## Round 1 지적 해소 확인

| Round 1 지적 | Round 2 판정 | 직접 확인한 근거 |
|---|---|---|
| 360px 라벨 5.66~8px·mplsvg `lang="en"` | **부분 해소** | 13/13 HTML이 `lang="ko"`, 31상태 가시 텍스트 최솟값 10.12px 이상, 9px 미만 0건입니다. 하지만 여러 상태에서 확대된 라벨끼리 새로 겹칩니다. |
| §6 `예`가 증류에만 연결 | **해소** | desktop은 공통 branch 뒤 x=130/380/630 세 하향 화살표가 세 상자에 각각 연결됩니다. mobile은 `예 → 아래 세 계약` 다음에 CE·증류·VAE/RLHF 계약 세 개가 모두 노출됩니다. |
| §1 정보량 `-0.00 nat` | **해소** | source에서 0 근처 값을 0.0으로 정규화하고, 생성 HTML·실제 첫 상태는 `0.00 nat`입니다. `-0.00 nat`는 0건입니다. |

## 직전 개선본 대비 diff 요약 (직접 확인한 것)

- Round 2에서 section staging JSON 6개와 visual index는 바뀌지 않았습니다. Round 1의 §5 ECE 범위·§6 KL 방향 및 손실 가족 경계 문면이 그대로 남아 있습니다.
- `build_v3.py`는 생성 mplsvg의 `lang`을 한국어로 고정하고, 420px 이하에서 SVG text를 확대하며, `information-surprise`의 signed zero 표시를 정규화합니다.
- `ece-binning` 가중합 상태는 기존 세 줄 라벨을 막대 안 `n=…`과 막대 위 기여값으로 분리했습니다. fixture와 계산식은 동일합니다.
- `loss-family-pipeline`은 desktop에서 공통 branch와 세 화살표를 갖고, 420px 이하에서는 별도 세로 카드 지도를 표시합니다.
- section `id`·`title`·`binds_cells`는 originals 대비 6/6 같고, 7개 code 문자열과 `static_output`도 originals 대비 동일합니다. code를 직접 실행한 출력은 7/7 일치했습니다.
- index 13개, HTML 13개, 상태 31개, WebP 31개, `.v2-frames.py.bak` 13개가 유지됩니다. hidden·dangling·orphan은 각각 0입니다.

## 접힘 통독 검사 (접힌 내용 없이 학습 목표에 도달하는가)

- 6개 절 모두 collapse 0개이며 Round 2에서 본문 변경이 없습니다.
- 텍스트만 순서대로 읽는 경로에서는 놀라움→엔트로피→CE→KL 방향→softmax 안정화→calibration→손실 가족 경계가 여전히 완결됩니다.
- §5의 낮은 ECE 범위 제한과 §6의 `H(p,q)`, distillation `p∥q`, VAE·RLHF `q∥p`, calibration 평가 조건은 접기 밖에 있습니다.
- 이번 FAIL은 본문 통독 경로가 아니라 모바일 시각자료의 핵심 라벨 충돌에서 발생합니다.

## 하류 인용 보존 확인

- §1~§5의 공식·fixture·전환 문장은 Round 1과 동일하고 §6이 회수하는 앵커도 유지됩니다.
- §6의 `모든 손실이 교차 엔트로피라는 뜻은 아닙니다`, KL 인자 방향, calibration 조건은 그대로입니다.
- 후속 `generative-ai-math`의 VAE `q∥p`, `rl-preference-optimization`의 정책 KL, `transformer-math`의 softmax·최댓값 빼기 계약과 충돌하는 삭제나 극성 반전은 없습니다.

## 실제 시각자료·수치 회귀 검사

- Chromium에서 13개 HTML의 31개 상태를 360×760, 768×760, 1200×760으로 전부 렌더했습니다.
- 세 폭 모두 가로 overflow 0, note 하단의 760px 초과 0, 상태별 stage 크기 변화 0, 활성 frame·`aria-pressed` 오류 0, console/page error 0입니다.
- 360px 전체 가시 텍스트 최솟값은 10.12px, 9px 미만 0건입니다. 13/13 루트 언어는 `ko`입니다.
- 13개 HTML은 `mathcheck.py` 13/13을 통과했습니다.
- 생성기를 저장소 밖 임시 복제본에서 연속 2회 실행했습니다. 두 실행의 13개 HTML 해시가 같고 저장된 HTML과도 13/13 일치했습니다.
- §5 과신 fixture의 bin count는 `781/834/773/792/820`, weighted ECE는 `0.1741356500…`이며 화면은 `0.174`입니다. 단순 gap 평균으로 되돌아가지 않았습니다.
- §6 분해는 `0.8018 + 0.0851 = 0.8869`, RLHF `3.5/1.0`은 설명용 fixture라는 source·본문·화면 계약을 유지합니다.
- `eval`, `new Function`, `Math.random`, `Date.now`, `allow-same-origin`, 외부 script/link는 0건입니다.

## 결함 10유형 재검사

1. **본문 주장이 그림에서 거짓** — signed zero와 손실 지도 위상은 해소됐습니다. 새 수학적 거짓은 없지만 핵심 라벨 겹침 때문에 화면의 주장을 안정적으로 읽을 수 없습니다.
2. **목록 판본 어긋남** — 재발 없음. body 상태 라벨과 버튼 라벨은 12개 다중 상태 자산에서 전부 일치합니다.
3. **인용 문자열이 화면에 없음** — 재발 없음. 다만 일부 인용 문자열이 다른 라벨과 겹쳐 판독성이 훼손됩니다.
4. **결론을 가르는 변수가 화면에 없음** — 재발 없음. ECE count·기여분과 RLHF fixture 성격은 화면에 존재합니다.
5. **고정 높이·좁은 폭 잘림** — 잘림은 0건입니다. 그러나 360px 글자 확대가 label collision을 새로 만들었습니다.
6. **같은 문자열/개념의 색 충돌** — 13개 자산 78쌍에서 새 극성 충돌은 없습니다.
7. **무출처 빈도·최상급 단정** — Round 2 본문 무변경이며 새 차단 단정은 없습니다.
8. **순서 없는 것에 순서 주장** — 손실 지도 위상은 본문의 안/밖→역할→방향→평가 조건 순서와 일치합니다.
9. **자산 간 상호작용** — ECE 두 자산의 seed·count·weighted ECE와 KL 자산들의 p/q 역할은 일치합니다. 모바일 text 확대 회귀가 여러 자산에 공통으로 나타납니다.
10. **“반영했다”가 실제로 반영됐는가** — 세 지적의 source 변경은 모두 생성물에 있습니다. 저자의 “31상태 최저 글자 높이·overflow 0”은 재현됐지만, 실제 화면의 라벨 간 겹침은 자기 보고에 없습니다.

## 아쉬운 점

### [중대] 모바일 글자 확대가 핵심 라벨의 배치를 무너뜨려 수식의 역할과 값을 겹쳐 보이게 합니다

- **위치**: 360px의 `information-surprise-states` p=1/p=.01, `kl-divergence-states` similar, `kl-pull-family-states` distillation, `ce-decomposition-states` 3상태, `rlhf-kl-anchor-states` 3상태
- **무엇이 아쉬운가**: 실제 렌더에서 `1.00`과 단위 설명, `4.61 nat`와 단위 설명이 겹칩니다. KL similar 상태는 `비교 q`와 `D_KL(p∥q)=0.12 nat`, distillation 상태는 `teacher p · 첫 인자`와 `D_KL(p∥q)`가 교차합니다. CE 분해는 `H(p)`와 `0.8018`이 세 상태 모두에서 겹치고 마지막 상태의 `H(p,q)`와 `0.8869`도 겹칩니다. RLHF 세 상태는 `원본 정책 p`와 `fixture — reward/β 계산 결과 아님`이 겹칩니다. 브라우저 bounding box 교차 면적도 각각 약 123~425px²로 재현됐습니다.
- **왜 문제인가**: 이 문자열들은 장식 라벨이 아니라 “어느 분포가 첫 인자인가”, “어느 값이 어느 항인가”, “이 숫자가 측정 결과인가 설명용 fixture인가”를 가르는 증거입니다. 중학생 수준의 설명 발판이 필요한 학습자는 겹친 화면에서 역할·값·경고를 분리해 읽기 어렵고, §3·§6이 이번 개선에서 회복한 핵심 계약을 시각자료 경로에서는 다시 놓치게 됩니다.

## 남은 관찰 (PASS 사유 아님)

- 360px ECE 가중합의 count·기여값 재배치는 핵심 계산을 읽을 수 있게 만들었고, 이 자산 자체에는 학습 차단 겹침이 없습니다. 축 제목과 일부 tick의 간격은 조밀하지만 bin별 판단은 가능합니다.
- mobile `loss-family-pipeline`은 화살표 대신 `예 → 아래 세 계약` 문면과 세 카드의 수직 순서로 관계를 전달합니다. 세 계약이 모두 노출되고 방향·calibration 범위가 맞으므로 Round 1 지적은 해소된 것으로 판정했습니다.
- §4는 기준선부터 16.2분이지만 Round 2 변경이 만든 회귀가 아니며 장 평균·code 고정비를 고려해 FAIL 사유로 올리지 않았습니다.
- visual index title 2건의 legacy 대비 변경은 Round 2에서 추가되지 않았고, 저자도 11/13 보존으로 자기 보고를 바로잡았습니다.

## 자가신고 10건에 대한 판단

- **확인 9건**: 13/13 `lang="ko"`, 31상태 최저 가시 글자 높이, 9px 미만 0, overflow·상태·console 오류 0, desktop 세 갈래, mobile 세 계약, `0.00 nat`, ECE fixture·가중값, 13/13 mathcheck·결정론, section/code/index 보호.
- **불완전 1건**: “실제 브라우저 재검증”은 글자 높이와 overflow를 재현하지만 label collision을 포착하지 못했습니다. 글자가 커졌다는 사실만으로 각 라벨이 독립적으로 읽힌다는 결론은 성립하지 않습니다.

## 잘 된 점 (되돌리지 말 것)

- 모든 HTML의 `lang="ko"`와 360px에서 9px 미만 텍스트 0건을 만든 접근성 개선 의도.
- §5 ECE 가중합에서 count를 막대 안에, 기여값을 막대 위에 분리하면서 `781/834/773/792/820`과 `0.1741356500…` fixture를 보존한 점.
- §6 desktop 지도의 하나의 shared branch와 세 하향 화살표, mobile의 `예 → 아래 세 계약` 및 CE·증류·VAE/RLHF 세 카드.
- §1 p=1에서 `0.00 nat`를 source·생성물·실제 화면 모두에 일치시키고 `-0.00`을 제거한 점.
- Round 1에서 회복한 §5 aggregate ECE 범위 제한, §6 KL 방향·손실 가족 안/밖·calibration 조건·RLHF fixture 경계.
- 7개 code/static output, 13개 asset·31개 상태, WebP 31개와 legacy source backup 13개, 상태 라벨 exact match.
- 360·768·1200px의 overflow 0, layout jump 0, console error 0과 저장 HTML 13/13 생성 결정론.
