---
id: WF-006
title: Definir o corpus e o método de coleta
label: wayfinder:grilling
parent: MAP-001
status: closed
assignee: claude
blocked_by: [WF-001, WF-004, WF-016, WF-017, WF-018, WF-020]
resolution_comment: ../comments/WF-006-resolution.md
---

## Question

O teste é estratificado meio a meio; o corpus precisa de itens "enganoso" em
quantidade, e Estadão, AFP Checamos e UOL Confere são as fontes mais ricas.

A API do Google fornece itens de avaliação de 2026 com alegação, autor, data
e rótulo para Aos Fatos, Estadão, UOL Confere, AFP Checamos e Comprova, mas
não a Lupa nem o corpo das checagens. A base de recuperação depende de
autorização das agências para usar as páginas.

Restrições herdadas do protocolo: cada item precisa de data de publicação
confiável; o corpus precisa de checagens de 2026 para o estrato posterior ao
corte de conhecimento dos modelos; o FACTCK.BR não tem o corpo das checagens e
não serve como base de recuperação; só como fonte de alegações rotuladas para
testes de fumaça.

Quais agências, períodos, critérios de inclusão, campos e métodos de aquisição
devem compor o corpus de recuperação e o conjunto de avaliação?
