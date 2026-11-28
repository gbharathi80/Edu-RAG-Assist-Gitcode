[README.md](https://github.com/user-attachments/files/35544292/README.md)
# EduRAG-Assist

A hallucination-aware retrieval-augmented framework for document-grounded educational question answering.

The pipeline combines:

1. dense retrieval (all-MiniLM-L6-v2);
2. MMR selection of k = 5 passages from a candidate pool of N = 20;
3. answer generation with a small language model through Ollama (llama3.2:3b by default);
4. sentence-level NLI verification of the explanation (cross-encoder/nli-deberta-v3-small, 3-sentence evidence windows, τ = 0.5);
5. entailment-based citation of the supporting passage.

The first line of each answer, which carries the direct answer, is never removed. Verification applies only to the explanation sentences after it.

## Repository layout

| Path | Contents |
|---|---|
| `config.py`, `pipeline.py`, `modules/`, `utils/` | The EduRAG-Assist pipeline |
| `app.py`, `interfaces.py` | Interactive demo |
| `experiments/` | Experiment runners: `run_protocol.py` (TQA, SciQ, SQuAD 2.0, HotpotQA, TriviaQA), `independent_eval.py` (RoBERTa-MNLI and LLM-judge re-evaluation), `baselines.py` (Self-RAG, CRAG, FLARE, Adaptive-RAG and HiRAG control-logic re-implementations), `stats.py`, `human_eval.py`, `run_all.sh`, and `EduRAG_kaggle.ipynb` (the notebook used to run everything on Kaggle T4 GPUs) |
| `analysis/` | Scripts that turn the raw records into the tables in the paper |
| `results/main/` | TQA (500 questions) and SciQ (200 questions): all configurations, seeds 1–3, independent evaluations |
| `results/sens/` | Sensitivity runs (λ, τ, k, N) on 200 TQA questions |
| `results/base/` | Re-implemented baselines on 200 SQuAD 2.0 questions |
| `results/slm/` | Four small language models on SQuAD 2.0, HotpotQA and TriviaQA (200 questions each) |
| `results/tables/` | Output of the analysis scripts (the numbers reported in the paper) |
| `docs/` | Change log of the round-2 corrections and the original design document |

All result files are stored compressed (`*.jsonl.gz`); the analysis scripts read them directly, and `gunzip` restores the plain `.jsonl` files. Each line of a `*.jsonl` file is one record for a (question, configuration, seed). It holds the raw and delivered answers, the claims with their verifier scores, citations, retrieval statistics and answer metrics.

## Setup

```bash
pip install -r requirements.txt
# install Ollama (https://ollama.com), then:
ollama pull llama3.2:3b
ollama pull qwen2.5:7b        # LLM judge for independent_eval.py
```

The TQA data is from the Allen Institute for AI (`tqa_v1_val.json`). SciQ, SQuAD 2.0, HotpotQA and TriviaQA are loaded with the Hugging Face `datasets` library.

## Reproducing the paper's tables from the released records

No GPU is needed. The scripts load the NLI model once to re-apply the claim extraction.

```bash
python analysis/tables_main.py tqa      # Tables 3, 4, 6 and evaluator agreement (TQA)
python analysis/tables_main.py sciq     # SciQ rows of Table 3
python analysis/table5_sensitivity.py   # Table 5
python analysis/table7_squad.py         # Table 7
python analysis/table11_slm.py          # Table 11
```

The outputs are saved in `results/tables/`.

`analysis/refilter.py` re-applies the final verification rule (answer line protected) to the stored verifier decisions. The TQA and SQuAD 2.0 runs were produced before that rule was added, so this keeps every dataset scored identically.

## Running the experiments again

```bash
bash experiments/run_all.sh            # resumable; about 30 GPU hours on a T4 for everything
```

Alternatively, open `experiments/EduRAG_kaggle.ipynb` on Kaggle (GPU T4, Internet on) and run all cells.

## Notes

- Accuracy (TQA, SciQ) and F1 (general QA) are computed on the direct answer line. Grounding is computed on the delivered explanation sentences.
- The baselines are re-implementations of each method's control logic on the shared backbone. Their trained components are replaced by prompted substitutes, so they are not the published systems.
- `docs/CHANGES_ROUND2.md` lists the corrections made after the second review (C1–C15).
