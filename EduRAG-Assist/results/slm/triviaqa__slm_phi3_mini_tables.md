# triviaqa: n = 200 questions, seeds = [1, 2, 3], model = phi3:mini

## Main / ablation table (mean ± SD across seeds)

| System | f1_score | exact_match | rouge_l | faithfulness | hallucination_rate | citation_coverage | diversity | jaccard_vs_dense |
|---|---|---|---|---|---|---|---|---|
| Vanilla RAG | 0.119 ± 0.001 | 0.003 ± 0.003 | 0.113 ± 0.001 | 0.399 ± 0.070 | 0.609 ± 0.065 | - | 0.449 ± 0.000 | 1.000 ± 0.000 |
| EduRAG-Assist (full) | 0.260 ± 0.028 | 0.043 ± 0.006 | 0.252 ± 0.028 | 0.471 ± 0.055 | 0.524 ± 0.064 | 0.492 ± 0.067 | 0.558 ± 0.000 | 0.553 ± 0.000 |

## Claim counts (denominators for the rate metrics)

| System | mean claims / answer (post) | mean claims (pre) | zero-claim answers (%) | all-claims-removed warnings (%) |
|---|---|---|---|---|
| Vanilla RAG | 2.32 | 2.32 | 0.0 | 0.0 |
| EduRAG-Assist (full) | 1.50 | 2.24 | 0.0 | 45.2 |

## Paired tests (per-question means over seeds; Wilcoxon signed-rank, bootstrap 95% CI, Holm-corrected)

| Comparison (B − A) | Metric | n | Mean diff | 95% CI | d_z | p | p (Holm) |
|---|---|---|---|---|---|---|---|
| EduRAG-Assist (full) − Vanilla RAG | f1_score | 200 | +0.141 | [+0.116, +0.166] | 0.76 | 5.72e-23 | 2.67e-22 |
| EduRAG-Assist (full) − Vanilla RAG | exact_match | 200 | +0.040 | [+0.018, +0.065] | 0.24 | 0.000859 | 0.000859 |
| EduRAG-Assist (full) − Vanilla RAG | rouge_l | 200 | +0.139 | [+0.114, +0.165] | 0.75 | 5.34e-23 | 2.67e-22 |
| EduRAG-Assist (full) − Vanilla RAG | faithfulness | 200 | +0.072 | [+0.031, +0.111] | 0.25 | 0.000265 | 0.00053 |
| EduRAG-Assist (full) − Vanilla RAG | hallucination_rate | 200 | -0.085 | [-0.130, -0.040] | -0.26 | 0.000175 | 0.000526 |
| EduRAG-Assist (full) − Vanilla RAG | diversity | 200 | +0.109 | [+0.095, +0.123] | 1.09 | 1.29e-31 | 7.74e-31 |
| EduRAG-Assist (full) − Vanilla RAG | jaccard_vs_dense | 200 | -0.447 | [-0.478, -0.415] | -1.97 | 7.33e-32 | 5.13e-31 |
