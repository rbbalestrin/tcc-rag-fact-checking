# Parecer do orientador, 19/10/2026, e o que foi feito

Parecer original em `parecer-neilor-2026-10-19.docx`. Ele avaliou a versão de
16 páginas enviada em 16/10, antes de resultados e conclusão existirem.

| # | Ponto do parecer | Situação |
|---|---|---|
| 1 | Completar resultados e conclusão | Feito. Resultados em cinco subseções com quatro tabelas, e conclusão respondendo às duas hipóteses. Resumo e abstract reescritos para reportar o que foi medido, sem prometer. |
| 2 | Reconciliar a formação do dataset | Feito. Tabela do funil, de 3.396 itens da API até as partições, com a conta fechando. O texto antigo omitia o segundo sorteio de 45 itens da classe falso, que explica 436 anotados em vez de 391. |
| 3 | Precisar o alcance da tarefa e dos vereditos | Feito. Parágrafo próprio na introdução dizendo que o sistema não decide se uma alegação é verdadeira. Repetido no resumo, no abstract e na conclusão. Mapeamento de rótulos ganhou os números reais do teste e duas ressalvas editoriais. |
| 4 | Fortalecer a auditoria das anotações | Parcial. O artigo agora quantifica a divergência da heurística contra o julgamento final, 17 em 391. A revisão humana de uma amostra documentada continua pendente e está marcada no texto. É tarefa do aluno. |
| 5 | Refinar o controle de evidências e de vazamento | Feito. As datas usadas estão documentadas por fonte: a substituição pela data de circulação recai inteiramente sobre o Estadão Verifica, 119 dos 250 itens de teste e 500 dos 1.592 da base. O texto argumenta por que a substituição é conservadora quanto a vazamento. |
| 6 | Detalhar a avaliação da recuperação | Feito. Os 93% ganharam origem, tamanho da amostra e critério de relevância, com a ressalva de que medem autorrecuperação e não a recuperação do experimento, onde a checagem de referência é sempre excluída. O truncamento em 1.500 caracteres foi medido: 99% das checagens passam do limite e o modelo recebe em média 46% do texto. |
| 7 | Interpretar corretamente a comparação entre modelos | Feito. Tabela de custo agora traz tokens de entrada e saída, latência, hardware e custo por item. Ressalva explícita de que a comparação é entre duas configurações concretas, e de que só o modelo comercial tem medida de variabilidade, por ter rodado três vezes contra uma. |
| 8 | Revisão final de apresentação e consistência | Feito em parte. O caractere corrompido na data era o indicador ordinal masculino, incompatível com a codificação de fonte do template, trocado por `\textsuperscript{o}`. Afirmação sobre inexistência de trabalhos anteriores foi atenuada. A disponibilidade dos artefatos continua condicionada à decisão sobre o que abre na entrega, marcada no texto. |
| Dúvida da banca | Separar recuperação, memorização e dificuldade | Respondida em subseção própria na discussão, com três experimentos adicionais que fariam a separação: recuperação ideal, escore de dificuldade independente da condição, e paráfrase da evidência. |

## O que continua aberto

1. Revisão humana de uma amostra da anotação, com contagem de correções.
2. Análise qualitativa dos erros. A amostra sai de `experimento/erros.py`; a
   classificação nos quatro tipos é manual.
3. Decisão com a orientação sobre quais artefatos ficam abertos na entrega.
