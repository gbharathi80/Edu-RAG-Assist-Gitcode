"""
Human evaluation with a baseline arm and agreement statistics (R1-7, R3-2.3, R3 req. 3),
plus a human-labelled claim set for reporting the verifier's accuracy.

Step 1 - build blinded sheets:
  python experiments/human_eval.py make --records results/main/tqa__main.jsonl \
      --corpus results/main/tqa__corpus.jsonl --n_questions 50 --n_claims 300 --outdir human/

  -> human/answers_sheet.csv : 50 questions x 2 systems (Vanilla RAG, EduRAG-Assist), shuffled,
                               system identity hidden; raters score 1-5 on four criteria
  -> human/claims_sheet.csv  : 300 claim-evidence pairs, stratified by the verifier's decision;
                               raters label 1 = supported by the evidence, 0 = not supported
  -> human/key.csv           : hidden mapping item_id -> system / verifier score (do not give to raters)
  Give each of the 3 raters their own copy, e.g. answers_R1.csv, answers_R2.csv, answers_R3.csv.

Step 2 - analyse:
  python experiments/human_eval.py analyse --outdir human/ --raters R1 R2 R3 \
      [--indep results/main/tqa__indep.jsonl]
"""
import argparse
import json
import os

import sys
import numpy as np
import pandas as pd

sys.path.insert(0, os.path.dirname(os.path.abspath(__file__)))
from qa_data import read_jsonl  # noqa: E402

CRITERIA = ["evidence_faithfulness", "answer_correctness", "citation_support", "relevance"]
RUBRIC = {  # print this rubric in the manuscript appendix
    "evidence_faithfulness": "5 = every statement is supported by the shown passages; 1 = mostly unsupported",
    "answer_correctness": "5 = fully correct w.r.t. the reference answer; 1 = wrong",
    "citation_support": "5 = every citation points to a passage that supports its sentence; 1 = none do "
                        "(score 1 if there are no citations)",
    "relevance": "5 = directly answers the question; 1 = off-topic",
}


def make(a):
    rng = np.random.default_rng(7)
    corpus = {r["doc_id"]: r["text"] for r in read_jsonl(a.corpus)}
    recs = list(read_jsonl(a.records))
    recs = [r for r in recs if r["seed"] == a.seed and r["config"] in ("vanilla", "full")]
    by_q = {}
    for r in recs:
        by_q.setdefault(r["qid"], {})[r["config"]] = r
    qids = sorted(q for q, v in by_q.items() if len(v) == 2)
    qids = list(rng.choice(qids, size=min(a.n_questions, len(qids)), replace=False))
    rows, key = [], []
    for q in qids:
        for cfg in ("vanilla", "full"):
            r = by_q[q][cfg]
            iid = f"A{len(rows) + 1:03d}"
            rows.append({"item_id": iid, "question": r["question"], "reference": json.dumps(r["gold"]),
                         "passages": "\n\n".join(f"[{i + 1}] {corpus[d]}" for i, d in enumerate(r["active_doc_ids"])),
                         "system_answer": r["final_answer"], **{c: "" for c in CRITERIA}, "comment": ""})
            key.append({"item_id": iid, "qid": q, "system": cfg})
    order = rng.permutation(len(rows))
    os.makedirs(a.outdir, exist_ok=True)
    pd.DataFrame([rows[i] for i in order]).to_csv(os.path.join(a.outdir, "answers_sheet.csv"), index=False)

    # claims stratified by the primary verifier's decision
    pool = []
    for r in recs:
        if r["config"] != "full":
            continue
        for c in r["pre_claims"]:  # pre-filter, so unsupported claims are included
            if c["doc"] is not None:
                pool.append({"qid": r["qid"], "claim": c["text"], "evidence": corpus[c["doc"]],
                             "doc": c["doc"], "primary_score": c["score"], "primary_supported": c["supported"]})
    pool = pd.DataFrame(pool)
    half = a.n_claims // 2
    parts = [g.sample(min(half, len(g)), random_state=7) for _, g in pool.groupby("primary_supported")]
    cl = pd.concat(parts).sample(frac=1, random_state=7).reset_index(drop=True)
    cl["item_id"] = [f"C{i + 1:03d}" for i in range(len(cl))]
    cl[["item_id", "claim", "evidence"]].assign(label="").to_csv(os.path.join(a.outdir, "claims_sheet.csv"), index=False)
    pd.DataFrame(key).to_csv(os.path.join(a.outdir, "key.csv"), index=False)
    cl.drop(columns=["evidence"]).to_csv(os.path.join(a.outdir, "claims_key.csv"), index=False)
    json.dump(RUBRIC, open(os.path.join(a.outdir, "rubric.json"), "w"), indent=2)
    print(f"{len(rows)} answer items, {len(cl)} claim items written to {a.outdir}")


def kripp(matrix, level):
    import krippendorff
    return krippendorff.alpha(reliability_data=np.asarray(matrix, float), level_of_measurement=level)


def analyse(a):
    from scipy.stats import wilcoxon
    from sklearn.metrics import cohen_kappa_score, f1_score, precision_score, recall_score, roc_auc_score
    key = pd.read_csv(os.path.join(a.outdir, "key.csv"))
    sheets = {r: pd.read_csv(os.path.join(a.outdir, f"answers_{r}.csv")) for r in a.raters}
    out = ["## Human evaluation (blinded, 2 systems, %d raters)\n" % len(a.raters),
           "| Criterion | Vanilla RAG mean ± SD | EduRAG-Assist mean ± SD | Wilcoxon p | Krippendorff α (ordinal) |",
           "|---|---|---|---|---|"]
    for c in CRITERIA:
        m = pd.concat([s.set_index("item_id")[c].rename(r) for r, s in sheets.items()], axis=1)
        alpha = kripp(m.T.values, "ordinal")
        mm = m.mean(1).rename("score").reset_index().merge(key, on="item_id")
        piv = mm.pivot(index="qid", columns="system", values="score")
        p = wilcoxon(piv["full"], piv["vanilla"]).pvalue if (piv["full"] != piv["vanilla"]).any() else 1.0
        out.append(f"| {c} | {piv['vanilla'].mean():.2f} ± {piv['vanilla'].std():.2f} | "
                   f"{piv['full'].mean():.2f} ± {piv['full'].std():.2f} | {p:.3g} | {alpha:.2f} |")

    ck = pd.read_csv(os.path.join(a.outdir, "claims_key.csv"))
    labs = pd.concat([pd.read_csv(os.path.join(a.outdir, f"claims_{r}.csv")).set_index("item_id")["label"].rename(r)
                      for r in a.raters], axis=1)
    alpha = kripp(labs.T.values, "nominal")
    gold = (labs.mean(1) >= 0.5).astype(int).rename("human").reset_index().merge(ck, on="item_id")
    y = gold.human.values
    pred = gold.primary_supported.astype(int).values
    out += ["\n## Verifier accuracy against human labels (%d claim-evidence pairs; inter-rater α = %.2f)\n" % (len(y), alpha),
            "| Judge | Accuracy | Precision | Recall | F1 | AUROC | Cohen's κ vs human |", "|---|---|---|---|---|---|---|"]
    rows = [("Primary verifier (nli-deberta-v3-small)", pred, gold.primary_score.values)]
    if a.indep:
        claims = {}
        for r in read_jsonl(a.indep):
            for c in r["claims"]:
                claims[(r["qid"], c["claim"])] = c
        n2 = [claims.get((q, t), {}) for q, t in zip(gold.qid, gold.claim if "claim" in gold else [""] * len(gold))]
        if any(n2):
            rows.append(("Independent NLI (roberta-large-mnli)",
                         np.array([int(bool(x.get("nli2_supported"))) for x in n2]),
                         np.array([x.get("nli2_max_entail", np.nan) for x in n2])))
    for name, p_, s_ in rows:
        auc = roc_auc_score(y, s_) if len(set(y)) > 1 and not np.isnan(s_).any() else float("nan")
        out.append(f"| {name} | {(p_ == y).mean():.3f} | {precision_score(y, p_, zero_division=0):.3f} | "
                   f"{recall_score(y, p_, zero_division=0):.3f} | {f1_score(y, p_, zero_division=0):.3f} | "
                   f"{auc:.3f} | {cohen_kappa_score(y, p_):.2f} |")
    open(os.path.join(a.outdir, "human_tables.md"), "w").write("\n".join(out) + "\n")
    print("\n".join(out))


if __name__ == "__main__":
    ap = argparse.ArgumentParser()
    sub = ap.add_subparsers(dest="cmd", required=True)
    m = sub.add_parser("make")
    m.add_argument("--records", required=True); m.add_argument("--corpus", required=True)
    m.add_argument("--n_questions", type=int, default=50); m.add_argument("--n_claims", type=int, default=300)
    m.add_argument("--seed", type=int, default=1); m.add_argument("--outdir", default="human")
    s = sub.add_parser("analyse")
    s.add_argument("--outdir", default="human"); s.add_argument("--raters", nargs="+", required=True)
    s.add_argument("--indep")
    args = ap.parse_args()
    make(args) if args.cmd == "make" else analyse(args)
