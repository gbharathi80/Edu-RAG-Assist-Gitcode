# EduRAG-Assist: round-2 fixes and experiment scripts

## 1. Code fixes in this version

| ID | File | Fix |
|----|------|-----|
| C1 | modules/hallucination_detector.py | Entailment column read from the model's id2label. nli-deberta-v3-small is {0: contradiction, 1: entailment, 2: neutral}; the old code used column 2 (neutral). |
| C2 | pipeline.py | Faithfulness / hallucination are scored on the delivered (filtered, citation-stripped) answer; raw-answer scores kept as `pre`. |
| C3 | modules/llm_generator.py, config.py | Ollama `seed` is now passed; a failed Ollama call raises instead of silently returning an extractive fallback. |
| C4 | config.py, pipeline.py | MMR selects k=5 from a dense candidate pool of N=20 (`mmr_candidate_pool`). |
| C5 | modules/hallucination_detector.py | Zero-claim answers no longer reuse the previous question's metrics; short answers are verified as one "question + answer" claim (`short_answer_policy`). Claims are split on line breaks too. |
| C6 | pipeline.py | Citation metrics exist only for configurations that cite. |
| C7 | pipeline.py, modules/citation_generator.py | One citation procedure: the NLI-argmax evidence document of each supported claim in the delivered answer. The cosine >= 0.6 path is off. |
| C8 | utils/metrics.py | Citation markers / warning prefix stripped before scoring; official SQuAD normalisation; multiset token F1; max over gold aliases. |
| C10 | config.py | Generator pinned to llama3.2:3b. |
| -  | modules/hallucination_detector.py | No silent fallback from NLI to cosine similarity. |
| C12 | modules/hallucination_detector.py | Claim normalisation: meta-language removed ("according to the context", "as stated in Source 2", option letters, quote marks); quoted text verified as its own claim; letter-only MC answers verified as "<stem> <option text>", true/false as the statement or its negation; filtering keeps line breaks. |
| C13 | experiments/run_protocol.py | Prompts ask for a plain factual explanation without source or option references; when line 1 names one option text, the text wins over a conflicting letter. |
| C14 | modules/hallucination_detector.py | Long passages are checked in overlapping 3-sentence windows (maximum entailment over windows), so evidence beyond the NLI model's 512-token input is no longer missed. |
| C15 | modules/hallucination_detector.py, config.py | The first line of the answer (the direct answer or chosen option) is never removed by verification (`protect_answer_line`); only the explanation sentences after it are filtered. A low-confidence warning is added when no claim is supported. |

## 2. Experiments
`experiments/run_all.sh` runs everything in order (resumable). Rough cost on an RTX 3050 8 GB:
configurations sharing the same context share one cached generation, so the 8-configuration
run needs 2 generations per question per seed. TQA n=500 x 3 seeds is about 3,000 generations,
roughly 3-5 hours with llama3.2:3b.

| Script | Produces |
|--------|----------|
| run_protocol.py | one JSONL record per (question, configuration, seed): answers, accuracy / F1 / EM / ROUGE-L, pre/post claims and scores, claim counts, citations, retrieval hit@k, diversity, overlap with dense top-k |
| independent_eval.py | claim-level re-judging by roberta-large-mnli and an LLM judge (qwen2.5:7b); faithfulness and citation correctness |
| stats.py | revised tables: mean ± SD over seeds, claim-count table, paired Wilcoxon + bootstrap CI + d_z, Holm correction |
| human_eval.py | blinded 2-arm answer sheet (50 questions) and 300-claim labelling sheet; Krippendorff alpha, Wilcoxon, verifier accuracy / P / R / F1 / AUROC / kappa |

Check before running:
* TQA field names in qa_data.load_tqa against your copy of the release.
* Which path produced the original TQA run (app.py chunks uploads at 800 chars / 150 overlap).
* The five contemporary baselines are not in the repo: run them on the SAME items, k, model and
  seeds, and push their code with the rest.
