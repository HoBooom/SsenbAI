# 수학 8장 `math.transformer-math` geometry·matrix·token 개선 독립 검증 r2

## 판정: PASS

- r1의 학습 차단 결함 3건이 현재 staging·source·HTML과 결함 표적 실제 렌더에서 모두 해소됐습니다.
- 이번 라운드에서 새로 생긴 거짓 진술, 논증 단절, 판독 불가, 계산 계약 위반은 찾지 못했습니다.
- 아래 `남은 관찰`은 PASS 사유가 아니며, 학습을 실제로 막는 결함으로 판단하지 않은 항목입니다.

## 직전 확정본 대비 diff 요약 (직접 확인한 것)

- §3 `attention-token-vector-matrix-states`의 방향 fixture는 `Q_it=[1,0]`, `K_cat=[1,0]`, `K_ate=[√0.5,√0.5]`, `K_it=[0,1]`로 바뀌었습니다. 세 Key의 길이가 모두 1이고, source가 계산하는 scaled score와 생성 HTML의 score 행은 `0.707 > 0.500 > 0.000`입니다.
- Path C 6개 자산은 생성된 SVG의 실제 viewBox 비율을 모바일 frame에 반영하고 모바일 SVG 글자를 보정하는 공통 경로를 사용합니다. 결함 표적 렌더에서 실제 글자 bounding height 최솟값은 298px에서 약 **10.5px**였고 10px 미만인 핵심 라벨은 없었습니다.
- `head-split-concat-states`의 ③·④은 각각 단일 폭 숫자 패널이며 숫자 셀에 줄바꿈 금지가 적용됐습니다. 298px 실제 렌더에서 보이는 모든 numeric `.cell`은 `scrollHeight<=clientHeight`, `scrollWidth<=clientWidth`였습니다.
- r2 변경 뒤에도 서로 다른 fixture의 전환 설명, fused QKV의 `X` fan-out, projected QKV→reshape→head attention→concat/`W_O`, block 포함 관계와 §5의 residual·LayerNorm 경계가 source·HTML·staging에 남아 있습니다.

## 접힘 통독 검사 (접힌 내용 없이 학습 목표에 도달하는가)

- 6절 모두 collapse 0개입니다. 접기를 열어야만 얻는 핵심 전제는 없습니다.
- 주 흐름은 `token id → embedding row → +position → X → Q/K/V → score → scaling·mask·softmax → weights·V → heads → concat/W_O → residual/LN → repeated block`을 완결합니다.
- r1에서 끊겼던 방향→내적→score 연결은 단위 Key라는 통제 조건과 수치 순서가 함께 노출되어, 화면을 포함한 통독에서도 자기모순 없이 도달합니다.

## 하류 인용 보존 확인

- §1의 `X:(3,4)`가 §2 QKV로, §2 Q/K와 V가 §3 score와 weighted sum으로, §3 context가 §4 head별 attention으로 이어지는 shape·역할 앵커가 유지됐습니다.
- §4 `Concat:(3,4)→W_O`는 §5 residual 입력으로, §5 MHA/FFN의 두 경계는 §6 block 포함 관계로 회수됩니다.
- token id=주소, 행벡터 `XW`, projected tensor가 reshape 대상이라는 문면, 동일 `F_l(h)` 통제, `I+J_F` 비보장, LayerNorm affine 전후가 모두 주 흐름에 남아 있습니다. 사라진 문장을 뒤 절이 허위로 부르는 경우는 찾지 못했습니다.

## 결함 10유형 재검사

1. **본문 주장이 그림에서 거짓** — 재발 없음. 단위 Key의 방향 정렬 순서와 화면 score `0.707 > 0.500 > 0.000`이 일치합니다.
2. **목록·판본 어긋남** — 재발 없음. Q/K/V, attention 3단계, MHA 4단계의 수·순서·문면이 유지됐습니다.
3. **인용 문자열이 화면에 없음** — 재발 없음. 자동 literal 대조가 HTML 버튼 64개와 staging의 강조 상태 라벨 **64/64 일치**를 냈습니다.
4. **결론 변수 미노출** — 재발 없음. 단위 길이 통제, Q/Key 방향, scaled score, fixture 한정이 화면과 설명에 함께 있습니다.
5. **공백·잘림·내부 overflow** — 재발 없음. 결함 표적 298px 렌더에서 Path C 글자 최솟값 약 10.5px, head numeric cell 수직·수평 초과 0, 외부 overflow 0, 표적 상태 높이 점프 0이었습니다.
6. **같은 문자열의 색 충돌** — r2 diff가 새로 만든 극성·개념 색 충돌을 찾지 못했습니다.
7. **무출처 빈도·최상급 단정** — r2 diff에 새로 생긴 세계 빈도·최상급 단정이 없습니다.
8. **순서 없는 것에 순서 주장** — 재발 없음. fan-out은 동시 분기이고 projection→reshape→attention→concat은 실제 의존 순서로 구분됩니다.
9. **자산 간 상호작용** — 기존 22자산의 fixture·shape·전달 계약을 source/HTML diff로 재확인했습니다. 단위 Key 자산은 앞 attention 숫자판과 별도 fixture임을 명시해 동일 run 오독을 막습니다.
10. **“반영했다”와 실제** — 아래 자동 게이트와 결함 표적 렌더에서 r2 자기 보고의 핵심 수치가 재현됐습니다.

## 실제 렌더·자동 게이트 증거

- 최신 리더 지시에 따라 직접 Chrome 재검증은 r1 결함에 직접 해당하는 Path C·head 표적 뷰를 298px에서 확인하고, 나머지 회귀는 source/HTML diff로 판정했습니다.
- 단위 Key 화면은 `Key 길이=1: 같은 방향일수록 큼`을 표시하고, 다음 score 화면과 aria 설명은 `[0.707,0.500,0.000]`을 표시합니다. source의 SymPy/NumPy fixture와 같은 값입니다.
- Path C 표적 뷰의 실제 SVG text bounding height 최솟값은 약 **10.5px**, 10px 미만 라벨 0건이었습니다. token·축·Q/K 이름과 score 설명이 판독 가능했습니다.
- `head-split-concat-states` ③·④을 포함한 표적 numeric cell의 최대 `scrollHeight-clientHeight=0`, `scrollWidth-clientWidth=0`이었습니다.
- `backend/.venv/bin/python tools/viz/mathcheck.py .../*.html`: **22/22 PASS**.
- 저장소를 건드리지 않는 project-root 미러에서 direct builder와 Path C 6개 source를 두 번 생성한 뒤 22 HTML+index를 비교했습니다: **23/23 byte-identical**.
- canonical 메타에 staging 6절을 메모리 병합한 `validate_concept`: **violations 0**.
- staging code 직접 실행과 `static_output`: **5/5 exact**.
- staging `visual.body_md`의 강조 상태 라벨과 HTML 버튼: **64/64 literal match**, mismatch 0.

## 아쉬운 점

- 없음.

## 남은 관찰 (PASS 사유 아님)

- 추정 시간은 §1 **17.65**, §2 **14.70**, §3 **16.64**, §4 **15.10**, §5 **15.52**, §6 **15.41분**, 평균 **15.84분**입니다. 평균 목표 상단보다 0.84분 높습니다.
- 이 초과는 §1·§3에서 기준선에 없던 의미공간과 token→vector→matrix 관찰 근거를 포함한 결과입니다. 해당 자산들은 텍스트 반복이 아니라 추상을 실제 판단 장면으로 바꾸는 역할을 하므로, 현재 0.84분 초과가 학습을 실제로 방해한다고 보지 않았습니다. 분량 목표의 예외 수용 여부는 리더 판단 사항입니다.
- 직접 재렌더 범위 밖의 자산은 이번 라운드에서 source/HTML diff와 자동 게이트로 회귀를 판단했습니다. 이는 미확인 사항이 아니라 이번 r2 검증 범위의 명시입니다.

## 자가신고 8건에 대한 판단

1. **단위 Key로 방향 효과 통제** — 사실. 세 Key norm이 1이고 방향·내적·score 순서가 일치합니다.
2. **Path C 모바일 최소 글자 10px 이상** — 결함 표적 298px 실제 렌더에서 재현됐습니다(최소 약 10.5px).
3. **head ③·④ cell overflow 0** — 결함 표적 실제 렌더에서 재현됐습니다.
4. **외부 overflow·상태 높이 점프 회귀 없음** — 표적 렌더와 source/HTML diff에서 회귀를 찾지 못했습니다.
5. **mathcheck 22/22** — 독립 재현됐습니다.
6. **source 2회 생성 23/23 byte-identical** — project-root 미러에서 독립 재현됐습니다.
7. **aggregate validator·code/static·label literal** — 각각 violations 0, 5/5 exact, 64/64로 독립 재현됐습니다.
8. **평균 15.84분과 보호 앵커 유지** — 산출값과 현재 구조가 일치합니다. 목표 상단 초과는 남은 관찰이지만 학습 차단 결함은 아닙니다.

## 잘 된 점 (되돌리지 말 것)

- 세 Key 길이를 통제하면서 `cat`·`ate`·`it`의 방향 차이를 `0.707 > 0.500 > 0.000`으로 잇고, 별도 설명 fixture라는 한정을 유지한 구성을 되돌리지 말아야 합니다.
- Path C의 공통 frame 비율과 실제 렌더 글자 하한, `head-split-concat-states` 숫자 셀의 한 줄 판독성을 보호해야 합니다.
- 서로 다른 fixture의 입력·출력 shape·다음 전달을 명시한 전환 설명을 유지해야 합니다.
- §2의 행벡터 오른쪽 곱과 `qkv-matmul-grid` 검산, fused QKV의 `X` fan-out을 유지해야 합니다.
- projected QKV→head reshape→head별 attention→concat/`W_O`의 포함·의존 관계를 유지해야 합니다.
- §6에서 embedding을 반복 block 밖에 두고, MHA 안에 QKV·scaled attention·concat/`W_O`를 포함하며, MHA/FFN의 두 residual·norm 경계와 block ×N 범위를 구분한 구조를 되돌리지 말아야 합니다.
- §5의 동일 `F_l(h)` 통제, `I+J_F` 비보장, LayerNorm affine 전후, pre/post-LN 경계를 보호해야 합니다.
- mathcheck, 결정론적 2회 생성, aggregate schema, code/static, label literal 게이트가 모두 통과하는 현재 상태를 보호해야 합니다.
