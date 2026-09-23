---
id: WF-019
title: Prototipar a comparação dos modelos no hardware disponível
label: wayfinder:prototype
parent: MAP-001
status: open
assignee: null
blocked_by: [WF-004, WF-005, WF-007]
---

## Question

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
