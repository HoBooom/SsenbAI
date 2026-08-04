# ML 섹션 점검 문제 저작 기준 (2026-08, 장별 병렬)

## 무엇을 만드나

각 절 하단 "문제 풀기" 버튼으로 열리는 팝업 문항입니다. 시험이 아니라 **이 절을 소화했는지 확인**하는 점검입니다.

- **코드로 이해하기가 있는 절**: 5~7문항 — 개념 2~3 / 코드 2 / 프롬프트 1~2
- **코드로 이해하기가 없는 절**: 3문항 — 개념 3

절 분량과 소재 수에 따라 5~7 사이에서 저자가 판단합니다. **문항 수를 채우려고 지엽적인 것을 묻지 않습니다.**

## 세 유형

### ① 개념 이해 — `concept_check` / `math_model_link` / `data_eval_judgment` / `pipeline_judgment`

절의 개념·주제를 이해했는지 묻습니다. `answer_format`은 `single_choice`(보기 4개) 또는 `true_false`(OX).

- **계산 문제 금지.** 손으로 계산기를 두드려야 풀리는 문항은 만들지 않습니다.
  수치를 대입해 값을 맞히는 것이 아니라, **무엇을 왜 그렇게 하는지**를 묻습니다.
- 절에서 **가볍게만 스친 소재는 OX로 내리고** `difficulty`도 낮춥니다.
- 학습자가 그 절을 읽었으면 답할 수 있어야 합니다. 다음 절이나 다른 장 지식이 필요하면 범위 밖입니다.

### ② 코드 블록 배치 — `answer_format: "block_placement"`

코드에 빈칸을 뚫고 알맞은 블록을 배치하게 합니다. 짧은 코드 한 줄부터 5~8줄까지, 빈칸도 여러 개 가능합니다.

```jsonc
"answer_format": "block_placement",
"options": [],                          // 비웁니다
"block_placement": {
  "full_solution": "…전체 코드…",        // 빈칸이 채워진 완성 코드
  "slots": [ {"id": "s1", "answer": "…한 줄…"} ],   // 빈칸(순서대로)
  "block_split": { "blocks": ["…", "…"] },          // 팔레트에 나올 블록(정답 블록들)
  "distractors": ["…그럴듯한 오답 블록…"]            // 선택 — 흔한 실수 형태
}
```

- **그 절 실습 셀의 `full_solution`에서 가져와 씁니다.** 코드를 새로 지어내지 않습니다.
  실습 셀 코드를 그대로 쓰거나, 핵심만 남겨 짧게 줄입니다.
- 빈칸은 **판단이 걸리는 줄**에 뚫습니다. import나 상수 대입처럼 외우기만 하는 줄은 피합니다.
- `slots[].answer`는 `block_split.blocks`에 그대로 있어야 합니다.
- `distractors`는 **흔한 오개념**이어야 합니다(예: `fit_transform`을 test에도 쓰기, 정렬 없이 shift).

### ③ 다음 프롬프트 선택 — `item_type: "next_prompt_choice"`

문제 상황이나 결과 상태를 주고, **AI에게 다음에 요청할 가장 적절한 프롬프트**를 고르게 합니다.

- 상황을 문두에 구체적으로 적습니다(수치·증상·이미 확인한 것).
- 정답은 **원인 가설을 세우고 검증 절차를 요청하는** 프롬프트입니다.
- 오답은 **그럴듯하지만 진단 없이 개선을 요구하거나, 범위를 벗어나거나, 이미 아는 것을 다시 묻는** 프롬프트입니다.
- 이 유형이 이 교과목의 차별점입니다. 형식적으로 만들지 마세요.

## 공통 규칙

- **문항은 그림을 참조하지 않습니다.** "그림에서…", "[상태] 상태에서…" 같은 문면 없이
  좌표·수치·조건을 문두에 직접 적어 문항만으로 상황이 성립하게 합니다. `viz_ref`는 쓰지 않습니다.
- **오답마다 `explanation_md` 필수** — "왜 아닌지"를 씁니다. 해설이 본체입니다.
- 종합 `explanation_md`도 필수 — 정답의 원리를 한두 문장으로.
- 오답은 "그럴듯한 실수"여야 합니다. 명백히 틀린 보기를 채우지 마세요.
- 문면은 **한글 ~습니다체**, 수식은 `$...$` 래핑.

## 파일 형식

`_workspace/content/ml/{slug}/assessment.json`

```jsonc
{
  "schema_version": "assessment.v1",
  "items": [
    {
      "id": "quiz-ml-{slug}-{절번호}-{001}",     // 전역 유일
      "usage": ["lesson_quiz"],
      "item_type": "concept_check",              // concept_check | math_model_link | code_reading
                                                 // | data_eval_judgment | ai_code_verification
                                                 // | next_prompt_choice | pipeline_judgment
      "difficulty": "easy",                      // easy | medium | hard
      "concept_tags": ["ml.…"],                  // 1개 이상, {track}.{concept-slug} 표기
      "binds_lesson": "ml.{slug}",
      "bound_section": "{concept.json의 sections[].id}",   // 반드시 실재해야 함
      "stem_md": "…",
      "answer_format": "single_choice",          // single_choice | true_false | block_placement
      "options": [
        {"id":"a","body_md":"…","correct":false,"explanation_md":"왜 아닌지"},
        {"id":"b","body_md":"…","correct":true, "explanation_md":"왜 맞는지"}
      ],
      "hint_md": "…",                            // 선택 — 없으면 힌트 버튼이 안 나옴
      "explanation_md": "…",                     // 종합 해설(필수)
      "status": "draft",
      "content_version": 1
    }
  ]
}
```

- `true_false`는 `options`가 정확히 2개이고 id가 `"o"`(참)·`"x"`(거짓)입니다.
- `single_choice`는 `correct: true`가 **정확히 1개**입니다.
- `block_placement`는 `options: []`로 두고 `block_placement` 객체를 채웁니다.
- `id` 절번호는 concept.json의 절 순서(1부터)를 씁니다.

## 참고할 것

- 같은 형식의 완성 예시: `_workspace/content/math/*/assessment.json` (수학 트랙 201문항)
- 계약 정본: `_workspace/contracts/decision-section-quiz.md`

## 하지 말 것

- 다른 장의 파일을 고치지 않습니다(장별 병렬이라 충돌합니다).
- `concept.json`·`notebook.json`·`visualizations/`·`frontend/`를 고치지 않습니다. **새로 만드는 것은 `assessment.json` 하나뿐입니다.**
- 손계산이 필요한 문항, 그림 참조 문항, 절 범위 밖 문항을 만들지 않습니다.

## 끝내기 전 자체 검증

```bash
python3 - <<'PY'
import json
slug="{SLUG}"
a=json.load(open(f"_workspace/content/ml/{slug}/assessment.json"))
c=json.load(open(f"_workspace/content/ml/{slug}/concept.json"))
sec={s["id"] for s in c["sections"]}
ids=set(); bad=[]
for it in a["items"]:
    if it["id"] in ids: bad.append(f"id 중복 {it['id']}")
    ids.add(it["id"])
    if it["bound_section"] not in sec: bad.append(f"없는 절 {it['bound_section']}")
    if it["binds_lesson"] != f"ml.{slug}": bad.append(f"binds_lesson {it['id']}")
    if not it.get("concept_tags"): bad.append(f"tags 없음 {it['id']}")
    if not it.get("explanation_md"): bad.append(f"종합해설 없음 {it['id']}")
    af=it["answer_format"]
    if af=="block_placement":
        bp=it.get("block_placement") or {}
        blocks=set((bp.get("block_split") or {}).get("blocks") or [])
        for s in bp.get("slots") or []:
            if s["answer"] not in blocks: bad.append(f"slot이 blocks에 없음 {it['id']}")
        if not bp.get("full_solution"): bad.append(f"full_solution 없음 {it['id']}")
    else:
        opts=it["options"]
        if sum(1 for o in opts if o.get("correct")) != 1: bad.append(f"정답 개수 {it['id']}")
        if af=="true_false" and [o["id"] for o in opts]!=["o","x"]: bad.append(f"OX id {it['id']}")
        for o in opts:
            if not o.get("explanation_md"): bad.append(f"오답 해설 없음 {it['id']}/{o['id']}")
print("문항", len(a["items"]), "| 위반", len(bad)); [print("  ", b) for b in bad[:20]]
PY
```

## 보고

1. 절별 문항 수와 유형 구성
2. 블록 배치 문항이 어느 실습 셀 코드를 썼는지
3. 프롬프트 문항이 다루는 상황
4. 자체 검증 결과
