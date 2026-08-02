# 11장 모델 구조 시각자료 개선 — 저작자 보고서 R1

## 범위와 결과

- 소유 범위만 수정했습니다: 공통 생성기, `reg-vs-norm-purpose.html`, 신규 `embedding-retrieval-shape-flow.html`, `rag-eval-pipeline.html`, staging §11.3·§11.4·§11.6.
- canonical `concept.json`, `visualizations/index.json`, frontend mirror, `notes.md`는 수정하지 않았습니다.
- 경로 A 자체완결 HTML이며 세 자료 모두 2상태, `viewBox="0 0 760 380"`로 상태 전환 시 canvas 크기가 같습니다.

## 관찰 뒤의 판단

1. `reg-vs-norm-purpose`: 학습자는 정칙화가 weight·edge와 loss/optimizer 경로에, layer norm이 Attention과 Linear 사이 activation `[B,L,d]`에 작용한다는 차이를 판별할 수 있습니다. 정칙화의 목적은 일반화 격차 감소, 정규화의 목적은 forward 신호 안정화로 분리했습니다.
2. `embedding-retrieval-shape-flow`: 문서 인덱싱 `[N,L]→[N,d]`과 질의 검색 `[B,L]→[B,d]→[B,k,d]→[B,k]→context`를 같은 frozen/shared embedding model 위에서 비교합니다. 유사도 밀집은 저장 단계가 아니라 query와 document index를 비교해 순위를 만드는 경계의 문제임을 표시했습니다.
3. `rag-eval-pipeline`: 전체 query→embedding→vector DB→ANN→reranker→context→LLM generator→answer 경로를 고정하고, retrieval 지표와 answer 지표가 붙는 경계만 바꿉니다. §11.4가 shape·검색 구조를 설명하고 §11.6은 평가 신호의 귀속을 설명하므로 역할이 중복되지 않습니다.

## staging 변화와 분량

분량은 `main flow chars/600 + visuals`로 계산했습니다. 이 레슨은 개념 전용이라 cell 비용은 없습니다.

| 섹션 | 이전 | 이후 | 변화 |
|---|---:|---:|---:|
| §11.3 | 5,801자·시각 3개·12.67분 | 5,874자·시각 3개·12.79분 | 상태별 해설로 +73자 |
| §11.4 | 5,503자·시각 3개·12.17분 | 6,077자·시각 4개·14.13분 | 구조 시각 1개와 상태별 해설 추가 |
| §11.6 | 6,234자·시각 3개·13.39분 | 6,220자·시각 3개·13.37분 | 기존 설명을 두 평가 경계 중심으로 치환 |

세 섹션 모두 10~15분 범위입니다. collapse를 새로 만들지 않았고, 접기를 열지 않는 주 흐름에서 판단 목표에 도달합니다.

## 신규 index item 제안

리더가 canonical 병합 시 다음 항목만 `index.json`에 추가해야 합니다. 이 라운드에서는 공유 index를 수정하지 않았습니다.

```json
{
  "id": "embedding-retrieval-shape-flow",
  "title": "임베딩 검색의 tensor shape 흐름",
  "type": "interactive",
  "bound_section": "curse-of-dimensionality-and-concentration",
  "asset": "embedding-retrieval-shape-flow.html",
  "sandbox": {
    "iframe_attrs": "allow-scripts",
    "csp": "default-src 'none'; script-src 'unsafe-inline'; style-src 'unsafe-inline'",
    "max_height_px": 620
  }
}
```

## 보호 항목과 회귀 확인

- section id/title, 기존 수식·코드·fixture·하류 인용 문장은 보존했습니다.
- 플롯과 기존 숨김/노출 자산은 재설계하지 않았습니다.
- generator 전체 재실행 뒤 `deploy-checklist-board.html`, `sparsity-1d-2d-3d-states.html`을 포함한 비소유 직접 HTML은 HEAD와 byte-identical입니다. 최종 diff의 생성 HTML은 지정된 2개와 신규 1개뿐입니다.
- forward는 실선, 평가·진단 신호는 accent 점선, shape는 orange badge, trainable은 primary 실선 테두리, frozen/shared는 muted 점선 테두리로 통일했습니다.
- learner-facing label은 한국어이며 `data-en`, state button `aria-pressed`, SVG `role="img"`·`aria-label`, MathML note를 포함합니다. 외부 자산·난수·연속 제어는 없습니다.

## 검증

- `python3 tools/viz/mathcheck.py .../{reg-vs-norm-purpose,embedding-retrieval-shape-flow,rag-eval-pipeline}.html` → **3/3 PASS**.
- 세 자료 모두 상태별 고유 viewBox 1개(`0 0 760 380`).
- staging JSON 3개 `jq empty` PASS.
- generator 전체 재실행 후 비소유 HTML diff 0.

## 남은 위험

- 신규 asset은 의도적으로 index 미등록 상태라 리더의 index item 병합 전에는 실제 레슨에서 보이지 않습니다.
- 360px 실제 iframe에서 긴 한국어 라벨의 체감 크기와 SVG 내부 겹침은 브라우저 렌더 검증이 남아 있습니다. 구조·overflow 정적 규칙과 동일 viewBox는 충족했지만, critic/리더가 모든 상태를 실제 화면에서 클릭해 확인해야 합니다.
- `frozen/shared embedding`과 `trainable reranker`는 대표적인 검색 배포 구성을 보여 주며, 모든 제품의 fine-tuning 설정을 일반화한 주장은 아닙니다.
