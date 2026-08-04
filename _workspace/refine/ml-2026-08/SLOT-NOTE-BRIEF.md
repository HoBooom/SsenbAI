# 블록 배치 빈칸 설명(`slots[].note`) 저작 기준

## 무엇을 하나

점검 문제의 코드 블록 배치 문항은 채점 뒤 **정답 코드 셀**을 보여 줍니다. 이때 각 빈칸 줄 끝에
`# ← {note}` 형태로 "이 자리를 왜 그렇게 채우는가"를 붙입니다. 그 `note`를 저작합니다.

대상: `_workspace/content/ml/{slug}/assessment.json`에서
`item["answer_format"] == "block_placement"`인 문항의 `block_placement.slots[]` 각각.

## 쓰는 법

`slots[]`의 각 원소에 `"note": "…"`를 **추가**합니다(기존 `id`·`answer`는 손대지 않습니다).

```jsonc
"slots": [
  { "id": "s1", "answer": "    return gradient_sum * gradient_sum / (hessian_sum + reg_lambda)",
    "note": "분모의 λ가 잎 하나가 낼 수 있는 주장의 크기를 눌러 줍니다" }
]
```

## 문면 규칙

- **한 줄, 40~70자.** 코드 오른쪽에 붙으므로 길면 줄이 밀립니다.
- **왜 그 답인지**를 씁니다. 무엇을 하는 코드인지의 기계적 서술이 아니라, **그 선택이 무엇을
  지키는지 / 다른 선택이면 무엇이 깨지는지**를 짚습니다.
  - 약한 예: `구조 점수를 계산합니다` (코드를 다시 읽은 것뿐)
  - 좋은 예: `분모의 λ가 잎 하나가 낼 수 있는 주장의 크기를 눌러 줍니다`
  - 좋은 예: `train에서만 fit해야 val 통계가 학습에 새지 않습니다`
- 그 문항의 **오답 블록(`distractors`)이 왜 틀렸는지**가 자연히 드러나면 가장 좋습니다.
- 어체는 `~습니다`체. 코드 주석이지만 학습자용 설명이라 종결형을 씁니다.
- 마크다운·KaTeX를 쓰지 않습니다(코드 주석으로 그대로 렌더됩니다). `#`를 넣지 마세요.

## 절대 지킬 것

- `slots[].answer`·`block_split.blocks`·`distractors`·`full_solution` 문자열을 **바꾸지 마세요.**
  `note`만 추가합니다.
- 다른 필드(`status`·`options`·`explanation_md` 등)도 건드리지 마세요.
- 담당 장의 `assessment.json` 하나만 수정합니다.

## 자체 검증

```bash
python3 - <<'PY'
import json, ast
slug="{SLUG}"
p=f"_workspace/content/ml/{slug}/assessment.json"
a=json.load(open(p)); n=miss=bad=0
for it in a["items"]:
    if it["answer_format"]!="block_placement": continue
    bp=it["block_placement"]; ast.parse(bp["full_solution"])
    blocks=set(bp["block_split"]["blocks"])
    for s in bp["slots"]:
        n+=1
        if not s.get("note"): miss+=1; print("note 없음", it["id"], s["id"])
        elif len(s["note"])>90 or "#" in s["note"]: bad+=1; print("문면 위반", it["id"], s["id"])
        if s["answer"] not in bp["full_solution"] or s["answer"] not in blocks:
            bad+=1; print("answer 훼손", it["id"], s["id"])
print(f"슬롯 {n} · note 없음 {miss} · 위반 {bad}")
PY
```

## 보고
1. 저작한 슬롯 수
2. "다른 선택이면 무엇이 깨지는지"를 드러낸 예시 3개
3. 검증 결과
