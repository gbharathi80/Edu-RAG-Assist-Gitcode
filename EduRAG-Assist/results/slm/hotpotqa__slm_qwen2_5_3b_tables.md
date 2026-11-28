# hotpotqa: n = 200 questions, seeds = [1, 2, 3], model = qwen2.5:3b

## Main / ablation table (mean ± SD across seeds)

| System | f1_score | exact_match | rouge_l | faithfulness | hallucination_rate | citation_coverage | gold_hit_at_k | diversity | jaccard_vs_dense |
|---|---|---|---|---|---|---|---|---|---|
| Vanilla RAG | 0.132 ± 0.002 | 0.000 ± 0.000 | 0.131 ± 0.002 | 0.341 ± 0.010 | 0.665 ± 0.014 | - | 0.950 ± 0.000 | 0.609 ± 0.000 | 1.000 ± 0.000 |
| EduRAG-Assist (full) | 0.170 ± 0.013 | 0.040 ± 0.010 | 0.169 ± 0.013 | 0.412 ± 0.016 | 0.580 ± 0.015 | 0.426 ± 0.016 | 0.950 ± 0.000 | 0.696 ± 0.000 | 0.583 ± 0.000 |

## Claim counts (denominators for the rate metrics)

| System | mean claims / answer (post) | mean claims (pre) | zero-claim answers (%) | all-claims-removed warnings (%) |
|---|---|---|---|---|
| Vanilla RAG | 1.91 | 1.91 | 0.0 | 0.0 |
| EduRAG-Assist (full) | 1.41 | 1.96 | 0.0 | 49.0 |

## Paired tests (per-question means over seeds; Wilcoxon signed-rank, bootstrap 95% CI, Holm-corrected)

| Comparison (B − A) | Metric | n | Mean diff | 95% CI | d_z | p | p (Holm) |
|---|---|---|---|---|---|---|---|
| EduRAG-Assist (full) − Vanilla RAG | f1_score | 200 | +0.038 | [+0.009, +0.067] | 0.18 | 0.165 | 0.472 |
| EduRAG-Assist (full) − Vanilla RAG | exact_match | 200 | +0.040 | [+0.018, +0.065] | 0.23 | 0.00113 | 0.00634 |
| EduRAG-Assist (full) − Vanilla RAG | rouge_l | 200 | +0.039 | [+0.011, +0.068] | 0.19 | 0.157 | 0.472 |
| EduRAG-Assist (full) − Vanilla RAG | faithfulness | 200 | +0.071 | [+0.024, +0.118] | 0.21 | 0.0119 | 0.0478 |
| EduRAG-Assist (full) − Vanilla RAG | hallucination_rate | 200 | -0.085 | [-0.136, -0.036] | -0.23 | 0.00106 | 0.00634 |
| EduRAG-Assist (full) − Vanilla RAG | gold_hit_at_k | 200 | +0.000 | [-0.020, +0.020] | 0.00 | 1 | 1 |
| EduRAG-Assist (full) − Vanilla RAG | diversity | 200 | +0.087 | [+0.075, +0.098] | 1.06 | 1.07e-30 | 7.51e-30 |
| EduRAG-Assist (full) − Vanilla RAG | jaccard_vs_dense | 200 | -0.417 | [-0.446, -0.387] | -1.96 | 5.19e-32 | 4.15e-31 |
