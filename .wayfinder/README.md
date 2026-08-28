# Rastreador Wayfinder local

Este diretório é o rastreador provisório do TCC.

- `map.md` é a issue-mapa canônica.
- `issues/*.md` são issues filhas.
- `comments/*-resolution.md` são comentários de resolução de issues fechadas.
- `status: open|closed` representa o estado.
- `assignee: null` representa uma issue não reivindicada.
- `blocked_by` lista as identidades das issues bloqueadoras.
- Uma issue aberta, sem responsável e sem bloqueadores abertos está na
  fronteira.

Ao criar o projeto no ForgeURI, migre o mapa e as issues preservando títulos,
labels, relações filhas, dependências, comentários de resolução e estado. O
ForgeURI será a origem institucional; o GitHub será o espelho.
