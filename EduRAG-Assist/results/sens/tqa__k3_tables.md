# tqa: n = 200 questions, seeds = [1, 2, 3], model = llama3.2:3b

## Main / ablation table (mean ± SD across seeds)

| System | accuracy | faithfulness | hallucination_rate | citation_coverage | gold_hit_at_k | diversity | jaccard_vs_dense |
|---|---|---|---|---|---|---|---|
| Vanilla RAG | 0.547 ± 0.040 | 0.548 ± 0.009 | 0.450 ± 0.007 | - | 0.820 ± 0.000 | 0.356 ± 0.000 | 1.000 ± 0.000 |
| EduRAG-Assist (full) | 0.528 ± 0.026 | 0.679 ± 0.024 | 0.296 ± 0.020 | 0.707 ± 0.018 | 0.755 ± 0.000 | 0.514 ± 0.000 | 0.510 ± 0.000 |

## Claim counts (denominators for the rate metrics)

| System | mean claims / answer (post) | mean claims (pre) | zero-claim answers (%) | all-claims-removed warnings (%) |
|---|---|---|---|---|
| Vanilla RAG | 1.97 | 1.97 | 0.0 | 0.0 |
| EduRAG-Assist (full) | 1.38 | 1.94 | 0.0 | 4.5 |

## Paired tests (per-question means over seeds; Wilcoxon signed-rank, bootstrap 95% CI, Holm-corrected)

| Comparison (B − A) | Metric | n | Mean diff | 95% CI | d_z | p | p (Holm) |
|---|---|---|---|---|---|---|---|
| EduRAG-Assist (full) − Vanilla RAG | accuracy | 200 | -0.018 | [-0.052, +0.015] | -0.08 | 0.323 | 0.323 |
| EduRAG-Assist (full) − Vanilla RAG | faithfulness | 200 | +0.131 | [+0.086, +0.174] | 0.42 | 1.23e-09 | 4.9e-09 |
| EduRAG-Assist (full) − Vanilla RAG | hallucination_rate | 200 | -0.154 | [-0.201, -0.106] | -0.45 | 4.18e-09 | 1.25e-08 |
| EduRAG-Assist (full) − Vanilla RAG | gold_hit_at_k | 200 | -0.065 | [-0.115, -0.015] | -0.18 | 0.0124 | 0.0247 |
| EduRAG-Assist (full) − Vanilla RAG | diversity | 200 | +0.158 | [+0.141, +0.177] | 1.22 | 1.2e-29 | 5.98e-29 |
| EduRAG-Assist (full) − Vanilla RAG | jaccard_vs_dense | 200 | -0.489 | [-0.522, -0.456] | -2.05 | 5.19e-33 | 3.11e-32 |
