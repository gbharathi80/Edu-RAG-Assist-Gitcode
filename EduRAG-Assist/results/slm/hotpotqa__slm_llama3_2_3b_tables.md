# hotpotqa: n = 200 questions, seeds = [1, 2, 3], model = llama3.2:3b

## Main / ablation table (mean ± SD across seeds)

| System | f1_score | exact_match | rouge_l | faithfulness | hallucination_rate | citation_coverage | gold_hit_at_k | diversity | jaccard_vs_dense |
|---|---|---|---|---|---|---|---|---|---|
| Vanilla RAG | 0.086 ± 0.003 | 0.000 ± 0.000 | 0.085 ± 0.003 | 0.435 ± 0.016 | 0.562 ± 0.022 | - | 0.950 ± 0.000 | 0.609 ± 0.000 | 1.000 ± 0.000 |
| EduRAG-Assist (full) | 0.145 ± 0.008 | 0.035 ± 0.009 | 0.145 ± 0.008 | 0.534 ± 0.010 | 0.457 ± 0.008 | 0.542 ± 0.009 | 0.950 ± 0.000 | 0.696 ± 0.000 | 0.583 ± 0.000 |

## Claim counts (denominators for the rate metrics)

| System | mean claims / answer (post) | mean claims (pre) | zero-claim answers (%) | all-claims-removed warnings (%) |
|---|---|---|---|---|
| Vanilla RAG | 2.40 | 2.40 | 0.0 | 0.0 |
| EduRAG-Assist (full) | 1.57 | 2.45 | 0.0 | 37.0 |

## Paired tests (per-question means over seeds; Wilcoxon signed-rank, bootstrap 95% CI, Holm-corrected)

| Comparison (B − A) | Metric | n | Mean diff | 95% CI | d_z | p | p (Holm) |
|---|---|---|---|---|---|---|---|
| EduRAG-Assist (full) − Vanilla RAG | f1_score | 200 | +0.059 | [+0.038, +0.081] | 0.37 | 1.93e-05 | 9.65e-05 |
| EduRAG-Assist (full) − Vanilla RAG | exact_match | 200 | +0.035 | [+0.020, +0.053] | 0.28 | 0.000246 | 0.000492 |
| EduRAG-Assist (full) − Vanilla RAG | rouge_l | 200 | +0.059 | [+0.038, +0.082] | 0.37 | 1.38e-05 | 8.28e-05 |
| EduRAG-Assist (full) − Vanilla RAG | faithfulness | 200 | +0.099 | [+0.050, +0.147] | 0.28 | 9.11e-05 | 0.000273 |
| EduRAG-Assist (full) − Vanilla RAG | hallucination_rate | 200 | -0.105 | [-0.156, -0.053] | -0.28 | 5.8e-05 | 0.000232 |
| EduRAG-Assist (full) − Vanilla RAG | gold_hit_at_k | 200 | +0.000 | [-0.020, +0.020] | 0.00 | 1 | 1 |
| EduRAG-Assist (full) − Vanilla RAG | diversity | 200 | +0.087 | [+0.075, +0.098] | 1.06 | 1.07e-30 | 7.51e-30 |
| EduRAG-Assist (full) − Vanilla RAG | jaccard_vs_dense | 200 | -0.417 | [-0.446, -0.387] | -1.96 | 5.19e-32 | 4.15e-31 |
