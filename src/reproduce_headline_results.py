"""Recompute the headline results from the archived aggregate workbook and compare them
with the figures reported in the dissertation. Writes results/reproduction_check.md and
results/within_tool_correlations.csv.

Usage:  python src/reproduce_headline_results.py data/dissertation_validated_production_results_v01.xlsx
Method follows Dissertation Appendix E.4: per-tool visibility per 1,000 eligible
exchanges over the 28 months Apr 2023 - Jul 2025 (absent months = 0), compared with the
monthly Google Trends mean index; same-month Pearson and Spearman, plus one-month leads
in each direction (27 pairs). No significance tests and no pooling across tools.
"""
import os
import sys

import pandas as pd

WILDCHAT = "WildChat-4.8M"
OPENAI_FAMILY = ["chatgpt", "gpt_4", "gpt_3_5", "gpt_2", "dall_e"]


def main(path):
    out_dir = os.path.join(os.path.dirname(os.path.abspath(__file__)), "..", "results")
    rec = pd.read_excel(path, sheet_name="Rec Monthly")
    tm = pd.read_excel(path, sheet_name="Tool Monthly")
    gt = pd.read_excel(path, sheet_name="Google Trends Data")
    it = pd.read_excel(path, sheet_name="Intent Task")

    rows = []  # (measure, reported, recomputed)

    # --- RQ1: prevalence --------------------------------------------------
    r = rec[(rec.source_corpus == WILDCHAT) & (rec.analysis_population == "all_eligible")
            & (rec.longitudinal_status == "core")].sort_values("month")
    total_den, total_rec = r.denominator_exchanges.sum(), r.recommendation_exchanges.sum()
    rows.append(("WildChat eligible exchanges", "2,039,141", f"{total_den:,.0f}"))
    rows.append(("WildChat recommendation-seeking exchanges", "15,282", f"{total_rec:,.0f}"))
    rows.append(("Prevalence per 1,000 eligible", "7.49", f"{total_rec / total_den * 1000:.2f}"))
    rows.append(("Months in panel", "28", f"{r.month.nunique()}"))
    rows.append(("Monthly prevalence minimum (per 1,000)", "1.41",
                 f"{r.prevalence_per_1000_exchanges.min():.2f}"))
    rows.append(("Monthly prevalence maximum (per 1,000)", "43.90",
                 f"{r.prevalence_per_1000_exchanges.max():.2f}"))
    mj = r[r.month.isin(["2024-05", "2024-06"])].recommendation_exchanges.sum()
    rows.append(("May-Jun 2024 recommendation exchanges", "5,282", f"{mj:,.0f}"))
    rows.append(("May-Jun 2024 share of WildChat total", "34.6%", f"{mj / total_rec * 100:.1f}%"))

    # --- RQ2: concentration ----------------------------------------------
    w = tm[(tm.source_corpus == WILDCHAT) & (tm.analysis_population == "all_eligible")]
    by_tool = w.groupby("canonical_tool_id").visibility_exchanges.sum().sort_values(ascending=False)
    total_vis = by_tool.sum()
    rows.append(("Visibility links, WildChat all-eligible", "4,562", f"{total_vis:,.0f}"))
    rows.append(("Tools with visibility", "53", f"{(by_tool > 0).sum()}"))
    rows.append(("ChatGPT share of visibility", "23.2%", f"{by_tool['chatgpt'] / total_vis * 100:.1f}%"))
    rows.append(("Top-5 share", "57.6%", f"{by_tool.head(5).sum() / total_vis * 100:.1f}%"))
    rows.append(("Top-10 share", "79.3%", f"{by_tool.head(10).sum() / total_vis * 100:.1f}%"))
    top19 = by_tool.head(19)
    rows.append(("Top-19 share (Trends tools)", "93.7%", f"{top19.sum() / total_vis * 100:.1f}%"))
    rows.append(("OpenAI-family share", "47.2%",
                 f"{by_tool.reindex(OPENAI_FAMILY).sum() / total_vis * 100:.1f}%"))

    # --- Intent composition ----------------------------------------------
    i = it[(it.source_corpus == WILDCHAT) & (it.analysis_population == "all_eligible")]
    shares = i.groupby("intent").recommendation_exchanges.sum()
    shares = shares / shares.sum() * 100
    for name, rep in [("evaluation", "49.1%"), ("discovery", "24.3%"),
                      ("comparison", "19.7%"), ("switching", "6.9%")]:
        rows.append((f"Intent share: {name}", rep, f"{shares.get(name, float('nan')):.1f}%"))

    # --- RQ3: within-tool correspondence ----------------------------------
    months = sorted(r.month.unique())
    gt = gt.copy()
    gt["month"] = pd.to_datetime(gt["month"]).dt.strftime("%Y-%m")
    corr_rows = []
    for tool_id in top19.index:
        v = (w[w.canonical_tool_id == tool_id].set_index("month")
             .visibility_per_1000_exchanges.reindex(months).fillna(0.0))
        t = (gt[gt.canonical_tool_id == tool_id].set_index("month")
             .trends_monthly_mean_index.reindex(months))
        name = w[w.canonical_tool_id == tool_id].canonical_tool_name.iloc[0]
        corr_rows.append({
            "tool": name,
            "pearson": v.corr(t, method="pearson"),
            "spearman": v.corr(t, method="spearman"),
            "chatbot_leads": v.iloc[:-1].reset_index(drop=True).corr(t.iloc[1:].reset_index(drop=True)),
            "trends_leads": t.iloc[:-1].reset_index(drop=True).corr(v.iloc[1:].reset_index(drop=True)),
            "months_with_visibility": int((v > 0).sum()),
        })
    c = pd.DataFrame(corr_rows).sort_values("pearson", ascending=False)
    c.round(2).to_csv(os.path.join(out_dir, "within_tool_correlations.csv"), index=False)
    rows.append(("Median same-month Pearson", "0.19", f"{c.pearson.median():.2f}"))
    rows.append(("Median same-month Spearman", "0.19", f"{c.spearman.median():.2f}"))
    rows.append(("Median chatbot-leads coefficient", "0.22", f"{c.chatbot_leads.median():.2f}"))
    rows.append(("Median Trends-leads coefficient", "0.08", f"{c.trends_leads.median():.2f}"))
    rows.append(("Tools with Pearson > 0.5", "1", f"{(c.pearson > 0.5).sum()}"))
    rows.append(("Tools with |Pearson| < 0.3", "12", f"{(c.pearson.abs() < 0.3).sum()}"))
    rows.append(("Tools with positive Pearson", "15", f"{(c.pearson > 0).sum()}"))

    lines = ["# Reproduction check", "",
             "Recomputed from the archived aggregate workbook and compared with the figures "
             "reported in the dissertation. 'Match' means the rounded values agree.", "",
             "| Measure | Reported | Recomputed | Match |", "|---|---|---|---|"]
    mismatches = 0
    for measure, reported, got in rows:
        ok = reported.replace(",", "") == got.replace(",", "")
        mismatches += 0 if ok else 1
        lines.append(f"| {measure} | {reported} | {got} | {'yes' if ok else '**NO**'} |")
    lines += ["", f"{len(rows) - mismatches} of {len(rows)} measures match."]
    with open(os.path.join(out_dir, "reproduction_check.md"), "w") as f:
        f.write("\n".join(lines) + "\n")
    print("\n".join(lines))
    print()
    print(c.round(2).to_string(index=False))


if __name__ == "__main__":
    main(sys.argv[1] if len(sys.argv) > 1 else "data/dissertation_validated_production_results_v01.xlsx")
