# tqa: n = 200 questions, seeds = [1, 2, 3], model = llama3.2:3b

## Main / ablation table (mean ± SD across seeds)

| System | accuracy | faithfulness | hallucination_rate | citation_coverage | gold_hit_at_k | diversity | jaccard_vs_dense |
|---|---|---|---|---|---|---|---|
| Vanilla RAG | 0.540 ± 0.000 | 0.611 ± 0.020 | 0.382 ± 0.015 | - | 0.965 ± 0.000 | 0.475 ± 0.000 | 1.000 ± 0.000 |
| EduRAG-Assist (full) | 0.525 ± 0.023 | 0.732 ± 0.012 | 0.239 ± 0.013 | 0.769 ± 0.012 | 0.925 ± 0.000 | 0.541 ± 0.000 | 0.597 ± 0.000 |

## Claim counts (denominators for the rate metrics)

| System | mean claims / answer (post) | mean claims (pre) | zero-claim answers (%) | all-claims-removed warnings (%) |
|---|---|---|---|---|
| Vanilla RAG | 2.02 | 2.02 | 0.0 | 0.0 |
| EduRAG-Assist (full) | 1.49 | 1.89 | 0.0 | 6.8 |

## Paired tests (per-question means over seeds; Wilcoxon signed-rank, bootstrap 95% CI, Holm-corrected)

| Comparison (B − A) | Metric | n | Mean diff | 95% CI | d_z | p | p (Holm) |
|---|---|---|---|---|---|---|---|
| EduRAG-Assist (full) − Vanilla RAG | accuracy | 200 | -0.015 | [-0.055, +0.025] | -0.05 | 0.326 | 0.326 |
| EduRAG-Assist (full) − Vanilla RAG | faithfulness | 200 | +0.121 | [+0.083, +0.159] | 0.44 | 3.62e-10 | 1.25e-09 |
| EduRAG-Assist (full) − Vanilla RAG | hallucination_rate | 200 | -0.143 | [-0.187, -0.101] | -0.46 | 3.13e-10 | 1.25e-09 |
| EduRAG-Assist (full) − Vanilla RAG | gold_hit_at_k | 200 | -0.040 | [-0.070, -0.015] | -0.20 | 0.00468 | 0.00936 |
| EduRAG-Assist (full) − Vanilla RAG | diversity | 200 | +0.066 | [+0.060, +0.073] | 1.43 | 3.01e-34 | 1.51e-33 |
| EduRAG-Assist (full) − Vanilla RAG | jaccard_vs_dense | 200 | -0.403 | [-0.422, -0.384] | -2.98 | 6.16e-35 | 3.7e-34 |
