# tqa: n = 200 questions, seeds = [1, 2, 3], model = llama3.2:3b

## Main / ablation table (mean ± SD across seeds)

| System | accuracy | faithfulness | hallucination_rate | citation_coverage | gold_hit_at_k | diversity | jaccard_vs_dense |
|---|---|---|---|---|---|---|---|
| Vanilla RAG | 0.535 ± 0.039 | 0.542 ± 0.014 | 0.460 ± 0.019 | - | 0.905 ± 0.000 | 0.411 ± 0.000 | 1.000 ± 0.000 |
| EduRAG-Assist (full) | 0.548 ± 0.012 | 0.694 ± 0.008 | 0.279 ± 0.009 | 0.725 ± 0.009 | 0.835 ± 0.000 | 0.536 ± 0.000 | 0.532 ± 0.000 |

## Claim counts (denominators for the rate metrics)

| System | mean claims / answer (post) | mean claims (pre) | zero-claim answers (%) | all-claims-removed warnings (%) |
|---|---|---|---|---|
| Vanilla RAG | 1.94 | 1.94 | 0.0 | 0.0 |
| EduRAG-Assist (full) | 1.43 | 1.89 | 0.0 | 4.0 |

## Paired tests (per-question means over seeds; Wilcoxon signed-rank, bootstrap 95% CI, Holm-corrected)

| Comparison (B − A) | Metric | n | Mean diff | 95% CI | d_z | p | p (Holm) |
|---|---|---|---|---|---|---|---|
| EduRAG-Assist (full) − Vanilla RAG | accuracy | 200 | +0.013 | [-0.023, +0.048] | 0.05 | 0.45 | 0.45 |
| EduRAG-Assist (full) − Vanilla RAG | faithfulness | 200 | +0.153 | [+0.110, +0.197] | 0.48 | 1.34e-09 | 4.02e-09 |
| EduRAG-Assist (full) − Vanilla RAG | hallucination_rate | 200 | -0.181 | [-0.231, -0.134] | -0.51 | 2.34e-10 | 9.34e-10 |
| EduRAG-Assist (full) − Vanilla RAG | gold_hit_at_k | 200 | -0.070 | [-0.120, -0.025] | -0.21 | 0.00427 | 0.00853 |
| EduRAG-Assist (full) − Vanilla RAG | diversity | 200 | +0.125 | [+0.112, +0.140] | 1.24 | 1.73e-32 | 8.63e-32 |
| EduRAG-Assist (full) − Vanilla RAG | jaccard_vs_dense | 200 | -0.468 | [-0.496, -0.440] | -2.33 | 2.56e-33 | 1.53e-32 |
