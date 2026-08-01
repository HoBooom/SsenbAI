"""6.5 V2 · signal-vs-noise-race — MDI can rank ID noise near real signal; permutation does not.
Real from cell ml-06-05-importance: MDI signal 0.501 / noise_id 0.499; perm 0.236 / 0.041.
x축 라벨은 실제 열 이름(signal·noise_id)이므로 원문 유지.
"""
from _dtviz import plot, save, L, INK, PRIMARY, ORANGE, MUTED

MDI = {"signal": 0.501, "noise_id": 0.499}
PERM = {"signal": 0.236, "noise_id": 0.041}


def _bars(values, title, sid, note):
    fig, ax = plot()
    names = list(values.keys())
    vals = [values[n] for n in names]
    colors = [PRIMARY, ORANGE]
    ax.bar(names, vals, color=colors, width=0.5, zorder=3)
    for i, v in enumerate(vals):
        ax.text(i, v + 0.012, f"{v:.3f}", ha="center", fontsize=16, color=INK, fontweight="bold")
    ax.set_ylim(0, 0.6)
    ax.set_ylabel(L("중요도(importance)", "importance"), fontsize=16, color=INK)
    ax.set_title(title, fontsize=16, color=INK)
    ax.text(0.5, 0.55, note, ha="center", fontsize=13, color=MUTED, transform=ax.transData)
    save(fig, "signal-vs-noise-race", sid)


def render():
    _bars(MDI, L("MDI: noise_id 가 signal 만큼 중요해 보입니다",
                 "MDI: noise_id looks almost as important as signal"), "mdi",
          L("카디널리티가 높은 ID는 분기 기회를 많이 얻습니다",
            "high-cardinality ID gets many split chances"))
    _bars(PERM, L("홀드아웃 permutation: noise_id 가 무너집니다",
                  "Permutation on holdout: noise_id collapses"), "permutation",
          L("signal 0.236 대 noise_id 0.041", "signal 0.236 vs noise_id 0.041"))


if __name__ == "__main__":
    render()
