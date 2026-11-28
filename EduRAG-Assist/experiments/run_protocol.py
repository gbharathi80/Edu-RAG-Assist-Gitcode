"""
Unified evaluation protocol for EduRAG-Assist (round-2 revision).

One script produces every per-question record used by Tables 3-7 and 11:
  python experiments/run_protocol.py --dataset tqa --data_path tqa_v1_val.json \
      --n 500 --seeds 1 2 3 --configs all --out results/main

Output: <out>/<dataset>__<tag>.jsonl, one line per (question, configuration, seed),
plus <out>/<dataset>__corpus.jsonl (doc_id -> text) for the independent evaluator.

Design choices that answer the reviewers:
  * one dataset, n, split and sample seed per run, written into every record (R3 req. 1)
  * leave-one-out AND add-one configurations (R3 req. 2)
  * MMR selects k documents from a pool of N candidates (R1-2)
  * generation is cached per (model, seed, prompt): configurations that feed the
    LLM the same context get the SAME raw answer, so ablation differences come
    from the module, not from sampling noise (R1-5, R3-2.2)
  * claim counts, zero-claim answers and pre/post-filter scores are logged (R3 req. 4)
"""
import argparse
import dataclasses
import hashlib
import itertools
import json
import os
import re
import sys
import time

import numpy as np

HERE = os.path.dirname(os.path.abspath(__file__))
sys.path.insert(0, os.path.join(HERE, ".."))
sys.path.insert(0, HERE)

from config import RAGConfig  # noqa: E402
from pipeline import RAGPipeline  # noqa: E402
from utils.metrics import MetricsLogger, clean_answer  # noqa: E402
from qa_data import LOADERS, read_jsonl  # noqa: E402

# name -> (use_mmr, use_hallucination_detection, use_citation)
CONFIGS = {
    "vanilla":        (False, False, False),
    "full":           (True,  True,  True),
    "full_minus_mmr": (False, True,  True),    # leave-one-out
    "full_minus_ver": (True,  False, True),
    "full_minus_cit": (True,  True,  False),
    "plus_mmr":       (True,  False, False),   # add-one (kept for continuity with old Table 4)
    "plus_ver":       (False, True,  False),
    "plus_cit":       (False, False, True),
}
GROUPS = {"all": list(CONFIGS), "main": ["vanilla", "full"],
          "loo": ["vanilla", "full", "full_minus_mmr", "full_minus_ver", "full_minus_cit"]}

MC_TEMPLATE = """Context:
{context}

{question}

Using only the context, choose the correct option.
Line 1: the option letter and the option text, e.g. "(B) photosynthesis".
Line 2: one or two plain factual sentences that state the answer using facts from the context. Do not mention the context, sources, source numbers or option letters, and do not use quotation marks."""

SPAN_TEMPLATE = """Context:
{context}

Question: {question}

Answer using only the context. Line 1: the short answer only. Line 2: at most two plain factual sentences that support it. Do not mention the context, sources or source numbers, and do not use quotation marks."""


class CachedGenerator:
    """Wraps LLMGenerator.generate with a (model, seed, prompt) cache shared by all pipelines."""
    cache = {}

    def __init__(self, gen):
        self.gen = gen
        self._orig = gen.generate

    def generate(self, query, documents, system_prompt=None, template=None):
        ctx = self.gen._build_context(documents)
        key = hashlib.sha1(json.dumps([self.gen.config.llm_model, self.gen.config.llm_seed,
                                       self.gen.config.llm_temperature, template, query, ctx]).encode()).hexdigest()
        if key not in self.cache:
            t = time.time()
            self.cache[key] = (self._orig(query, documents, system_prompt=system_prompt, template=template),
                               (time.time() - t) * 1000)
        ans, ms = self.cache[key]
        self.gen._last_metrics = {"generation_time_ms": ms, "num_context_docs": len(documents)}
        return ans


def format_question(item):
    if not item["choices"]:
        return item["question"]
    opts = "\n".join(f"({k.upper()}) {v}" for k, v in item["choices"].items())
    return f"Question: {item['question']}\nOptions:\n{opts}"


def parse_choice(answer, choices):
    """Option from line 1. If line 1 names exactly one option TEXT, the text wins
    over a conflicting letter (the model sometimes writes '(A) magma' when magma
    is option D). Otherwise the letter is used; then the text of the whole answer."""
    text = clean_answer(answer)
    first = text.strip().splitlines()[0] if text.strip() else ""
    norm = lambda x: re.sub(r"[^a-z0-9 ]", "", x.lower()).strip()
    m = re.match(r"^\W*\(?([a-hA-H])\)?(\W|$)", first)
    rest = norm(first[m.end():]) if m else norm(first)
    if rest:
        exact = [k for k, v in choices.items() if norm(v) == rest]
        if len(exact) == 1:
            return exact[0]
        contained = [k for k, v in choices.items() if norm(v) and norm(v) in rest]
        if len(contained) == 1:
            return contained[0]
    if m and m.group(1).lower() in choices:
        return m.group(1).lower()
    hits = [k for k, v in choices.items() if norm(v) and norm(v) in norm(text)]
    return hits[0] if len(hits) == 1 else None


def diversity(docs):
    embs = np.array([d.document.embedding for d in docs], dtype=np.float32)
    if len(embs) < 2:
        return None
    embs = embs / np.linalg.norm(embs, axis=1, keepdims=True)
    sim = embs @ embs.T
    iu = np.triu_indices(len(embs), 1)
    return float(1.0 - sim[iu].mean())


def claim_rows(claims):
    return [{"text": c.text, "score": c.support_score, "supported": c.is_supported,
             "doc": (c.supporting_doc_ids or [None])[0]} for c in claims]


def main():
    ap = argparse.ArgumentParser()
    ap.add_argument("--dataset", required=True, choices=list(LOADERS))
    ap.add_argument("--data_path", help="TQA json file")
    ap.add_argument("--split", default=None)
    ap.add_argument("--n", type=int, default=500)
    ap.add_argument("--sample_seed", type=int, default=2026)
    ap.add_argument("--seeds", type=int, nargs="+", default=[1, 2, 3])
    ap.add_argument("--configs", default="all")
    ap.add_argument("--model", default="llama3.2:3b")
    ap.add_argument("--k", type=int, default=5)
    ap.add_argument("--pool", type=int, default=20)
    ap.add_argument("--lam", type=float, default=0.7)
    ap.add_argument("--tau", type=float, default=0.5)
    ap.add_argument("--temperature", type=float, default=0.3)
    ap.add_argument("--short_answer_policy", default="qa_claim", choices=["qa_claim", "skip"])
    ap.add_argument("--tag", default="main")
    ap.add_argument("--out", default="results")
    a = ap.parse_args()

    os.makedirs(a.out, exist_ok=True)
    kw = {"n": a.n, "sample_seed": a.sample_seed}
    if a.dataset == "tqa":
        items, corpus = LOADERS["tqa"](a.data_path, **kw)
    else:
        if a.split:
            kw["split"] = a.split
        items, corpus = LOADERS[a.dataset](**kw)
    print(f"{a.dataset}: {len(items)} questions, corpus {len(corpus)} passages")

    out_path = os.path.join(a.out, f"{a.dataset}__{a.tag}.jsonl")
    done = set()
    if os.path.exists(out_path):
        good = list(read_jsonl(out_path))
        done = {(r["qid"], r["config"], r["seed"]) for r in good}
        with open(out_path, "w") as f:  # rewrite without any truncated line
            for r in good:
                f.write(json.dumps(r, default=str) + "\n")

    names = GROUPS.get(a.configs, a.configs.split(","))
    shared_retriever = None
    pipes = {}
    for name in names:
        mmr, ver, cit = CONFIGS[name]
        cfg = RAGConfig(use_mmr=mmr, use_hallucination_detection=ver, use_citation=cit,
                        top_k=a.k, mmr_top_n=a.k, mmr_candidate_pool=a.pool, mmr_lambda=a.lam,
                        hallucination_threshold=a.tau, llm_model=a.model,
                        llm_temperature=a.temperature, short_answer_policy=a.short_answer_policy,
                        log_metrics=False)
        p = RAGPipeline(cfg, MetricsLogger())
        if shared_retriever is None:
            p.index_documents(corpus)
            shared_retriever = p.retriever
        p.retriever = shared_retriever
        p.generator.generate = CachedGenerator(p.generator).generate
        # all pipelines share ONE evaluation detector config except tau, which is identical
        pipes[name] = p

    with open(os.path.join(a.out, f"{a.dataset}__corpus.jsonl"), "w") as f:
        for d in corpus:
            f.write(json.dumps({"doc_id": d.doc_id, "text": d.content}) + "\n")

    scorer = MetricsLogger()
    with open(out_path, "a") as fout:
        for seed, item, name in itertools.product(a.seeds, items, names):
            if (item["qid"], name, seed) in done:
                continue
            p = pipes[name]
            p.config.llm_seed = seed
            p.generator.config.llm_seed = seed
            template = MC_TEMPLATE if item["choices"] else SPAN_TEMPLATE
            r = p.query(format_question(item), template=template)
            active = r.get_active_docs()[: a.k]
            dense_top = [d.document.doc_id for d in r.retrieved_docs[: a.k]]
            active_ids = [d.document.doc_id for d in active]
            gold = set(item["gold_doc_ids"])
            rec = {
                "dataset": a.dataset, "split": a.split, "n": len(items), "sample_seed": a.sample_seed,
                "tag": a.tag, "qid": item["qid"], "config": name, "seed": seed, "model": a.model,
                "k": a.k, "pool": a.pool if CONFIGS[name][0] else a.k, "lambda": a.lam, "tau": a.tau,
                "question": item["question"], "gold": item["gold"],
                "raw_answer": r.raw_answer, "final_answer": r.final_answer,
                "active_doc_ids": active_ids, "dense_topk_ids": dense_top,
                "jaccard_vs_dense": len(set(active_ids) & set(dense_top)) / len(set(active_ids) | set(dense_top)),
                "diversity": diversity(active),
                "avg_query_sim": float(np.mean([d.score for d in active])),
                "gold_recall_at_k": (len(gold & set(active_ids)) / len(gold)) if gold else None,
                "gold_hit_at_k": (float(bool(gold & set(active_ids)))) if gold else None,
                "gen_ms": r.metrics.get("generation_time_ms"),
                "pre": r.eval_pre_stats, "post": r.eval_hallucination_stats,
                "pre_claims": claim_rows(r.eval_pre_claims), "post_claims": claim_rows(r.eval_claims),
                "citation": r.citation_stats if CONFIGS[name][2] else None,
                "citations": [{"claim": c["span"], "doc": c["doc_id"]} for c in r.citations],
                "removed_all_warning": r.final_answer.startswith("[Warning"),
            }
            if item["choices"]:
                # the option is read from the generated answer; verification acts on the
                # explanation sentences (an option line is < 4 words and is never a claim)
                pred = parse_choice(r.raw_answer, item["choices"])
                rec.update({"pred_choice": pred, "accuracy": float(pred == item["gold"]),
                            "unparsed": pred is None})
            else:
                rec.update(scorer.compute_answer_quality(r.final_answer, item["gold"]))
            fout.write(json.dumps(rec, default=str) + "\n")
            fout.flush()
    print("wrote", out_path)


if __name__ == "__main__":
    main()
