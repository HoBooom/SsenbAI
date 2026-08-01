# 수학 for 인공지능 6장 — 정보이론과 손실함수 개선 브리프

## 기준선과 작업 경계

- 기준 시점: 2026-07-31 현재 워킹트리
- 원본: `_workspace/content/math/information-theory-loss/`
- 변경 불가 대조군: `_workspace/refine/math-information-theory-loss/originals/`
- 절별 staging: `_workspace/refine/math-information-theory-loss/sections/`
- 원본 스냅샷 6개와 staging 6개는 대응 `concept.json` section 객체와 구조 해시가 각각 일치합니다.
- 개선 라운드는 section 파일만 다룹니다. 원본 `concept.json`·`notes.md`·visual index·프론트엔드는 리더 병합 전 수정하지 않습니다.
- section의 `id`·`title`·`binds_cells`와 code/static output fixture는 보호 대상입니다.

## 대상 학습자와 이번 목표

- 대상은 **중학생 수준의 설명 발판이 필요한 AI 엔지니어 지망 대학생**입니다. 로그·확률분포를 처음 보더라도 직관에서 정의와 실무 판단까지 따라와야 합니다.
- 사건의 놀라움 → 분포의 평균 놀라움 → 정답과 예측의 벌점 → 분포 차이와 방향 → 로짓의 안정적 확률화 → 확률의 정직성 → 손실 가족의 적용 범위 순서로 장의 인과를 완결합니다.
- 각 절은 “왜 배우는가”, 구체적인 AI 사용 지점, 실제 코드/API에서 무엇을 판단하는가를 주 흐름에서 확보합니다.
- 교차 엔트로피·KL·calibration을 한 가족으로 묶되 서로 다른 계약(분포 방향, 정답 사건, 평가 모집단)을 지우지 않습니다.
- 이번 기준선의 상세 판정과 결함 인과는 `reports/baseline-score.md`에 있습니다. 수정 방법은 이 브리프와 보고서에서 지시하지 않습니다.

## 분량 예산과 현재 추정

추정식은 `주 흐름 문자수/600 + visible visual×1.0 + code×2.5`입니다. 주 흐름 문자는 접기 밖 `body_md + visual.body_md + formula note/plain + code explanation_md`를 셌고 code 원문은 제외했습니다.

| 절 | 주 흐름 | 접기 | visible viz | code | 추정 |
|---|---:|---:|---:|---:|---:|
| 1. `entropy` | 4,651자 | 0자 | 2 | 1 | 12.3분 |
| 2. `cross-entropy` | 5,236자 | 0자 | 2 | 1 | 13.2분 |
| 3. `kl-divergence-and-mutual-information` | 5,094자 | 0자 | 2 | 1 | 13.0분 |
| 4. `softmax-and-log-sum-exp` | 5,507자 | 0자 | 2 | 2 | 16.2분 |
| 5. `calibration` | 5,106자 | 0자 | 2 | 1 | 13.0분 |
| 6. `ai-link-loss-family` | 6,157자 | 0자 | 3 | 1 | 15.8분 |

- 장 평균은 약 13.9분으로 10~15분 대역 안입니다.
- 4절과 6절은 개별 상단을 넘습니다. 4절은 code 2개, 6절은 visible viz 3개의 고정비를 갖습니다.
- 현재 collapse는 6절 모두 0개입니다. 접기 도입 여부와 무관하게 핵심 정의·판단 계약·하류 인용 앵커는 주 흐름에 남아야 합니다.

## 절 목록과 앞뒤 연결

1. `entropy`는 사건 하나의 정보량에서 분포 전체의 평균 놀라움으로 확장하고, “한 분포”에서 “정답과 예측 두 분포”를 비교하는 교차 엔트로피로 넘깁니다.
2. `cross-entropy`는 one-hot에서 한 항만 남는 분류 손실과 MLE/NLL을 세우고, 총 벌점 중 모델 어긋남만 분리하는 KL로 넘깁니다.
3. `kl-divergence-and-mutual-information`은 KL의 비대칭성과 방향 선택을 세우고 VAE·증류·RLHF, 결합분포와 독립분포의 MI로 확장합니다. 이 방향 계약은 6절과 후속 생성·RL 장이 사용합니다.
4. `softmax-and-log-sum-exp`는 로짓→확률과 최댓값 빼기·log-sum-exp를 세우고, 같은 온도를 확률 보정에 사용하는 5절로 넘깁니다.
5. `calibration`은 confidence와 실제 정답률, reliability diagram, ECE와 temperature scaling을 세우고 6절의 배포 판단으로 넘깁니다.
6. `ai-link-loss-family`는 앞 다섯 절을 회수해 분류·LLM·증류·RLHF의 공통점과 적용 경계를 결말로 남깁니다.

## notes에서 추출한 보호 항목 — 되돌리지 말 것

- §1: `I(x)=-log p(x)`, `H(p)=-sum p log p`, bit/nat 구분, `0 log 0=0`과 코드 마스킹, fixture `0.4531 / 1.6094 / 0.673`.
- §2: one-hot `p=[0,0,1,0]`, 예측 `good=[0.05,0.10,0.80,0.05]`, `bad=[0.35,0.35,0.10,0.20]`, `H(p,q)=-log q(y)`, 출력 `0.2231 / 2.3026 / 0.2231`, MLE/NLL 연결과 라이브러리의 로짓 입력 계약.
- §3: `D_KL(p||q)=H(p,q)-H(p)`, KL 비대칭성과 인자 순서, 코드 출력 `0.1927 / 0.2231`, VAE `D_KL(q||p)`·증류 `D_KL(p||q)`·RLHF `D_KL(q||p)`의 방향 구분, MI의 결합분포 대 독립분포 정의.
- §4: logits fixture `[2.0,1.0,0.3,-1.0]`, 안정화 `z-z.max()`, 출력 `[0.6249,0.2299,0.1142,0.0311]`, log-sum-exp 항등식, temperature 출력 3행과 순위 보존.
- §5: confidence와 accuracy의 구분, seed 7·N=4000·5 bins fixture, 가중 ECE `0.174`, validation에서 정한 temperature를 배포에 고정한다는 계약, ECE·하위집단 한계.
- §6: `p=[0.7,0.2,0.1]`, `q=[0.5,0.3,0.2]`, `H(p,q)=H(p)+D_KL(p||q)`와 출력 `0.8018 / 0.8869 / 0.0851 / 0.8869`, “모든 손실이 교차 엔트로피는 아님”의 적용 경계.
- 7개 code 블록의 현재 실행 출력은 static output과 7/7 문자 단위로 일치합니다.

## 하류 인용 앵커

### 이 장 안의 역참조

- §2는 §1의 “한 분포의 엔트로피”를 교차 엔트로피와 대조합니다.
- §3은 §1 `H(p)`와 §2 `H(p,q)`를 빼서 `D_KL`을 세웁니다.
- §4는 §2의 교차 엔트로피가 logits를 직접 받는 안정화 이유를 회수하고 §5 temperature scaling의 전제를 세웁니다.
- §5는 §4 softmax·temperature와 §2 교차 엔트로피를 과신의 배경으로 부릅니다.
- §6은 §1~§5를 절 번호와 공식으로 전량 회수합니다. 위 보호 문자열은 접기 안으로 숨거나 사라지면 안 됩니다.

### 후속 수학 레슨이 사용하는 계약

- `generative-ai-math`는 VAE ELBO의 `D_KL(q(z|x)||p(z))`와 “잠재분포를 표준정규 근처에 둔다”는 의미를 사용합니다.
- `rl-preference-optimization`은 preference cross-entropy와 RLHF 목적의 `KL(pi||pi_ref)`·reward hacking 방지 역할을 사용합니다.
- `transformer-math`는 softmax의 합 1·순위 보존·점수 포화와 최댓값 빼기 안정화를 attention 계산에서 사용합니다.

## visible 시각자료 전수 목록과 숨김·고아 집계

- flow 노출 visual 13개, index 항목 13개, 실제 상태 프레임 31장, 생성 소스 13개입니다.
- flow 미참조 index 항목 0, index 미등록 flow 참조 0, index 미참조 frame 0, index 미참조 source 0, 누락 frame 0입니다.
- 13개 자산의 78쌍을 fixture·색 의미·순서·결론 선공개·본문 역할 관점으로 대조합니다.

| 절 | viz | 상태 수 | 현재 표현 | 학습 난점 | 관찰 뒤 학습자가 내려야 할 결정 |
|---|---|---:|---|---|---|
| §1 | `information-surprise-states` | 3 | 확률/정보량 2패널 막대 | 낮은 확률이 왜 큰 정보를 주는지 | 사건 확률이 작아질수록 `-ln p`가 커지는 방향을 판정합니다. |
| §1 | `entropy-shape-states` | 2 | 5-class 막대 비교 | 한 사건 정보량과 분포 평균을 혼동 | 뾰족함은 낮은 entropy이며 정답 여부와 별개라고 판정합니다. |
| §2 | `cross-entropy-penalty-states` | 3 | one-hot과 예측 막대 중첩 | 정답은 그대로인데 벌점이 변하는 이유 | 정답 클래스에 준 확률 하나가 손실 크기를 가른다고 판정합니다. |
| §2 | `one-hot-mask-grid` | 1 | 4행 숫자 격자 | 합 기호에서 한 항만 남는 이유 | one-hot의 0이 비정답 항을 없앤다고 판정합니다. |
| §3 | `kl-divergence-states` | 2 | 두 밀도곡선과 겹침 | KL을 대칭 거리로 읽는 위험 | 같은 `p`에서 선택된 `q`가 바뀌면 KL 값이 달라짐을 읽되 겹침 넓이 자체가 KL 정의는 아님을 구분합니다. |
| §3 | `kl-pull-family-states` | 3 | 같은 곡선·화살표, 역할 라벨 전환 | VAE·증류·RLHF의 방향 계약이 다름 | 기법마다 기준/근사 분포와 `D_KL` 인자 순서를 따로 판정합니다. |
| §4 | `softmax-transform-states` | 2 | logits/확률 막대 전환 | 음수 점수와 확률의 차이 | 순위는 유지되고 양수·합 1 조건이 생겼다고 판정합니다. |
| §4 | `softmax-stability-states` | 3 | 숫자 격자 계산 단계 | 수학적으로 같은 식이 코드에서 실패하는 이유 | 큰 logits에서는 최댓값을 뺀 경로만 유한하게 계산된다고 판정합니다. |
| §5 | `calibration-reliability-states` | 2 | reliability plot | 높은 confidence와 실제 정답률을 동일시 | 점의 대각선 이탈 방향으로 과신/과소확신을 판정합니다. ECE 하나가 개별 예측 신뢰를 보장하지 않음은 본문 계약입니다. |
| §5 | `ece-binning-states` | 3 | bin 막대→gap→가중합 | `|B_m|/n`의 역할 | gap뿐 아니라 bin 크기가 ECE 기여도를 가른다고 판정합니다. |
| §6 | `loss-family-pipeline` | 1 | 박스-화살표 지도 | 서로 다른 손실의 계약을 한 흐름에 겹침 | 어떤 값이 분포이고 기준/비교 분포가 무엇인지 확인한 뒤 지도 적용 가능 여부를 판정합니다. |
| §6 | `ce-decomposition-states` | 3 | 누적 막대 항등식 | 세 공식 관계의 암기 부담 | `H(p)`와 `D_KL`의 합이 `H(p,q)`와 같은 높이라고 판정합니다. |
| §6 | `rlhf-kl-anchor-states` | 3 | 1D 정책 곡선 이동 | KL 계수와 reward가 정책 이동을 어떻게 가르는지 화면에 없음 | 표시된 shift가 계산 결과인지 설명용 fixture인지 구분할 수 있어야 합니다. |

## 시각자료 재설계 시 보호할 사실과 현재 제약

- 모든 노출 자산은 `type:"frames"` 레거시이고 프레임 내부 핵심 라벨이 영어입니다. 현재 한국어 body 해설이 상태를 번역하지만, 그림 단독 회상성과 최신 한국어 라벨 표준은 충족하지 않습니다.
- 레거시 이관 시 보존 대상은 fixture·seed·상태 구성/개수·학습 의도입니다. 현재 프레임이나 소스를 삭제하지 않습니다.
- 플롯 자산은 계산 수치와 축이 관찰을 가르며, 숫자 격자/파이프라인은 계산 순서와 역할 라벨이 관찰을 가릅니다. 표현이 이 판단을 대신 통보하면 결함입니다.
- §5 두 자산은 같은 seed 7 fixture를 쓰지만 `calibration-reliability-states.py`의 ECE는 단순 bin 평균, `ece-binning-states.py`와 본문 공식은 bin 크기 가중평균입니다. 반올림하면 둘 다 `0.174`라 화면 숫자만으로는 구현 차이가 숨습니다.
- §6 RLHF shift `3.5/1.0`은 reward 함수·KL 계수에서 계산된 결과가 아니라 소스에 직접 놓인 그림 fixture입니다. 관찰 결정이 계산 인과로 오인되지 않는지가 검증 대상입니다.

## 결함 10유형 자가 점검 목록

1. 본문 수치·관계가 실제 프레임과 계산에서 참인가
2. 공식·목록·체크 질문의 항목 수·순서·극성·분포 방향이 본문/자산/코드에서 같은가
3. 본문의 상태 라벨·수치 인용이 index와 실제 화면에 있는가
4. 결론을 가르는 seed·bin weight·temperature·KL 방향·reward/KL 계수가 화면에서 읽히는가
5. 레거시 aspect ratio와 실제 프레임 가장자리에 잘림이 없는가
6. 동일한 `p/q`, 정답, 예측, 경고 색이 자산 사이에서 같은 뜻인가
7. `대개·보통·가장·상당수·흔·자주·대부분·거의·종종`의 세계 주장이 출처 또는 범위를 갖는가
8. 학습·배포 파이프라인의 순서와 적용 범위에 논거가 있는가
9. 13개 자산 78쌍에서 fixture·색·라벨·결론이 충돌하지 않는가
10. notes의 “동일 계산·재사용·검증 완료” 주장이 소스·프레임·본문에서 실제로 재현되는가

## 다음 라운드로 넘기는 미해결 항목

- §5의 aggregate ECE에서 개별 확률 신뢰로 건너뛰는 문장과 두 ECE 소스의 계산 계약 차이.
- §6의 단일 loss pipeline이 KL 방향·calibration의 대상 사건·비정보이론 손실의 적용 경계를 지우는 문제.
- §6 RLHF shift 화면이 계산되지 않은 fixture를 KL 효과의 결과처럼 보이게 하는 문제.
- §3에서 KL 비대칭을 가르친 직후 동일 곡선/화살표를 재사용하는 세 상태가 방향 차이를 얼마나 보존하는지.
- 전 자산의 레거시 frames·영어 화면 라벨과 최신 자체완결 HTML·한국어 라벨 표준 사이의 이관 부채.

## 2026-07-31 후속 규율 — 수식 설명·접기·시각자료 재검수

- 대상 독자는 중학생 수준의 설명에서 출발해야 하는 AI 엔지니어 지망 대학생입니다.
- 모든 대표 공식과 인라인 수식은 접기를 열지 않아도 기호, 식의 결론, AI 사용 지점을 이해할 수 있어야 합니다.
- 항별 계산, 유도, 두 번째 수치 예시처럼 선택적으로 읽어도 되는 보충만 구체적인 제목의 `collapse`에 둡니다. 핵심 정의·판단 규칙·뒤 절이 인용하는 전제는 접지 않습니다.
- 시각자료는 실제 화면에서 목적·본문 수치·표현 선택·축/눈금·상태·모바일·접근성을 다시 검증합니다.
