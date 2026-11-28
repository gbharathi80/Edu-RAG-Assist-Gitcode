"""
Aggregate per-question records into the revised tables, with complete statistics.

  python experiments/stats.py --records results/main/tqa__main.jsonl \
      [--indep results/main/tqa__indep.jsonl] --out results/main/tqa_tables.md

Statistical procedure (state this verbatim in Section 4.4 of the manuscript):
  * Each question is run under 3 generation seeds. Per-seed means give the
    mean +/- SD across seeds reported in the tables (run-to-run variability).
  * For significance, per-question scores are first averaged over seeds, then two
    systems are compared on the same questions with the two-sided Wilcoxon
    signed-rank test; the 95% CI of the mean paired difference is a percentile
    bootstrap (10,000 resamples of questions, fixed RNG seed 0). The effect size is
    Cohen's d_z (mean difference / SD of differences).
  * p-values are Holm-corrected within each comparison family (one family per
    pair of systems, over all metrics in that family).
  * Rate metrics (faithfulness, hallucination rate) are averaged only over
    answers that contain >= 1 verifiable claim; the share of zero-claim answers is
    reported separately so the denominator is always visible.
"""
import argparse
import json

import numpy as np
import pandas as pd
from scipy.stats import wilcoxon
import os, sys
sys.path.insert(0, os.path.dirname(os.path.abspath(__file__)))
from qa_data import read_jsonl  # noqa: E402

ORDER = ["vanilla", "full", "full_minus_mmr", "full_minus_ver", "full_minus_cit",
         "plus_mmr", "plus_ver", "plus_cit"]
LABEL = {"vanilla": "Vanilla RAG", "full": "EduRAG-Assist (full)", "full_minus_mmr": "Full - MMR",
         "full_minus_ver": "Full - verification", "full_minus_cit": "Full - citation",
         "plus_mmr": "Vanilla + MMR", "plus_ver": "Vanilla + verification", "plus_cit": "Vanilla + citation"}


def flatten(path, indep=None):
    rows = []
    for r in read_jsonl(path):
        post, pre, cit = r.get("post") or {}, r.get("pre") or {}, r.get("citation") or {}
        row = {k: r.get(k) for k in ["dataset", "qid", "config", "seed", "model", "tag",
                                     "accuracy", "f1_score", "exact_match", "rouge_l",
                                     "gold_hit_at_k", "gold_recall_at_k", "diversity",
                                     "jaccard_vs_dense", "avg_query_sim", "gen_ms", "unparsed"]}
        row.update({
            "n_claims_post": post.get("num_claims"), "n_claims_pre": pre.get("num_claims"),
            "zero_claim": float((post.get("num_claims") or 0) == 0),
            "faithfulness": post.get("faithfulness_score"),
            "hallucination_rate": post.get("hallucination_rate"),
            "hallucination_rate_pre": pre.get("hallucination_rate"),
            "citation_coverage": cit.get("citation_coverage") if r.get("citation") is not None else None,
            "removed_all_warning": float(bool(r.get("removed_all_warning"))),
        })
        rows.append(row)
    df = pd.DataFrame(rows)
    if indep:
        ind = pd.DataFrame([{k: v for k, v in r.items() if k != "claims"} for r in read_jsonl(indep)])
        df = df.merge(ind.drop(columns=["dataset", "n_claims"], errors="ignore"),
                      on=["qid", "config", "seed"], how="left")
    return df


def mean_sd_over_seeds(df, metric):
    per_seed = df.groupby(["config", "seed"])[metric].mean()
    g = per_seed.groupby("config")
    return g.mean(), g.std(ddof=1)


def paired(df, a, b, metric, n_boot=10000):
    q = df[df.config.isin([a, b])].groupby(["qid", "config"])[metric].mean().unstack()
    q = q.dropna(subset=[a, b]) if a in q and b in q else q.iloc[0:0]
    if len(q) < 2:
        return None
    d = (q[b] - q[a]).values
    rng = np.random.default_rng(0)
    boots = d[rng.integers(0, len(d), (n_boot, len(d)))].mean(1)
    if np.allclose(d, 0):
        p = 1.0
    else:
        p = wilcoxon(q[b], q[a], zero_method="wilcox", alternative="two-sided").pvalue
    sd = d.std(ddof=1)
    return {"n": len(d), "diff": d.mean(), "lo": np.percentile(boots, 2.5),
            "hi": np.percentile(boots, 97.5), "p": p, "dz": d.mean() / sd if sd > 0 else np.nan}


def holm(ps):
    ps = np.asarray(ps, float)
    order = np.argsort(ps)
    adj = np.empty_like(ps)
    run = 0.0
    for rank, i in enumerate(order):
        run = max(run, (len(ps) - rank) * ps[i])
        adj[i] = min(1.0, run)
    return adj


def fmt(m, s):
    if pd.isna(m):
        return "-"
    return f"{m:.3f} ± {s:.3f}" if not pd.isna(s) else f"{m:.3f}"


def main():
    ap = argparse.ArgumentParser()
    ap.add_argument("--records", required=True)
    ap.add_argument("--indep")
    ap.add_argument("--out", required=True)
    a = ap.parse_args()
    df = flatten(a.records, a.indep)
    ds = df.dataset.iloc[0]
    n_q, seeds = df.qid.nunique(), sorted(int(s) for s in df.seed.unique())
    answer = ["accuracy"] if df.accuracy.notna().any() else ["f1_score", "exact_match", "rouge_l"]
    grounding = ["faithfulness", "hallucination_rate", "citation_coverage"]
    indep = [c for c in ["nli2_faithfulness", "judge_faithfulness",
                         "nli2_citation_correctness", "judge_citation_correctness"] if c in df]
    retrieval = ["gold_hit_at_k", "diversity", "jaccard_vs_dense"]
    metrics = [m for m in answer + grounding + indep + retrieval if df[m].notna().any()]
    configs = [c for c in ORDER if c in set(df.config)]

    out = [f"# {ds}: n = {n_q} questions, seeds = {seeds}, model = {df.model.iloc[0]}\n"]
    out.append("## Main / ablation table (mean ± SD across seeds)\n")
    out.append("| System | " + " | ".join(metrics) + " |")
    out.append("|---" * (len(metrics) + 1) + "|")
    for c in configs:
        cells = []
        for m in metrics:
            mu, sd = mean_sd_over_seeds(df[df.config == c], m)
            cells.append(fmt(mu.get(c, np.nan), sd.get(c, np.nan)))
        out.append(f"| {LABEL[c]} | " + " | ".join(cells) + " |")

    out.append("\n## Claim counts (denominators for the rate metrics)\n")
    out.append("| System | mean claims / answer (post) | mean claims (pre) | zero-claim answers (%) | all-claims-removed warnings (%) |")
    out.append("|---|---|---|---|---|")
    for c in configs:
        s = df[df.config == c]
        out.append(f"| {LABEL[c]} | {s.n_claims_post.mean():.2f} | {s.n_claims_pre.mean():.2f} | "
                   f"{100 * s.zero_claim.mean():.1f} | {100 * s.removed_all_warning.mean():.1f} |")

    families = [("vanilla", "full")] + [("full", c) for c in ["full_minus_mmr", "full_minus_ver", "full_minus_cit"]
                                         if c in configs]
    out.append("\n## Paired tests (per-question means over seeds; Wilcoxon signed-rank, bootstrap 95% CI, Holm-corrected)\n")
    out.append("| Comparison (B − A) | Metric | n | Mean diff | 95% CI | d_z | p | p (Holm) |")
    out.append("|---|---|---|---|---|---|---|---|")
    for A, B in families:
        if A not in configs or B not in configs:
            continue
        res = [(m, paired(df, A, B, m)) for m in metrics]
        res = [(m, r) for m, r in res if r]
        adj = holm([r["p"] for _, r in res]) if res else []
        for (m, r), pa in zip(res, adj):
            out.append(f"| {LABEL[B]} − {LABEL[A]} | {m} | {r['n']} | {r['diff']:+.3f} | "
                       f"[{r['lo']:+.3f}, {r['hi']:+.3f}] | {r['dz']:.2f} | {r['p']:.3g} | {pa:.3g} |")

    open(a.out, "w").write("\n".join(out) + "\n")
    print("\n".join(out))


if __name__ == "__main__":
    main()
