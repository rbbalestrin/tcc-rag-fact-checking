---
id: WF-009
title: Definir a arquitetura reprodutível do pipeline
label: wayfinder:grilling
parent: MAP-001
status: closed
assignee: claude
blocked_by: [WF-005, WF-007, WF-008]
resolution_comment: ../comments/WF-009-resolution.md
---

## Question

O pipeline não tem fallback externo nem limiar de similaridade: o retriever
devolve sempre as k checagens mais próximas. Três condições por modelo (com
RAG, sem RAG, evidência irrelevante) compartilham o mesmo prompt exceto o
bloco de evidências.

Como organizar coleta, validação, indexação, recuperação, prompts, inferência e
registro de execuções para que o pipeline possa ser repetido e auditado?
