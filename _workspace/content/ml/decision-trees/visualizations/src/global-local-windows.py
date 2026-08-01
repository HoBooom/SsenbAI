"""6.5 V4 · global-local-windows — global importance table vs two rows' local paths.
Real from cell ml-06-05-global-local: importance signal 0.971 / noise_id 0.029;
row 246 pred 1 path [0,4,5]; row 443 pred 0 path [0,1,3]. 열 이름·MDI·수치는 원문 유지.
"""
from _dtviz import diagram, save, box, label, L, INK, PRIMARY, PRIMARY_FILL, ORANGE, MUTED


def render():
    fig, ax = diagram()
    label(ax, 8, 8.5, L("전역 순위와 개별 경로는 서로 다른 질문에 답합니다",
                        "Global ranking and local path answer different questions"),
          fs=16, bold=True)
    # left window: global importance
    box(ax, 0.8, 2.2, 6.4, 5.4, face="white", edge=INK, lw=2.2)
    label(ax, 4.0, 7.1, L("전역 중요도(global importance)", "global importance"),
          fs=14, bold=True, color=PRIMARY)
    rows = [(L("특성", "feature"), "MDI"), ("signal", "0.971"), ("noise_id", "0.029")]
    for r, (a, b) in enumerate(rows):
        y = 6.1 - r * 0.9
        label(ax, 2.5, y, a, fs=15, color=(INK if r else MUTED), bold=(r == 0))
        label(ax, 5.6, y, b, fs=15, color=(INK if r else MUTED), bold=(r == 0))
    label(ax, 4.0, 2.7, L("데이터 우선순위 결정에 사용", "use for data priority"),
          fs=12, color=MUTED)
    # right window: local paths
    box(ax, 8.8, 2.2, 6.4, 5.4, face="white", edge=INK, lw=2.2)
    label(ax, 12.0, 7.1, L("개별 결정 경로(local path)", "local decision paths"),
          fs=14, bold=True, color=ORANGE)
    label(ax, 12.0, 5.9, L("행 246:  예측 1   경로 [0, 4, 5]",
                           "row 246:  pred 1   path [0, 4, 5]"), fs=15, color=INK)
    label(ax, 12.0, 4.9, L("행 443:  예측 0   경로 [0, 1, 3]",
                           "row 443:  pred 0   path [0, 1, 3]"), fs=15, color=INK)
    label(ax, 12.0, 3.7, L("같은 트리, 다른 방문 노드", "same tree, different visited nodes"),
          fs=13, color=MUTED)
    label(ax, 12.0, 2.7, L("고객 이의 제기 대응에 사용", "use for a customer appeal"),
          fs=12, color=MUTED)
    save(fig, "global-local-windows", "windows")


if __name__ == "__main__":
    render()
