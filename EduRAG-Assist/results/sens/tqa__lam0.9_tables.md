# tqa: n = 200 questions, seeds = [1, 2, 3], model = llama3.2:3b

## Main / ablation table (mean ± SD across seeds)

| System | accuracy | faithfulness | hallucination_rate | citation_coverage | gold_hit_at_k | diversity | jaccard_vs_dense |
|---|---|---|---|---|---|---|---|
| Vanilla RAG | 0.535 ± 0.039 | 0.542 ± 0.014 | 0.460 ± 0.019 | - | 0.905 ± 0.000 | 0.411 ± 0.000 | 1.000 ± 0.000 |
| EduRAG-Assist (full) | 0.533 ± 0.008 | 0.717 ± 0.006 | 0.247 ± 0.004 | 0.754 ± 0.005 | 0.920 ± 0.000 | 0.435 ± 0.000 | 0.859 ± 0.000 |

## Claim counts (denominators for the rate metrics)

| System | mean claims / answer (post) | mean claims (pre) | zero-claim answers (%) | all-claims-removed warnings (%) |
|---|---|---|---|---|
| Vanilla RAG | 1.94 | 1.94 | 0.0 | 0.0 |
| EduRAG-Assist (full) | 1.42 | 1.85 | 0.0 | 4.3 |

## Paired tests (per-question means over seeds; Wilcoxon signed-rank, bootstrap 95% CI, Holm-corrected)

| Comparison (B − A) | Metric | n | Mean diff | 95% CI | d_z | p | p (Holm) |
|---|---|---|---|---|---|---|---|
| EduRAG-Assist (full) − Vanilla RAG | accuracy | 200 | -0.002 | [-0.030, +0.025] | -0.01 | 0.887 | 0.887 |
| EduRAG-Assist (full) − Vanilla RAG | faithfulness | 200 | +0.175 | [+0.139, +0.214] | 0.66 | 5.01e-17 | 2e-16 |
| EduRAG-Assist (full) − Vanilla RAG | hallucination_rate | 200 | -0.213 | [-0.255, -0.173] | -0.73 | 1.89e-17 | 9.72e-17 |
| EduRAG-Assist (full) − Vanilla RAG | gold_hit_at_k | 200 | +0.015 | [-0.015, +0.045] | 0.07 | 0.317 | 0.635 |
| EduRAG-Assist (full) − Vanilla RAG | diversity | 200 | +0.025 | [+0.019, +0.031] | 0.59 | 9.43e-15 | 2.83e-14 |
| EduRAG-Assist (full) − Vanilla RAG | jaccard_vs_dense | 200 | -0.141 | [-0.166, -0.116] | -0.78 | 1.62e-17 | 9.72e-17 |
