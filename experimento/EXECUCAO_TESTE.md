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

## Ordem das execuções

As duas primeiras começaram juntas, em 16/10/2026. As repetições 2 e 3 do
modelo comercial começaram enquanto a primeira do modelo local ainda rodava.

Durante a execução eu suspeitei que os processos estivessem disputando o
servidor Ollama e cheguei a adiar as repetições extras por causa disso. A
suspeita era falsa, e fica registrada aqui porque explica a ordem em que os
arquivos foram criados. A medição desmentiu a hipótese: a soma das latências
registradas por resposta cobre 100% do tempo decorrido da execução local, ou
seja, não há tempo perdido fora da geração. O Ollama manteve os dois modelos
residentes ao mesmo tempo, com uma carga do modelo de geração e duas do
modelo de embeddings em toda a execução. A latência média por resposta ficou
em 12,4 s, igual à do piloto, e as primeiras 30 respostas, produzidas
enquanto a execução comercial rodava em paralelo, foram em média mais
rápidas que as últimas 30.

A lição para a seção de resultados: a latência por resposta vem do campo
gravado em cada linha do JSONL, não de divisão de tempo de parede, e não
precisa de ressalva sobre concorrência.

## Análise

`avaliar.py` imprime métricas, estratos, McNemar e bootstrap.
`tabelas.py` gera `artigo/Tabelas/resultados.tex`, `estratos.tex` e
`custo.tex` a partir dos mesmos arquivos.

```sh
.venv/bin/python experimento/tabelas.py experimento/execucoes/teste_*.jsonl
```
