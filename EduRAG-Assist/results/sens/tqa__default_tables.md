# tqa: n = 200 questions, seeds = [1, 2, 3], model = llama3.2:3b

## Main / ablation table (mean ± SD across seeds)

| System | accuracy | faithfulness | hallucination_rate | citation_coverage | gold_hit_at_k | diversity | jaccard_vs_dense |
|---|---|---|---|---|---|---|---|
| Vanilla RAG | 0.535 ± 0.039 | 0.543 ± 0.016 | 0.460 ± 0.020 | - | 0.905 ± 0.000 | 0.411 ± 0.000 | 1.000 ± 0.000 |
| EduRAG-Assist (full) | 0.542 ± 0.006 | 0.701 ± 0.019 | 0.269 ± 0.014 | 0.735 ± 0.014 | 0.835 ± 0.000 | 0.521 ± 0.000 | 0.548 ± 0.000 |

## Claim counts (denominators for the rate metrics)

| System | mean claims / answer (post) | mean claims (pre) | zero-claim answers (%) | all-claims-removed warnings (%) |
|---|---|---|---|---|
| Vanilla RAG | 1.94 | 1.94 | 0.0 | 0.0 |
| EduRAG-Assist (full) | 1.41 | 1.85 | 0.0 | 3.2 |

## Paired tests (per-question means over seeds; Wilcoxon signed-rank, bootstrap 95% CI, Holm-corrected)

| Comparison (B − A) | Metric | n | Mean diff | 95% CI | d_z | p | p (Holm) |
|---|---|---|---|---|---|---|---|
| EduRAG-Assist (full) − Vanilla RAG | accuracy | 200 | +0.007 | [-0.030, +0.042] | 0.03 | 0.682 | 0.682 |
| EduRAG-Assist (full) − Vanilla RAG | faithfulness | 200 | +0.159 | [+0.117, +0.202] | 0.51 | 1.21e-10 | 3.62e-10 |
| EduRAG-Assist (full) − Vanilla RAG | hallucination_rate | 200 | -0.191 | [-0.239, -0.144] | -0.55 | 1.15e-11 | 4.59e-11 |
| EduRAG-Assist (full) − Vanilla RAG | gold_hit_at_k | 200 | -0.070 | [-0.120, -0.020] | -0.20 | 0.00604 | 0.0121 |
| EduRAG-Assist (full) − Vanilla RAG | diversity | 200 | +0.111 | [+0.099, +0.123] | 1.27 | 2.57e-32 | 1.28e-31 |
| EduRAG-Assist (full) − Vanilla RAG | jaccard_vs_dense | 200 | -0.452 | [-0.479, -0.425] | -2.31 | 2.69e-33 | 1.61e-32 |
