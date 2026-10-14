---
id: MAP-001
title: Concluir o TCC sobre checagem de fatos com RAG
label: wayfinder:map
status: open
---

## Destination

Entregar, demonstrar e defender um TCC integral que avalie de forma
reprodutível o efeito do RAG na checagem automatizada de fatos em português
brasileiro, comparando modelos locais e comerciais.

## Notes

- Domínio: pesquisa experimental aplicada em checagem automatizada de fatos.
- Consultar em cada sessão: Wayfinder, grilling e domain-modeling. Usar research
  para fatos externos e prototype quando uma decisão exigir um artefato para
  avaliação humana.
- Este esforço permite que a execução ingresse no mapa quando as decisões
  anteriores tornarem as tarefas precisas. O mapa acompanha o trabalho até a
  defesa e as correções finais.
- O PCC é ponto de partida. Modelos, ferramentas, tamanho da amostra e demais
  escolhas técnicas são revisáveis.
- Priorizar execução local. Cloud exige justificativa técnica, estimativa de
  custo e limite aprovado antes do gasto.
- Restrições institucionais conhecidas: artigo SBC de 20 a 25 páginas; entrega
  para a banca em 23/11/2026; defesa prevista entre 30/11/2026 e 11/12/2026;
  correção final até 16/12/2026; código e andamento no ForgeURI; demonstração
  executável na banca; pelo menos três contatos com o orientador.
- Fontes brutas de professores e orientadores ficam em `../input/`.
- O rastreador local será migrado para o ForgeURI e espelhado no GitHub.

## Decisions so far

- [Investigar acesso e condições de uso das fontes brasileiras](issues/WF-001-acesso-fontes.md) — confirmou que as três fontes restringem coleta automatizada; autorização escrita, teste da API de checagens do Google e alternativas licenciadas passam a anteceder a escolha do corpus.
- [Investigar desenhos experimentais sem vazamento entre base e teste](issues/WF-002-avaliacao-sem-vazamento.md) — distinguiu quatro formas de vazamento e indicou que a decisão de protocolo deve combinar corte temporal, controle por narrativa ou paráfrase e mascaramento da fonte de referência.
- [Investigar modelos atuais e opções de execução local](issues/WF-003-modelos-atuais.md) — encontrou candidatos locais compatíveis com o M5 de 16 GB, APIs de baixo custo e embeddings compactos, mas condicionou a seleção a um piloto com qualidade em português, memória, latência e custo medidos.
- [Investigar corpora alternativos com licença compatível](issues/WF-018-corpora-alternativos.md) — separou corpora de verificação baseada em alegações dos conjuntos de classificação textual e identificou FACTCK.BR, X-Fact e MultiClaim como candidatos, todos com limitações diferentes de evidência, acesso ou proveniência. Correção em 21/09/2026: o `reviewBody` do FACTCK.BR contém só a frase de abertura, um terço vazio; o dataset não serve como base de recuperação.
- [Definir a unidade de avaliação e o papel da extração de alegações](issues/WF-004-unidade-avaliacao.md) — a unidade é a alegação isolada e literal, com metadados separados e marca manual de alegação composta; a extração fica só na demonstração, e as duas condições recebem o mesmo prompt exceto o bloco de evidências.
- [Definir o protocolo experimental e a prevenção de vazamento](issues/WF-005-protocolo-experimental.md) — base de checagens anteriores inteiras, split temporal, três condições por modelo (com RAG, sem RAG, evidência irrelevante), estratos por checagem relacionada e por data de corte do modelo, fallback externo e limiar descartados; o artigo declara a hipótese concorrente de que os modelos atuais dispensam RAG.
- [Definir a migração do PCC para o artigo final do TCC](issues/WF-012-migracao-artigo.md) — artigo em `artigo/` no repositório, estrutura SBC em sete seções com orçamento de páginas, escrita incremental a partir da metodologia, UTF-8, título mantido, duas hipóteses na introdução, orientador Neilor Tonin como segundo autor e reuniões registradas no repositório.
- [Produzir a versão 0.1 do TCC](issues/WF-021-tcc-versao-0-1.md) — `artigo/Artigo.tex` compila em 10 páginas com resumo, introdução, fundamentação, trabalhos relacionados em rascunho, metodologia e implementação provisória; resultados e conclusão marcados como pendentes.
- [Testar a cobertura da Google Fact Check Tools API](issues/WF-017-testar-api-google.md) — 4.048 checagens em pt-BR, 338 de 2026, com Aos Fatos, Estadão, UOL, AFP e Comprova, sem Lupa e sem corpo da checagem; rótulos quase só "falso", o que força o ticket de rótulos a tratar o desequilíbrio.
- [Definir o esquema do dataset e a harmonização dos rótulos](issues/WF-007-esquema-rotulos.md) — duas classes, falso e enganoso, com tabela de mapeamento publicada e exclusão de vereditos não textuais; teste estratificado meio a meio com baseline "sempre falso"; data da checagem com a da alegação como substituta; esquema JSONL de 16 campos com partição fixada.
- [Solicitar autorização acadêmica às agências de checagem](issues/WF-016-autorizacao-agencias.md) — decisão do aluno: coleta direta das páginas públicas em pequena escala para uso acadêmico, sem pedido prévio e sem redistribuição dos textos; ressalvas sobre termos de uso registradas para a orientação.
- [Confirmar a proveniência e a autorização de uso do FACTCK.BR](issues/WF-020-proveniencia-factckbr.md) — perdeu o objeto: o dataset não contém o corpo das checagens.
- [Prototipar a comparação dos modelos no hardware disponível](issues/WF-019-piloto-modelos.md) — pilha: Qwen3.5 9B Q4 local, GPT-5.6 Luna via OpenRouter, EmbeddingGemma com busca exata; em 20 itens de 2026, RAG tira os dois modelos do acaso e evidência irrelevante não; 2,5 h por execução local, US$ 0,30 por execução comercial.
- [Definir o corpus e o método de coleta](issues/WF-006-corpus-coleta.md) — itens da API do Google (3.396) e base coletada das páginas (2.105 textos de Aos Fatos, Estadão e Comprova); corte em 1º/07/2025 com filtro temporal item a item; 391 candidatos aguardam revisão manual antes do sorteio de 125 + 25 por classe.
- [Revisar manualmente os candidatos e congelar as partições](issues/WF-022-revisao-candidatos.md) — anotação feita pelo assistente por decisão do aluno, com critérios registrados; 111 exclusões por conteúdo não textual, 21 compostas; teste com 125 + 125 e calibração com 25 + 25, semente 2026, congelados.
- [Selecionar modelos, embeddings e infraestrutura](issues/WF-008-selecao-modelos.md) — Qwen3.5-9B Q4 (Ollama, digest fixo) e GPT-5.6 Luna (OpenRouter, corte 16/02/2026); EmbeddingGemma com busca exata; limiar único de 16/02/2026 para o estrato de corte de conhecimento.
- [Definir métricas e análise estatística](issues/WF-010-metricas-analise.md) — acurácia, P/R/F1 por classe, F1 macro, matriz de confusão, baseline majoritário, McNemar entre condições pareadas, bootstrap para IC, estratos por data de corte, checagem relacionada e alegação composta.
- [Concluir a calibração e congelar o experimento](issues/WF-023-calibracao-congelamento.md) — seis execuções de calibração sem respostas inválidas; prompt v1 escolhido por F1 macro médio de com e sem RAG nos dois modelos, critério fixado antes de abrir os números; runner grava prompt, resposta inteira, digests e hashes e aborta retomadas divergentes; configuração em `experimento/CONGELADO.md`.
- [Definir a arquitetura reprodutível do pipeline](issues/WF-009-arquitetura-pipeline.md) — pacote `experimento/` com `rodar.py` e `avaliar.py`, execuções em JSONL retomáveis com registro completo de parâmetros, prompts versionados e congelamento documentado antes do teste.

## Not yet specified

- Execução do conjunto de teste nos dois modelos, com autorização do aluno
  para o gasto no Luna, e análise conforme WF-010.
- Conteúdo de trabalhos relacionados, implementação, resultados e conclusão,
  e ciclos de revisão com o orientador.
- Implementação da demonstração e roteiro da defesa.
- Procedimento de entrega, congelamento de artefatos e correções pós-banca.

## Out of scope

- Plataforma pública de checagem em tempo real.
- Monitoramento contínuo de redes sociais ou aplicativos de mensagem.
- Verificação de imagens, áudio ou vídeo.
- Substituição do trabalho jornalístico profissional.
- Fine-tuning, salvo se uma decisão futura demonstrar que ele é necessário para
  responder à pergunta de pesquisa e o destino for revisto.
