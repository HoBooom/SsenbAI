# -*- coding: utf-8 -*-
"""절간 앵커 충돌 검사 — 병렬 라운드의 부작용을 잡는 리더 전용 도구.

7개 절을 동시에 개선하면 앞 절이 문면을 바꿔도 뒤 절이 모른다. 이 검사는
**앵커가 자기 출처 절의 주 흐름에 살아 있는가**와 **그것을 부르는 절이 실제로
같은 문면을 쓰는가**를 양방향으로 대조한다.

문자열 유사도로는 못 잡는다 — 하류는 원문을 복사하지 않고 요약해서 부른다
(실측 유사도 0.322). 그래서 앵커 목록을 사람이 만들고 존재 여부만 기계가 센다.

usage:
  python3 crosscheck.py            # 스테이징 7개 절
  python3 crosscheck.py --merged   # 병합된 concept.json
exit 0 = 통과 / 1 = 반려
"""
import glob
import json
import os
import re
import shutil
import subprocess
import sys

HERE = os.path.dirname(os.path.abspath(__file__))
ROOT = "/Users/hobongs/Desktop/SsenbAI"
SEC = os.path.join(HERE, "..", "sections")
CONCEPT = os.path.join(ROOT, "_workspace/content/ml/problem-design/concept.json")
VIZDIR = os.path.join(ROOT, "_workspace/content/ml/problem-design/visualizations")
KATEX_DIR = os.path.join(ROOT, "frontend/node_modules/katex")

ORDER = [
    "what-is-machine-learning",
    "when-ml-is-needed",
    "prediction-unit-target-cost",
    "regression-classification-ranking",
    "same-data-different-outputs",
    "learning-without-labels",
    "baselines-and-success-criteria",
]

# ─────────────────────────────────────────────── 앵커 계약
# (출처 절 번호, 앵커 문면, 부르는 절 번호들)
# 출처 절의 **주 흐름**(접기 제외)에 살아 있어야 한다 — 접기로 내리면 하류 출발점이 접힌다.
ANCHORS = [
    (1, "기계학습을 배우는 사람이 가장 먼저 배워야 할 것은", [2]),
    (1, "두 단계 질문", [2]),
    (1, "여러 열을 섞어 만든 새로운 방향", [6]),
    (1, "표의 열이 아니라", [6]),
    (1, "일치가 보장되는 것은 아닙니다", [6]),
    (1, "우리 고객을 몇 개 유형으로 나눠 주세요", [6]),
    (1, "k = 2", [6]),
    (2, "다음 달에 이탈할 고객을 예측해 주세요", [3]),
    (2, "고객 한 명이 한 줄", [3]),
    # 2절 원문은 `행동에는 **용량**이 있습니다`(강조 마크업 포함) — 정규화 후 비교한다
    (2, "행동에는 용량이 있습니다", [7]),
    (3, "대상 × 결정 시점", [4, 5]),
    (3, "0.22", [4]),
    (3, "사람 검토", [4]),
    (3, "이탈 예측", [4, 5]),
    (3, "0.20", [5, 7]),
    (3, "0.71", [5]),
    (3, "정답 열", [6]),
    (3, "라벨 확정 시점", [6]),
    (3, "4 : 1", [7]),
    (3, "±0.05", [7]),
    (3, "놓침", [7]),
    (3, "거짓 경고", [7]),
    (3, "관측창", [7]),
    (3, "예측창", [7]),
    (4, "순위의 한 행 = 요청 × 후보", [5]),
    (4, "163 GBP", [5]),
    (4, "C102", [5]),
    (4, "C104", [5]),
    (4, "20 GBP", [7]),
    (4, "10 · 12 · 8 · 10 · 60 GBP", [7]),
    (4, "0.25", [7]),
    # ↓ 2026-07-30 병렬 라운드에서 4절이 재작성해 하류 인용이 끊긴 문장들.
    # 리더 앵커 목록에 없어서 crosscheck·저자 자체검사 어느 쪽도 잡지 못했다.
    # 4절 검증자와 5절 검증자가 독립적으로 같은 클러스터를 발견했다.
    (4, "합격 기준으로 삼을지는 이 장 마지막 절에서", [7]),   # 7절이 굵게 직접 인용
    (4, "출력을 바꾸면 타깃 열만 바뀌는 것이 아닙니다", [5]),  # 5절이 인용상자로 통째 인용
    (4, "채점하는 단위가 바뀌고", [5]),
    (4, "순위 모델의 채점도 이 단위로 합니다", [5]),          # 5절 두 번째 인용상자
    (4, "한 화면에 여러 건이 필요하기 때문입니다", [7]),        # 7절이 `같은 이유`로 지시
    (5, "anomaly_score", [6]),
    (5, "review_rank", [6]),
    (5, "고객 × 월요일", [6, 7]),
    (5, "이상 점수", [6]),
    # 5절이 7절에 넘기는 것은 값이 아니라 **채점 단위**다. `0.667`은 7절이 스스로
    # 유도하는 값이고 5절 원고에 없다(2026-07-30 리더 실측으로 앵커 목록 정정).
    (5, "점수가 100개", [7]),
    (6, "84.0%", [7]),
]

# 검수 반영분 — 출처 절 주 흐름에 남아야 한다(문면 변경 시 리더 승인 필요)
REVIEW_FIXES = {
    1: [
        "모델을 만드는 일과 모델을 쓰는 일",
        "조건문으로 적을 수 없",
        "검은 테두리는 데이터·처리·답입니다",
    ],
}

# 절별 배치 viz 수 (불변식)
VIZ_COUNT = {1: 2, 2: 5, 3: 5, 4: 7, 5: 2, 6: 5, 7: 7}

# 셀·실습을 가리키는 문면만 잡는다. `오른쪽 세 칸`처럼 **자산 화면의 좌우 구조 묘사는
# 제거 대상이 아니므로** 넓은 `오른쪽`을 쓰지 않는다(2026-07-30 실측으로 좁힘).
CELL_WORDS = [
    "실습 셀", "오른쪽 셀", "오른쪽 실습", "번째 셀", "번째 실습",
    "셀 출력", "블록을 배치", "빈칸을 채우", "셀(`ml-",
]
FREQ_ROOTS = ["대개", "보통", "가장", "상당수", "자주", "대부분", "거의", "종종", "흔히"]
# 표적은 **세계에 대한** 무출처 주장이다. 저자의 판단·순서 주장과, 화면에서 검산되는
# 집합 안의 최댓값·최솟값은 표적이 아니다(defect-taxonomy ⑦).
FREQ_ALLOW = [
    "가장 먼저 배워야 할 것은", "가장 유리한", "마흔", "흔들",
    "가장 비슷한", "가장 가까", "가장 작은", "가장 낮은", "가장 높은", "가장 큰",
    "거의 없는", "거의 사라졌", "거의 같아",
]
# 접기 제목의 빈 라벨 판정 — 마커를 걷어낸 뒤 실질 내용이 남는지로 본다.
BARE_MARKERS = ["더 보기", "자세히 보기", "예시 더 보기", "이어 보기", "숫자로 보기",
                "원자료", "표 전문", "항목 전문", "(", ")", "—", "-", " "]

FAILS, WARNS = [], []


def bad(msg):
    FAILS.append(msg)


def warn(msg):
    WARNS.append(msg)


# ─────────────────────────────────────────────── 텍스트 수집
# 앵커 비교는 **강조 마크업을 걷어낸 뒤** 한다. 2절 원문이 `행동에는 **용량**이 있습니다`인데
# 7절은 `행동에는 용량이 있습니다`로 인용해, 문자열 그대로 비교하면 살아 있는 앵커를
# 소실로 오판한다(2026-07-30 실측).
# ⚠ `<[^>]+>`로 태그를 지우면 안 된다. 본문에 `점수 = 0.22  <- 모델이 내는 것` 같은
# 화살표가 있어서 `<-`부터 다음 `>`까지가 통째로 삭제되고, 그 안의 앵커가 소실로 오판된다
# (실제로 4절 `사람 검토`가 이 경로로 사라졌다 — 2026-07-30 리더 실측).
# 허용된 스팬 태그만 지운다.
_EMPH = re.compile(r"</?span[^>]*>|\*\*|\*|`")
norm = lambda s: _EMPH.sub("", s)


def texts(flow, main_only):
    out = []
    for b in flow:
        if b["type"] == "collapse":
            if main_only:
                continue
            out.append(b.get("title", ""))
            out.extend(texts(b["blocks"], False))
        else:
            for k in ("body_md", "explanation_md", "note", "caption"):
                if b.get(k):
                    out.append(b[k])
    return out


def load():
    if "--merged" in sys.argv:
        d = json.load(open(CONCEPT, encoding="utf-8"))
        return {i: s for i, s in enumerate(d["sections"], 1)}
    suffix = ".baseline.json" if "--baseline" in sys.argv else ".json"
    secs = {}
    for i, sid in enumerate(ORDER, 1):
        p = os.path.join(SEC, f"{i:02d}-{sid}{suffix}")
        secs[i] = json.load(open(p, encoding="utf-8"))
    return secs


def main():
    secs = load()
    main_txt, all_txt, raw_all = {}, {}, {}
    for i, s in secs.items():
        if s["id"] != ORDER[i - 1]:
            bad(f"{i}절 id가 바뀌었습니다: {s['id']}")
        flow = s["body"].get("flow") or []
        main_txt[i] = norm("\n".join(texts(flow, True)))
        all_txt[i] = norm("\n".join(texts(flow, False)))
        raw_all[i] = "\n".join(texts(flow, False))

    # ① 앵커가 출처 절 주 흐름에 살아 있는가
    for src, anchor, cited_by in ANCHORS:
        if anchor not in main_txt[src]:
            where = "접기 안에만 있음" if anchor in all_txt[src] else "완전 소실"
            bad(f"앵커 소실 — {src}절 주 흐름에 `{anchor}` 없음({where}). "
                f"{'·'.join(map(str, cited_by))}절이 부릅니다")

    # ② 부르는 절이 같은 문면을 쓰는가 (한쪽만 바뀐 경우를 잡는다)
    #
    # ⚠ 이 검사는 **패러프레이즈 인용을 구조적으로 못 잡는다.** 하류는 원문을 복사하지 않고
    # 요약해서 부른다 — 6절이 1절의 `일치가 보장되는 것은 아닙니다`를
    # `1절도 같은 이유로 일치가 보장되는 것은 아니라고 못 박았습니다`로 부르는 것이 그 예다.
    # 그래서 이 경고는 **정보이지 결함 신호가 아니다.** 세 라운드에 걸쳐 세 저자가 같은 경고를
    # 리더 판단으로 올렸으므로 문면에 그 사실을 적어 둔다.
    for src, anchor, cited_by in ANCHORS:
        for dn in cited_by:
            if anchor not in all_txt[dn]:
                warn(f"하류 문면 불일치(정보) — {dn}절이 `{anchor}`({src}절)를 **축자로** 쓰지 않습니다. "
                     f"패러프레이즈 인용이면 정상입니다. 확인할 것은 두 가지뿐입니다 — "
                     f"① {src}절 주 흐름에 문면이 살아 있는가(위 ①이 검사) "
                     f"② {dn}절이 그 논지를 실제로 되받는가(사람이 읽어야 한다)")

    # ③ 검수 반영분
    for src, items in REVIEW_FIXES.items():
        for s in items:
            if s not in main_txt[src]:
                bad(f"검수 반영분 소실 — {src}절 주 흐름에 `{s}` 없음")

    # ③-2 축자 인용(blockquote)이 상류 절에 실재하는가
    # 이 장은 `> …` 인용상자를 "앞 절이 이렇게 적었다"의 **축자 인용**으로 쓴다.
    # 병렬 라운드에서 상류가 문면을 재작성하면 하류 인용이 허위가 되는데, 그 문장이
    # 앵커 목록에 없으면 아무 게이트도 잡지 못한다 — 실제로 5절의 4절 인용 2건이
    # 이 경로로 죽었다(2026-07-30 검증자 발견). 앵커 목록에 의존하지 않고 잡는다.
    #
    # 이 장은 `> …`를 다섯 용도로 쓴다 — 훅 / 한 줄 정리 / 장면 대화 / 자기 계약 재인용 /
    # **상류 절 인용**. 앞의 넷은 검사 대상이 아니다. 그래서 "인용상자 앞 문맥이 상류 절을
    # 지목하는가"로 표적을 좁힌다(`앞 절`·`N절`). 이것이 실제 결함만 남기는 유일한 판별이다.
    UPSTREAM_CUE = re.compile(r"앞 절|[1-7]절")
    for i in range(2, 8):
        for m in re.finditer(r"(?:^|\n)((?:>[^\n]*\n?)+)", raw_all[i]):
            q = re.sub(r"^>\s?", "", m.group(1), flags=re.M).strip()
            if len(q) < 25 or "<span" in q or "한 줄 정리" in q:
                continue
            if q.startswith(("(", '"', "“")) or re.match(r"^[^\n]{0,20}[:：]\s*[\"“]", q):
                continue
            lead = raw_all[i][max(0, m.start() - 220):m.start()]
            if not UPSTREAM_CUE.search(lead):
                continue          # 상류를 지목하지 않는 인용상자는 자기 문장이다
            probe = norm(q)[:30]
            if any(probe in all_txt[j] for j in range(1, i)):
                continue
            bad(f"{i}절 축자 인용이 상류 절에 없음 — `{q[:60]}…` "
                f"(상류가 이번 라운드에 문면을 바꿨는지 확인하라)")

    # ③-3 학습자 노출 산문에 한자(CJK)가 있으면 반려
    #
    # 이 장은 기승전결을 `起`·`承`·`轉`·`結`로 지시하던 이력이 있다. 2026-07-30 라운드에서
    # 6·7절 저자는 배경지식 0 기준 가독성을 이유로 한글(`첫 장면`·`앞에서`)로 바꿨고
    # 4·5절 저자는 "장 규약"이라며 원복했다. **리더가 장 전체 일관성을 보지 못해 갈린 채 나갔고
    # 사용자가 화면에서 발견했다.** 어느 방향이든 한 장 안에서 섞이면 안 되고, 학습자에게
    # 한자 지시어는 읽히지 않는다. 그래서 방향을 한글로 고정하고 게이트로 못 박는다.
    CJK = re.compile(r"[㐀-䶿一-鿿]")
    for i in range(1, 8):
        for m in CJK.finditer(raw_all[i]):
            ctx = raw_all[i][max(0, m.start() - 40):m.end() + 30].replace("\n", " ")
            bad(f"{i}절 학습자 노출 산문에 한자 `{m.group(0)}` — …{ctx}…")

    # ③-4 인라인 코드 칩 안의 수식은 KaTeX로 조판한다
    #
    # `docs/content-schema.md` §3.2 — 산문 속 수식 조각은 `$...$`로 감싼다. 코드 칩(백틱)은
    # 식별자·화면 문자열·열 이름의 채널이고, 등식·연산은 그 채널이 아니다.
    # 3절은 `$t_0$`·`p^{*} = \frac{…}{…}`로 조판하는데 6·7절은 같은 종류를 코드 칩으로 써서
    # 한 장 안에서 수식이 두 모양이 됐다(2026-07-30 사용자 지적).
    #
    # 채널을 가르는 기준은 **그 리터럴이 화면에 찍혀 있는가**다. `k = 3`·`±0.05`·`min_samples = 6`·
    # `TP / (TP + FN)`은 자산 HTML에 그대로 있으므로 화면 문자열이고 코드 칩이 맞다.
    # 7절 `precision@3 = 2 / 3 = 0.667`·`1 / 4 = 0.25`처럼 저자가 만든 계산은 화면에 없으므로
    # 수식이고 `$…$`여야 한다. 그래서 자산 대조로 판정한다 — 어림짐작하지 않는다.
    #
    # ⚠ 값 앵커(`0.25`·`0.667` 등)가 이 문면에 걸려 있다. 조판을 바꿀 때는 유니코드 기호를
    #   그대로 두고 `$`로만 감싸 앵커 리터럴을 보존해야 한다(`\pm`으로 바꾸면 `±0.05`가 사라진다).
    assets = "\n".join(
        open(p, encoding="utf-8").read()
        for p in glob.glob(os.path.join(VIZDIR, "*.html"))
    )
    MATHY = re.compile(r"[=×÷≤≥→∑√]|\s/\s|\^|±|−")
    IDENT_OK = re.compile(r"^[A-Za-z_][A-Za-z0-9_]*$")     # 식별자·열 이름
    # 프로그래밍 연산자를 쓰면 코드다 — 1절 `total >= 50000`은 "한 줄"이라고 명시한 코드이고,
    # 수식이라면 `≥`로 적는다. 이 구분이 없으면 게이트가 코드를 수식으로 오판한다.
    CODEY = re.compile(r">=|<=|==|!=|&&|\|\||\breturn\b|\bif\b")
    for i in range(1, 8):
        # ⚠ 정규식으로 짝지으면 안 된다. `` `1`. 9 / 12 = `0.750` ``에서 최소 길이 조건이
        # `` `1` ``을 건너뛰어 2·3번 백틱을 짝지으므로, 코드 칩이 아닌 산문 `. 9 / 12 = `가
        # 결함으로 잡힌다(2026-07-30 실측 오탐). 줄 단위로 백틱을 분할해 홀수 조각만 본다.
        for line in raw_all[i].split("\n"):
            parts = line.split("`")
            if len(parts) % 2 == 0:
                warn(f"{i}절 백틱 짝이 맞지 않는 줄 — …{line[:70]}…")
                continue
            for tok in parts[1::2]:
                if re.search(r"[가-힣]", tok) or IDENT_OK.match(tok):
                    continue
                if not MATHY.search(tok) or tok in assets or CODEY.search(tok):
                    continue                 # 화면 문자열·코드는 칩이 맞는 채널이다
                bad(f"{i}절 코드 칩 안 수식 `{tok}` — 이 리터럴은 어느 자산 화면에도 없으므로 "
                    f"화면 문자열이 아니라 수식이다. `$…$`로 조판하라(content-schema §3.2). "
                    f"앵커가 걸렸으면 유니코드 기호를 그대로 두고 `$`로만 감싸라")

    # ③-5 `$…$` 안의 KaTeX가 실제로 컴파일되는지 확인한다
    #
    # 조판을 바꾸는 순간 `\text{}` 누락·중첩 `$` 같은 사고가 난다. 파서가 통과해도 KaTeX가
    # 던지면 학습자 화면에는 빨간 에러 문자열이 뜬다. 그래서 렌더러와 같은 KaTeX로 컴파일한다.
    if shutil.which("node") and os.path.isdir(KATEX_DIR):
        exprs = sorted({
            m.group(1)
            for i in range(1, 8)
            for m in re.finditer(r"(?<!\$)\$([^$\n]{1,200})\$(?!\$)", raw_all[i])
        })
        if exprs:
            js = (
                "const k=require(%s);let bad=[];"
                "for(const e of JSON.parse(process.argv[1])){"
                "try{k.renderToString(e,{throwOnError:true})}"
                "catch(err){bad.push(e+' :: '+err.message)}}"
                "console.log(JSON.stringify(bad));" % json.dumps(KATEX_DIR)
            )
            r = subprocess.run(["node", "-e", js, json.dumps(exprs, ensure_ascii=False)],
                               capture_output=True, text=True)
            if r.returncode != 0:
                warn(f"KaTeX 컴파일 검사를 실행하지 못했다 — {r.stderr.strip()[:120]}")
            else:
                for line in json.loads(r.stdout):
                    bad(f"KaTeX 컴파일 실패 — {line[:140]}")
    else:
        warn("node 또는 frontend/node_modules/katex 가 없어 KaTeX 컴파일 검사를 건너뛰었다")

    # ④ 타깃 극성 (장 규약 1 = 무구매)
    for i in (3, 4, 5, 6, 7):
        t = all_txt[i]
        if "구매가 없으면" in t and "구매가 없으면 `1`" not in t and "구매가 없으면 1" not in t:
            warn(f"{i}절 타깃 극성 문면 확인 필요 — `구매가 없으면 1`이 아닌 형태")
        if re.search(r"구매가 있으면\s*`?1`?", t):
            bad(f"{i}절 타깃 극성 뒤집힘 — 장 규약은 `1 = 무구매`입니다")

    # ⑤ 구조 불변식
    total_viz = total_cap = 0
    for i, s in secs.items():
        flow = s["body"].get("flow") or []
        nviz = ncap = ncode = 0

        def walk(bs, depth):
            nonlocal nviz, ncap, ncode
            for b in bs:
                if b["type"] == "collapse":
                    if depth > 0:
                        bad(f"{i}절 접기 중첩(깊이 {depth + 1}) — 깊이 1만 허용")
                    title = (b.get("title") or "").strip()
                    if not title:
                        bad(f"{i}절 접기 제목 비어 있음")
                    else:
                        rest = title
                        for mk in BARE_MARKERS:
                            rest = rest.replace(mk, "")
                        if len(rest.strip()) < 8:
                            bad(f"{i}절 접기 빈 라벨 제목(내용 예고 없음): {title}")
                    if not b.get("blocks"):
                        bad(f"{i}절 접기 blocks 비어 있음: {b.get('title')}")
                    walk(b["blocks"], depth + 1)
                else:
                    if b["type"] == "visual":
                        nviz += 1
                        if not (b.get("body_md") or "").strip():
                            bad(f"{i}절 visual `{b.get('viz')}` 해설(body_md) 없음")
                        if (b.get("caption") or "").strip():
                            ncap += 1
                        else:
                            bad(f"{i}절 visual `{b.get('viz')}` 캡션 소실")
                        a = os.path.join(VIZDIR, f"{b.get('viz')}.html")
                        if not os.path.exists(a):
                            bad(f"{i}절 자산 파일 없음: {b.get('viz')}.html")
                    if b["type"] == "code":
                        ncode += 1
                        if depth == 0:
                            bad(f"{i}절 주 흐름에 code 블록 — 이 장은 코드 영역 없음")

        walk(flow, 0)
        total_viz += nviz
        total_cap += ncap
        if nviz != VIZ_COUNT[i]:
            bad(f"{i}절 배치 viz {nviz}건 (기대 {VIZ_COUNT[i]}건) — 배치 해제는 리더 권한")

        # 실습 셀 언급
        for w in CELL_WORDS:
            if w in all_txt[i]:
                bad(f"{i}절 실습 셀 언급 잔존: `{w}`")

        # 무출처 빈도·최상급
        t = all_txt[i]
        for r in FREQ_ROOTS:
            for m in re.finditer(re.escape(r), t):
                ctx = t[max(0, m.start() - 25):m.end() + 25]
                if any(a in ctx for a in FREQ_ALLOW):
                    continue
                warn(f"{i}절 무출처 빈도·최상급 후보 `{r}`: …{ctx.replace(chr(10), ' ')}…")

    if total_viz != 33:
        bad(f"장 배치 viz {total_viz}건 (기대 33건)")
    if total_cap != 33:
        bad(f"장 캡션 {total_cap}건 (기대 33건)")

    # ⑥ 자산 화면 문자열 — 본문 backtick 인용이 자산에 있는가 (표본 검사)
    assets = {}
    for f in os.listdir(VIZDIR):
        if f.endswith(".html"):
            assets[f[:-5]] = open(os.path.join(VIZDIR, f), encoding="utf-8").read()
    for i, s in secs.items():
        flow = s["body"].get("flow") or []
        bound = []

        def collect(bs):
            for b in bs:
                if b["type"] == "collapse":
                    collect(b["blocks"])
                elif b["type"] == "visual":
                    bound.append(b["viz"])

        collect(flow)
        pool = "\n".join(assets.get(v, "") for v in bound)
        if not pool:
            continue
        # 이 장은 backtick을 **화면 문자열**과 **용어·열 이름** 양쪽에 쓴다. 그래서 backtick
        # 전량을 검사하면 대부분 노이즈다. 표적을 좁힌다 — 문맥이 그것을 화면 요소로 지목할
        # 때만 본다(결함 ③: 본문이 인용한 문자열이 화면에 없음).
        SCREEN_CUE = re.compile(r"화면|그림|상자|칸|버튼|라벨|타일|도식|윗줄|아랫줄|줄에")
        for m in re.finditer(r"`([^`\n]{3,30})`", raw_all[i]):
            tok = m.group(1)
            if not re.search(r"[가-힣]", tok):
                continue
            if tok != tok.strip() or any(c in tok for c in "*|$"):
                continue
            ctx = raw_all[i][max(0, m.start() - 60):m.end() + 60]
            if not SCREEN_CUE.search(ctx):
                continue
            if tok in pool:
                continue
            warn(f"{i}절 화면 문자열 `{tok}` — 배치 자산 소스에 없음. "
                 f"자산이 문자열을 JS로 조립하면 grep에 안 걸리므로 **렌더를 열어** 확인하라")

    print(f"앵커 {len(ANCHORS)}건 · 검수 반영분 {sum(len(v) for v in REVIEW_FIXES.values())}건 검사")
    print(f"viz {total_viz}/33 · 캡션 {total_cap}/33")
    if WARNS:
        print(f"\n── 경고 {len(WARNS)}건 (판정 아님, 리더 확인)")
        for w in WARNS[:40]:
            print("  ⚠", w)
        if len(WARNS) > 40:
            print(f"  … 외 {len(WARNS) - 40}건")
    if FAILS:
        print(f"\n── 반려 {len(FAILS)}건")
        for f in FAILS:
            print("  ✗", f)
        return 1
    print("\n통과 — 반려 0건")
    return 0


if __name__ == "__main__":
    sys.exit(main())
