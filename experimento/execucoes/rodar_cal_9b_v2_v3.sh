#!/bin/zsh
cd /Users/renanbez/Desktop/learning/tcc/tcc-rag-fact-checking
for v in v2 v3; do
  echo "== inicio $v $(date -Iseconds)"
  .venv/bin/python experimento/rodar.py --modelo ollama:qwen3.5:9b-q4_K_M --particao calibracao --prompt $v \
    > experimento/execucoes/log_cal_9b_${v}.txt 2>&1
  echo "== fim $v rc=$? $(date -Iseconds)"
done
