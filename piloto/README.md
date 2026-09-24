# Piloto de modelos

Testes de fumaça para escolher os modelos do experimento. Nada aqui é
resultado do TCC: a amostra tem 12 itens, o prompt não foi calibrado e os
dados são do FACTCK.BR (2016 a 2019), anteriores ao treino de qualquer modelo
atual.

## Máquina

MacBook Air, Apple M5, 16 GB de memória unificada. Ollama 0.34.2 com
`OLLAMA_FLASH_ATTENTION=1` e `OLLAMA_KV_CACHE_TYPE=q8_0`.

## Amostra

`amostra_smoke12.json`: 12 alegações do FACTCK.BR, 4 por classe, sorteadas
com semente 7. Rótulos originais mapeados assim, só para este teste:
Verdadeiro → verdadeiro; Falso → falso; Exagerado, Distorcido, Impreciso,
"Verdadeiro, mas", Insustentável → enganoso.

## Execuções em 21/09/2026

| Modelo | Condição | Acerto | Latência média | Memória | Observação |
|---|---|---|---|---|---|
| Qwen3.5 4B Q4_K_M | sem RAG, sem raciocínio, JSON | 4/12 | 5,7 s | 3,1 GB | respondeu "enganoso" nos 12 itens; justificativas inventadas |
| Qwen3.5 4B Q4_K_M | sem RAG, raciocínio ligado | 0/4 | 47 a 57 s | 3,1 GB | 700 tokens sem chegar a veredito |
| Qwen3.5 9B Q4_K_M | sem RAG, sem raciocínio, JSON | 2/12 | 8,7 s | 5,4 GB | respondeu "falso" em 10 de 12 |
| Qwen3.5 9B Q4_K_M | com `reviewBody` do FACTCK.BR, rótulos mascarados | 3/12 | 7,9 s | 5,4 GB | teste inválido: o campo não contém evidência (ver abaixo) |

| GPT-5.6 Luna (OpenRouter) | sem RAG, prompt v0, sem raciocínio | 4/12 | 1,8 s | API | respondeu "enganoso" nos 12 itens |
| Qwen3.5 9B hospedado (OpenRouter) | sem RAG, prompt v0 | 4/12 | 2,9 s | API | 6 "falso", 4 "verdadeiro", 1 inválido |
| GPT-5.6 Luna | sem RAG, prompt v1, sem raciocínio | 6/12 | 2,1 s | API | distribuição 4/5/3; análises coerentes |
| GPT-5.6 Luna | sem RAG, prompt v1, raciocínio baixo | 3/12 | 4,8 s | API | 4 saídas truncadas em 400 tokens |
| Qwen3.5 9B Q4_K_M local | sem RAG, prompt v1 | 4/12 | 16,7 s | 5,4 GB | respondeu "verdadeiro" em 11 de 12 |

Custo total das chamadas de API neste dia: menos de US$ 0,02.

Resultados brutos em `resultado_*.json`. Scripts: `smoke_sem_rag.py` (Ollama) e
`smoke_api.py` (OpenRouter). Prompts em `prompt_semrag_v*.txt`; a variável
`PROMPT_FILE` escolhe qual usar.

## Prompt v0 versus v1

O prompt v0 definia "enganoso" como qualquer alegação "exagerada, distorcida,
sem contexto ou imprecisa" e pedia o veredito direto em JSON. Até o modelo
comercial colapsou nessa categoria. O prompt v1 define as três classes por
critério de decisão, manda escolher entre verdadeiro e falso quando não há
motivo concreto para enganoso, e pede duas ou três frases de análise antes do
veredito. Com v1 o Luna passou a distribuir as respostas e acertou metade; o
9B local continuou colapsando, agora em "verdadeiro". Raciocínio interno
baixo no Luna piorou o resultado porque estourou o orçamento de saída.

Dos seis erros do Luna com v1, dois são itens que dependem de imagem (a foto
"de Frei Betto" e o "golaço" em vídeo). O corpus real deve excluir alegações
cujo veredito depende de conteúdo não textual.


## FACTCK.BR não tem o corpo da checagem

O campo `reviewBody` do FACTCK.BR guarda apenas a frase de abertura da
checagem: mediana de 148 caracteres, máximo de 1.294, e 439 dos 1.313 itens
contêm só a palavra "Empty". O relatório de corpora alternativos afirmava que
o campo trazia o corpo completo; isso está errado. O dataset serve para
alegação, veredito, agência, data e URL, nada mais. Não pode ser base de
recuperação, nem histórica. O teste "com evidência" acima, portanto, não deu
evidência ao modelo e não mede nada sobre uso de evidência.

## Leitura

Sem evidência e sem raciocínio, os dois modelos locais colapsam em uma
classe. Isso não é acurácia de 33% ou 17%; é ausência de discriminação. O
raciocínio interno do 4B é lento demais para 4.500 chamadas e não converge no
orçamento de tokens testado.

Consequências para o desenho:

- O prompt de calibração precisa ser testado contra colapso de classe, com
  a distribuição das respostas reportada, não só o acerto.
- Um orçamento de raciocínio limitado, ou saída em duas etapas (análise curta
  e depois veredito), deve entrar na calibração.
- O modelo comercial distingue classes com o prompt v1 e o local não. É
  exatamente a diferença que a condição com RAG deve tentar reduzir.
- O orçamento de saída precisa acomodar análise e veredito; raciocínio interno
  só com limite de tokens maior e custo medido.
- Alegações cujo veredito depende de imagem ou vídeo saem do corpus.

## Execuções em 23/09/2026: duas classes, itens de 2026

Amostra `amostra_2026_20.json`: 20 alegações de 2026 da API do Google, 10
falso e 10 enganoso, sem itens sobre imagem ou vídeo. Prompt
`prompt_2classes_v1.txt`, com autor da alegação e análise antes do veredito.

| Modelo | Condição | Acerto | Latência | Distribuição |
|---|---|---|---|---|
| GPT-5.6 Luna | sem RAG | 10/20 | 1,9 s | 14 falso, 6 enganoso |
| Qwen3.5 9B Q4 local | sem RAG | 10/20 | 12,8 s | ver `resultado_9b_2c_2026.json` |

Metade é o acaso para duas classes balanceadas. As análises do Luna dizem
"não há registro" para eventos de 2026 e caem em "falso"; num item ele
declara que a data de setembro de 2026 "ainda é futura". Ou seja: para
alegações posteriores ao corte de conhecimento, o modelo comercial não
distingue distorção de invenção sem evidência. É o estrato em que a
recuperação tem mais a oferecer, e é a comparação central do experimento.

## Recuperação com EmbeddingGemma

150 textos de checagem coletados, 768 dimensões, busca exata por cosseno.
Consulta: a alegação de cada checagem; alvo: a própria checagem.
Top-1 0,81, top-3 0,93. Similaridade média do par correto 0,69 contra 0,60
do melhor par errado. Indexar 150 textos levou 66 s; 150 consultas, 3 s.
Suficiente para a base prevista, sem banco vetorial.

## Três condições sobre a amostra de 2026 (24/09/2026)

Base de recuperação: 2.105 checagens coletadas de Aos Fatos, Estadão e
Comprova, indexadas com EmbeddingGemma. Para cada item, só entram checagens
com data anterior à do item, excluída a própria. k = 3, 1.500 caracteres
por checagem. Script `rag_smoke.py`, prompt `prompt_2classes_rag_v1.txt`.

| Modelo | Com RAG | Sem RAG | Evidência irrelevante | Latência com RAG |
|---|---|---|---|---|
| GPT-5.6 Luna | 12/20 | 10/20 | 10/20 | 2,8 s |
| Qwen3.5 9B Q4 local | 13/20 | 11/20 | 9/20 | 11,6 s |

Nos dois modelos o RAG sobe dois pontos sobre a condição sem evidência, e a
evidência irrelevante não sobe. Os acertos ganhos são itens "enganoso" em
que a checagem anterior expôs o fato real por trás da distorção. O 9B
continua respondendo "falso" em 17 de 20 mesmo com RAG, então o ganho dele
é frágil. Vinte itens não sustentam conclusão; sustentam a decisão de
seguir com este desenho.

Custo do Luna nas três condições: US$ 0,02.

## Recomendação de pilha para o experimento

- Local: Qwen3.5 9B Q4_K_M via Ollama. Cabe em 5,4 GB, 12 s por chamada
  com RAG; 250 itens em três condições dão cerca de 2,5 horas por execução.
- Comercial: GPT-5.6 Luna via OpenRouter. Cerca de US$ 0,30 por execução
  completa; três repetições ficam abaixo de US$ 1.
- Embeddings: EmbeddingGemma, busca exata em NumPy.
- Ministral 3 8B fica como substituto declarado, não testado.
- Repetições: três por condição no Luna; no 9B, uma execução e uma
  segunda só se sobrar tempo.

## Pendências do piloto

- Ministral 3 8B Q4 como alternativa de outra família.
- Modelo comercial: feito com GPT-5.6 Luna; falta um segundo fornecedor.
- Condição com RAG sobre a amostra de 2026, assim que a coleta terminar.
- Repetir com a amostra do corpus real, quando existir.
