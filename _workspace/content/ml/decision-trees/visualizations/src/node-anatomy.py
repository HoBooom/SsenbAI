"""6.1 V1 · node-anatomy — one node's parts: question, samples, class counts, prediction.
Root node of the fixed 8-row fixture tree (cell ml-06-01-tree-text).
분기 조건(balance <= 400 ?)·노드 번호·수치는 원문 유지.
"""
from _dtviz import diagram, save, box, label, arrow, L, INK, PRIMARY, PRIMARY_FILL, ORANGE, MUTED


def render():
    fig, ax = diagram()
    label(ax, 8, 8.5, L("노드 하나 = 질문, 그 질문이 본 샘플, 그리고 예측이 나오는 자리",
                        "One node = a question, its samples, and where the prediction comes from"),
          fs=17, bold=True)
    # big node card
    box(ax, 4.5, 2.6, 7, 4.6, face="white", edge=INK, lw=2.8)
    label(ax, 8, 6.5, "node 0", fs=15, color=MUTED)
    box(ax, 5.1, 5.4, 5.8, 0.9, face=PRIMARY_FILL, edge=PRIMARY)
    label(ax, 8, 5.85, "balance <= 400 ?", fs=20, bold=True, color=PRIMARY)
    label(ax, 8, 4.75, L("샘플 수 = 8", "samples = 8"), fs=16)
    label(ax, 8, 4.05, L("클래스별 개수 = [4, 4]", "class counts = [4, 4]"), fs=16)
    # fs 13: 한국어 문장이 카드(가로 7.0) 안에 여유를 두고 들어가도록
    label(ax, 8, 3.35, L("예측은 이 글자가 아니라 잎(leaf)의 다수결에서 나옵니다",
                         "prediction = majority of leaf, not this text"), fs=13, color=ORANGE)
    # annotations
    label(ax, 1.7, 5.85, L("질문", "the question"), fs=14, color=PRIMARY, ha="center")
    arrow(ax, 2.7, 5.85, 5.0, 5.85, color=PRIMARY)
    label(ax, 14.4, 4.4, L("근거:\n몇 개 행이\n뒷받침하는가", "support:\nhow many\nrows agree"),
          fs=13, color=MUTED, ha="center")
    arrow(ax, 13.2, 4.4, 11.1, 4.4, color=MUTED)
    label(ax, 8, 1.7, L("순수해 보이는 비율에도 샘플 수가 나란히 붙어 있어야 합니다.",
                        "A pure-looking ratio still needs its sample count next to it."),
          fs=14, color=INK)
    save(fig, "node-anatomy", "anatomy")


if __name__ == "__main__":
    render()
