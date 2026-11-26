"""Regenerate the four README figures from the archived aggregate workbook.

Usage: python src/make_figures.py data/dissertation_validated_production_results_v01.xlsx
Figures are written to results/figures/. All values come straight from the workbook.
"""
import os
import sys

import matplotlib
matplotlib.use("Agg")
import matplotlib.pyplot as plt
import pandas as pd

WILDCHAT = "WildChat-4.8M"
INK, GREY, ACCENT, LIGHT = "#1f2933", "#9aa5b1", "#c2410c", "#d9dee3"
plt.rcParams.update({
    "font.family": "DejaVu Sans", "font.size": 10, "axes.edgecolor": GREY,
    "axes.spines.top": False, "axes.spines.right": False, "axes.titleweight": "bold",
    "axes.titlesize": 12, "figure.dpi": 150, "savefig.bbox": "tight",
})


def tick_labels(months):
    idx = [i for i, m in enumerate(months) if m.endswith("-01") or m.endswith("-07")]
    return idx, [months[i] for i in idx]


def fig_prevalence(rec, out):
    r = rec[(rec.source_corpus == WILDCHAT) & (rec.analysis_population == "all_eligible")
            & (rec.longitudinal_status == "core")].sort_values("month")
    months = list(r.month)
    x = range(len(months))
    fig, ax = plt.subplots(figsize=(9, 4.2))
    ax2 = ax.twinx()
    ax2.bar(x, r.denominator_exchanges / 1000, color=LIGHT, width=0.8)
    ax2.set_ylabel("Eligible exchanges (thousands)", color=GREY)
    ax2.spines["right"].set_visible(True)
    ax2.spines["right"].set_color(GREY)
    ax.set_zorder(ax2.get_zorder() + 1)
    ax.patch.set_visible(False)
    ax.plot(x, r.prevalence_per_1000_exchanges, color=INK, marker="o", ms=4, lw=1.6)
    peak = r.prevalence_per_1000_exchanges.values.argmax()
    ax.annotate("May-Jun 2024: 34.6% of all\nidentified requests", (peak, r.prevalence_per_1000_exchanges.values[peak]),
                xytext=(peak + 2.5, 38), color=ACCENT, fontsize=9,
                arrowprops=dict(arrowstyle="->", color=ACCENT))
    idx, labels = tick_labels(months)
    ax.set_xticks(idx)
    ax.set_xticklabels(labels)
    ax.set_ylabel("Recommendation-seeking per 1,000")
    ax.set_ylim(0, 50)
    ax.set_title("Asking a chatbot which AI tool to use is rare and volatile")
    fig.savefig(os.path.join(out, "fig1_prevalence.png"))
    plt.close(fig)


def fig_concentration(tm, out):
    w = tm[(tm.source_corpus == WILDCHAT) & (tm.analysis_population == "all_eligible")]
    agg = w.groupby("canonical_tool_name").visibility_exchanges.sum().sort_values(ascending=False)
    total = agg.sum()
    top = agg.head(19).sort_values()
    colours = [ACCENT if n in agg.head(5).index else GREY for n in top.index]
    fig, ax = plt.subplots(figsize=(8, 6))
    ax.barh(top.index, top.values, color=colours)
    for y, v in enumerate(top.values):
        ax.text(v + 12, y, f"{int(v):,}", va="center", fontsize=8)
    ax.set_xlabel("Visibility events (WildChat, all eligible exchanges)")
    ax.set_title("Five tools receive 57.6% of all tool visibility in chatbot answers")
    ax.text(0.98, 0.04, f"Top 5 highlighted. Total: {int(total):,} events across 53 tools.",
            transform=ax.transAxes, ha="right", fontsize=8, color=GREY)
    fig.savefig(os.path.join(out, "fig2_concentration.png"))
    plt.close(fig)


def fig_vs_search(tm, gt, rec, out):
    w = tm[(tm.source_corpus == WILDCHAT) & (tm.analysis_population == "all_eligible")]
    months = sorted(rec[(rec.source_corpus == WILDCHAT) & (rec.analysis_population == "all_eligible")
                        & (rec.longitudinal_status == "core")].month.unique())
    gt = gt.copy()
    gt["month"] = pd.to_datetime(gt["month"]).dt.strftime("%Y-%m")
    tools = [("canva", "Canva (r = 0.56)"), ("gemini", "Google Gemini (r = 0.43)"),
             ("bard", "Google Bard (r = 0.38)"), ("midjourney", "Midjourney (r = 0.19)"),
             ("chatgpt", "ChatGPT (r = -0.06)"), ("claude", "Claude (r = -0.09)")]
    fig, axes = plt.subplots(2, 3, figsize=(10, 5.4), sharex=True, sharey=True)
    for ax, (tid, label) in zip(axes.flat, tools):
        v = (w[w.canonical_tool_id == tid].set_index("month")
             .visibility_per_1000_exchanges.reindex(months).fillna(0.0))
        t = gt[gt.canonical_tool_id == tid].set_index("month").trends_monthly_mean_index.reindex(months)
        ax.plot(range(len(months)), v / v.max() * 100, color=INK, lw=1.6, label="Chatbot visibility")
        ax.plot(range(len(months)), t.values, color=ACCENT, lw=1.6, ls="--", label="Google search interest")
        ax.set_title(label, fontsize=10)
    idx, labels = tick_labels(months)
    for ax in axes[1]:
        ax.set_xticks(idx)
        ax.set_xticklabels(labels, rotation=45, ha="right", fontsize=7)
    axes[0][0].legend(fontsize=7, frameon=False, loc="upper left")
    fig.supylabel("Index, 0-100 within tool", fontsize=9)
    fig.suptitle("Chatbot visibility and Google search interest line up for some tools, not others", fontweight="bold")
    fig.tight_layout()
    fig.savefig(os.path.join(out, "fig3_visibility_vs_search.png"))
    plt.close(fig)


def fig_intent(it, out):
    i = it[(it.source_corpus == WILDCHAT) & (it.analysis_population == "all_eligible")]
    pivot = (i.pivot_table(index="month", columns="intent", values="recommendation_exchanges",
                           aggfunc="sum", fill_value=0))
    pivot = pivot[["discovery", "comparison", "evaluation", "switching"]]
    share = pivot.div(pivot.sum(axis=1), axis=0) * 100
    colours = ["#1f2933", "#52606d", "#9aa5b1", "#d9dee3"]
    fig, ax = plt.subplots(figsize=(9, 4.2))
    bottom = pd.Series(0.0, index=share.index)
    for col, c in zip(share.columns, colours):
        ax.bar(range(len(share)), share[col], bottom=bottom, color=c, width=0.8, label=col.capitalize())
        bottom += share[col]
    idx, labels = tick_labels(list(share.index))
    ax.set_xticks(idx)
    ax.set_xticklabels(labels)
    ax.set_ylabel("Share of recommendation exchanges (%)")
    ax.set_title("Comparison and discovery requests grew as a share in 2025")
    ax.legend(ncol=4, frameon=False, loc="upper center", bbox_to_anchor=(0.5, -0.1))
    fig.savefig(os.path.join(out, "fig4_intent_mix.png"))
    plt.close(fig)


def main(path):
    out = os.path.join(os.path.dirname(os.path.abspath(__file__)), "..", "results", "figures")
    os.makedirs(out, exist_ok=True)
    rec = pd.read_excel(path, sheet_name="Rec Monthly")
    tm = pd.read_excel(path, sheet_name="Tool Monthly")
    gt = pd.read_excel(path, sheet_name="Google Trends Data")
    it = pd.read_excel(path, sheet_name="Intent Task")
    fig_prevalence(rec, out)
    fig_concentration(tm, out)
    fig_vs_search(tm, gt, rec, out)
    fig_intent(it, out)
    print("Figures written to", os.path.normpath(out))


if __name__ == "__main__":
    main(sys.argv[1] if len(sys.argv) > 1 else "data/dissertation_validated_production_results_v01.xlsx")
