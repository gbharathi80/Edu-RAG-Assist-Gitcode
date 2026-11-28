# squad2: n = 200 questions, seeds = [1, 2, 3], model = llama3.2:3b

## Main / ablation table (mean ± SD across seeds)

| System | f1_score | exact_match | rouge_l | faithfulness | hallucination_rate | citation_coverage | gold_hit_at_k | diversity | jaccard_vs_dense |
|---|---|---|---|---|---|---|---|---|---|
| Vanilla RAG | 0.117 ± 0.003 | 0.000 ± 0.000 | 0.116 ± 0.002 | 0.579 ± 0.005 | 0.418 ± 0.009 | - | 0.865 ± 0.000 | 0.535 ± 0.000 | 1.000 ± 0.000 |
| EduRAG-Assist (full) | 0.189 ± 0.017 | 0.040 ± 0.018 | 0.186 ± 0.017 | 0.785 ± 0.026 | 0.183 ± 0.026 | 0.820 ± 0.024 | 0.875 ± 0.000 | 0.651 ± 0.000 | 0.541 ± 0.000 |

## Claim counts (denominators for the rate metrics)

| System | mean claims / answer (post) | mean claims (pre) | zero-claim answers (%) | all-claims-removed warnings (%) |
|---|---|---|---|---|
| Vanilla RAG | 2.59 | 2.59 | 0.0 | 0.0 |
| EduRAG-Assist (full) | 1.83 | 2.62 | 0.0 | 12.5 |

## Paired tests (per-question means over seeds; Wilcoxon signed-rank, bootstrap 95% CI, Holm-corrected)

| Comparison (B − A) | Metric | n | Mean diff | 95% CI | d_z | p | p (Holm) |
|---|---|---|---|---|---|---|---|
| EduRAG-Assist (full) − Vanilla RAG | f1_score | 200 | +0.072 | [+0.051, +0.096] | 0.44 | 6.57e-11 | 2.63e-10 |
| EduRAG-Assist (full) − Vanilla RAG | exact_match | 200 | +0.040 | [+0.022, +0.062] | 0.26 | 0.00029 | 0.000579 |
| EduRAG-Assist (full) − Vanilla RAG | rouge_l | 200 | +0.071 | [+0.049, +0.095] | 0.43 | 3.06e-10 | 9.18e-10 |
| EduRAG-Assist (full) − Vanilla RAG | faithfulness | 200 | +0.206 | [+0.171, +0.241] | 0.81 | 2.96e-21 | 1.78e-20 |
| EduRAG-Assist (full) − Vanilla RAG | hallucination_rate | 200 | -0.236 | [-0.274, -0.197] | -0.83 | 1.29e-19 | 6.46e-19 |
| EduRAG-Assist (full) − Vanilla RAG | gold_hit_at_k | 200 | +0.010 | [-0.020, +0.040] | 0.04 | 0.527 | 0.527 |
| EduRAG-Assist (full) − Vanilla RAG | diversity | 200 | +0.116 | [+0.103, +0.130] | 1.20 | 1.37e-31 | 9.61e-31 |
| EduRAG-Assist (full) − Vanilla RAG | jaccard_vs_dense | 200 | -0.459 | [-0.490, -0.428] | -2.07 | 4.82e-32 | 3.85e-31 |
