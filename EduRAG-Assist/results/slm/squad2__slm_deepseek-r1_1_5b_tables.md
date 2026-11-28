# squad2: n = 200 questions, seeds = [1, 2, 3], model = deepseek-r1:1.5b

## Main / ablation table (mean ± SD across seeds)

| System | f1_score | exact_match | rouge_l | faithfulness | hallucination_rate | citation_coverage | gold_hit_at_k | diversity | jaccard_vs_dense |
|---|---|---|---|---|---|---|---|---|---|
| Vanilla RAG | 0.116 ± 0.008 | 0.000 ± 0.000 | 0.112 ± 0.007 | 0.457 ± 0.008 | 0.548 ± 0.012 | - | 0.865 ± 0.000 | 0.535 ± 0.000 | 1.000 ± 0.000 |
| EduRAG-Assist (full) | 0.130 ± 0.007 | 0.003 ± 0.003 | 0.125 ± 0.006 | 0.517 ± 0.052 | 0.474 ± 0.059 | 0.526 ± 0.059 | 0.875 ± 0.000 | 0.651 ± 0.000 | 0.541 ± 0.000 |

## Claim counts (denominators for the rate metrics)

| System | mean claims / answer (post) | mean claims (pre) | zero-claim answers (%) | all-claims-removed warnings (%) |
|---|---|---|---|---|
| Vanilla RAG | 2.14 | 2.14 | 2.2 | 0.0 |
| EduRAG-Assist (full) | 1.60 | 2.26 | 2.0 | 40.3 |

## Paired tests (per-question means over seeds; Wilcoxon signed-rank, bootstrap 95% CI, Holm-corrected)

| Comparison (B − A) | Metric | n | Mean diff | 95% CI | d_z | p | p (Holm) |
|---|---|---|---|---|---|---|---|
| EduRAG-Assist (full) − Vanilla RAG | f1_score | 200 | +0.014 | [+0.002, +0.028] | 0.15 | 0.0616 | 0.185 |
| EduRAG-Assist (full) − Vanilla RAG | exact_match | 200 | +0.003 | [+0.000, +0.010] | 0.07 | 0.317 | 0.635 |
| EduRAG-Assist (full) − Vanilla RAG | rouge_l | 200 | +0.013 | [+0.001, +0.027] | 0.14 | 0.0449 | 0.18 |
| EduRAG-Assist (full) − Vanilla RAG | faithfulness | 200 | +0.056 | [+0.015, +0.098] | 0.18 | 0.0107 | 0.0535 |
| EduRAG-Assist (full) − Vanilla RAG | hallucination_rate | 200 | -0.070 | [-0.117, -0.023] | -0.20 | 0.00377 | 0.0226 |
| EduRAG-Assist (full) − Vanilla RAG | gold_hit_at_k | 200 | +0.010 | [-0.020, +0.040] | 0.04 | 0.527 | 0.635 |
| EduRAG-Assist (full) − Vanilla RAG | diversity | 200 | +0.116 | [+0.103, +0.130] | 1.20 | 1.37e-31 | 9.61e-31 |
| EduRAG-Assist (full) − Vanilla RAG | jaccard_vs_dense | 200 | -0.459 | [-0.490, -0.428] | -2.07 | 4.82e-32 | 3.85e-31 |
