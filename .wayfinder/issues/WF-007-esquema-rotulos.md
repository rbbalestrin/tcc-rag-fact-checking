---
id: WF-007
title: Definir o esquema do dataset e a harmonização dos rótulos
label: wayfinder:grilling
parent: MAP-001
status: closed
assignee: claude
blocked_by: [WF-004, WF-006]
resolution_comment: ../comments/WF-007-resolution.md
---

## Question

Desequilíbrio medido em 21/09/2026: "verdadeiro" é 24 em 4.048 checagens da
API do Google, e menos de 1% nas agências brasileiras em 2025 e 2026. O esquema
de três classes precisa decidir como lidar com isso.

Qual esquema preserva a proveniência, as evidências e os rótulos originais, e
qual regra auditável deve convertê-los nos rótulos usados pelo experimento?

O esquema guarda a alegação literal, autor, data e agência em campos
separados, e um campo binário de alegação composta anotado manualmente.
