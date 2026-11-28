# squad2: n = 200 questions, seeds = [1, 2, 3], model = qwen2.5:3b

## Main / ablation table (mean ± SD across seeds)

| System | f1_score | exact_match | rouge_l | faithfulness | hallucination_rate | citation_coverage | gold_hit_at_k | diversity | jaccard_vs_dense |
|---|---|---|---|---|---|---|---|---|---|
| Vanilla RAG | 0.221 ± 0.007 | 0.003 ± 0.003 | 0.217 ± 0.006 | 0.502 ± 0.018 | 0.493 ± 0.014 | - | 0.865 ± 0.000 | 0.535 ± 0.000 | 1.000 ± 0.000 |
| EduRAG-Assist (full) | 0.245 ± 0.013 | 0.012 ± 0.006 | 0.242 ± 0.014 | 0.527 ± 0.009 | 0.456 ± 0.015 | 0.539 ± 0.011 | 0.875 ± 0.000 | 0.651 ± 0.000 | 0.541 ± 0.000 |

## Claim counts (denominators for the rate metrics)

| System | mean claims / answer (post) | mean claims (pre) | zero-claim answers (%) | all-claims-removed warnings (%) |
|---|---|---|---|---|
| Vanilla RAG | 2.90 | 2.90 | 0.0 | 0.0 |
| EduRAG-Assist (full) | 1.36 | 3.85 | 0.0 | 37.7 |

## Paired tests (per-question means over seeds; Wilcoxon signed-rank, bootstrap 95% CI, Holm-corrected)

| Comparison (B − A) | Metric | n | Mean diff | 95% CI | d_z | p | p (Holm) |
|---|---|---|---|---|---|---|---|
| EduRAG-Assist (full) − Vanilla RAG | f1_score | 200 | +0.024 | [+0.001, +0.048] | 0.14 | 0.0293 | 0.146 |
| EduRAG-Assist (full) − Vanilla RAG | exact_match | 200 | +0.008 | [-0.003, +0.022] | 0.09 | 0.163 | 0.654 |
| EduRAG-Assist (full) − Vanilla RAG | rouge_l | 200 | +0.025 | [+0.002, +0.049] | 0.14 | 0.018 | 0.108 |
| EduRAG-Assist (full) − Vanilla RAG | faithfulness | 200 | +0.025 | [-0.022, +0.072] | 0.07 | 0.319 | 0.654 |
| EduRAG-Assist (full) − Vanilla RAG | hallucination_rate | 200 | -0.037 | [-0.088, +0.013] | -0.10 | 0.178 | 0.654 |
| EduRAG-Assist (full) − Vanilla RAG | gold_hit_at_k | 200 | +0.010 | [-0.020, +0.040] | 0.04 | 0.527 | 0.654 |
| EduRAG-Assist (full) − Vanilla RAG | diversity | 200 | +0.116 | [+0.103, +0.130] | 1.20 | 1.37e-31 | 9.61e-31 |
| EduRAG-Assist (full) − Vanilla RAG | jaccard_vs_dense | 200 | -0.459 | [-0.490, -0.428] | -2.07 | 4.82e-32 | 3.85e-31 |
