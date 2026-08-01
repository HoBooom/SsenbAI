# 수학 8장 `transformer-math` 개선 검증 — Round 2

## 판정: PASS

- 6개 절 평균 진단 점수: **93.8/100**
- 절별 게이트: **PASS 6개 / FAIL 0개**
- Round 1의 유일한 FAIL 사유였던 §5 residual 비교의 혼입 변수가 해소됐습니다.
- 두 상태는 같은 seed 7, 같은 5개 초기값, 같은 40개 층별 가중치, 같은 하위층 함수 $F_\ell(h)=0.1W_\ell h$를 사용합니다. 실제 source에서 residual 분기가 추가하는 차이는 $+h_\ell$ 하나뿐입니다.
- §1·§2·§3·§4·§6의 Round 1 PASS 내용과 19개 visual·53상태·보호 계약에도 회귀가 없습니다.

## 이전 라운드 지적 해소 확인

| Round 1 지적 | Round 2 직접 확인 | 판정 |
|---|---|:---:|
| without 상태는 `h=W@h`, residual 상태는 `h=h+0.1W@h`여서 residual 유무 외에 하위층 계수도 달랐음 | 현재 두 상태 모두 먼저 `f=ALPHA*(W@h)`를 계산합니다. without은 `h=f`, residual은 `h=h+f`이며 `ALPHA=0.1`은 공통입니다. | 해소 |
| 같은 초기값·층별 W라는 화면 선언을 곡선에 귀속할 수 없었음 | 독립 재계산에서 두 실행의 초기값 배열과 5×40개 W 배열이 각각 `array_equal=True`였습니다. 시작 norm은 다섯 경로 모두 4.0입니다. | 해소 |
| 결론을 가르는 계수 차이가 화면에 보이지 않았음 | 제목은 “같은 F(h)에서 +h 항만”, readout은 `F(h)=0.1 W h`, note와 두 상태 ARIA label은 같은 F와 residual 상태의 `+h`만을 명시합니다. §5 visual body도 같은 두 갱신식을 적습니다. | 해소 |
| 곡선 차이를 residual identity 경로에 귀속할 수 없었음 | 공통 F만 반복한 최종 norm은 약 $6.20\times10^{-40}$~$7.29\times10^{-39}$, 같은 F에 $+h$를 더한 최종 norm은 4.32~5.62입니다. 통제 조건이 같으므로 이 fixture 안의 차이는 identity 경로 유무에서만 생깁니다. | 해소 |

## 절별 점수와 게이트

| 절 | 점수 | 게이트 | Round 2 판단 |
|---|---:|:---:|---|
| §1 embedding·위치 | **88** | PASS | Round 1 PASS 내용과 3개 visual·상태에 회귀 없음. |
| §2 Q·K·V | **96** | PASS | `$xW` 행벡터 convention, Q·K/V 역할, fused QKV 정합 유지. |
| §3 scaled attention | **95** | PASS | self/cross-attention shape 구분과 scaling의 포화 완화 범위 유지. |
| §4 multi-head | **94** | PASS | projection 뒤 reshape, head별 attention, concat·`W^O` 순서 유지. |
| §5 residual·LN | **95** | PASS | residual 비교가 동일 F의 통제 비교가 됐고 `$I+J_F`의 비보장 범위, affine 전후, pre/post-LN 설명도 보존됨. |
| §6 AI 연결 | **95** | PASS | embedding 반복 범위, MHA 포함 관계, FFN과 두 residual/norm 경계, 설명용 도메인 fixture 한정 유지. |

## 직전 확정본 대비 diff 요약 (직접 확인한 것)

- Round 2 변경은 §5 flow 3 `residual-stability-states` 해설, 해당 source, 생성 HTML과 저자 보고에 한정됩니다.
- section id·title과 flow 블록 수 `28/31/32/32/31/34`는 전부 보존됐습니다.
- 최초 기준선 대비 변경 블록 수는 Round 1과 같은 **0/2/9/7/10/7**입니다. §1·§2·§3·§4·§6의 변경 범위가 늘어나지 않았습니다.
- 5개 code 블록의 `code`·`static_output`·`language`·`binds_cells` 보호 필드는 최초 기준선과 **5/5 동일**합니다.
- index는 **20개 = interactive 19 + hidden frames 1**, visible ref 19개·unique 19개·orphan 0을 유지합니다.
- v2 source backup 19개와 기존 frame 디렉터리 20개가 유지됩니다.

## 접힘 통독 검사

- 6개 절 모두 collapse 0개이며 접기를 열지 않는 경로가 전체 학습 경로입니다.
- §5 첫 visual은 이제 같은 $F_\ell$을 고정한 뒤 identity 경로의 유무만 비교합니다. 이어지는 residual 식 $y=x+F(x)$, Jacobian $I+J_F$, LayerNorm의 토큰 내부 축·affine 전후, pre/post-LN까지 논리가 끊기지 않습니다.
- §1→§6의 embedding+위치 → Q/K/V → scaled attention → projected multi-head → residual/LN → 실제 block 조립 흐름도 유지됩니다.

## 하류 인용 보존 확인

- §5의 residual 식, identity 항의 도움과 비보장 범위, LayerNorm fixture, affine 전후, pre/post-LN은 §6의 MHA·FFN 두 sublayer 경계에서 그대로 회수됩니다.
- §1·§2·§3·§4의 보호 앵커와 §6의 LLM·ViT·추천·그래프 연결도 Round 1 판본과 같은 의미로 살아 있습니다.
- Round 2 변경으로 사라지거나 허위가 된 하류 인용은 없습니다.

## 시각자료·실행 검증

- `mathcheck.py`: **19/19 PASS**
- staging 6절 메모리 병합 `validate_concept`: 위반 **0**
- 수정 source 재생성: exit 0, SHA-256 `45aee98556279fb547a8ac38555957c8b7221eeb39828845761fb91fdfa47366` 전후 동일
- residual 통제 조건 독립 재계산:
  - 초기값 배열 동일: `True`
  - 층별 W 배열 동일: `True`
  - 시작 norm: `[4,4,4,4,4]`
  - without 최종 norm: 약 $10^{-40}$~$10^{-39}$
  - residual 최종 norm: 4.32~5.62
- 실제 브라우저 전체 회귀:
  - 360px: 19개·53상태, 가로 넘침 0, 720px 초과 0, 상태 활성 오류 0
  - 768px: 19개·53상태, 가로 넘침 0, 720px 초과 0, 상태 활성 오류 0
- 수정 visual 두 상태는 360px에서 문서 높이 502px·최하단 471px, 768px에서 문서 높이 630px·최하단 600px로 동일합니다. 상태 전환에 따른 레이아웃 점프나 잘림이 없습니다.
- 제목·상태 버튼·층 축 0~40·공통 F readout·한계 note를 실제 렌더에서 확인했습니다.

## 결함 10유형 재검사

1. **본문 주장이 그림에서 거짓** — Round 1 재발 건 해소. source·HTML·§5 body의 두 갱신식이 같습니다.
2. **목록·판본 어긋남** — 재발 없음. Round 1 PASS였던 QKV·shape·head·block 판본 유지.
3. **인용 문자열이 화면에 없음** — 재발 없음. 수정 상태 2개와 전체 53상태 전환 확인.
4. **결론을 가르는 변수가 화면에 없음** — 해소. 공통 `F(h)=0.1Wh`와 residual 상태의 `+h`가 화면에 명시됩니다.
5. **고정 높이·좁은 폭 잘림** — 360/768 전체 53상태에서 재발 없음.
6. **같은 문자열·개념의 색 충돌** — Round 2 변경으로 생긴 충돌 없음.
7. **무출처 빈도·최상급 단정** — 새 단정 없음. 실제 학습의 gradient 안정성을 보장하지 않는다는 한계가 유지됩니다.
8. **순서 없는 것에 순서 주장** — 재발 없음. 공통 F 계산 뒤 identity 항 유무라는 비교 순서가 source와 화면에서 같습니다.
9. **자산 간 상호작용** — §5의 stability→residual path→LayerNorm 세 자산은 residual 효과, Jacobian, affine 정규화를 서로 다른 판단으로 유지합니다. 다른 171쌍의 Round 1 PASS 계약에도 변경 없음.
10. **“반영했다”와 실제** — 저자 보고의 source 식, 본문·라벨, hash, index, 19/53상태, 보호 필드 주장을 직접 재현했습니다.

## 아쉬운 점

- 없음.

## 남은 관찰 (PASS 사유 아님)

- §1의 약 16.1분 분량은 Round 1과 같습니다. baseline PASS 보호에 따른 비차단 관찰입니다.
- §3 softmax 식의 분모 상한 `n`과 앞 문단의 `n_q,n_k` 표기 차이는 Round 1의 비차단 관찰로 남아 있습니다.
- source visual은 아직 frontend mirror와 실제 lesson route에 동기화되지 않았습니다. 이는 리더 통합 단계의 잔여이며 Round 2 저자 범위 밖입니다.
- 360px의 로그축 글자는 작지만 축·끝값·두 곡선군과 본문 판단은 실제 렌더에서 식별됐고, Round 2 변경으로 생긴 회귀는 아닙니다.

## 자가신고 7건에 대한 판단

1. **두 상태가 같은 `F_l(h)=0.1W_lh` 사용** — 일치.
2. **seed·초기값·층별 W·5경로·40층 동일** — 독립 배열 비교로 일치.
3. **residual 상태에서만 `+h` 추가** — source 분기와 생성 HTML·본문에서 일치.
4. **§5 visual body/source/HTML만 변경** — section 구조·최초 기준선 대비 변경 블록 수와 Round 1 PASS 절 보호에서 일치.
5. **index 20·visible 19/53·backup 19·frame dir 20** — 일치.
6. **mathcheck 19/19·schema 0·결정론 hash** — 직접 재실행해 일치.
7. **360/768 두 상태 잘림·점프 없음** — 수정 visual뿐 아니라 전체 19/53상태 브라우저 회귀에서 일치.

## 잘 된 점 (되돌리지 말 것)

- §5 residual 비교에서 두 상태의 하위층 함수를 `$F_\ell(h)=0.1W_\ell h$`로 고정하고 identity 경로만 실험 변수로 둔 점.
- source·화면 제목·readout·note·ARIA label·본문의 두 갱신식을 같은 판본으로 맞춘 점.
- 공통 로그축에서 without 경로의 실제 신호 소실을 숨기지 않고 residual 경로와 직접 비교한 점.
- 이 fixture를 실제 Transformer의 gradient 안정성이나 모든 깊이의 norm 보장으로 확대하지 않은 한계 문장.
- Round 1에서 PASS한 Q/K/V convention, scaling 목적, cross/self shape 구분, projected head reshape, LayerNorm affine 전후, 실제 Transformer block 구조와 도메인 fixture 한정을 그대로 보존한 점.
- visible 19개·53상태, index·hidden 자산, source/frame backup, code/static output 계약을 유지한 점.
