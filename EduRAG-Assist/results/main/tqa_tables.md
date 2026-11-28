# tqa: n = 500 questions, seeds = [1, 2, 3], model = llama3.2:3b

## Main / ablation table (mean ± SD across seeds)

| System | accuracy | faithfulness | hallucination_rate | citation_coverage | nli2_faithfulness | judge_faithfulness | nli2_citation_correctness | judge_citation_correctness | gold_hit_at_k | diversity | jaccard_vs_dense |
|---|---|---|---|---|---|---|---|---|---|---|---|
| Vanilla RAG | 0.532 ± 0.048 | 0.568 ± 0.004 | 0.428 ± 0.009 | - | 0.640 ± 0.004 | 0.673 ± 0.006 | - | - | 0.890 ± 0.000 | 0.410 ± 0.000 | 1.000 ± 0.000 |
| EduRAG-Assist (full) | 0.516 ± 0.021 | 0.705 ± 0.009 | 0.259 ± 0.011 | 0.744 ± 0.012 | 0.704 ± 0.012 | 0.618 ± 0.009 | 0.832 ± 0.016 | 0.749 ± 0.015 | 0.806 ± 0.000 | 0.520 ± 0.000 | 0.544 ± 0.000 |
| Full - MMR | 0.532 ± 0.048 | 0.742 ± 0.005 | 0.225 ± 0.009 | 0.779 ± 0.009 | 0.743 ± 0.000 | 0.637 ± 0.005 | 0.826 ± 0.007 | 0.742 ± 0.019 | 0.890 ± 0.000 | 0.410 ± 0.000 | 1.000 ± 0.000 |
| Full - verification | 0.516 ± 0.021 | 0.549 ± 0.017 | 0.449 ± 0.020 | 0.551 ± 0.020 | 0.616 ± 0.013 | 0.665 ± 0.007 | 0.854 ± 0.020 | 0.777 ± 0.017 | 0.806 ± 0.000 | 0.520 ± 0.000 | 0.544 ± 0.000 |
| Full - citation | 0.516 ± 0.021 | 0.706 ± 0.009 | 0.259 ± 0.011 | - | 0.706 ± 0.012 | 0.619 ± 0.013 | - | - | 0.806 ± 0.000 | 0.520 ± 0.000 | 0.544 ± 0.000 |
| Vanilla + MMR | 0.516 ± 0.021 | 0.549 ± 0.017 | 0.449 ± 0.020 | - | - | - | - | - | 0.806 ± 0.000 | 0.520 ± 0.000 | 0.544 ± 0.000 |
| Vanilla + verification | 0.532 ± 0.048 | 0.742 ± 0.005 | 0.225 ± 0.008 | - | - | - | - | - | 0.890 ± 0.000 | 0.410 ± 0.000 | 1.000 ± 0.000 |
| Vanilla + citation | 0.532 ± 0.048 | 0.568 ± 0.004 | 0.428 ± 0.009 | 0.572 ± 0.009 | - | - | - | - | 0.890 ± 0.000 | 0.410 ± 0.000 | 1.000 ± 0.000 |

## Claim counts (denominators for the rate metrics)

| System | mean claims / answer (post) | mean claims (pre) | zero-claim answers (%) | all-claims-removed warnings (%) |
|---|---|---|---|---|
| Vanilla RAG | 1.97 | 1.97 | 0.0 | 0.0 |
| EduRAG-Assist (full) | 1.42 | 1.88 | 0.0 | 5.3 |
| Full - MMR | 1.44 | 1.97 | 0.0 | 5.4 |
| Full - verification | 1.88 | 1.88 | 0.0 | 0.0 |
| Full - citation | 1.40 | 1.88 | 0.0 | 5.3 |
| Vanilla + MMR | 1.88 | 1.88 | 0.0 | 0.0 |
| Vanilla + verification | 1.43 | 1.97 | 0.0 | 5.4 |
| Vanilla + citation | 1.97 | 1.97 | 0.0 | 0.0 |

## Paired tests (per-question means over seeds; Wilcoxon signed-rank, bootstrap 95% CI, Holm-corrected)

| Comparison (B − A) | Metric | n | Mean diff | 95% CI | d_z | p | p (Holm) |
|---|---|---|---|---|---|---|---|
| EduRAG-Assist (full) − Vanilla RAG | accuracy | 500 | -0.016 | [-0.041, +0.008] | -0.06 | 0.198 | 0.198 |
| EduRAG-Assist (full) − Vanilla RAG | faithfulness | 500 | +0.138 | [+0.110, +0.165] | 0.45 | 5.41e-22 | 2.7e-21 |
| EduRAG-Assist (full) − Vanilla RAG | hallucination_rate | 500 | -0.169 | [-0.200, -0.137] | -0.47 | 3.65e-22 | 2.19e-21 |
| EduRAG-Assist (full) − Vanilla RAG | nli2_faithfulness | 500 | +0.064 | [+0.031, +0.096] | 0.17 | 1.33e-05 | 4e-05 |
| EduRAG-Assist (full) − Vanilla RAG | judge_faithfulness | 500 | -0.055 | [-0.088, -0.022] | -0.15 | 0.00382 | 0.00765 |
| EduRAG-Assist (full) − Vanilla RAG | gold_hit_at_k | 500 | -0.084 | [-0.116, -0.054] | -0.24 | 1.52e-07 | 6.08e-07 |
| EduRAG-Assist (full) − Vanilla RAG | diversity | 500 | +0.109 | [+0.101, +0.117] | 1.25 | 1.05e-76 | 7.37e-76 |
| EduRAG-Assist (full) − Vanilla RAG | jaccard_vs_dense | 500 | -0.456 | [-0.474, -0.437] | -2.20 | 6.79e-79 | 5.44e-78 |
| Full - MMR − EduRAG-Assist (full) | accuracy | 500 | +0.016 | [-0.008, +0.041] | 0.06 | 0.198 | 0.602 |
| Full - MMR − EduRAG-Assist (full) | faithfulness | 500 | +0.037 | [+0.012, +0.061] | 0.13 | 0.00224 | 0.0179 |
| Full - MMR − EduRAG-Assist (full) | hallucination_rate | 500 | -0.035 | [-0.063, -0.007] | -0.11 | 0.011 | 0.0658 |
| Full - MMR − EduRAG-Assist (full) | citation_coverage | 500 | +0.034 | [+0.007, +0.062] | 0.11 | 0.0193 | 0.0965 |
| Full - MMR − EduRAG-Assist (full) | nli2_faithfulness | 500 | +0.039 | [+0.012, +0.066] | 0.12 | 0.00576 | 0.0403 |
| Full - MMR − EduRAG-Assist (full) | judge_faithfulness | 500 | +0.019 | [-0.012, +0.050] | 0.05 | 0.15 | 0.602 |
| Full - MMR − EduRAG-Assist (full) | nli2_citation_correctness | 414 | -0.005 | [-0.034, +0.024] | -0.02 | 0.612 | 1 |
| Full - MMR − EduRAG-Assist (full) | judge_citation_correctness | 414 | -0.001 | [-0.034, +0.033] | -0.00 | 0.838 | 1 |
| Full - MMR − EduRAG-Assist (full) | gold_hit_at_k | 500 | +0.084 | [+0.054, +0.116] | 0.24 | 1.52e-07 | 1.37e-06 |
| Full - MMR − EduRAG-Assist (full) | diversity | 500 | -0.109 | [-0.117, -0.101] | -1.25 | 1.05e-76 | 1.05e-75 |
| Full - MMR − EduRAG-Assist (full) | jaccard_vs_dense | 500 | +0.456 | [+0.437, +0.474] | 2.20 | 6.79e-79 | 7.47e-78 |
| Full - verification − EduRAG-Assist (full) | accuracy | 500 | +0.000 | [+0.000, +0.000] | nan | 1 | 1 |
| Full - verification − EduRAG-Assist (full) | faithfulness | 500 | -0.156 | [-0.174, -0.138] | -0.76 | 7.08e-49 | 7.79e-48 |
| Full - verification − EduRAG-Assist (full) | hallucination_rate | 500 | +0.189 | [+0.169, +0.211] | 0.80 | 1.22e-45 | 1.1e-44 |
| Full - verification − EduRAG-Assist (full) | citation_coverage | 500 | -0.193 | [-0.214, -0.173] | -0.81 | 7.68e-46 | 7.68e-45 |
| Full - verification − EduRAG-Assist (full) | nli2_faithfulness | 500 | -0.088 | [-0.112, -0.064] | -0.33 | 5.28e-13 | 4.22e-12 |
| Full - verification − EduRAG-Assist (full) | judge_faithfulness | 500 | +0.046 | [+0.021, +0.072] | 0.16 | 0.00163 | 0.0114 |
| Full - verification − EduRAG-Assist (full) | nli2_citation_correctness | 426 | +0.004 | [-0.003, +0.011] | 0.06 | 0.141 | 0.705 |
| Full - verification − EduRAG-Assist (full) | judge_citation_correctness | 426 | +0.014 | [+0.003, +0.026] | 0.12 | 0.00887 | 0.0532 |
| Full - verification − EduRAG-Assist (full) | gold_hit_at_k | 500 | +0.000 | [+0.000, +0.000] | nan | 1 | 1 |
| Full - verification − EduRAG-Assist (full) | diversity | 500 | +0.000 | [+0.000, +0.000] | nan | 1 | 1 |
| Full - verification − EduRAG-Assist (full) | jaccard_vs_dense | 500 | +0.000 | [+0.000, +0.000] | nan | 1 | 1 |
| Full - citation − EduRAG-Assist (full) | accuracy | 500 | +0.000 | [+0.000, +0.000] | nan | 1 | 1 |
| Full - citation − EduRAG-Assist (full) | faithfulness | 500 | +0.000 | [-0.000, +0.001] | 0.06 | 0.156 | 1 |
| Full - citation − EduRAG-Assist (full) | hallucination_rate | 500 | +0.000 | [-0.000, +0.001] | 0.02 | 0.715 | 1 |
| Full - citation − EduRAG-Assist (full) | nli2_faithfulness | 500 | +0.001 | [+0.000, +0.002] | 0.11 | 0.0116 | 0.0929 |
| Full - citation − EduRAG-Assist (full) | judge_faithfulness | 500 | +0.001 | [-0.002, +0.004] | 0.04 | 0.266 | 1 |
| Full - citation − EduRAG-Assist (full) | gold_hit_at_k | 500 | +0.000 | [+0.000, +0.000] | nan | 1 | 1 |
| Full - citation − EduRAG-Assist (full) | diversity | 500 | +0.000 | [+0.000, +0.000] | nan | 1 | 1 |
| Full - citation − EduRAG-Assist (full) | jaccard_vs_dense | 500 | +0.000 | [+0.000, +0.000] | nan | 1 | 1 |
