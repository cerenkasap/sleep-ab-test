import matplotlib.pyplot as plt
import pandas as pd
from matplotlib.ticker import FuncFormatter

COLORS = {
    "Unadjusted": "#257de0",
    "Adjusted": "#f47230",
    "Adjusted + BMI": "#00b894",
}
INK, MUTED, GRID = "#191919", "#666666", "#e7e7e7"


def plot_estimates(estimates: pd.DataFrame, path) -> None:
    """Forest plot of the association per extra hour of sleep, by model."""
    outcomes = list(dict.fromkeys(estimates["outcome"]))
    offsets = dict(zip(COLORS, (-0.24, 0, 0.24)))

    fig, ax = plt.subplots(figsize=(8, 4.8))
    for model, group in estimates.groupby("model", sort=False):
        y = [outcomes.index(o) + offsets[model] for o in group["outcome"]]
        ax.hlines(y, group["low_sd"], group["high_sd"], color=COLORS[model], lw=2)
        ax.plot(
            group["estimate_sd"], y, "o", ms=9, color=COLORS[model],
            markeredgecolor="white", markeredgewidth=1.5, label=model,
        )

    ax.axvline(0, color=MUTED, lw=1.2)
    ax.set_yticks(range(len(outcomes)), outcomes, fontsize=11)
    ax.invert_yaxis()
    ax.xaxis.set_major_formatter(FuncFormatter(lambda x, _: f"{x:+.1f}" if x else "0"))
    ax.set_xlabel(
        "Difference per extra hour of sleep, in standard deviations (95% CI)", color=MUTED
    )
    ax.grid(axis="x", color=GRID, lw=0.8)
    ax.set_axisbelow(True)
    ax.tick_params(length=0, labelcolor=MUTED)
    ax.tick_params(axis="y", labelcolor=INK)
    ax.spines[:].set_visible(False)

    fig.suptitle(
        "Adjustment shrinks the heart rate gap, but not the stress gap",
        x=0.02, ha="left", fontsize=13, fontweight="bold", color=INK,
    )
    fig.legend(
        *ax.get_legend_handles_labels(), loc="upper left", bbox_to_anchor=(0.01, 0.94),
        ncols=3, frameon=False, labelcolor=MUTED,
    )
    fig.tight_layout(rect=(0, 0, 1, 0.91))
    fig.savefig(path, dpi=200)
    plt.close(fig)
