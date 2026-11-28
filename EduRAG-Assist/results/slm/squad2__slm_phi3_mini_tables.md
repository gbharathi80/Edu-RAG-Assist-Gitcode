# squad2: n = 200 questions, seeds = [1, 2, 3], model = phi3:mini

## Main / ablation table (mean ± SD across seeds)

| System | f1_score | exact_match | rouge_l | faithfulness | hallucination_rate | citation_coverage | gold_hit_at_k | diversity | jaccard_vs_dense |
|---|---|---|---|---|---|---|---|---|---|
| Vanilla RAG | 0.137 ± 0.004 | 0.000 ± 0.000 | 0.133 ± 0.004 | 0.407 ± 0.072 | 0.593 ± 0.075 | - | 0.865 ± 0.000 | 0.535 ± 0.000 | 1.000 ± 0.000 |
| EduRAG-Assist (full) | 0.246 ± 0.022 | 0.015 ± 0.005 | 0.241 ± 0.022 | 0.470 ± 0.056 | 0.509 ± 0.053 | 0.496 ± 0.056 | 0.875 ± 0.000 | 0.651 ± 0.000 | 0.541 ± 0.000 |

## Claim counts (denominators for the rate metrics)

| System | mean claims / answer (post) | mean claims (pre) | zero-claim answers (%) | all-claims-removed warnings (%) |
|---|---|---|---|---|
| Vanilla RAG | 2.35 | 2.35 | 0.0 | 0.0 |
| EduRAG-Assist (full) | 1.56 | 2.35 | 0.0 | 45.3 |

## Paired tests (per-question means over seeds; Wilcoxon signed-rank, bootstrap 95% CI, Holm-corrected)

| Comparison (B − A) | Metric | n | Mean diff | 95% CI | d_z | p | p (Holm) |
|---|---|---|---|---|---|---|---|
| EduRAG-Assist (full) − Vanilla RAG | f1_score | 200 | +0.109 | [+0.088, +0.131] | 0.71 | 4.27e-19 | 2.56e-18 |
| EduRAG-Assist (full) − Vanilla RAG | exact_match | 200 | +0.015 | [+0.005, +0.028] | 0.18 | 0.0139 | 0.0277 |
| EduRAG-Assist (full) − Vanilla RAG | rouge_l | 200 | +0.107 | [+0.086, +0.129] | 0.70 | 1.55e-18 | 7.73e-18 |
| EduRAG-Assist (full) − Vanilla RAG | faithfulness | 200 | +0.064 | [+0.021, +0.106] | 0.21 | 0.00188 | 0.00565 |
| EduRAG-Assist (full) − Vanilla RAG | hallucination_rate | 200 | -0.084 | [-0.130, -0.038] | -0.26 | 0.000159 | 0.000636 |
| EduRAG-Assist (full) − Vanilla RAG | gold_hit_at_k | 200 | +0.010 | [-0.020, +0.040] | 0.04 | 0.527 | 0.527 |
| EduRAG-Assist (full) − Vanilla RAG | diversity | 200 | +0.116 | [+0.103, +0.130] | 1.20 | 1.37e-31 | 9.61e-31 |
| EduRAG-Assist (full) − Vanilla RAG | jaccard_vs_dense | 200 | -0.459 | [-0.490, -0.428] | -2.07 | 4.82e-32 | 3.85e-31 |
