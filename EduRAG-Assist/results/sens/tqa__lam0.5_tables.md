# tqa: n = 200 questions, seeds = [1, 2, 3], model = llama3.2:3b

## Main / ablation table (mean ± SD across seeds)

| System | accuracy | faithfulness | hallucination_rate | citation_coverage | gold_hit_at_k | diversity | jaccard_vs_dense |
|---|---|---|---|---|---|---|---|
| Vanilla RAG | 0.535 ± 0.039 | 0.542 ± 0.014 | 0.460 ± 0.019 | - | 0.905 ± 0.000 | 0.411 ± 0.000 | 1.000 ± 0.000 |
| EduRAG-Assist (full) | 0.523 ± 0.008 | 0.706 ± 0.022 | 0.265 ± 0.030 | 0.737 ± 0.029 | 0.730 ± 0.000 | 0.615 ± 0.000 | 0.260 ± 0.000 |

## Claim counts (denominators for the rate metrics)

| System | mean claims / answer (post) | mean claims (pre) | zero-claim answers (%) | all-claims-removed warnings (%) |
|---|---|---|---|---|
| Vanilla RAG | 1.94 | 1.94 | 0.0 | 0.0 |
| EduRAG-Assist (full) | 1.34 | 2.02 | 0.0 | 3.5 |

## Paired tests (per-question means over seeds; Wilcoxon signed-rank, bootstrap 95% CI, Holm-corrected)

| Comparison (B − A) | Metric | n | Mean diff | 95% CI | d_z | p | p (Holm) |
|---|---|---|---|---|---|---|---|
| EduRAG-Assist (full) − Vanilla RAG | accuracy | 200 | -0.012 | [-0.055, +0.028] | -0.04 | 0.907 | 0.907 |
| EduRAG-Assist (full) − Vanilla RAG | faithfulness | 200 | +0.165 | [+0.119, +0.210] | 0.49 | 2.94e-10 | 8.83e-10 |
| EduRAG-Assist (full) − Vanilla RAG | hallucination_rate | 200 | -0.195 | [-0.246, -0.146] | -0.53 | 2.32e-11 | 9.29e-11 |
| EduRAG-Assist (full) − Vanilla RAG | gold_hit_at_k | 200 | -0.175 | [-0.240, -0.115] | -0.39 | 3.3e-07 | 6.61e-07 |
| EduRAG-Assist (full) − Vanilla RAG | diversity | 200 | +0.205 | [+0.191, +0.218] | 2.10 | 1.5e-34 | 7.51e-34 |
| EduRAG-Assist (full) − Vanilla RAG | jaccard_vs_dense | 200 | -0.740 | [-0.759, -0.722] | -5.46 | 1.09e-35 | 6.52e-35 |
