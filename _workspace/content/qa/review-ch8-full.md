# 사전 검수 — math.transformer-math (챕터8, 6섹션 전량 flow 신규 저작)

- 대상: `_workspace/content/math/transformer-math/` (lesson.json·concept.json 6섹션·visualizations 5 frames·notes.md)
- 검수일: 2026-07-07 · 검수자: content-reviewer (사전 심사)
- 판정: **조건부 통과** — 하드 게이트 반려 0. 학습자 노출 결함 1건(§1→§3 미완결 예고)을 저작자 수정 후 사람 검수 큐 상신 권장.

## 1. 레슨 스켈레톤
- lesson_id `math.transformer-math` · track `math` · slug `transformer-math` 정합. status `in_review`.
- concept 6섹션 ↔ curriculum.json `sub_topics` 6개 title **1:1 완전 일치**(순서 포함). key_concepts/ai_links도 본문과 정합.

## 2. 형식 게이트(단계2 + §8-13~16 시뮬레이션) — PASS
- 블록 type 전부 text|visual|formula|code · text/visual body_md 비어있지 않음 · visual.viz 5개 전부 index 실재.
- formula.katex 순수식($ 없음) · note/plain/vars.meaning 산문 수식 `$...$` 래핑 OK(생짜 TeX 0).
- code 5블록 AST 파싱 OK · explanation_md 존재 · static_output 문자열.
- flow-레거시 배타 OK(어느 섹션도 body_md직속/media/summary/code_illustration 공존 없음).
- frames: states/default_state/frame실재/.webp/alt/label 전부 충족 · source .py 5개 실재 · **GIF 0**.
- 섹션별 블록수/visual: §1 7/1, §2 7/1, §3 10/1, §4 7/1, §5 8/1, §6 6/**0**(종합 섹션 warning, notes.md 사유 기록됨).

## 3. code 블록 static_output 실측(python3 바이트 비교) — 5/5 MATCH
| 섹션 | 결과 |
|---|---|
| §1 embedding+PE | MATCH |
| §2 qkv | MATCH |
| §3 scaled dot-product | MATCH |
| §4 multi-head | MATCH |
| §5 residual/layernorm | MATCH |

## 4. frames 육안 검증(12프레임) — PASS
- 전 프레임 화이트 캔버스·단일 블루(#0066cc, combined는 동일 블루 계열 틴트)·한글 tofu 0(영문/숫자 라벨).
- **§3 attention-scaling(엄밀 확인)**: 소스가 seed 88로 실제 q·k 내적→softmax 계산. unscaled tok3=**90.1%**(argmax tok3), scaled max=**29.1%** — 소스 재실행값·index alt·본문 수치 3자 일치. 작위 아님.
- **§4 multi-head(엄밀 확인)**: d_model=4를 dims0-1(위치)/dims2-3(의미)로 쪼개 head별 실제 softmax attention. head-1은 대각 국소밴드("sat"행 0.03/0.23/0.47/0.23/0.03), head-2는 의미짝(it→cat 0.47, sat↔slept 0.41~0.47) — 두 head가 같은 X에서 차원 분할만으로 서로 다른 실제 패턴 산출. 작위 아님.
- §1 PE 3상태(고주파 파장6.3 / 저주파 파장199 / 위치12 지문 겹침), §2 QKV 3방향 투영, §5 residual 유무(발산·요동 vs 평평 띠) — alt/label/본문 해설과 그림 일치.

## 5. 교육 품질(§5)
- [시각→설명] 리듬: §1·§2·§4·§5 양호(visual 아래 body_md가 해당 그림을 실제 해설). §6은 종합 섹션(visual 0, 4연속 도메인 text) — §3.2 예외·notes.md 사유로 허용.
- **깊이 적정(리서치 배제)**: RoPE=이름만("범위 밖, 이름만 기억"), pre/post-LN=이름+"깊이 팔 필요 없음", head pruning=한 줄. causal masking(§3 말미)은 -inf→0 직관 수준(구현/증명 없음) — 엔지니어 깊이 적정.
- **softmax 재사용(정보이론 챕터 대조)**: §3은 softmax 성질을 재유도하지 않고 "정보이론 챕터에서 구현한 함수를 그대로 가져다 씀"으로 위임. info-theory `softmax-and-log-sum-exp` 섹션이 합=1·오버플로·포화(temperature)를 담당 → **중복 없음, 재사용 정합**.
- 콘텐츠 축 vs notes.md 대조: 각 섹션 ①개념②AI연결③수학vs코드표기④코드⑤실무 커버, §6 시각 미부착 사유 명시 — 대조 통과.
- 어체: 전 산문 ~습니다체. formula note/plain 명사형 종결 허용 범위.

## 6. 챕터 일관성
- §6 종합이 1~5절을 순서(1-2-3-4-5)대로 정확 회수, 각 절 핵심을 정확 매핑. LLM·ViT·순차추천·GAT 4분야 = title/ai_links 정합.
- **§1→§3 "순서 모름" 예고 교차확인 → 미완결(FINDING-1)**: §1이 "attention이 왜 순서를 모르는지는 §3에서 직접 확인합니다"라고 명시 예고. 그러나 §3 전체에 permutation-invariance/위치 부재를 확인·서술하는 대목이 없음(§3의 유일한 "순서" 언급은 attention weight 순위 유지 문맥으로, 예고와 무관). QK^T 설명이 위치가 계산에 들어가지 않음을 암시하나 명시 회수는 부재.

## 7. 판정·조치
**하드 게이트 반려: 0**

**조건부(저작자 수정 후 사람검수 권장):**
- FINDING-1 (§1→§3 미완결 예고, 학습자 노출): 둘 중 택1 —
  (a) §3 QK^T 블록에 1문장 추가("이 점수 계산에는 토큰의 위치가 전혀 들어가지 않습니다 — 그래서 §1에서 positional encoding으로 순서를 미리 심었습니다"), 또는
  (b) §1의 "§3에서 직접 확인합니다" 예고를 약화.

**warning(사람 판단 플래그):**
- W1 §3 블록3-5 text 3연속(QK^T·softmax·√d) — 경계선 글벽. 심장 섹션이라 정당하고 visual로 귀결하나, 중간 시각/공식 분할 여지.
- W2 §5 code 해설 "위 그림의 평평한 띠가 바로 이 숫자(2.83=√8)입니다" — code는 d=8(norm 2.83)이나 viz는 hidden dim=16(band≈√16=4). 그림 밴드에 숫자 라벨은 없어 학습자 감지 어려우나 cross-media 수치 정합 느슨. 문구 완화("같은 원리입니다") 권장.
- W3 §4 본문 "sat과 slept이 서로를 크게(0.47) 주목" — 실측 slept→sat=0.47, sat→slept=0.41(비대칭). 히트맵에 0.47 존재하므로 오독 위험 낮음. 참고.
- W4 §6 visual 0 — 종합 섹션 의도, 게이트 warning(정상).

**사람 검수 필요 포인트:** FINDING-1 예고-회수 처리 방침, W1 §3 글벽 허용 여부.
