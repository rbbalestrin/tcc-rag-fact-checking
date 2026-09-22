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

Resultados brutos em `resultado_*.json`. Script: `smoke_sem_rag.py`.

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
- A comparação com um modelo comercial ainda não foi feita: não há chave de
  API disponível na máquina.

## Pendências do piloto

- Ministral 3 8B Q4 como alternativa de outra família.
- Modelo comercial (GPT-5.6 Luna ou equivalente) na mesma amostra.
- EmbeddingGemma e busca exata para a recuperação.
- Repetir com a amostra do corpus real, quando existir.
