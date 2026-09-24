---
id: WF-015
title: Conectar o mapa ao ForgeURI e configurar o espelho GitHub
label: wayfinder:task
parent: MAP-001
status: open
assignee: null
blocked_by: []
mode: HITL
---

## Question

Andamento em 24/09/2026: código sincronizado no ForgeURI (remoto `origin`,
Forgejo, token em `piloto/.env`, helper em `scripts/forge-credential.sh`).
Falta migrar o mapa e os tickets para issues nativas do Forge.

Andamento em 23/09/2026: espelho GitHub criado e sincronizado, privado, em
https://github.com/rbbalestrin/tcc-rag-fact-checking (remoto `github`). O
ForgeURI é um Gitea em https://www.forge.uricer.edu.br/neilor/tcc-103440-renan
e aguarda token de acesso pessoal (`FORGE_TOKEN` em `piloto/.env`).

Criar ou obter o repositório no ForgeURI, migrar o mapa e suas relações para o
rastreador institucional e configurar o GitHub como espelho sem expor segredos.
