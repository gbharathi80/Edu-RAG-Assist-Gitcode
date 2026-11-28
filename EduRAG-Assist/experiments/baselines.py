"""
Contemporary RAG baselines re-implemented at the level of their CONTROL LOGIC
(R1-8, R3-2.1), on the same protocol as EduRAG-Assist:
same items (qa_data loader + sample seed), corpus, retriever (all-MiniLM-L6-v2),
k = 5, generator (llama3.2:3b via Ollama, temperature 0.3), answer prompt and seeds.

What is reproduced and what is not (state this in the paper's fidelity table):
  self_rag   Asai et al. 2024. Retrieval-need decision, one candidate answer per
             passage, one critique per candidate giving relevance (IsRel), support
             (IsSup) and usefulness (IsUse) together, best candidate selected by the critique
             score. NOT reproduced: the trained reflection-token generator/critic;
             critiques are prompted from the same backbone.
  crag       Yan et al. 2024. Retrieval evaluator labels each passage
             relevant / ambiguous / irrelevant; 'correct' -> knowledge refinement
             (keep only query-relevant sentences of relevant passages);
             'incorrect' -> corrective re-retrieval from a wider pool (N = 20);
             'ambiguous' -> both. NOT reproduced: the fine-tuned T5 evaluator and
             web search (replaced by prompted evaluation and wider corpus search).
  flare      Jiang et al. 2023. Look-ahead retrieval: a tentative answer is
             generated, used as the next query, and the answer regenerated from the
             new passages (up to 2 rounds; stops when the retrieved set no longer
             changes). NOT reproduced: token-probability triggering (Ollama does not
             expose token log-probabilities for this setup).
  adaptive   Jeong et al. 2024. Query-complexity classifier (A: no retrieval,
             B: single-step, C: multi-step) routing to no-retrieval, single-step RAG
             or two-hop iterative retrieval. NOT reproduced: the trained T5
             classifier (prompted classification instead).
  hirag      Huang et al. 2025. Two-level hierarchical retrieval: passages are
             clustered (k-means on embeddings) into topic communities; the query
             selects the top communities (global level) and passages within them
             (local level), bridged by adding the best passage of each selected
             community. NOT reproduced: the LLM-built hierarchical knowledge graph
             (HiIndex) and its entity-level bridging.

Every final answer is also scored for grounding with the SAME pipeline verifier and
claim rules as EduRAG-Assist, so methods can be compared on grounding as well as F1.

Usage:
  python experiments/baselines.py --dataset squad2 --n 200 --seeds 1 2 3 --out results/base
  python experiments/baselines.py --table --out results/base \
         --edurag results/slm/squad2__slm_llama3_2_3b.jsonl
"""
import argparse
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
from qa_data import LOADERS, read_jsonl  # noqa: E402
from utils.metrics import MetricsLogger, clean_answer  # noqa: E402

METHODS = ["vanilla", "self_rag", "crag", "flare", "adaptive", "hirag"]

ANSWER_TEMPLATE = """Context:
{context}

Question: {question}

Answer using only the context. Line 1: the short answer only. Line 2: at most two plain factual sentences that support it. Do not mention the context, sources or source numbers, and do not use quotation marks."""

NO_CONTEXT_TEMPLATE = """Question: {question}

Line 1: the short answer only. Line 2: at most two plain factual sentences that support it."""


class Runner:
    def __init__(self, cfg, corpus):
        from modules.dense_retrieval import DenseRetriever
        from modules.llm_generator import LLMGenerator
        from modules.hallucination_detector import HallucinationDetector
        self.cfg = cfg
        self.ret = DenseRetriever(cfg)
        self.ret.index(corpus)
        self.gen = LLMGenerator(cfg)
        self.det = HallucinationDetector(cfg)
        self.calls = 0
        self._clusters = None

    # ── primitives ──────────────────────────────────────────────────────────
    def llm(self, prompt, system="You are a careful assistant. Follow the instructions exactly."):
        self.calls += 1
        return self.gen._generate_ollama(system, prompt).strip()

    def retrieve(self, query, k):
        return self.ret.retrieve(query, k)

    def ctx(self, docs):
        return "\n\n".join(f"[{i + 1}] {d.document.content}" for i, d in enumerate(docs))

    def answer(self, question, docs):
        if not docs:
            return self.llm(NO_CONTEXT_TEMPLATE.format(question=question))
        return self.llm(ANSWER_TEMPLATE.format(context=self.ctx(docs), question=question))

    def yes(self, text):
        return bool(re.match(r"^\W*(yes|relevant|supported|fully|correct)", text.strip().lower()))

    # ── methods ─────────────────────────────────────────────────────────────
    def vanilla(self, q):
        docs = self.retrieve(q, self.cfg.top_k)
        return self.answer(q, docs), docs

    def self_rag(self, q):
        need = self.llm(f"Question: {q}\nWould retrieving documents help answer this question accurately? Answer Yes or No.")
        if not self.yes(need):
            return self.answer(q, []), []
        docs = self.retrieve(q, self.cfg.top_k)
        best, best_s, best_d = None, -1.0, []
        for d in docs:
            cand = self.answer(q, [d])
            crit = self.llm(
                f"Passage: {d.document.content}\nQuestion: {q}\nAnswer: {cand}\n"
                "Judge the passage and the answer. Reply in exactly this format:\n"
                "Relevant: Yes or No\nSupport: Fully, Partially or No\nUseful: a number from 1 to 5").lower()
            rel = re.search(r"relevant:\s*(yes|no)", crit)
            sup = re.search(r"support:\s*(fully|partially|no)", crit)
            use = re.search(r"useful:\s*([1-5])", crit)
            s_rel = 1.0 if (rel and rel.group(1) == "yes") else 0.0
            s_sup = {"fully": 1.0, "partially": 0.5}.get(sup.group(1), 0.0) if sup else 0.0
            s_use = (int(use.group(1)) - 1) / 4 if use else 0.0
            score = s_rel + s_sup + 0.5 * s_use
            if score > best_s:
                best, best_s, best_d = cand, score, [d]
        return best, best_d

    def _refine(self, q, docs):
        """CRAG knowledge refinement: keep query-relevant sentences."""
        qe = self.ret._compute_embedding(q)
        kept = []
        for d in docs:
            sents = [s for s in re.split(r"(?<=[.!?])\s+", d.document.content) if len(s.split()) > 3]
            if not sents:
                continue
            se = np.array([self.ret._compute_embedding(s) for s in sents])
            sims = se @ qe / (np.linalg.norm(se, axis=1) * np.linalg.norm(qe) + 1e-9)
            top = sorted(np.argsort(-sims)[:3])
            kept.append(" ".join(sents[i] for i in top))
        return kept

    def crag(self, q):
        docs = self.retrieve(q, self.cfg.top_k)
        labels = []
        for d in docs:
            r = self.llm(f"Passage: {d.document.content}\nQuestion: {q}\nDoes the passage contain information that answers the question? Answer Correct, Ambiguous, or Incorrect.").lower()
            labels.append("correct" if r.startswith("correct") else ("ambiguous" if r.startswith("ambig") else "incorrect"))
        good = [d for d, l in zip(docs, labels) if l == "correct"]
        if good:
            action, use = "correct", good
        elif all(l == "incorrect" for l in labels):
            action, use = "incorrect", self.retrieve(q, 20)[self.cfg.top_k:self.cfg.top_k * 2]
        else:
            action, use = "ambiguous", [d for d, l in zip(docs, labels) if l == "ambiguous"] + self.retrieve(q, 20)[self.cfg.top_k:self.cfg.top_k + 2]
        refined = self._refine(q, use)
        ctx = "\n\n".join(f"[{i + 1}] {t}" for i, t in enumerate(refined)) or "(no relevant passages)"
        return self.llm(ANSWER_TEMPLATE.format(context=ctx, question=q)), use

    def flare(self, q):
        docs = self.retrieve(q, self.cfg.top_k)
        ans = self.answer(q, docs)
        for _ in range(2):
            look = clean_answer(ans).replace("\n", " ")
            new = self.retrieve(f"{q} {look}", self.cfg.top_k)
            if [d.document.doc_id for d in new] == [d.document.doc_id for d in docs]:
                break
            docs = new
            ans = self.answer(q, docs)
        return ans, docs

    def adaptive(self, q):
        c = self.llm(f"Question: {q}\nClassify the question: A = answerable from general knowledge without documents; B = needs one document lookup; C = needs several reasoning steps over multiple documents. Reply with A, B or C only.").strip().upper()
        lvl = c[:1] if c[:1] in "ABC" else "B"
        if lvl == "A":
            return self.answer(q, []), []
        docs = self.retrieve(q, self.cfg.top_k)
        if lvl == "B":
            return self.answer(q, docs), docs
        sub = self.llm(f"Context:\n{self.ctx(docs[:3])}\n\nQuestion: {q}\nWrite one short search query for the missing information needed to answer the question. Reply with the query only.")
        more = [d for d in self.retrieve(sub, self.cfg.top_k) if d.document.doc_id not in {x.document.doc_id for x in docs}]
        docs = (docs[:3] + more[:2])[: self.cfg.top_k]
        return self.answer(q, docs), docs

    def _build_clusters(self):
        from sklearn.cluster import KMeans
        E = np.array([d.embedding for d in self.ret.documents])
        n = max(2, int(np.sqrt(len(E))))
        km = KMeans(n_clusters=n, n_init=5, random_state=0).fit(E)
        cent = km.cluster_centers_ / np.linalg.norm(km.cluster_centers_, axis=1, keepdims=True)
        self._clusters = (km.labels_, cent)

    def hirag(self, q):
        if self._clusters is None:
            self._build_clusters()
        labels, cent = self._clusters
        pos = {id(d): i for i, d in enumerate(self.ret.documents)}
        lab = lambda d: labels[pos[id(d.document)]]
        qe = self.ret._compute_embedding(q)
        qe = qe / (np.linalg.norm(qe) + 1e-9)
        top_c = list(np.argsort(-(cent @ qe))[:2])
        cand = self.retrieve(q, 50)
        local = [d for d in cand if lab(d) in top_c][: self.cfg.top_k - len(top_c)]
        bridge = []
        for c in top_c:
            for d in cand:
                if lab(d) == c and d not in local:
                    bridge.append(d); break
        docs = (local + bridge)[: self.cfg.top_k] or cand[: self.cfg.top_k]
        return self.answer(q, docs), docs

    # ── grounding with the pipeline verifier ────────────────────────────────
    def grounding(self, q, ans, docs):
        if not docs:
            return {"n_claims": 0, "supported_share": None}
        claims = self.det.verify_claims(self.det.extract_claims(clean_answer(ans), q), docs)
        if not claims:
            return {"n_claims": 0, "supported_share": None}
        return {"n_claims": len(claims), "supported_share": float(np.mean([c.is_supported for c in claims]))}


def run(a):
    kw = {"n": a.n, "sample_seed": a.sample_seed}
    if a.dataset == "tqa":
        items, corpus = LOADERS["tqa"](a.data_path, **kw)
    else:
        if a.split:
            kw["split"] = a.split
        items, corpus = LOADERS[a.dataset](**kw)
    print(f"{a.dataset}: {len(items)} questions, corpus {len(corpus)} passages", flush=True)
    os.makedirs(a.out, exist_ok=True)
    path = os.path.join(a.out, f"{a.dataset}__baselines.jsonl")
    good = list(read_jsonl(path)) if os.path.exists(path) else []
    done = {(r["qid"], r["method"], r["seed"]) for r in good}
    with open(path, "w") as f:
        for r in good:
            f.write(json.dumps(r) + "\n")
    cfg = RAGConfig(llm_model=a.model, llm_temperature=0.3, top_k=5, log_metrics=False)
    R = Runner(cfg, corpus)
    scorer = MetricsLogger()
    methods = a.methods.split(",") if a.methods != "all" else METHODS
    with open(path, "a") as f:
        for seed in a.seeds:
            cfg.llm_seed = seed
            R.gen.config.llm_seed = seed
            for item in items:
                for m in methods:
                    if (item["qid"], m, seed) in done:
                        continue
                    R.calls = 0
                    t = time.time()
                    ans, docs = getattr(R, m)(item["question"])
                    rec = {"dataset": a.dataset, "qid": item["qid"], "method": m, "seed": seed, "model": a.model,
                           "answer": ans, "doc_ids": [d.document.doc_id for d in docs],
                           "llm_calls": R.calls, "latency_s": time.time() - t}
                    rec.update(scorer.compute_answer_quality(ans, item["gold"]))
                    rec.update(R.grounding(item["question"], ans, docs))
                    f.write(json.dumps(rec, default=str) + "\n")
                    f.flush()
    print("wrote", path)


def table(a):
    from scipy.stats import wilcoxon
    import pandas as pd
    rows = list(read_jsonl(os.path.join(a.out, f"{a.dataset}__baselines.jsonl")))
    if a.edurag and os.path.exists(a.edurag):   # EduRAG-Assist rows from the SLM run (same items, model, seeds)
        for r in read_jsonl(a.edurag):
            if r["config"] == "full":
                sup = [c["supported"] for c in r["post_claims"]]
                rows.append({"qid": r["qid"], "method": "edurag", "seed": r["seed"], "f1_score": r.get("f1_score"),
                             "exact_match": r.get("exact_match"), "rouge_l": r.get("rouge_l"),
                             "supported_share": float(np.mean(sup)) if sup else None,
                             "n_claims": len(sup), "llm_calls": 1, "latency_s": (r.get("gen_ms") or 0) / 1000})
    df = pd.DataFrame(rows)
    names = {"vanilla": "Vanilla RAG", "edurag": "EduRAG-Assist", "self_rag": "Self-RAG*", "crag": "CRAG*",
             "flare": "FLARE*", "adaptive": "Adaptive-RAG*", "hirag": "HiRAG*"}
    out = [f"# {a.dataset}: n = {df.qid.nunique()}, seeds = {sorted(int(s) for s in df.seed.unique())}",
           "", "| Method | F1 | EM | ROUGE-L | Supported sentences (verifier) | LLM calls / question |",
           "|---|---|---|---|---|---|"]
    for m in [x for x in ["vanilla", "edurag", "self_rag", "crag", "flare", "adaptive", "hirag"] if x in set(df.method)]:
        s = df[df.method == m]
        def ms(col):
            per = s.groupby("seed")[col].mean()
            return f"{per.mean():.3f} ± {per.std(ddof=1):.3f}" if len(per) > 1 else f"{per.mean():.3f}"
        out.append(f"| {names[m]} | {ms('f1_score')} | {ms('exact_match')} | {ms('rouge_l')} | {ms('supported_share')} | {s.llm_calls.mean():.1f} |")
    out += ["", "\\* control-logic re-implementation with the shared backbone (see fidelity table).", "",
            "| Comparison vs EduRAG-Assist | Metric | n | Difference | p (Wilcoxon) |", "|---|---|---|---|---|"]
    if "edurag" in set(df.method):
        for m in [x for x in ["vanilla", "self_rag", "crag", "flare", "adaptive", "hirag"] if x in set(df.method)]:
            for col in ["f1_score", "supported_share"]:
                p_ = df[df.method.isin([m, "edurag"])].groupby(["qid", "method"])[col].mean().unstack().dropna()
                if len(p_) < 2:
                    continue
                d = p_["edurag"] - p_[m]
                p = wilcoxon(d).pvalue if (d != 0).any() else 1.0
                out.append(f"| EduRAG-Assist − {names[m]} | {col} | {len(d)} | {d.mean():+.3f} | {p:.3g} |")
    txt = "\n".join(out)
    open(os.path.join(a.out, f"{a.dataset}_baselines_table.md"), "w").write(txt + "\n")
    print(txt)


if __name__ == "__main__":
    ap = argparse.ArgumentParser()
    ap.add_argument("--dataset", default="squad2", choices=list(LOADERS))
    ap.add_argument("--split", default=None)
    ap.add_argument("--data_path", default=None)
    ap.add_argument("--n", type=int, default=200)
    ap.add_argument("--sample_seed", type=int, default=2026)
    ap.add_argument("--seeds", type=int, nargs="+", default=[1, 2, 3])
    ap.add_argument("--methods", default="all")
    ap.add_argument("--model", default="llama3.2:3b")
    ap.add_argument("--out", default="results/base")
    ap.add_argument("--table", action="store_true")
    ap.add_argument("--edurag", default=None)
    a = ap.parse_args()
    table(a) if a.table else run(a)
