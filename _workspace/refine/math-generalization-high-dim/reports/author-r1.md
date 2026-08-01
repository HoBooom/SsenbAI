# 챕터 11 개선 저자 보고 — Round 1

## 결과

기준선의 치명 결함을 staging에서 모두 교정하고, 본문에 노출된 frames 16건을 자체완결 HTML로 이관했습니다. canonical `concept.json`과 frontend mirror는 수정하지 않았습니다.

- §11.4: $[0,1]^d$의 부피는 $1$이라는 사실로 교정하고, 희박성의 원인을 고정 해상도에서 필요한 칸 수 $m^d$의 증가로 설명했습니다. 최근접/최원점 거리는 절대 차이가 아니라 상대 차이 또는 거리 비율의 대비라는 전제를 추가했습니다.
- §11.5: $L(N)\approx aN^{-\alpha}+L_\infty$와 로그 직선식의 기호, 연산 순서, AI 의미를 주 흐름에서 설명했습니다. 두 번째 10배 계산 217자만 구체적 제목의 collapse로 옮겼습니다. scaling 상태 전환은 공통 viewBox로 통일해 stage·SVG bbox가 전후 완전히 같습니다.
- §11.6: 다섯 질문/다섯 근거/다섯 체크리스트로 판본을 통일했습니다. embedding search는 검색 기반 서비스에만 적용하는 조건부 근거로 바꾸고, 다섯 근거가 고정된 순차 파이프라인이 아님을 명시했습니다. RAG는 $recall@k=r/R$, $precision@k=r/k$로 정의하고 최종 1위 품질을 hit@1·MRR로 분리했습니다.

## 실제 diff

파싱한 canonical section과 staging section의 구조적 대조 결과입니다.

| 절 | 실제 변경 |
|---|---|
| 11.1 | 변경 leaf 0 — 원문·코드·시각 바인딩 보존 |
| 11.2 | 변경 leaf 0 — 원문·코드·시각 바인딩 보존 |
| 11.3 | 변경 leaf 0 — 원문·코드·시각 바인딩 보존 |
| 11.4 | text leaf 4개 교체 — 소제목, 단위 정육면체/칸 수, 상대 거리 대비, 코사인 계산 순서 |
| 11.5 | 주 흐름 text 3개 교체 + collapse 1개 삽입 — 이후 블록 내용은 동일하고 배열 위치만 1칸 이동 |
| 11.6 | visual 해설/text leaf 3개 교체 — 다섯 근거, RAG 지표, 최종 체크리스트 |

자산 diff는 새 HTML 16개와 공통 재현 소스 `src/build-visible-html.py` 1개, index 소유 항목 16개 참조 전환입니다. index 항목 수는 20→20으로 불변이고 타입 분포만 `interactive 1 / frames 19`에서 `interactive 17 / frames 3`으로 바뀌었습니다. 기존 `frames/**`와 개별 생성 소스 16개는 삭제·수정하지 않았습니다. `notes.md`에는 이번 개선의 난점·표현·스토리보드·판단·검증 근거만 append했습니다.

## 읽기시간

측정식은 `주 흐름 공백 제외 글자수 / 600 + visual 수 × 1.0 + code 수 × 2.5`입니다. collapse 글자수는 주 흐름에서 제외해 별도 표기했습니다.

| 절 | before 주 흐름 | after 주 흐름 | collapse | visual | code | before 분 | after 분 |
|---|---:|---:|---:|---:|---:|---:|---:|
| 11.1 | 4,193 | 4,193 | 0 | 2 | 1 | 11.49 | 11.49 |
| 11.2 | 4,379 | 4,379 | 0 | 2 | 1 | 11.80 | 11.80 |
| 11.3 | 4,862 | 4,862 | 0 | 3 | 1 | 13.60 | 13.60 |
| 11.4 | 4,002 | 4,397 | 0 | 3 | 1 | 12.17 | 12.83 |
| 11.5 | 4,741 | 4,763 | 217 | 3 | 1 | 13.40 | 13.44 |
| 11.6 | 4,554 | 4,784 | 0 | 3 | 1 | 13.09 | 13.47 |
| 평균 | — | — | — | — | — | 12.59 | 12.77 |

6개 절 모두 10~15분 대역입니다. §11.4와 §11.6의 증가는 거짓 진술과 판본 충돌을 해소하는 필수 전제이며, §11.5의 두 번째 계산은 접힘 통독에서 제외해 주 흐름 증가를 22자로 제한했습니다.

## 코드 6개 실행

모든 코드는 보존된 원문을 실제 실행했고 `stdout.rstrip("\n") == static_output`을 문자 단위로 비교했습니다.

| 절 | 결과 | 실제 출력 |
|---|---|---|
| 11.1 | PASS | `A gap = 0.06` / `B gap = 0.28` |
| 11.2 | PASS | `high_bias bias^2 = 4.0 variance = 0.67` / `high_variance bias^2 = 0.0 variance = 24.0` |
| 11.3 | PASS | `A penalty = 25.0 total = 0.35` / `B penalty = 2.0 total = 0.16` |
| 11.4 | PASS | `std=0.573 / 0.141 / 0.031` 포함 3행 |
| 11.5 | PASS | `0.142` |
| 11.6 | PASS | `3 0.17` |

코드 6개는 고정 시드 또는 결정론 배열을 사용하며, 각 `explanation_md`가 수식의 연산과 출력의 AI 판단을 연결합니다. 짧은 손계산 코드에는 불필요한 행별 주석을 늘리지 않았고, §11.4 난수 실험은 `rng(42)`와 `axis=1`의 의미를 설명에서 명시했습니다.

## 노출 자산 16/16

| id | 경로 | 보존한 상태 순서 | 검증 |
|---|---|---|---|
| train-val-epoch-states | C / mplsvg | early → best → overfit | PASS |
| true-trend-vs-memorize | C / mplsvg | compare | PASS |
| bias-variance-dartboard-states | C / mplsvg | low-low → high-bias → high-var | PASS |
| bias-variance-ushape-states | C / mplsvg | two-curves → u-shape | PASS |
| reg-vs-norm-purpose | A / direct HTML | compare | PASS |
| weight-decay-fit-states | C / mplsvg | no-penalty → with-decay | PASS |
| layer-norm-activation-states | C / mplsvg | spread → shifted → normed | PASS |
| sparsity-1d-2d-3d-states | A / direct HTML | dim-1 → dim-2 → dim-3 | PASS |
| cosine-histogram-dims-states | C / mplsvg | d-3 → d-50 → d-1000 | PASS |
| close-scores-ranking | C / mplsvg | ranking | PASS |
| scaling-law-loglog-states | C / mplsvg | linear-axes → loglog-axes | PASS |
| loglog-slope-triangle | C / mplsvg | triangle | PASS |
| compute-budget-balance-states | C / mplsvg | data-heavy → model-heavy → balanced | PASS |
| deploy-checklist-board | A / direct HTML | board | PASS |
| loss-pattern-diagnosis-states | C / mplsvg | high-bias → high-variance | PASS |
| rag-eval-pipeline | A / direct HTML | pipeline | PASS |

검증 결과:

- 공통 생성 소스 재실행 전후 SHA-256: **16/16 바이트 동일**.
- `mathcheck.py visualizations/`: 기존 숨김 interactive 포함 **17/17 PASS**.
- index id·항목 수: **20/20 유지**. 노출 16건 상태 수 합계 **32**, id와 순서 16/16 유지.
- 360px Chrome 렌더: **16/16 `scrollWidth == clientWidth == 360`**, body `overflow:hidden`, stage 332px / SVG 314px, 콘솔 오류 0.
- §11.5 상태 전환: 선형→log-log 전후 stage `[14,103.25,332,193.078125]`, SVG `[23,112.25,314,175.078125]`로 완전 동일.
- 한국어는 360px 실물 렌더에서 판독 확인. Python 플롯 소스는 `L(ko,en)`, 직접 HTML은 `data-en`으로 영어 원문을 보존했습니다. 수식 라벨·note는 MathML, 모든 SVG는 `role=img`와 `aria-label`, 상태 버튼은 `aria-pressed`를 갖습니다.
- 토큰 외 인라인 색·외부 네트워크·비결정론 API·내부 스크롤 없음. `xmlns` URI는 SVG 네임스페이스이며 외부 요청이 아닙니다.

## 접힘 통독과 자가 점검

- collapse를 닫아도 §11.5의 대표 공식, 연산 순서, $\alpha$의 의미, log-log 직선 해석, 코드 대응, 예산 판단이 모두 주 흐름에 남습니다. 접힌 217자는 같은 공식을 $\alpha=0.2$와 $0.05$로 한 번 더 계산하는 보충입니다.
- 결함 1(그림과 거짓): 단위 정육면체 부피·상대 거리 대비를 교정했고, 희박성 자산 note도 같은 판본입니다.
- 결함 2·8(목록/순서): 다섯 질문·다섯 근거·다섯 체크리스트가 동일합니다. 검증 근거가 먼저라는 논거만 남기고 나머지에는 고정 순서가 없다고 적었습니다.
- 결함 3·4(화면 문자열/판단 변수): 상태 라벨은 본문 `[라벨]`과 일치하고, RAG 분모 `R`, `k`, 관련 문서 수 `r`를 화면과 해설에 모두 표시했습니다.
- 결함 5(좁은 폭 잘림): 360px 전 자산 가로 overflow 0, 620px index 높이 안에서 실물 확인했습니다.
- 결함 6·9(색/자산 상호작용): train=primary, validation=orange, 결과 강조=accent 규약을 유지했습니다. 동일 fixture를 공유하는 상태는 색과 viewBox가 같습니다.
- 결함 7(무출처 단정): 이번 변경 문장에 새 빈도·최상급 단정을 추가하지 않았습니다.
- 결함 10(실제 반영): staging 소스, 생성 HTML, 브라우저 렌더에서 각각 확인했습니다.

### 저자 자가신고

1. canonical 병합은 권한 밖이므로 의도적으로 수행하지 않았습니다. staging 6개가 병합 입력입니다.
2. frontend mirror 동기화·재시드는 권한 밖이므로 수행하지 않았습니다.
3. 숨김 레거시 frames 3건(`bias-variance-fits-states`, `regularization-variance-states`, `high-dim-concentration-states`)은 이번 “노출 frames 16건” 범위 밖이라 보존했습니다. 기존 숨김 interactive `overfitting-curves-states`는 mathcheck와 index 정합만 확인했습니다.
4. 신규 16개 HTML은 하나의 공통 생성 소스를 사용합니다. 개별 v2 소스는 fixture 정본·감사 이력으로 그대로 남아 있으며, 공통 생성기가 이를 import하므로 fixture가 갈라질 여지를 줄였습니다.
