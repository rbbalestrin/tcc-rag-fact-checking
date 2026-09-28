---
id: WF-010
title: Definir métricas e análise estatística
label: wayfinder:grilling
parent: MAP-001
status: closed
assignee: claude
blocked_by: [WF-005, WF-007]
resolution_comment: ../comments/WF-010-resolution.md
---

## Question

As classes são duas: falso e enganoso. Métricas binárias por classe, F1
macro e baseline de classe majoritária sobre a distribuição natural.

A análise reporta estratos por checagem anterior relacionada e por data de
corte de conhecimento do modelo. Saída inválida (recusa, texto sem veredito)
conta como erro e é reportada à parte. Se houver repetições, reportar média e
desvio.

Quais métricas, comparações pareadas, medidas de incerteza e análises de erro
permitem avaliar a contribuição do RAG e a diferença entre os modelos?
