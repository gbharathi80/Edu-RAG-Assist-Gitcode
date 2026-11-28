# triviaqa: n = 200 questions, seeds = [1, 2, 3], model = qwen2.5:3b

## Main / ablation table (mean ± SD across seeds)

| System | f1_score | exact_match | rouge_l | faithfulness | hallucination_rate | citation_coverage | diversity | jaccard_vs_dense |
|---|---|---|---|---|---|---|---|---|
| Vanilla RAG | 0.183 ± 0.007 | 0.003 ± 0.003 | 0.172 ± 0.007 | 0.506 ± 0.010 | 0.503 ± 0.004 | - | 0.449 ± 0.000 | 1.000 ± 0.000 |
| EduRAG-Assist (full) | 0.209 ± 0.004 | 0.012 ± 0.006 | 0.193 ± 0.001 | 0.516 ± 0.005 | 0.473 ± 0.015 | 0.551 ± 0.017 | 0.558 ± 0.000 | 0.553 ± 0.000 |

## Claim counts (denominators for the rate metrics)

| System | mean claims / answer (post) | mean claims (pre) | zero-claim answers (%) | all-claims-removed warnings (%) |
|---|---|---|---|---|
| Vanilla RAG | 1.73 | 1.73 | 0.0 | 0.0 |
| EduRAG-Assist (full) | 1.41 | 1.72 | 0.0 | 42.7 |

## Paired tests (per-question means over seeds; Wilcoxon signed-rank, bootstrap 95% CI, Holm-corrected)

| Comparison (B − A) | Metric | n | Mean diff | 95% CI | d_z | p | p (Holm) |
|---|---|---|---|---|---|---|---|
| EduRAG-Assist (full) − Vanilla RAG | f1_score | 200 | +0.025 | [+0.005, +0.046] | 0.17 | 0.00244 | 0.0122 |
| EduRAG-Assist (full) − Vanilla RAG | exact_match | 200 | +0.008 | [-0.003, +0.022] | 0.09 | 0.163 | 0.49 |
| EduRAG-Assist (full) − Vanilla RAG | rouge_l | 200 | +0.021 | [+0.002, +0.041] | 0.15 | 0.0047 | 0.0188 |
| EduRAG-Assist (full) − Vanilla RAG | faithfulness | 200 | +0.011 | [-0.029, +0.048] | 0.04 | 0.698 | 0.698 |
| EduRAG-Assist (full) − Vanilla RAG | hallucination_rate | 200 | -0.030 | [-0.073, +0.014] | -0.09 | 0.238 | 0.49 |
| EduRAG-Assist (full) − Vanilla RAG | diversity | 200 | +0.109 | [+0.095, +0.123] | 1.09 | 1.29e-31 | 7.74e-31 |
| EduRAG-Assist (full) − Vanilla RAG | jaccard_vs_dense | 200 | -0.447 | [-0.478, -0.415] | -1.97 | 7.33e-32 | 5.13e-31 |
