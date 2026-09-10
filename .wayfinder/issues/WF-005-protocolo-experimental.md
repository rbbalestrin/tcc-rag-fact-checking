---
id: WF-005
title: Definir o protocolo experimental e a prevenção de vazamento
label: wayfinder:grilling
parent: MAP-001
status: closed
assignee: claude
blocked_by: [WF-002, WF-004]
resolution_comment: ../comments/WF-005-resolution.md
---

## Question

Como separar corpus de recuperação, amostras de calibração e conjunto de teste
para isolar o efeito do RAG sem permitir acesso direto ou indireto às respostas?

A unidade é o item de avaliação (alegação literal, metadados e veredito de
referência). Inclui decidir quais metadados entram no prompt, comum às duas
condições, e como a checagem de referência de cada item sai da base de
recuperação.
