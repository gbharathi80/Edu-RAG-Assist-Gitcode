#!/usr/bin/env bash
# Full round-2 experiment schedule. Prerequisites:
#   pip install -r requirements.txt datasets transformers torch krippendorff
#   ollama pull llama3.2:3b qwen2.5:3b phi3:mini deepseek-r1:1.5b qwen2.5:7b
#   TQA release unpacked so that $TQA points to tqa_v1_val.json
# Each run appends and resumes, so the script can be stopped and restarted.
set -euo pipefail
TQA=${TQA:-data/tqa/val/tqa_v1_val.json}
R=results

# 1. Primary educational benchmark: TQA text, n=500, 3 seeds, all 8 configurations   (Tables 3, 4, 6)
python experiments/run_protocol.py --dataset tqa --data_path "$TQA" --n 500 --seeds 1 2 3 --configs all --out $R/main
# 2. Second educational benchmark: SciQ test, n=500                                    (Tables 3, 4, 6)
python experiments/run_protocol.py --dataset sciq --split test --n 500 --seeds 1 2 3 --configs all --out $R/main

# 3. Sensitivity, one factor at a time on TQA n=200 (others at default lambda=0.7, tau=0.5, k=5, pool=20)  (Table 5)
for L in 0.3 0.5 0.9; do python experiments/run_protocol.py --dataset tqa --data_path "$TQA" --n 200 --seeds 1 2 3 --configs vanilla,full --lam $L --tag lam$L --out $R/sens; done
for T in 0.3 0.7;     do python experiments/run_protocol.py --dataset tqa --data_path "$TQA" --n 200 --seeds 1 2 3 --configs vanilla,full --tau $T --tag tau$T --out $R/sens; done
for K in 3 10;        do python experiments/run_protocol.py --dataset tqa --data_path "$TQA" --n 200 --seeds 1 2 3 --configs vanilla,full --k $K --tag k$K --out $R/sens; done
for P in 10 40;       do python experiments/run_protocol.py --dataset tqa --data_path "$TQA" --n 200 --seeds 1 2 3 --configs vanilla,full --pool $P --tag pool$P --out $R/sens; done
python experiments/run_protocol.py --dataset tqa --data_path "$TQA" --n 200 --seeds 1 2 3 --configs vanilla,full --tag default --out $R/sens

# 4. Small-language-model comparison: same protocol, Vanilla and Full, n=200 per dataset   (Table 11)
for M in llama3.2:3b qwen2.5:3b phi3:mini deepseek-r1:1.5b; do
  T=$(echo $M | tr ':.' '__')
  for D in squad2 hotpotqa triviaqa; do
    python experiments/run_protocol.py --dataset $D --n 200 --seeds 1 2 3 --configs vanilla,full --model $M --tag slm_$T --out $R/slm
  done
done

# 5. Independent evaluator (different NLI family + LLM judge of a different family)       (Tables 4, 6, 10)
for D in tqa sciq; do
  python experiments/independent_eval.py --records $R/main/${D}__main.jsonl --corpus $R/main/${D}__corpus.jsonl --out $R/main/${D}__indep.jsonl
  python experiments/stats.py --records $R/main/${D}__main.jsonl --indep $R/main/${D}__indep.jsonl --out $R/main/${D}_tables.md
done
for f in $R/sens/*__*.jsonl $R/slm/*__*.jsonl; do
  case $f in *corpus*) continue;; esac
  python experiments/stats.py --records $f --out ${f%.jsonl}_tables.md
done

# 6. Human study sheets (then collect answers_R{1,2,3}.csv and claims_R{1,2,3}.csv and run 'analyse')
python experiments/human_eval.py make --records $R/main/tqa__main.jsonl --corpus $R/main/tqa__corpus.jsonl --n_questions 50 --n_claims 300 --outdir human
