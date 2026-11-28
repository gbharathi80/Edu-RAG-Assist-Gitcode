# sciq: n = 200 questions, seeds = [1, 2, 3], model = llama3.2:3b

## Main / ablation table (mean ± SD across seeds)

| System | accuracy | faithfulness | hallucination_rate | citation_coverage | nli2_faithfulness | judge_faithfulness | nli2_citation_correctness | judge_citation_correctness | gold_hit_at_k | diversity | jaccard_vs_dense |
|---|---|---|---|---|---|---|---|---|---|---|---|
| Vanilla RAG | 0.783 ± 0.051 | 0.702 ± 0.006 | 0.293 ± 0.009 | - | 0.832 ± 0.024 | 0.824 ± 0.011 | - | - | 0.955 ± 0.000 | 0.559 ± 0.000 | 1.000 ± 0.000 |
| EduRAG-Assist (full) | 0.785 ± 0.091 | 0.813 ± 0.014 | 0.154 ± 0.012 | 0.816 ± 0.013 | 0.876 ± 0.033 | 0.830 ± 0.034 | 0.911 ± 0.014 | 0.912 ± 0.004 | 0.930 ± 0.000 | 0.659 ± 0.000 | 0.551 ± 0.000 |
| Full - MMR | 0.783 ± 0.051 | 0.843 ± 0.025 | 0.128 ± 0.026 | 0.848 ± 0.015 | 0.887 ± 0.036 | 0.830 ± 0.016 | 0.905 ± 0.028 | 0.874 ± 0.016 | 0.955 ± 0.000 | 0.559 ± 0.000 | 1.000 ± 0.000 |
| Full - verification | 0.785 ± 0.091 | 0.671 ± 0.014 | 0.327 ± 0.006 | 0.673 ± 0.006 | 0.826 ± 0.030 | 0.815 ± 0.024 | 0.916 ± 0.015 | 0.912 ± 0.004 | 0.930 ± 0.000 | 0.659 ± 0.000 | 0.551 ± 0.000 |
| Full - citation | 0.785 ± 0.091 | 0.823 ± 0.014 | 0.144 ± 0.012 | - | 0.895 ± 0.023 | 0.842 ± 0.031 | - | - | 0.930 ± 0.000 | 0.659 ± 0.000 | 0.551 ± 0.000 |
| Vanilla + MMR | 0.785 ± 0.091 | 0.671 ± 0.014 | 0.327 ± 0.006 | - | - | - | - | - | 0.930 ± 0.000 | 0.659 ± 0.000 | 0.551 ± 0.000 |
| Vanilla + verification | 0.783 ± 0.051 | 0.847 ± 0.025 | 0.122 ± 0.026 | - | - | - | - | - | 0.955 ± 0.000 | 0.559 ± 0.000 | 1.000 ± 0.000 |
| Vanilla + citation | 0.783 ± 0.051 | 0.702 ± 0.006 | 0.293 ± 0.009 | 0.707 ± 0.009 | - | - | - | - | 0.955 ± 0.000 | 0.559 ± 0.000 | 1.000 ± 0.000 |

## Claim counts (denominators for the rate metrics)

| System | mean claims / answer (post) | mean claims (pre) | zero-claim answers (%) | all-claims-removed warnings (%) |
|---|---|---|---|---|
| Vanilla RAG | 1.80 | 1.80 | 0.0 | 0.0 |
| EduRAG-Assist (full) | 1.38 | 1.77 | 0.0 | 18.8 |
| Full - MMR | 1.41 | 1.80 | 0.0 | 16.0 |
| Full - verification | 1.77 | 1.77 | 0.0 | 0.0 |
| Full - citation | 1.37 | 1.77 | 0.0 | 18.8 |
| Vanilla + MMR | 1.77 | 1.77 | 0.0 | 0.0 |
| Vanilla + verification | 1.41 | 1.80 | 0.0 | 16.0 |
| Vanilla + citation | 1.80 | 1.80 | 0.0 | 0.0 |

## Paired tests (per-question means over seeds; Wilcoxon signed-rank, bootstrap 95% CI, Holm-corrected)

| Comparison (B − A) | Metric | n | Mean diff | 95% CI | d_z | p | p (Holm) |
|---|---|---|---|---|---|---|---|
| EduRAG-Assist (full) − Vanilla RAG | accuracy | 200 | +0.002 | [-0.037, +0.042] | 0.01 | 0.677 | 1 |
| EduRAG-Assist (full) − Vanilla RAG | faithfulness | 200 | +0.111 | [+0.078, +0.146] | 0.45 | 1.55e-09 | 7.75e-09 |
| EduRAG-Assist (full) − Vanilla RAG | hallucination_rate | 200 | -0.139 | [-0.179, -0.099] | -0.48 | 1.48e-10 | 8.85e-10 |
| EduRAG-Assist (full) − Vanilla RAG | nli2_faithfulness | 200 | +0.044 | [+0.009, +0.078] | 0.18 | 0.00769 | 0.0308 |
| EduRAG-Assist (full) − Vanilla RAG | judge_faithfulness | 200 | +0.006 | [-0.036, +0.047] | 0.02 | 0.744 | 1 |
| EduRAG-Assist (full) − Vanilla RAG | gold_hit_at_k | 200 | -0.025 | [-0.050, +0.000] | -0.13 | 0.0588 | 0.176 |
| EduRAG-Assist (full) − Vanilla RAG | diversity | 200 | +0.100 | [+0.091, +0.110] | 1.41 | 9.14e-33 | 6.4e-32 |
| EduRAG-Assist (full) − Vanilla RAG | jaccard_vs_dense | 200 | -0.449 | [-0.475, -0.423] | -2.38 | 3.24e-34 | 2.59e-33 |
| Full - MMR − EduRAG-Assist (full) | accuracy | 200 | -0.002 | [-0.042, +0.037] | -0.01 | 0.677 | 1 |
| Full - MMR − EduRAG-Assist (full) | faithfulness | 200 | +0.030 | [-0.001, +0.060] | 0.14 | 0.0205 | 0.184 |
| Full - MMR − EduRAG-Assist (full) | hallucination_rate | 200 | -0.027 | [-0.061, +0.008] | -0.11 | 0.0823 | 0.412 |
| Full - MMR − EduRAG-Assist (full) | citation_coverage | 200 | +0.032 | [-0.006, +0.069] | 0.12 | 0.0606 | 0.411 |
| Full - MMR − EduRAG-Assist (full) | nli2_faithfulness | 200 | +0.010 | [-0.024, +0.044] | 0.04 | 0.485 | 1 |
| Full - MMR − EduRAG-Assist (full) | judge_faithfulness | 200 | +0.000 | [-0.041, +0.042] | 0.00 | 0.929 | 1 |
| Full - MMR − EduRAG-Assist (full) | nli2_citation_correctness | 179 | -0.003 | [-0.034, +0.027] | -0.01 | 0.964 | 1 |
| Full - MMR − EduRAG-Assist (full) | judge_citation_correctness | 179 | -0.040 | [-0.077, -0.005] | -0.16 | 0.0473 | 0.379 |
| Full - MMR − EduRAG-Assist (full) | gold_hit_at_k | 200 | +0.025 | [+0.000, +0.050] | 0.13 | 0.0588 | 0.411 |
| Full - MMR − EduRAG-Assist (full) | diversity | 200 | -0.100 | [-0.110, -0.091] | -1.41 | 9.14e-33 | 9.14e-32 |
| Full - MMR − EduRAG-Assist (full) | jaccard_vs_dense | 200 | +0.449 | [+0.423, +0.475] | 2.38 | 3.24e-34 | 3.56e-33 |
| Full - verification − EduRAG-Assist (full) | accuracy | 200 | +0.000 | [+0.000, +0.000] | nan | 1 | 1 |
| Full - verification − EduRAG-Assist (full) | faithfulness | 200 | -0.142 | [-0.167, -0.118] | -0.80 | 9.31e-21 | 1.02e-19 |
| Full - verification − EduRAG-Assist (full) | hallucination_rate | 200 | +0.173 | [+0.145, +0.202] | 0.84 | 2.43e-20 | 2.43e-19 |
| Full - verification − EduRAG-Assist (full) | citation_coverage | 200 | -0.143 | [-0.168, -0.119] | -0.81 | 1.03e-18 | 9.27e-18 |
| Full - verification − EduRAG-Assist (full) | nli2_faithfulness | 200 | -0.050 | [-0.080, -0.021] | -0.24 | 0.000708 | 0.00567 |
| Full - verification − EduRAG-Assist (full) | judge_faithfulness | 200 | -0.015 | [-0.041, +0.013] | -0.08 | 0.234 | 1 |
| Full - verification − EduRAG-Assist (full) | nli2_citation_correctness | 185 | +0.004 | [+0.000, +0.010] | 0.10 | 0.18 | 1 |
| Full - verification − EduRAG-Assist (full) | judge_citation_correctness | 185 | +0.000 | [+0.000, +0.000] | nan | 1 | 1 |
| Full - verification − EduRAG-Assist (full) | gold_hit_at_k | 200 | +0.000 | [+0.000, +0.000] | nan | 1 | 1 |
| Full - verification − EduRAG-Assist (full) | diversity | 200 | +0.000 | [+0.000, +0.000] | nan | 1 | 1 |
| Full - verification − EduRAG-Assist (full) | jaccard_vs_dense | 200 | +0.000 | [+0.000, +0.000] | nan | 1 | 1 |
| Full - citation − EduRAG-Assist (full) | accuracy | 200 | +0.000 | [+0.000, +0.000] | nan | 1 | 1 |
| Full - citation − EduRAG-Assist (full) | faithfulness | 200 | +0.009 | [-0.001, +0.024] | 0.10 | 0.139 | 0.836 |
| Full - citation − EduRAG-Assist (full) | hallucination_rate | 200 | -0.010 | [-0.025, +0.002] | -0.10 | 0.141 | 0.836 |
| Full - citation − EduRAG-Assist (full) | nli2_faithfulness | 200 | +0.018 | [+0.005, +0.035] | 0.16 | 0.026 | 0.208 |
| Full - citation − EduRAG-Assist (full) | judge_faithfulness | 200 | +0.013 | [+0.002, +0.027] | 0.14 | 0.0431 | 0.302 |
| Full - citation − EduRAG-Assist (full) | gold_hit_at_k | 200 | +0.000 | [+0.000, +0.000] | nan | 1 | 1 |
| Full - citation − EduRAG-Assist (full) | diversity | 200 | +0.000 | [+0.000, +0.000] | nan | 1 | 1 |
| Full - citation − EduRAG-Assist (full) | jaccard_vs_dense | 200 | +0.000 | [+0.000, +0.000] | nan | 1 | 1 |
