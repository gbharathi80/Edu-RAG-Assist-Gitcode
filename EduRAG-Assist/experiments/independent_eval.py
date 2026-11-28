"""
Independent re-scoring of claims (answers R1-4, R3-2.3, R3 req. 3).

The pipeline's own verifier (cross-encoder/nli-deberta-v3-small) is NOT used here.
Each post-filter claim is re-judged by
  (a) a second NLI model of a different family:  FacebookAI/roberta-large-mnli
  (b) an LLM judge of a different family from the generator, run through Ollama
      (default qwen2.5:7b; the generator is llama3.2:3b)
Two questions are asked per claim:
  faithfulness : is the claim supported by ANY of the k passages given to the LLM?
  citation     : is the claim supported by the ONE passage it cites?   (citing configs only)

Usage:
  python experiments/independent_eval.py --records results/main/tqa__main.jsonl \
      --corpus results/main/tqa__corpus.jsonl --out results/main/tqa__indep.jsonl
"""
import argparse
import json
import os
import re

import sys
import numpy as np

sys.path.insert(0, os.path.dirname(os.path.abspath(__file__)))
from qa_data import read_jsonl  # noqa: E402

JUDGE_PROMPT = """You are checking whether a statement is supported by evidence.

Evidence:
{evidence}

Statement: {claim}

Is every part of the statement directly supported by the evidence? Answer with exactly one word: SUPPORTED or UNSUPPORTED."""


class IndepNLI:
    def __init__(self, name="FacebookAI/roberta-large-mnli"):
        from transformers import AutoModelForSequenceClassification, AutoTokenizer
        import torch
        self.torch = torch
        self.tok = AutoTokenizer.from_pretrained(name)
        self.device = "cuda" if torch.cuda.is_available() else "cpu"
        self.model = AutoModelForSequenceClassification.from_pretrained(name).to(self.device).eval()
        lab = {v.lower(): int(k) for k, v in self.model.config.id2label.items()}
        self.ent = next(i for l, i in lab.items() if l.startswith("entail"))
        self.name = name

    def p_entail(self, premises, hypothesis):
        hypothesis = " ".join(hypothesis.split()[:120])   # runaway (repetitive) claims are cut to 120 words
        """Max entailment over 3-sentence windows of each premise (same windowing
        as the pipeline verifier, so long passages are not truncated)."""
        import re
        out = []
        for prem in premises:
            sents = [x.strip() for x in re.split(r"(?<=[.!?])\s+|\n+", prem.strip()) if x.strip()]
            wins = [" ".join(sents[i:i + 3]) for i in range(max(1, len(sents) - 2))] if sents else [prem]
            best = 0.0
            for i in range(0, len(wins), 32):
                with self.torch.no_grad():
                    enc = self.tok(wins[i:i + 32], [hypothesis] * len(wins[i:i + 32]), truncation=True,
                                   max_length=512, padding=True, return_tensors="pt").to(self.device)
                    best = max(best, float(self.model(**enc).logits.softmax(-1)[:, self.ent].max()))
            out.append(best)
        return out


class LLMJudge:
    def __init__(self, model="qwen2.5:7b", url="http://localhost:11434/api/generate"):
        self.model, self.url = model, url

    def supported(self, evidence, claim):
        claim = " ".join(claim.split()[:120])
        import requests
        r = requests.post(self.url, json={"model": self.model, "stream": False,
                                          "prompt": JUDGE_PROMPT.format(evidence=evidence, claim=claim),
                                          "options": {"temperature": 0, "seed": 0, "num_predict": 5}},
                          timeout=180)
        r.raise_for_status()
        out = r.json()["response"].strip().upper()
        if re.match(r"^UNSUPPORTED", out):
            return False
        if re.match(r"^SUPPORTED", out):
            return True
        return None  # unparseable; counted and reported


def main():
    ap = argparse.ArgumentParser()
    ap.add_argument("--records", required=True)
    ap.add_argument("--corpus", required=True)
    ap.add_argument("--out", required=True)
    ap.add_argument("--nli", default="FacebookAI/roberta-large-mnli")
    ap.add_argument("--judge", default="qwen2.5:7b")
    ap.add_argument("--nli_threshold", type=float, default=0.5)
    ap.add_argument("--configs", default="vanilla,full,full_minus_mmr,full_minus_ver,full_minus_cit")
    ap.add_argument("--no_llm", action="store_true")
    a = ap.parse_args()

    corpus = {r["doc_id"]: r["text"] for r in read_jsonl(a.corpus)}
    nli = IndepNLI(a.nli)
    judge = None if a.no_llm else LLMJudge(a.judge)
    keep = set(a.configs.split(","))

    done = set()
    if os.path.exists(a.out):
        good = list(read_jsonl(a.out))
        done = {(r["qid"], r["config"], r["seed"]) for r in good}
        with open(a.out, "w") as f:
            for r in good:
                f.write(json.dumps(r) + "\n")

    with open(a.out, "a") as f:
        for r in read_jsonl(a.records):
            if r["config"] not in keep or (r["qid"], r["config"], r["seed"]) in done:
                continue
            passages = [corpus[d] for d in r["active_doc_ids"]]
            cited = {c["claim"]: c["doc"] for c in r.get("citations") or []}
            rows = []
            for c in r["post_claims"]:
                pe = nli.p_entail(passages, c["text"])
                row = {"claim": c["text"], "primary_score": c["score"], "primary_supported": c["supported"],
                       "nli2_max_entail": max(pe), "nli2_supported": max(pe) >= a.nli_threshold}
                if judge:
                    row["judge_supported"] = judge.supported("\n\n".join(passages), c["text"])
                doc = cited.get(c["text"][:100])
                if doc is not None:
                    ce = nli.p_entail([corpus[doc]], c["text"])[0]
                    row.update({"cited_doc": doc, "nli2_cite_entail": ce,
                                "nli2_cite_correct": ce >= a.nli_threshold})
                    if judge:
                        row["judge_cite_correct"] = judge.supported(corpus[doc], c["text"])
                rows.append(row)

            def share(key):
                v = [x[key] for x in rows if x.get(key) is not None]
                return float(np.mean(v)) if v else None

            f.write(json.dumps({
                "dataset": r["dataset"], "qid": r["qid"], "config": r["config"], "seed": r["seed"],
                "n_claims": len(rows),
                "nli2_faithfulness": share("nli2_supported"),
                "judge_faithfulness": share("judge_supported"),
                "nli2_citation_correctness": share("nli2_cite_correct"),
                "judge_citation_correctness": share("judge_cite_correct"),
                "judge_unparsed": sum(1 for x in rows if "judge_supported" in x and x["judge_supported"] is None),
                "claims": rows,
            }) + "\n")
            f.flush()
    print("wrote", a.out)


if __name__ == "__main__":
    main()
