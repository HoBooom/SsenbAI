# 저작 노트 — math.information-theory-loss (개념 전용 레슨, 신규)

- **개념 전용 레슨**(content-schema §3): notebook.json·binds_cells 미사용. 섹션 6개는 curriculum.json의 sub_topics를 그대로 승격(id 케밥, title 동일).
- **신규 저작**: 레거시 body_md 없이 처음부터 `body.flow` [시각→설명] 표준으로 저작(math-track.md).

## 6/6 섹션 완료 (2026-07-07)

- **§1 entropy(8블록)**: 놀라움 비유($I(x)=-\log p(x)$), $H(p)=-\sum p\log p$. 수학 $0\log 0=0$ 약속 vs 코드 `log(0)=-inf`·`nan` 함정(마스킹). **frames `entropy-shape-states`**(2상태: peaked H=0.45/uniform H=1.61=ln5).
- **§2 cross-entropy(8블록)**: one-hot 정답 분포 도입, $H(p,q)=-\sum p\log q$가 one-hot에서 $-\log q(y)$ 한 항으로 축약(코드 `CrossEntropyLoss`가 정수 인덱스 받는 이유). MLE와 등가(음의 로그우도). **frames `cross-entropy-penalty-states`**(3상태: good/mixed/bad, CE 0.22→0.92→2.30).
- **§3 kl-divergence-and-mutual-information(9블록)**: $D_{KL}(p\|q)=H(p,q)-H(p)$ 관계로 §1·§2 회수, VAE/distillation/RLHF KL penalty. mutual information=$D_{KL}(p(x,y)\|p(x)p(y))$로 KL의 특수경우. `torch.nn.functional.kl_div` API 함정(log_q 입력·순서) 명시. **frames `kl-divergence-states`**(2상태: similar KL=0.12/different KL=1.52) — 비대칭성 code로 실증($D_{KL}(p\|q)\ne D_{KL}(q\|p)$).
- **§4 softmax-and-log-sum-exp(8블록)**: $\text{softmax}(z)_i=e^{z_i}/\sum e^{z_j}$, 순위 보존·지수 부풀림. 안정화 트릭은 linear-algebra-numerics의 floating-point-stability를 "재사용"으로 짧게만 언급(중복 회피). temperature scaling 코드 포함. **frames `softmax-transform-states`**(2상태: raw-scores/probabilities).
- **§5 calibration(8블록)**: 확신도 vs 실제 정답률 구분, ECE 정의(연속 조건부기대값→bin 근사). temperature scaling으로 사후 보정. **frames `calibration-reliability-states`**(2상태: well-calibrated ECE=0.011/overconfident ECE=0.174) — reliability diagram, seed 7 시뮬레이션과 code가 동일 계산 공유.
- **§6 ai-link-loss-family(6블록, 종합)**: 1~5절 인용 회수(entropy/cross-entropy/KL·MI/softmax·LSE/calibration), $H(p,q)=H(p)+D_{KL}(p\|q)$ 항등식으로 분류 손실=distillation=RLHF가 entropy 가족의 변주임을 조망. code로 항등식 numpy 검증. 시각자료 미부착(종합 섹션 원칙).

모든 code 블록 static_output은 실제 python3 실행 결과와 바이트 일치 확인. §4가 §의 linear-algebra-numerics 부동소수점 섹션과 중복 없이 역할 분담(그쪽=수치 안정화 상세, 이쪽=softmax 의미). 프론트 미러 동기화는 sync-viz-assets.py로 완료 예정.

## 가독성 리듬 표준 확산 적용 (2026-07-09)

- **적용 표준**: math-track.md §2b(2026-07-09 확정) — 도입 훅 콜아웃(`왜 배우나요?`/`AI 어디에 쓰이나요?` emphasis 라벨)·`### 소제목` 독립 블록 분할(2~5)·`> **한 줄 정리**` 콜아웃(섹션당 2 내외, 종합 0~1)·소제목/콜아웃-산문 블록 분리·비유 원칙(섹션당 1 이하, 정의 선행). 챕터1(data-representation) 확정본과 동일 리듬.
- **작업 범위**: text(산문) 블록만 재구성 — 훅 신설, 소제목 삽입, 종결부 "기억할 한 문장" 산문을 `한 줄 정리` 콜아웃으로 이관(§1·§2·§3), §3의 긴 mutual-info/API 함정 블록을 소제목 경계로 2분할. **visual/formula/code 블록은 바이트 보존**(자산 지문 6/6 일치 검증 — viz/caption/body_md, katex/note/plain/vars, code/explanation_md/static_output 전 필드).
- **섹션별 요약**(수정전 블록수 → 수정후, 소제목 N, 정리 콜아웃 M, 훅):
  - §1 entropy: 8→15, 소제목 4(드문 일일수록 정보/평균 놀라움=entropy/∑ vs 마스킹/실무 헷갈림 게이지), 정리 2, 훅 O. 비유 0(놀라움은 직접 예시).
  - §2 cross-entropy: 8→15, 소제목 4(두 분포의 벌점/one-hot 한 항/왜 cross-entropy=최대우도/실무 기본 손실), 정리 2, 훅 O.
  - §3 kl-and-mutual-info: 9→18(2주제 밀도로 최장), 소제목 5(entropy 빼면/거리 아님/AI 속 KL/mutual info/수학 순서 vs API 규약), 정리 2, 훅 O.
  - §4 softmax-log-sum-exp: 8→15, 소제목 4(로짓→확률/어디에 있나/등식 vs 안전한 계산 순서/온도 조절), 정리 2, 훅 O.
  - §5 calibration: 8→15, 소제목 4(확신도 vs 정답률/왜 과신/연속 정의→bin 근사/temperature scaling), 정리 2, 훅 O.
  - §6 ai-link(종합): 6→11, 소제목 4(다섯 도구/분류·언어 손실=CE/CE=entropy+KL/RLHF와 전체 그림), 정리 0(종합 남발 금지·마지막 산문이 이미 종합 recap), 훅 O.
- **검증**: 훅 6/6, 소제목 4·4·5·4·4·4, 정리 2·2·2·2·2·0, 산문 블록 `###`/`>` 혼입 0건, 섹션별 비유 0(외부 도메인 은유 없이 직접 예시 유지), emphasis 스팬 12(훅 2×6), 자산 지문 6/6 일치.

## 2026-07-18 §6.1~§6.6 개선본 이관 (ssenbai_학습자료)

소스: `수학 for 인공지능/06_정보이론과_손실함수/6.1.md~6.6.md` → `concept.json` sections[0..5] 전면 재저작(conversion-spec.md 준수). 섹션 id·`body.katex`·`body.citations` 유지, title은 md `#` 제목(절 번호 제거)으로 교체. 훅→학습목표(불릿 변환)→`###` 소제목(구분선 리듬)→흔한 오해→스스로 확인하기→마무리 순서로 md를 충실히 이관.

### 섹션별 콘텐츠 축 ①~⑤

- **§1 entropy(30블록)**: ① 놀라움→정보량→엔트로피 도입 ② active learning·OOD 감지·confidence 모니터링 ③ 수학 $0\log 0=0$ 약속 vs 코드 `log(0)=-inf` 마스킹("코드에서는 0 확률을 조심") ④ entropy 마스킹 구현 code 1개 ⑤ 라벨링 예산 100장 시나리오. 비유 1(동전 던지기 — 1:1 대응·수학 용어 착지 md 원문 유지).
- **§2 cross-entropy(32블록)**: ① 손실=벌점 도입 ② 분류·LLM next-token 기본 손실 ③ 원-핫 벡터(수학) vs 정수 인덱스(`CrossEntropyLoss`) 표기 차이 ④ 원식=축약식 동치 확인 code 1개 ⑤ softmax 이중 적용·정답 형식 실수. MLE/음의 로그우도 연결 유지.
- **§3 kl-divergence-and-mutual-information(30블록)**: ① CE 분해→KL 도입 ② VAE/증류/RLHF ③ 수학 $\|$ 표기 vs `kl_div` API 규약(로그확률 인자·순서) — md의 코드 해설 문단에 유지 ④ 비대칭성 실증 code 1개(이산 p/q) ⑤ 방향 선택=설계 결정. mutual information은 formula 블록+해설.
- **§4 softmax-and-log-sum-exp(34블록)**: ① 로짓→확률 번역 ② 분류 마지막 층·LLM 토큰 분포·attention ③ 수학 등식 vs 안전한 계산 순서(최댓값 빼기) ④ 안정화 softmax·temperature code 2개 ⑤ LLM temperature·calibration 연결.
- **§5 calibration(33블록)**: ① 확신도 vs 정답률 ② 의료·자율주행 안전 필수 분야 ③ 연속 정의(조건부확률)를 bin 근사로 — 산문 유지 ④ seed 7 결정론 ECE code 1개 ⑤ validation에서 $T$ 탐색·고정. 비유 1(일기예보 강수확률 — md 원문, 1:1 대응 명시).
- **§6 ai-link-loss-family(35블록, 종합)**: ① 다섯 도구 회수 ② 분류=LLM 손실 동형·증류·RLHF ③ 생략(표기 차이 논점 없음 — 앞 절에서 소화) ④ $H(p,q)=H(p)+D_{KL}$ 항등식 검증 code 1개 ⑤ "새로운 손실을 읽는 4질문" 습관. 종합 섹션이지만 md 설계 메모 3개에 따라 visual 3개 부착(구 버전의 "종합 무부착 원칙"은 md 개선본 설계가 대체).

### viz 13개 — 난점→표현→상태 구성

신규 8종(모두 matplotlib+DESIGN.md 팔레트, 다중 상태는 고정 캔버스 1280×720·bbox_inches 미사용(스펙 §6.1), 단일 상태는 recenter+tight):

1. **information-surprise-states(3상태, §6.1)** — 난점: "확률이 큰데 왜 정보가 작나요?". 표현: 좌 p(x) 막대·우 $-\ln p$ 막대의 반비례 2패널(계산 구조 — 곡선보다 직접적). 상태: p=1.0(I=0)/0.5(0.69)/0.01(4.61), 실측 -ln 값. `-0.00` 음수 0 표기·라벨 충돌은 렌더 후 자가 검수에서 수정.
2. **one-hot-mask-grid(1상태, §6.2)** — 난점: "합이 있는데 왜 한 항만 보나요?". 표현: q/-ln q/p/곱 4행 숫자 격자(vizstyle sq), 정답 열만 PRIMARY, 0 열은 FAINT, 우측 sum=0.2231 화살표. code 블록 수치(0.2231)와 결속.
3. **kl-pull-family-states(3상태, §6.3)** — 난점: VAE/증류/RLHF 속 KL이 같은 역할임을 못 봄. 표현: 동일 그림(p 고정+q+당기는 화살표)에 라벨만 교체 — "같은 구조, 다른 이름"을 상태 전환 자체로 체험. md 메모의 2.5D 기둥 대신 평면 분포 곡선 채택(분포 비교는 §4.1상 곡선이 명확).
4. **softmax-stability-states(3상태, §6.4)** — 난점: "수학적으로 같은데 왜 코드는 다르게?". 표현: 숫자 격자 흐름 — [1000,999,998]→inf(ORANGE 경고)/[0,-1,-2]→[1.000,0.368,0.135] 합 1.503(PRIMARY)/등식+softmax [0.665,0.245,0.090] 동일. 전부 실측값.
5. **ece-binning-states(3상태, §6.5)** — 난점: $|B_m|/n$ 가중치의 필요성. 표현: code 블록과 동일 시뮬레이션(seed 7)의 bin별 쌍막대→gap 화살표(ORANGE)→gap×weight=기여분 표 합산 ECE 0.174. 프레임 수치=코드 실행값(n=781/834/773/792/820).
6. **loss-family-pipeline(1상태, §6.6)** — 난점: 다섯 도구의 위치 관계. 표현: 각진 박스+화살표 평면 지도(md 메모의 2.5D 대신 §4.1 "데이터 흐름" 표현 — 절 번호 태그 병기). 박스-텍스트 겹침은 자가 검수 2회 반복으로 해소.
7. **ce-decomposition-states(3상태, §6.6)** — 난점: 세 공식의 관계 암기 부담. 표현: 누적 막대 H(p) 0.8018→+D_KL 0.0851→=H(p,q) 0.8869 동일 높이 점선 비교. code 블록 수치와 동일.
8. **rlhf-kl-anchor-states(3상태, §6.6)** — 난점: KL penalty가 추상 정규화로 읽힘. 표현: 정책 분포 곡선 — 원본만/보상만(shift 3.5, ORANGE)/KL 정박(shift 1.0, PRIMARY) 이동 거리 대비.

재사용 5종(모두 실제 프레임을 Read로 열어 md 설계 메모와 상태·수치 일치 확인 후 재사용 판정):

- `entropy-shape-states`(2상태) — 메모 "뾰족/균등 5클래스 H=0.453/1.609"와 일치(프레임 표기 0.45/1.61 반올림).
- `cross-entropy-penalty-states`(3상태) — 메모 "one-hot 고정+good/unsure/bad 0.223/0.916/2.303"와 일치(0.2231/0.9163/2.3026).
- `kl-divergence-states`(2상태) — 메모 "같은 p 위 가까운/먼 q+겹침 면적+KL 값"과 일치(0.12/1.52 nats).
- `softmax-transform-states`(2상태) — 메모 "음수·합 2.3 로짓 vs 양수·합 1.0 확률"과 일치.
- `calibration-reliability-states`(2상태) — 메모 "대각선 위/아래 reliability diagram"과 일치(ECE 0.011/0.174, 0.95→0.78 본문 결속).

### code static_output 재검증

7개 code 블록 전부 `tools/viz/.venv/bin/python` 실행 출력과 문자 단위 일치(PASS) — §1 entropy(0.4531/1.6094/0.673), §2 CE(0.2231/2.3026/0.2231), §3 KL(0.1927/0.2231), §4 softmax([0.6249…]/1.0/0 0)·temperature(3행, `0.23  ` 이중 공백 포함 일치), §5 ECE(0.174), §6 항등식(0.8018/0.8869/0.0851/0.8869). §5 코드는 `default_rng(7)` 고정 시드 결정론(스펙 §2.8 허용 — 난수 사용이지만 시드 고정).

### md 원문과 달리한 점

- md의 "예상 출력은 …" 산문은 code 블록 `explanation_md`로 재구성(출력값은 전부 실측과 동일 — 수치 수정 없음).
- §1 code의 md 산문 "0.4531, 1.6094, 0.673" 그대로 재현됨(round가 후행 0을 제거해 0.673).
- 구버전 concept.json의 §1 entropy 코드에 있던 scipy 비교 줄은 md 개선본에 없어 md 기준으로 대체(설명 산문에서 scipy 언급 유지).
- viz 설계 메모의 "2.5D" 지정 2건(kl-pull-family, loss-family-pipeline, rlhf-kl-anchor 메모)은 math-track §4.1 표현 매핑에 따라 평면 곡선/박스 지도로 구현(분포·데이터 흐름은 2.5D가 명확성을 더하지 않음 — 사유 상기).
- 6.6 섹션은 구버전에서 시각자료 0개("종합 섹션 원칙")였으나 md 개선본 설계 메모 3개에 따라 visual 3개 부착.
- 프레임 안 한글 금지 규칙에 따라 viz 라벨·주석은 영문/수식으로 작성(버튼 label·alt는 한국어).

### 미해결/사람 판단 필요

- `body.citations`는 기존 값 유지 — §4 인용의 `Guo2017-modern-calibration`(calibration 논문)은 temperature scaling 언급과 정합하나, §1 `CoverThomas2006` 등은 새 본문에서 명시 인용되지 않음(내용상 어긋남은 없음, 표시용).
- 프론트 미러 동기화(`scripts/sync-viz-assets.py`)·DB 시드는 스펙 §1에 따라 리더가 일괄 수행 예정(미실행).

## 2026-07-19 "스스로 확인하기" 섹션 폐지

사용자 결정. 개선본 이관 때 md에서 따라온 `### 스스로 확인하기`(자가 점검 질문 목록)를 전 섹션에서 제거했다. 소제목 블록 + 질문 목록 블록 + 앞선 구분선을 함께 지워 구분선 중복 없이 [본문 → 흔한 오해 → 마무리] 리듬을 유지한다. 개념 본문은 읽기 흐름 중심으로 두고, 확인 문항은 별도 assessment(문항 뱅크) 소관으로 분리한다는 방침.

## 2026-08-02 §6.4 엄격 실제 렌더 재검수

- `softmax-stability-states`를 텍스트 중심 빈 판에서 로짓 숫자 카드→지수 계산→실패/안전 결과가 연결되는 계산판으로 재구성하고, 360px에서는 세로 전용 구조를 사용합니다.
- `[1000,999,998]`, shift `[0,-1,-2]`, exp `[1.000,0.368,0.135]`, 합 1.503, softmax `[0.665,0.245,0.090]` fixture와 세 상태의 수학적 동등성은 그대로 보존합니다.
- 보호: 큰 로짓의 overflow와 max-shift의 수치 안정성을 한 흐름에서 비교하는 계약을 텍스트 슬라이드 형태로 되돌리지 않습니다.
