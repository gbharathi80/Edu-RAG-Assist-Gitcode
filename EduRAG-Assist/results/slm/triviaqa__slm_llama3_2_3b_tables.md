# triviaqa: n = 200 questions, seeds = [1, 2, 3], model = llama3.2:3b

## Main / ablation table (mean ± SD across seeds)

| System | f1_score | exact_match | rouge_l | faithfulness | hallucination_rate | citation_coverage | diversity | jaccard_vs_dense |
|---|---|---|---|---|---|---|---|---|
| Vanilla RAG | 0.105 ± 0.002 | 0.000 ± 0.000 | 0.099 ± 0.001 | 0.533 ± 0.005 | 0.464 ± 0.007 | - | 0.449 ± 0.000 | 1.000 ± 0.000 |
| EduRAG-Assist (full) | 0.235 ± 0.011 | 0.085 ± 0.005 | 0.221 ± 0.010 | 0.678 ± 0.012 | 0.302 ± 0.010 | 0.702 ± 0.013 | 0.558 ± 0.000 | 0.553 ± 0.000 |

## Claim counts (denominators for the rate metrics)

| System | mean claims / answer (post) | mean claims (pre) | zero-claim answers (%) | all-claims-removed warnings (%) |
|---|---|---|---|---|
| Vanilla RAG | 2.41 | 2.41 | 0.0 | 0.0 |
| EduRAG-Assist (full) | 1.63 | 2.44 | 0.0 | 27.3 |

## Paired tests (per-question means over seeds; Wilcoxon signed-rank, bootstrap 95% CI, Holm-corrected)

| Comparison (B − A) | Metric | n | Mean diff | 95% CI | d_z | p | p (Holm) |
|---|---|---|---|---|---|---|---|
| EduRAG-Assist (full) − Vanilla RAG | f1_score | 200 | +0.129 | [+0.101, +0.158] | 0.63 | 2.91e-19 | 1.45e-18 |
| EduRAG-Assist (full) − Vanilla RAG | exact_match | 200 | +0.085 | [+0.057, +0.115] | 0.41 | 2.69e-07 | 2.69e-07 |
| EduRAG-Assist (full) − Vanilla RAG | rouge_l | 200 | +0.122 | [+0.094, +0.149] | 0.61 | 8.06e-18 | 3.22e-17 |
| EduRAG-Assist (full) − Vanilla RAG | faithfulness | 200 | +0.145 | [+0.106, +0.184] | 0.52 | 1.72e-11 | 4.95e-11 |
| EduRAG-Assist (full) − Vanilla RAG | hallucination_rate | 200 | -0.163 | [-0.205, -0.120] | -0.54 | 1.65e-11 | 4.95e-11 |
| EduRAG-Assist (full) − Vanilla RAG | diversity | 200 | +0.109 | [+0.095, +0.123] | 1.09 | 1.29e-31 | 7.74e-31 |
| EduRAG-Assist (full) − Vanilla RAG | jaccard_vs_dense | 200 | -0.447 | [-0.478, -0.415] | -1.97 | 7.33e-32 | 5.13e-31 |
