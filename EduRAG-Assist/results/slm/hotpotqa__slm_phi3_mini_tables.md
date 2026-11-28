# hotpotqa: n = 200 questions, seeds = [1, 2, 3], model = phi3:mini

## Main / ablation table (mean ± SD across seeds)

| System | f1_score | exact_match | rouge_l | faithfulness | hallucination_rate | citation_coverage | gold_hit_at_k | diversity | jaccard_vs_dense |
|---|---|---|---|---|---|---|---|---|---|
| Vanilla RAG | 0.108 ± 0.009 | 0.003 ± 0.003 | 0.107 ± 0.009 | 0.310 ± 0.041 | 0.695 ± 0.039 | - | 0.950 ± 0.000 | 0.609 ± 0.000 | 1.000 ± 0.000 |
| EduRAG-Assist (full) | 0.172 ± 0.025 | 0.027 ± 0.010 | 0.172 ± 0.026 | 0.353 ± 0.063 | 0.648 ± 0.072 | 0.359 ± 0.072 | 0.950 ± 0.000 | 0.696 ± 0.000 | 0.583 ± 0.000 |

## Claim counts (denominators for the rate metrics)

| System | mean claims / answer (post) | mean claims (pre) | zero-claim answers (%) | all-claims-removed warnings (%) |
|---|---|---|---|---|
| Vanilla RAG | 2.23 | 2.23 | 0.0 | 0.0 |
| EduRAG-Assist (full) | 1.40 | 2.18 | 0.0 | 56.3 |

## Paired tests (per-question means over seeds; Wilcoxon signed-rank, bootstrap 95% CI, Holm-corrected)

| Comparison (B − A) | Metric | n | Mean diff | 95% CI | d_z | p | p (Holm) |
|---|---|---|---|---|---|---|---|
| EduRAG-Assist (full) − Vanilla RAG | f1_score | 200 | +0.064 | [+0.039, +0.091] | 0.35 | 5.53e-05 | 0.000277 |
| EduRAG-Assist (full) − Vanilla RAG | exact_match | 200 | +0.023 | [+0.007, +0.043] | 0.18 | 0.0126 | 0.0502 |
| EduRAG-Assist (full) − Vanilla RAG | rouge_l | 200 | +0.065 | [+0.040, +0.092] | 0.35 | 3.49e-05 | 0.000209 |
| EduRAG-Assist (full) − Vanilla RAG | faithfulness | 200 | +0.043 | [+0.003, +0.084] | 0.15 | 0.0545 | 0.109 |
| EduRAG-Assist (full) − Vanilla RAG | hallucination_rate | 200 | -0.048 | [-0.091, -0.006] | -0.16 | 0.018 | 0.0539 |
| EduRAG-Assist (full) − Vanilla RAG | gold_hit_at_k | 200 | +0.000 | [-0.020, +0.020] | 0.00 | 1 | 1 |
| EduRAG-Assist (full) − Vanilla RAG | diversity | 200 | +0.087 | [+0.075, +0.098] | 1.06 | 1.07e-30 | 7.51e-30 |
| EduRAG-Assist (full) − Vanilla RAG | jaccard_vs_dense | 200 | -0.417 | [-0.446, -0.387] | -1.96 | 5.19e-32 | 4.15e-31 |
