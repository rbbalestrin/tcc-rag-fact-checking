---
id: WF-019
title: Prototipar a comparação dos modelos no hardware disponível
label: wayfinder:prototype
parent: MAP-001
status: closed
assignee: claude
blocked_by: [WF-004, WF-005, WF-007]
resolution_comment: ../comments/WF-019-resolution.md
---

## Question

23/09/2026: com duas classes e itens de 2026, Luna e Qwen3.5 9B ficam no
acaso (10/20) sem RAG. EmbeddingGemma recupera a checagem certa em top-3 em
93% dos casos. Falta a condição com RAG e um segundo fornecedor.

O prompt do piloto precisa ser reescrito para duas classes, falso e enganoso.

Andamento em 21/09/2026: Ollama instalado; Qwen3.5 4B e 9B Q4 testados sem
RAG em 12 itens. Ambos colapsam em uma classe sem raciocínio; o 4B com
raciocínio não converge. Ver `piloto/README.md`. GPT-5.6 Luna via OpenRouter
distingue classes com o prompt v1 (6/12); o 9B local não. Faltam Ministral 3
8B, um segundo fornecedor comercial e o embedding.

O piloto mede latência e custo por chamada para decidir se o experimento usa
uma ou três execuções por condição.

Qual combinação local e comercial oferece qualidade suficiente em português
brasileiro dentro dos limites observados de memória, latência, falhas e custo,
quando executada sobre uma pequena amostra representativa e sem vazamento?

A amostra é composta de itens de avaliação. O piloto não mede extração de
alegações.
