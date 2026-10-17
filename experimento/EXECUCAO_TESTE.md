# Execução do conjunto de teste

Início em 16/10/2026. Registra o que foi rodado, em que ordem e por quê.
Os parâmetros são os de `CONGELADO.md` e nenhum deles mudou.

## Verificação antes de disparar

| Item | Esperado | Conferido |
|---|---|---|
| `rodar.py` sha256 | `90b8cd95…b313314` | igual |
| `prompts/v1.txt` sha256 | `dd6c28d5…51c496` | igual |
| Digest do Qwen3.5 9B Q4_K_M | `6488c96f…893ea7` | igual |
| Digest do EmbeddingGemma | `85462619…14679f1` | igual |
| Partição de teste | 250 itens | 250 |

## Execuções

| Execução | Modelo | Repetição | Arquivo |
|---|---|---|---|
| 1 | Qwen3.5 9B Q4_K_M | 1 | `execucoes/teste_qwen3.5_9b-q4_K_M_v1_k3_r1.jsonl` |
| 2 | GPT-5.6 Luna | 1 | `execucoes/teste_openai_gpt-5.6-luna_v1_k3_r1.jsonl` |
| 3 | GPT-5.6 Luna | 2 | `execucoes/teste_openai_gpt-5.6-luna_v1_k3_r2.jsonl` |
| 4 | GPT-5.6 Luna | 3 | `execucoes/teste_openai_gpt-5.6-luna_v1_k3_r3.jsonl` |

Três repetições no modelo comercial e uma no local seguem WF-010. A tabela
de `CONGELADO.md` registra `Repetições 1` como o valor do parâmetro de cada
execução, não como o total; o comando de referência lá é o da primeira.
Repetir não toca em nenhum parâmetro e não usa o conjunto de teste para
ajuste, então não fere o congelamento. O teste de McNemar usa a primeira
repetição de cada condição, como WF-010 determina.

O gasto no modelo comercial foi autorizado pelo aluno em 16/10/2026 com teto
de US$ 3,00. A primeira repetição consumiu cerca de US$ 0,30, o que mantém
as três dentro do teto.

## Ordem e contenção

As duas primeiras execuções começaram juntas. O Qwen caiu de 12 s por
resposta, medidos no piloto, para perto de 170 s, porque os dois processos
disputavam o mesmo servidor Ollama: o local gera e os dois recuperam
embeddings pela mesma instância, em 16 GB de memória unificada.
As repetições extras do comercial foram adiadas para depois do término das
duas primeiras, de modo que o modelo local termine sem concorrência. Isso
muda o relógio, não o resultado: temperatura zero, mesmos prompts, mesma
base e mesmas sementes.

A latência registrada por resposta fica no JSONL de cada execução. A tabela
de custo e latência do artigo sai da primeira repetição de cada modelo, e a
contenção precisa ser mencionada ali, porque a latência do Qwen na primeira
repetição não representa o modelo rodando sozinho.

## Análise

`avaliar.py` imprime métricas, estratos, McNemar e bootstrap.
`tabelas.py` gera `artigo/Tabelas/resultados.tex`, `estratos.tex` e
`custo.tex` a partir dos mesmos arquivos.

```sh
.venv/bin/python experimento/tabelas.py experimento/execucoes/teste_*.jsonl
```
