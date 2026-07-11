# 사전 검수 노트 — linear-algebra-numerics `summary.narrative` (파일럿)

- **대상**: `_workspace/content/math/linear-algebra-numerics/concept.json`
  - `sections[0]` matmul-transpose · `narrative`
  - `sections[1]` rank-inverse · `narrative`
- **범위**: `summary.narrative`만 (본문 depth·code_illustration·타 섹션 제외; narrative↔본문 정합 확인 위해 두 섹션 depth.easy/master body_md는 읽음)
- **기준 정본**: content-schema §3.1 + §8-11-1 / quality-gates.md narrative 단언 / curriculum-authoring §2b·§2c
- **전체 판정**: **통과 (반려 0건)** — 조건: 어원 서술 사람 재확인 권장(아래 플래그)

---

## 1. 형식 게이트 (§8-11-1)

| 항목 | §0 matmul-transpose | §1 rank-inverse |
|------|---------------------|-----------------|
| what/why/when/how/recap 5필드 비어있지 않음 | 통과 | 통과 |
| `what_formulas[].katex` 순수식(`$` 없음)·KaTeX 파싱 | 통과 (`C_{ij}=\sum...`, `(AB)^T=B^TA^T`) | 통과 (`A^{-1}=\frac{1}{ad-bc}...`, `\operatorname{rank}(A)+\dim(\text{null }A)=n`) |
| `what_formulas[].vars[].{sym,meaning}` 존재 | 통과 | 통과 |
| `*_md` 산문 속 수식 조각 `$...$` 래핑 (생짜 TeX 없음) | 통과 | 통과 |
| ~습니다체 | 통과 | 통과 |
| 문답당 2~5문장 내 | 통과 (what 3 / why 4 / when 4목록 / how 3 / recap 2) | 통과 (what 3 / why 4 / when 4목록 / how 3 / recap 2) |
| recap 1~3줄 | 통과 (2문장) | 통과 (2문장) |
| `one_liner` 병존(필수 유지) | 통과 | 통과 |

- 생짜 TeX 노출 사례 없음. vars meaning 내 차원 표기(`($m\times k$)`)·기호(`$(A^T)_{ij}=A_{ji}$`)까지 `$` 래핑 확인.
- when_md는 md 불릿 목록(스키마 허용) — 장문 아님.

## 2. Why 세 갈래

**§0 matmul-transpose** — 세 갈래 모두 존재, 통과.
- ①배우는 이유: "딥러닝의 한 층(layer)이 하는 일이 바로 이 행렬곱 … 거의 모든 계산의 기본기".
- ②이름의 유래: matrix(라틴어 자궁·모체, Sylvester 명명) / transpose(trans+ponere).
- ③공식의 필연성: "행과 열의 내적" 정의가 선형변환 합성에서 필연.

**§1 rank-inverse** — 세 갈래 모두 존재, 통과.
- ①배우는 이유: 선형계 풀이 가능성·데이터 압축·모델 경량화.
- ②이름의 유래: rank(줄·열→등급/계급, Frobenius) / inverse(라틴어 invertere = in-+vertere).
- ③공식의 필연성: `ad-bc`(행렬식)=넓이 배율, `0`이면 납작하게 눌려 되돌리기 불가.

**어원 사실성 검토 (검수자 재확인 권장 — 아래 §7 플래그)**
- matrix: 라틴어 mater→matrix('자궁/모체'), Sylvester(1850) 명명, "여러 소행렬식(minor)을 낳는 틀" 서술 — 사료상 정확(Sylvester 원문 취지와 부합). 과장·민간어원 아님.
- transpose: 라틴어 trans('가로질러')+ponere('놓다') — 정확.
- rank: 본래 '줄·열'(고프랑스어 renc, 게르만 기원) → '등급/계급'으로 확장, "군대의 계급도 같은 어원" — 정확. "Frobenius가 이 용법을 정착시켰다"는 통설과 부합하나 저작권/최초성 주장은 사람 재확인 권장.
- inverse: 라틴어 invertere('뒤집다·되돌리다') — 정확.

## 3. How 유도 흐름 (+ 수학 정확성)

**§0** — 결과 재진술 아닌 도출. 통과.
- 행렬곱 = 선형변환 합성 → 성분 풀면 `\sum_t A_{it}B_{tj}` 자연 도출.
- 전치 순서 뒤집힘: 성분 추적 `((AB)^T)_{ij}=(AB)_{ji}=\sum_t A_{jt}B_{ti}=\sum_t (B^T)_{it}(A^T)_{tj}=(B^TA^T)_{ij}`.
- **인덱스 검산 결과 정확**: `(B^T)_{it}=B_{ti}`, `(A^T)_{tj}=A_{jt}` → 곱 `A_{jt}B_{ti}` 일치. 오류 없음.

**§1** — 도출 과정 제시. 통과.
- 2×2 역행렬을 `AA^{-1}=I` 직접 풀이 → 공통 인수 `1/(ad-bc)`로 묶임 → adjugate `[[d,-b],[-c,a]]`.
- `ad-bc=0` ⇒ 0으로 나눔 ⇒ 역행렬 불가, 이를 "두 열 선형종속·rank 미충족·서로 다른 입력이 같은 출력으로 겹침"과 동일 사실로 연결 — 수학적으로 올바르고 개념 통합적.

## 4. When 실전성

- **§0**: 선형층 forward(XW) / 배치 처리 / 어텐션 QK^T / 모양 맞추기 전치 — 4개, AI/ML 실전. 통과.
- **§1**: 선형계 풀이 가능성(det≠0) / 정보 손실 진단(유효 rank·표현 붕괴) / 모델 경량화·LoRA(Low-Rank) / 차원 축소 — 4개. 통과.

## 5. 본문 정합

- **§0**: 수치 `AB=[[19,22],[43,50]]`, `(AB)^T=B^TA^T` 규칙이 depth.easy/master와 일치. 기호·명칭 드리프트 없음. 오개념 없음.
- **§1**: `rank(B)=1` (B=[[1,2],[2,4]]), `A=[[2,1],[1,1]]`·det=1·`A^{-1}=[[1,-1],[-1,2]]`, 차원 정리 `rank+dim(null)=n`가 depth와 일치. 오개념 없음.
- 참고(반려 아님): §0 when의 "어텐션 QK^T"와 §1 why의 "넓이 배율(det)" 해석은 각각 정확하나 해당 섹션 본문에서 전개되진 않음(전자는 후속 개념 선참조, 후자는 추가 직관). 정합 위반 아님 — 사람 검수자 판단용 참고.

## 6. 기존 필드 보존

- **§0**: `one_liner`·`formulas`(행렬곱·곱의전치, note/plain/point 포함)·`cautions`·`media`("matmul-stepper") 훼손 없음.
- **§1**: `one_liner`·`formulas`(행렬식·역행렬·차원정리)·`cautions` 훼손 없음.
- 두 섹션 모두 summary가 top-level `symbols` 대신 `formulas[].vars` 구조 사용 — 기존 설계 그대로(narrative 추가로 인한 손상 없음).

## 7. 사람 검수 필요 포인트 (플래그)

- **[어원 재확인 권장]** matrix/Sylvester, rank/Frobenius의 "명명·정착" 최초성 주장은 통설과 부합하나 역사적 귀속은 사람 최종 확인 권장(민간어원·과장은 발견되지 않음).
- **[정합 판단용 참고]** §0 when의 어텐션(QK^T) 선참조 및 §1 why의 det 넓이 배율 해석을 본문과 정렬할지 여부는 편집 판단(현 상태로도 정확·무결).
