# hotpotqa: n = 200 questions, seeds = [1, 2, 3], model = deepseek-r1:1.5b

## Main / ablation table (mean ± SD across seeds)

| System | f1_score | exact_match | rouge_l | faithfulness | hallucination_rate | citation_coverage | gold_hit_at_k | diversity | jaccard_vs_dense |
|---|---|---|---|---|---|---|---|---|---|
| Vanilla RAG | 0.073 ± 0.003 | 0.000 ± 0.000 | 0.072 ± 0.004 | 0.287 ± 0.021 | 0.719 ± 0.019 | - | 0.950 ± 0.000 | 0.609 ± 0.000 | 1.000 ± 0.000 |
| EduRAG-Assist (full) | 0.082 ± 0.005 | 0.002 ± 0.003 | 0.081 ± 0.006 | 0.287 ± 0.020 | 0.713 ± 0.019 | 0.281 ± 0.019 | 0.950 ± 0.000 | 0.696 ± 0.000 | 0.583 ± 0.000 |

## Claim counts (denominators for the rate metrics)

| System | mean claims / answer (post) | mean claims (pre) | zero-claim answers (%) | all-claims-removed warnings (%) |
|---|---|---|---|---|
| Vanilla RAG | 2.92 | 2.92 | 4.0 | 0.0 |
| EduRAG-Assist (full) | 1.58 | 2.79 | 3.0 | 62.2 |

## Paired tests (per-question means over seeds; Wilcoxon signed-rank, bootstrap 95% CI, Holm-corrected)

| Comparison (B − A) | Metric | n | Mean diff | 95% CI | d_z | p | p (Holm) |
|---|---|---|---|---|---|---|---|
| EduRAG-Assist (full) − Vanilla RAG | f1_score | 200 | +0.009 | [-0.002, +0.021] | 0.11 | 0.0475 | 0.285 |
| EduRAG-Assist (full) − Vanilla RAG | exact_match | 200 | +0.002 | [+0.000, +0.005] | 0.07 | 0.317 | 1 |
| EduRAG-Assist (full) − Vanilla RAG | rouge_l | 200 | +0.009 | [-0.002, +0.021] | 0.11 | 0.0505 | 0.285 |
| EduRAG-Assist (full) − Vanilla RAG | faithfulness | 200 | +0.001 | [-0.038, +0.039] | 0.00 | 0.414 | 1 |
| EduRAG-Assist (full) − Vanilla RAG | hallucination_rate | 200 | -0.007 | [-0.048, +0.036] | -0.02 | 0.293 | 1 |
| EduRAG-Assist (full) − Vanilla RAG | gold_hit_at_k | 200 | +0.000 | [-0.020, +0.020] | 0.00 | 1 | 1 |
| EduRAG-Assist (full) − Vanilla RAG | diversity | 200 | +0.087 | [+0.075, +0.098] | 1.06 | 1.07e-30 | 7.51e-30 |
| EduRAG-Assist (full) − Vanilla RAG | jaccard_vs_dense | 200 | -0.417 | [-0.446, -0.387] | -1.96 | 5.19e-32 | 4.15e-31 |
