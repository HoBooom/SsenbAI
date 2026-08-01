# 8.6 독립 재검증 보고 — LLM·ViT·추천·그래프 종합

## 판정: PASS

이전 FAIL의 단일 원인이었던 순차 추천 `② item token·시간` 화면-정의 충돌이 해소되었습니다. 다섯 history item 각각이 `item embedding + time/order`의 결합 표현으로 보이며, order/time을 독립 sequence token처럼 배치한 요소는 남지 않았습니다. 다른 세 시각자료와 본문의 보호 항목에서도 회귀를 발견하지 못했습니다.

## 이전 FAIL 해소 확인

| 확인 항목 | 독립 실측 | 결과 |
|---|---|---|
| 다섯 history item | `drama`, `sf-1`, `comedy`, `sf-2`, `sf-3`가 ② 상태에 각각 1회 | 해소 |
| item 내부 결합 정보 | 각 item 안에 `emb + time 0`부터 `emb + time 4`까지 표시 | 해소 |
| 독립 order/time token | 별도 상자 라벨 `+order`, `+time` 0건 | 해소 |
| 오개념 차단 문구 | “time/order는 별도 token이 아니라 각 item 표현에 더하는 정보”가 화면에 노출 | 해소 |
| 본문·접근성 정합 | body는 “각 item embedding에 순서 또는 시간 정보를 더함”, SVG `aria-label`도 같은 정의 | 통과 |
| source 반영 | `combined`가 다섯 item별 결합 상자를 생성하고 재생성 HTML과 byte-for-byte 일치 | 통과 |

## 직전 확정본 대비 diff 요약

- 변경은 `domain_attention_v3_common.py`의 `recsys()` 두 번째 상태와 재생성된 `recsys-sequence-states.html`에 반영되었습니다.
- 본문·candidate index·LLM·ViT·graph 시각자료의 의미와 상태 구조는 유지되었습니다.
- 직전 확정본의 “모든 분야에서 수식이 한 글자도 같다”는 과장을 제거하고 `허용 후보 점수 → 정규화 → value 가중합`을 공통 골격으로 한 개선 방향도 그대로입니다.
- 개선본을 현재 concept의 8.6에 메모리상 교체한 backend schema 검증은 violation 0건입니다.

## 접힘 통독 검사

- collapse 블록은 0개입니다. 핵심 논리는 접힌 내용 없이 완결됩니다.
- 주 흐름 4,222자와 시각자료 4개 기준 약 11.04분, 보조 해설 포함 약 11.43분으로 10~15분 예산 안입니다.
- 수정된 순차 추천 화면도 본문과 같은 정의를 전달하므로 통독 중 상충하는 표상이 없습니다.

## 하류 인용 보존 확인

- 8.1 Q·K/V, 8.2 multi-head, 8.3 mask·자기회귀, 8.4 residual·layer norm, 8.5 attention+FFN의 절 번호와 앵커가 정확합니다.
- LLM token/causal/next-token, ViT patch/2D 위치/full self-attention, 추천 item/time-order/causal next-item, graph node/adjacency 이웃/출력의 대응이 유지됩니다.
- graph의 additive·edge-aware score 가능성과 세 설명 fixture의 비보편성 제한도 남아 있습니다.
- 마지막 다섯 질문과 마무리가 챕터 전체를 입력 단위·후보·위치/구조·mask·출력 목표로 종합합니다.

## 결함 10유형 재검사

1. **그림 주장 거짓 — 해소.** 추천 ② 상태가 각 item과 time/order의 결합을 실제 화면에 표시합니다.
2. **목록 어긋남 — 없음.** 버튼·SVG·`body_md` 상태 수와 라벨은 3/4/3/3으로 일치합니다.
3. **화면 미노출 문자열 — 없음.** causal, 2D 위치, full patch 후보, item별 결합, adjacency·self-loop·비연결 제외가 화면에 노출됩니다.
4. **결론 변수 누락 — 없음.** 네 도메인의 입력 단위·후보·위치/구조·mask·출력이 본문에 모두 있습니다.
5. **좁은 폭 잘림 — 없음.** 네 자산 모두 상태별 `viewBox="0 0 920 430"`과 반응형 SVG를 사용합니다.
6. **색 충돌 — 없음.** rect class는 정의된 `box/soft/orange/muted`만 사용합니다.
7. **무출처 단정 — 없음.** LLM weight·ViT 4×4/patch 설정·추천 SF weight를 설명 fixture로 제한합니다.
8. **순서 주장 — 해소.** order/time이 시간축의 별도 token이라는 잘못된 직렬화가 제거되었습니다.
9. **자산 상호작용 — 없음.** 네 자산이 도메인별 판단 목표를 분리하면서 공통 다섯 축으로 수렴합니다.
10. **실제 반영 누락 — 없음.** staging·index·HTML 4개·source를 직접 읽고 schema, mathcheck, 상태·ARIA·재생성 일치를 재검사했습니다.

## 아쉬운 점

없음.

## 남은 관찰 (PASS 사유 아님)

- ViT ④ 상태는 제목과 접근성 문구로 “전체 patch가 후보”임을 밝히며 모든 칸이 비마스크 상태입니다. 일부 patch의 파랑/흰색 차이에 별도 범례는 없지만 본문·상태 제목·화면 note가 후보 범위를 명시하므로 학습 결함으로 보지 않습니다.
- Route A SVG의 한국어 라벨에 영어 원문 보존용 `data-en`은 없지만 현재 한국어 학습·접근성·계산 정합을 막지 않는 운영 관찰입니다.

## 자가신고 판단

- 저자 보고의 schema 0건, mathcheck 4/4, 상태 수 3/4/3/3, 외부 요청·난수 0건, source 보존 진술은 독립 확인과 일치합니다.
- 네 HTML은 source에서 임시 경로로 재생성한 결과와 모두 byte-for-byte 일치했습니다.
- mathcheck는 LLM fixture weight, 4×4=16 patch, 추천 fixture weight, graph 이웃 weight를 각각 1/1, 총 4/4 PASS했습니다.

## 잘 된 점 (되돌리지 말 것)

- 수정된 추천 ② 상태에서 각 item 이름과 `emb + time i`를 같은 상자에 묶고 “별도 token이 아님”을 화면에 명시한 회귀 수정분을 보존해야 합니다.
- “모든 도메인의 수식이 문자 그대로 같다”는 오개념을 제거하고 `허용 후보 점수 → 정규화 → value 가중합`만 공통 골격으로 남긴 설명을 보존해야 합니다.
- 8.1~8.5를 실제 번호와 연결하고 입력 단위·후보·위치/구조·mask·출력의 다섯 질문으로 종합한 구조를 보존해야 합니다.
- LLM의 causal `j≤i`, next-token 목표, 한 query/head weight가 문맥 이해 전체의 증거가 아니라는 제한을 보존해야 합니다.
- ViT의 patch token·2D 위치·기본 full self-attention과 window/local 변형, 4×4 grid와 16×16 pixel patch가 예시라는 구분을 보존해야 합니다.
- 순차 추천의 causal history·padding mask·next-item 목표와 SF weight가 고정 fixture라는 제한을 보존해야 합니다.
- graph의 adjacency 이웃, 선택적 self-loop, 비연결 node 제외, node/link/graph 출력과 additive·edge-aware score 가능성을 함께 설명한 부분을 보존해야 합니다.
- 네 도메인의 대응표와 마지막 다섯 질문으로 챕터를 닫는 마무리를 보존해야 합니다.
- schema violation 0, mathcheck 4/4, 10~15분 분량, 외부 요청·난수 0, source 재생성 일치라는 통과 항목을 보존해야 합니다.
