# Resolução de Revisar manualmente os candidatos e congelar as partições

## Answer

A anotação foi feita em 28/09/2026 pelo assistente de IA que conduz o mapa
(Claude), por decisão do aluno, e não pelos modelos avaliados nem pelo
aluno. Critérios aplicados a 436 candidatos (391 iniciais mais 45 "falso"
puxados da reserva porque a exclusão deixou a classe abaixo do necessário):

- `nao_textual = sim` quando a própria alegação tem como objeto um vídeo,
  foto, imagem, áudio ou montagem ("Vídeo mostra...", "Foto de...",
  "Em áudio, ..."), ou quando o veredito depende de a mídia ser autêntica
  ("X aparece vivo", "Y foi substituído por sósia"). Alegações sobre eventos
  que a agência verificou por vídeo, mas que afirmam um fato ("deputado
  ameaça Lula com arma"), ficaram como textuais.
- `composta = sim` quando a alegação afirma dois ou mais fatos que
  poderiam receber vereditos diferentes (dois números, dois atos, uma
  lista).

Resultado: 111 excluídos por conteúdo não textual, 21 compostos. A
heurística por palavras divergiu do julgamento em 17 dos 391 iniciais.

Partições, sorteio com semente 2026: teste com 125 falso e 125 enganoso;
calibração com 25 de cada; 248 em reserva. No teste, 140 itens são de 2026
e 110 do segundo semestre de 2025; Estadão Verifica tem 119, Aos Fatos 71,
AFP 47, Comprova 10, UOL 3. Em 119 itens a data vem da alegação, porque a
agência não informou a da checagem.

O aluno pode revisar qualquer linha de `dados/revisao_candidatos.csv`; uma
mudança em item de teste ou calibração exige nova rodada de sorteio e deve
ser registrada antes de qualquer execução do experimento.

## Assets

- `dados/revisao_candidatos.csv`, `dados/itens.jsonl`
