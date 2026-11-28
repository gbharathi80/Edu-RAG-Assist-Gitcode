# triviaqa: n = 200 questions, seeds = [1, 2], model = deepseek-r1:1.5b

## Main / ablation table (mean ± SD across seeds)

| System | f1_score | exact_match | rouge_l | faithfulness | hallucination_rate | citation_coverage | diversity | jaccard_vs_dense |
|---|---|---|---|---|---|---|---|---|
| Vanilla RAG | 0.148 ± 0.008 | 0.005 ± 0.007 | 0.137 ± 0.002 | 0.496 ± 0.081 | 0.505 ± 0.081 | - | 0.454 ± 0.007 | 1.000 ± 0.000 |
| EduRAG-Assist (full) | 0.155 ± 0.000 | 0.003 ± 0.004 | 0.142 ± 0.004 | 0.514 ± 0.056 | 0.478 ± 0.072 | 0.522 ± 0.063 | 0.562 ± 0.006 | 0.558 ± 0.007 |

## Claim counts (denominators for the rate metrics)

| System | mean claims / answer (post) | mean claims (pre) | zero-claim answers (%) | all-claims-removed warnings (%) |
|---|---|---|---|---|
| Vanilla RAG | 2.24 | 2.24 | 6.0 | 0.0 |
| EduRAG-Assist (full) | 1.54 | 2.10 | 4.9 | 41.9 |

## Paired tests (per-question means over seeds; Wilcoxon signed-rank, bootstrap 95% CI, Holm-corrected)

| Comparison (B − A) | Metric | n | Mean diff | 95% CI | d_z | p | p (Holm) |
|---|---|---|---|---|---|---|---|
| EduRAG-Assist (full) − Vanilla RAG | f1_score | 200 | +0.016 | [-0.004, +0.037] | 0.11 | 0.083 | 0.389 |
| EduRAG-Assist (full) − Vanilla RAG | exact_match | 200 | +0.000 | [-0.010, +0.013] | 0.00 | 1 | 1 |
| EduRAG-Assist (full) − Vanilla RAG | rouge_l | 200 | +0.015 | [-0.005, +0.035] | 0.10 | 0.116 | 0.389 |
| EduRAG-Assist (full) − Vanilla RAG | faithfulness | 190 | +0.045 | [-0.009, +0.098] | 0.12 | 0.0778 | 0.389 |
| EduRAG-Assist (full) − Vanilla RAG | hallucination_rate | 190 | -0.050 | [-0.110, +0.011] | -0.11 | 0.106 | 0.389 |
| EduRAG-Assist (full) − Vanilla RAG | diversity | 200 | +0.109 | [+0.095, +0.123] | 1.09 | 1.29e-31 | 7.74e-31 |
| EduRAG-Assist (full) − Vanilla RAG | jaccard_vs_dense | 200 | -0.447 | [-0.478, -0.415] | -1.97 | 7.33e-32 | 5.13e-31 |
