# tqa: n = 200 questions, seeds = [1, 2, 3], model = llama3.2:3b

## Main / ablation table (mean ± SD across seeds)

| System | accuracy | faithfulness | hallucination_rate | citation_coverage | gold_hit_at_k | diversity | jaccard_vs_dense |
|---|---|---|---|---|---|---|---|
| Vanilla RAG | 0.535 ± 0.039 | 0.542 ± 0.014 | 0.460 ± 0.019 | - | 0.905 ± 0.000 | 0.411 ± 0.000 | 1.000 ± 0.000 |
| EduRAG-Assist (full) | 0.528 ± 0.033 | 0.678 ± 0.008 | 0.298 ± 0.011 | 0.706 ± 0.011 | 0.700 ± 0.000 | 0.638 ± 0.000 | 0.169 ± 0.000 |

## Claim counts (denominators for the rate metrics)

| System | mean claims / answer (post) | mean claims (pre) | zero-claim answers (%) | all-claims-removed warnings (%) |
|---|---|---|---|---|
| Vanilla RAG | 1.94 | 1.94 | 0.0 | 0.0 |
| EduRAG-Assist (full) | 1.36 | 1.84 | 0.0 | 4.7 |

## Paired tests (per-question means over seeds; Wilcoxon signed-rank, bootstrap 95% CI, Holm-corrected)

| Comparison (B − A) | Metric | n | Mean diff | 95% CI | d_z | p | p (Holm) |
|---|---|---|---|---|---|---|---|
| EduRAG-Assist (full) − Vanilla RAG | accuracy | 200 | -0.007 | [-0.050, +0.037] | -0.02 | 0.834 | 0.834 |
| EduRAG-Assist (full) − Vanilla RAG | faithfulness | 200 | +0.136 | [+0.090, +0.182] | 0.40 | 5.04e-07 | 1.01e-06 |
| EduRAG-Assist (full) − Vanilla RAG | hallucination_rate | 200 | -0.162 | [-0.213, -0.110] | -0.42 | 6.52e-08 | 1.95e-07 |
| EduRAG-Assist (full) − Vanilla RAG | gold_hit_at_k | 200 | -0.205 | [-0.275, -0.140] | -0.42 | 3.23e-08 | 1.29e-07 |
| EduRAG-Assist (full) − Vanilla RAG | diversity | 200 | +0.227 | [+0.214, +0.241] | 2.32 | 1.5e-34 | 7.51e-34 |
| EduRAG-Assist (full) − Vanilla RAG | jaccard_vs_dense | 200 | -0.831 | [-0.843, -0.818] | -9.39 | 2.89e-37 | 1.74e-36 |
