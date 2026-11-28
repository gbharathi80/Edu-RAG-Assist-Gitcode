# squad2: n = 200, seeds = [1, 2, 3]

| Method | F1 | EM | ROUGE-L | Supported sentences (verifier) | LLM calls / question |
|---|---|---|---|---|---|
| Vanilla RAG | 0.136 ± 0.004 | 0.000 ± 0.000 | 0.135 ± 0.004 | 0.631 ± 0.014 | 1.0 |
| EduRAG-Assist | 0.189 ± 0.017 | 0.040 ± 0.018 | 0.186 ± 0.017 | 0.817 ± 0.026 | 1.0 |
| Self-RAG* | 0.093 ± 0.002 | 0.000 ± 0.000 | 0.090 ± 0.002 | 0.514 ± 0.021 | 6.3 |
| CRAG* | 0.116 ± 0.038 | 0.000 ± 0.000 | 0.114 ± 0.039 | 0.483 ± 0.151 | 6.0 |
| FLARE* | 0.140 ± 0.003 | 0.000 ± 0.000 | 0.137 ± 0.004 | 0.640 ± 0.016 | 2.7 |
| Adaptive-RAG* | 0.087 ± 0.025 | 0.000 ± 0.000 | 0.085 ± 0.025 | 0.612 ± 0.021 | 2.3 |
| HiRAG* | 0.123 ± 0.003 | 0.000 ± 0.000 | 0.120 ± 0.003 | 0.570 ± 0.011 | 1.0 |

\* control-logic re-implementation with the shared backbone (see fidelity table).

| Comparison vs EduRAG-Assist | Metric | n | Difference | p (Wilcoxon) |
|---|---|---|---|---|
| EduRAG-Assist − Vanilla RAG | f1_score | 200 | +0.052 | 0.000255 |
| EduRAG-Assist − Vanilla RAG | supported_share | 200 | +0.187 | 1.53e-13 |
| EduRAG-Assist − Self-RAG* | f1_score | 200 | +0.096 | 1.78e-16 |
| EduRAG-Assist − Self-RAG* | supported_share | 173 | +0.314 | 1.47e-16 |
| EduRAG-Assist − CRAG* | f1_score | 200 | +0.073 | 2.99e-09 |
| EduRAG-Assist − CRAG* | supported_share | 200 | +0.334 | 9.79e-24 |
| EduRAG-Assist − FLARE* | f1_score | 200 | +0.049 | 0.000901 |
| EduRAG-Assist − FLARE* | supported_share | 200 | +0.178 | 2.44e-12 |
| EduRAG-Assist − Adaptive-RAG* | f1_score | 200 | +0.102 | 3.21e-18 |
| EduRAG-Assist − Adaptive-RAG* | supported_share | 194 | +0.203 | 1.86e-11 |
| EduRAG-Assist − HiRAG* | f1_score | 200 | +0.066 | 4.06e-07 |
| EduRAG-Assist − HiRAG* | supported_share | 200 | +0.247 | 7.16e-16 |
