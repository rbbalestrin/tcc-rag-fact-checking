# Resolução de Definir o corpus e o método de coleta

## Answer

Duas fontes, dois papéis. A Google Fact Check Tools API fornece os itens de
avaliação: alegação, autor, datas, rótulo, título e URL de 3.396 checagens
de Aos Fatos, Estadão Verifica, Comprova, UOL Confere e AFP Checamos. A
coleta direta das páginas fornece a base de recuperação: 2.105 textos de
Aos Fatos, Estadão e Comprova (UOL e AFP bloqueiam acesso automatizado; a
Lupa não aparece na API).

Data de corte: 1º de julho de 2025. É a mais recente que deixa "enganoso"
em quantidade. O controle temporal é item a item: cada consulta só vê
checagens anteriores à data do item, nunca a própria. Isso refina a
resolução do protocolo, que falava em corte global; a base inteira fica
disponível e o filtro é aplicado na consulta.

Candidatos: 391, todos os 191 "enganoso" e 200 "falso" sorteados com
semente 2026. Passam por revisão manual (alegação composta e conteúdo não
textual) na planilha `dados/revisao_candidatos.csv`. Depois,
`dados/finalizar_particoes.py` sorteia 125 por classe para teste e 25 por
classe para calibração e grava a partição, que não muda mais.

Artefatos no git: `dados/itens.jsonl` (itens, sem texto),
`dados/base_indice.jsonl` (metadados da base), a planilha de revisão e os
scripts. O corpo das checagens fica só em `piloto/dados/base.jsonl`, fora
do git, conforme a decisão de não redistribuir.

## Assets

- `dados/montar_dataset.py`, `dados/finalizar_particoes.py`
- `dados/itens.jsonl`, `dados/base_indice.jsonl`, `dados/revisao_candidatos.csv`

## Consequências para o mapa

- A revisão manual dos 391 candidatos é tarefa do aluno e bloqueia a
  execução do experimento.
- A arquitetura do pipeline lê `itens.jsonl` e `base.jsonl` como estão.
