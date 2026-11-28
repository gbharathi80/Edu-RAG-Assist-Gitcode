# tqa: n = 200 questions, seeds = [1, 2, 3], model = llama3.2:3b

## Main / ablation table (mean ± SD across seeds)

| System | accuracy | faithfulness | hallucination_rate | citation_coverage | gold_hit_at_k | diversity | jaccard_vs_dense |
|---|---|---|---|---|---|---|---|
| Vanilla RAG | 0.535 ± 0.039 | 0.542 ± 0.014 | 0.460 ± 0.019 | - | 0.905 ± 0.000 | 0.411 ± 0.000 | 1.000 ± 0.000 |
| EduRAG-Assist (full) | 0.540 ± 0.005 | 0.718 ± 0.034 | 0.256 ± 0.034 | 0.748 ± 0.034 | 0.870 ± 0.000 | 0.488 ± 0.000 | 0.600 ± 0.000 |

## Claim counts (denominators for the rate metrics)

| System | mean claims / answer (post) | mean claims (pre) | zero-claim answers (%) | all-claims-removed warnings (%) |
|---|---|---|---|---|
| Vanilla RAG | 1.94 | 1.94 | 0.0 | 0.0 |
| EduRAG-Assist (full) | 1.48 | 2.09 | 0.0 | 3.2 |

## Paired tests (per-question means over seeds; Wilcoxon signed-rank, bootstrap 95% CI, Holm-corrected)

| Comparison (B − A) | Metric | n | Mean diff | 95% CI | d_z | p | p (Holm) |
|---|---|---|---|---|---|---|---|
| EduRAG-Assist (full) − Vanilla RAG | accuracy | 200 | +0.005 | [-0.028, +0.037] | 0.02 | 0.656 | 0.656 |
| EduRAG-Assist (full) − Vanilla RAG | faithfulness | 200 | +0.177 | [+0.135, +0.218] | 0.57 | 1.19e-13 | 4.76e-13 |
| EduRAG-Assist (full) − Vanilla RAG | hallucination_rate | 200 | -0.205 | [-0.252, -0.158] | -0.60 | 2.1e-13 | 6.31e-13 |
| EduRAG-Assist (full) − Vanilla RAG | gold_hit_at_k | 200 | -0.035 | [-0.080, +0.005] | -0.11 | 0.108 | 0.217 |
| EduRAG-Assist (full) − Vanilla RAG | diversity | 200 | +0.077 | [+0.068, +0.087] | 1.17 | 1.36e-31 | 6.81e-31 |
| EduRAG-Assist (full) − Vanilla RAG | jaccard_vs_dense | 200 | -0.400 | [-0.426, -0.374] | -2.12 | 5.8e-33 | 3.48e-32 |
