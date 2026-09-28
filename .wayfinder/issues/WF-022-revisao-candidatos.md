---
id: WF-022
title: Revisar manualmente os 391 candidatos e congelar as partições
label: wayfinder:task
parent: MAP-001
status: closed
assignee: claude
blocked_by: [WF-006]
mode: HITL
resolution_comment: ../comments/WF-022-resolution.md
---

## Question

Preencher em `dados/revisao_candidatos.csv` as colunas `nao_textual` (o
veredito depende de imagem, áudio ou vídeo?) e `composta` (a alegação afirma
mais de um fato que poderia receber veredito diferente?) com sim ou nao para
cada linha. A coluna `nao_textual_sugestao` é só uma heurística por palavras.
Depois rodar `python3 dados/finalizar_particoes.py` uma única vez.
