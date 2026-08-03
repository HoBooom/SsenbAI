#!/usr/bin/env python3
"""신규 산문 명사 × 자산·셀 기계 대조 (ML 15장 1~6절).

라운드 3 FAIL(`선발률`)과 그 뒤 자가 발견(`기준 표본`)의 원인은
"본문만 낱말이 바뀌어 화면·실습과 어긋나는" 결함인데,
결함 ②를 '목록 판본'으로만 좁게 본 탓에 자가검사에 절차가 없었습니다.
이 스크립트가 그 절차입니다.

절차: 신규 text 블록의 한국어 도메인 명사를 뽑아
      36개 자산의 **화면 표시 텍스트**와 그 절 셀에 대조합니다.
      자산 0 · 셀 0 인 낱말이 이탈 후보입니다.

실행: python3 checks/term_crosscheck.py [--all]
      (기본은 이탈 후보만, --all 은 전체 표)
"""
import json, sys, glob, os, re, html as htmllib

ROOT = os.path.dirname(os.path.dirname(os.path.abspath(__file__)))
SECTIONS = os.path.join(ROOT, "sections")
LESSON = "/Users/hobongs/Desktop/SsenbAI/_workspace/content/ml/explainability-fairness-robustness"
VIZ = os.path.join(LESSON, "visualizations")

# 조사·어미: 명사 뒤에 붙는 것만. 긴 것부터 벗깁니다.
PARTICLES = sorted(
    ["으로서", "으로써", "에서는", "에서도", "이라는", "라는", "에서", "에게", "으로", "까지",
     "부터", "보다", "처럼", "만큼", "마다", "조차", "라도", "이나", "나마", "든지",
     "은", "는", "이", "가", "을", "를", "의", "에", "로", "와", "과", "도", "만", "며",
     "이라", "라", "요", "고", "든", "야"],
    key=len, reverse=True,
)

# 도메인 명사가 아닌 것(용언·부사·대명사·수사·형식명사 등)
STOP = set("""
그러나 그래서 그리고 그런데 그러면 하지만 다만 반면 한편 따라서 그러므로 오히려 특히 함께 서로 각각 모두 전부
때문 경우 순간 상태 방식 사실 이것 그것 저것 무엇 어느 어떤 여기 거기 저기 지금 나중 먼저 다음 이번 아직 이미
있습니다 없습니다 합니다 봅니다 됩니다 씁니다 적습니다 만듭니다 나옵니다 놓칩니다 바뀝니다 달라집니다
수도 정도 이상 이하 여러 하나 둘째 셋째 자체 대로 만큼 채로 통해 대해 위해 관해 라고 하고 하며 하는 하지
학습자 사람 사이 아래 위로 안에 밖에 대신 바로 직접 실제 진짜 다시 이제 아마 거의 매우 아주 훨씬 조금 크게
""".split())

def visible_text(path):
    """자산 HTML의 화면 표시 텍스트(script/style/주석 제거)."""
    s = open(path, encoding="utf-8").read()
    s = re.sub(r"<!--.*?-->", " ", s, flags=re.S)
    s = re.sub(r"<script\b.*?</script>", " ", s, flags=re.S | re.I)
    s = re.sub(r"<style\b.*?</style>", " ", s, flags=re.S | re.I)
    # aria-label / title 은 접근성 표면이므로 살립니다.
    labels = " ".join(re.findall(r'(?:aria-label|title)="([^"]*)"', s))
    s = re.sub(r"<[^>]+>", " ", s)
    return htmllib.unescape(s + " " + labels)

def load_assets():
    return {os.path.basename(p)[:-5]: visible_text(p) for p in glob.glob(os.path.join(VIZ, "*.html"))}

def load_cells():
    nb = json.load(open(os.path.join(LESSON, "notebook.json"), encoding="utf-8"))
    return {c["id"]: json.dumps(c, ensure_ascii=False) for c in nb["cells"]}

def text_blocks(sec):
    return [b["body_md"] for b in sec["body"]["flow"] if b.get("type") == "text"]

PREDICATE = re.compile(
    r"(니다|니까|는지|은지|을지|습니|입니|봅니|줍니|랍니|겠|었|았|였|하는|되는|있는|없는"
    r"|하지|하고|하며|하면|해도|해서|되지|되면|져|쳐|켜|워|워서|아서|어서|같은|다른|많은"
    r"|작은|좋은|높은|낮은|새로|더라|든지|거나|지만|면서|므로|니까)"
)
STEM_END = re.compile(r"(하|되|지|고|서|며|면|야|해|여|아|어|나|자|게|짐|힘|림|둠|움)$")


def nouns(text):
    """한국어 도메인 명사 후보를 뽑습니다."""
    out = set()
    # 마크업/라틴/숫자를 걷어내고 한글 덩어리만 남깁니다.
    t = re.sub(r"<[^>]+>", " ", text)
    t = re.sub(r"\*\*|`|>|#", " ", t)
    for tok in re.findall(r"[가-힣]{2,}", t):
        if tok in STOP or PREDICATE.search(tok):
            continue
        cand = tok
        for _ in range(2):                      # 조사 최대 2겹
            for p in PARTICLES:
                if cand.endswith(p) and len(cand) - len(p) >= 2:
                    cand = cand[: -len(p)]
                    break
            else:
                break
        if len(cand) >= 2 and cand not in STOP and not STEM_END.search(cand):
            out.add(cand)
    return out

def canonical_prose():
    """장 전체(1~11절) baseline 산문 — 이미 검수를 통과한 낱말 목록."""
    out = []
    for f in glob.glob(os.path.join(SECTIONS, "*.round3-baseline.json")):
        out.append(json.dumps(json.load(open(f, encoding="utf-8")), ensure_ascii=False))
    return " ".join(out)


def main():
    show_all = "--all" in sys.argv
    assets, cells = load_assets(), load_cells()
    asset_all = " ".join(assets.values())
    base_all = canonical_prose()
    cells_all = " ".join(cells.values())

    rows = []
    for f in sorted(glob.glob(os.path.join(SECTIONS, "0[1-6]-*.round3.json"))):
        new = json.load(open(f, encoding="utf-8"))
        base = json.load(open(f.replace(".round3.json", ".round3-baseline.json"), encoding="utf-8"))
        new_text, base_text = "".join(text_blocks(new)), "".join(text_blocks(base))
        cell_text = " ".join(cells.get(cid, "") for cid in new["binds_cells"])
        # 이 절의 자산 해설(무변경) — 본문이 자산과 맞는지 보는 2차 표면
        own_assets = " ".join(v for k, v in assets.items() if k.startswith(new["id"]))

        base_nouns = nouns(base_text)
        for n in sorted(nouns(new_text)):
            a, c, o = asset_all.count(n), cell_text.count(n), own_assets.count(n)
            # 정본 표면 어디에도 없는가: 자산36 + 셀60 + 장 전체 baseline 산문
            unseen = (a == 0 and cells_all.count(n) == 0 and base_all.count(n) == 0)
            if show_all or unseen:
                rows.append((new["id"], n, a, o, c, "신규" if n not in base_nouns else "유지"))

    print("%-26s %-14s %7s %7s %6s %s" % ("절", "명사", "자산36", "자기절", "셀", "유래"))
    print("-" * 76)
    for sid, n, a, o, c, k in rows:
        mark = "  <<< 정본 표면 0" if (a == 0 and c == 0) else ""
        print("%-26s %-14s %7d %7d %6d %s%s" % (sid[:26], n, a, o, c, k, mark))
    print("\n총 %d건 (자산0·셀0: %d건, 그중 이번 라운드 신규: %d건)"
          % (len(rows), sum(1 for r in rows if r[2] == 0 and r[4] == 0),
             sum(1 for r in rows if r[2] == 0 and r[4] == 0 and r[5] == "신규")))

if __name__ == "__main__":
    main()
