# 블록 배치 문항 실행 결과(`block_placement.static_output`) 저작 기준

## 왜 하나

절 하단 점검 문제가 실습(코드로 이해하기 → 문제 풀기)의 진입점을 흡수했습니다. 실습에만 있던
**"빈칸을 다 채우면 그 셀의 실행 결과가 열린다"**를 점검 문제도 하게 만들어야 합니다.
채점 후 정답 코드 아래에 실행 결과를 보여 줍니다.

## 무엇을 하나

`item["answer_format"] == "block_placement"`인 문항마다:

1. **`block_placement.full_solution`이 단독으로 실행되게 만듭니다.**
   문항을 만들 때 실습 셀에서 코드를 줄이면서 import와 앞 셀 맥락이 잘려 나갔습니다.
   지금은 `NameError: name 'np' is not defined` 같은 이유로 대부분 실행되지 않습니다.
   - 원본 셀(`notebook.json`의 code 셀)에서 **필요한 import와 데이터 준비 줄만** 앞에 되살립니다.
   - 데이터 파일 경로는 그 레슨 디렉터리 기준 상대 경로입니다(`data/*.csv`).
   - 시각화(matplotlib) 코드는 되살리지 마세요 — 출력이 그림 파일이라 텍스트로 못 보여 줍니다.
   - 되살린 줄에는 짧은 주석을 답니다(예: `# 앞 셀에서 준비한 학습 표`).

2. **실제로 실행해 표준출력을 캡처합니다.** 지어내지 마세요.
   ```bash
   cd _workspace/content/ml/{slug} && python3 /tmp/<임시>.py
   ```
   성공하면 그 stdout을 `block_placement.static_output`에 그대로 넣습니다(끝 개행 포함).

3. **끝내 실행되지 않으면 `static_output`을 넣지 않습니다.** 필드를 비워 두면 화면에
   실행 결과 칸이 아예 안 나옵니다. **실행하지 않은 값을 추측해 넣지 마세요** —
   학습자가 틀린 결과를 외웁니다. 실행 못 한 문항은 보고에 id와 이유를 적으세요.

## 절대 지킬 것

- **`slots[].answer`·`block_split.blocks`·`distractors` 문자열은 한 글자도 바꾸지 마세요.**
  `full_solution` 앞에 줄을 **추가**하는 것은 됩니다. 정답 블록에 해당하는 줄은 손대지 마세요.
- 고친 뒤 반드시 확인: 모든 `slots[].answer`가 `full_solution` 안에 **문자 그대로** 남아 있고
  `block_split.blocks`에도 그대로 있는가. `full_solution`이 `ast.parse`를 통과하는가.
- `slots[].note`, `options`, `explanation_md`, `status` 등 다른 필드는 건드리지 마세요.
- 담당 장의 `assessment.json`만 수정합니다.

## 실행 환경

sklearn·numpy·pandas·matplotlib이 설치돼 있습니다. xgboost·lightgbm·catboost·hdbscan은
없을 수 있습니다 — 그런 문항은 실행 실패로 두고 보고하세요.
실행은 **60초 안에** 끝나야 합니다. 오래 걸리는 학습 코드는 그대로 두고 보고하세요.

## 자체 검증

```bash
python3 - <<'PY'
import json, ast
slug="{SLUG}"
a=json.load(open(f"_workspace/content/ml/{slug}/assessment.json"))
n=has=bad=0
for it in a["items"]:
    if it["answer_format"]!="block_placement": continue
    bp=it["block_placement"]; n+=1
    ast.parse(bp["full_solution"])
    blocks=set(bp["block_split"]["blocks"])
    for s in bp["slots"]:
        if s["answer"] not in bp["full_solution"] or s["answer"] not in blocks:
            bad+=1; print("answer 훼손", it["id"], s["id"])
        if not s.get("note"): bad+=1; print("note 소실", it["id"], s["id"])
    if bp.get("static_output"): has+=1
print(f"블록배치 {n} · 출력 있음 {has} · 위반 {bad}")
PY
```

## 보고
1. 문항 수 / 출력을 붙인 수 / 못 붙인 수
2. 못 붙인 문항의 id와 이유(모듈 없음 / 데이터 없음 / 시간 초과 등)
3. 검증 결과
