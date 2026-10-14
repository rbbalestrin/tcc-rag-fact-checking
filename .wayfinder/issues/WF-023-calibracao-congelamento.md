---
id: WF-023
title: Concluir a calibração e congelar o experimento
label: wayfinder:task
parent: MAP-001
status: closed
assignee: codex
blocked_by: [WF-009, WF-022]
resolution_comment: ../comments/WF-023-resolution.md
---

## Question

Qual configuração de prompt, número de checagens e tamanho dos trechos será
congelada para o teste? A escolha deve usar apenas os 50 itens de calibração.

## Andamento em 13/10/2026

O Luna tem execuções completas com os prompts v1, v2 e v3, todas com k=3 e
até 1.500 caracteres por texto de checagem. A execução local do Qwen com v1
foi concluída em 13/10, com 150 respostas válidas. Os 122 registros que já
existiam foram preservados byte a byte. A acurácia do Qwen foi 62% com RAG,
52% sem RAG e 46% no controle. A análise está em
[`experimento/CALIBRACAO.md`](../../experimento/CALIBRACAO.md).

O runner recebeu duas correções em 09/10: a retomada mantém a sequência
original de sorteio das evidências de controle, e uma falha de inferência
registra custo desconhecido sem reutilizar o custo da chamada anterior.
Dois testes de regressão passaram; o código anterior falhou nos mesmos
testes. Os parâmetros de inferência e os prompts não foram alterados.

## Antes do congelamento

- Definir o critério de escolha da configuração. Não escolher o prompt
  pelo maior ganho do RAG sobre a condição sem RAG, pois essa diferença é
  justamente o efeito que o teste pretende medir.
- Decidir se a calibração precisa de mais execuções locais. O Qwen ainda
  não foi avaliado com v2 ou v3.
- Completar a rastreabilidade prevista em WF-009. O runner atual salva
  URLs das evidências, mas não o prompt completo, e limita a resposta
  armazenada a 600 caracteres. Os metadados originais também não registram
  o digest do modelo nem detectam mudanças de parâmetros numa retomada.
- Documentar a seleção em `experimento/CONGELADO.md`, com parâmetros,
  versões e commit, antes de executar o conjunto de teste.

A retomada de 13/10 tem um registro adicional de versão do Ollama, digests
dos modelos, hash do runner e hash do JSONL anterior à execução em
`experimento/execucoes/calibracao_qwen_retomada_2026-10-13.json`.

## Fechamento em 13/10/2026

Qwen rodado com v2 e v3. Critério de seleção definido pelo aluno e
aplicado por `experimento/selecionar_prompt.py`: v1 escolhido.
Rastreabilidade do runner concluída e `CONGELADO.md` escrito. Ver a
resolução.
