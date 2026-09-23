# Resolução de Definir o esquema do dataset e a harmonização dos rótulos

## Answer

O experimento distingue duas classes: falso, quando a alegação não tem base
real, e enganoso, quando tem base real distorcida, exagerada ou fora de
contexto. A classe "verdadeiro" do PCC sai, porque as agências brasileiras
quase não a publicam: 24 itens em 4.048 checagens da API do Google. A tarefa
passa a ser explicitamente sobre alegações que circularam o bastante para
serem checadas.

Mapeamento, publicado com o dataset. Falso: falso, errado, fake. Enganoso:
enganoso, enganador, distorcido, fora de contexto, sem contexto, falta
contexto, não é bem assim, exagerado, impreciso, insustentável, esticado,
contraditório. Excluídos: montagem, sátira, impossível provar, sem registro,
discutível, ainda é cedo, verdadeiro. Quando o campo de rótulo traz uma
frase, vale a palavra antes dos dois-pontos. Alegações cujo veredito depende
de imagem, áudio ou vídeo saem, com marca manual.

O conjunto de teste é estratificado, metade falso e metade enganoso, e o
artigo declara isso. A tabela de resultados inclui o baseline "sempre falso"
calculado sobre a distribuição natural.

A data do item é a data da checagem; quando falta, como no Estadão, usa-se a
data da alegação, e um campo registra qual foi usada.

Esquema, um registro por item: id, alegacao, autor_alegacao, data_alegacao,
data_checagem, data_item, origem_data, agencia, url_checagem,
titulo_checagem, rotulo_original, rotulo, composta, nao_textual,
fonte_coleta, particao. JSONL como fonte da verdade, CSV exportado. A tabela
de mapeamento e a regra de data ficam em arquivo próprio, versionado junto.

## Assets

- [Glossário atualizado](../../CONTEXT.md): veredito, item de avaliação.

## Consequências para o mapa

- O artigo troca três classes por duas em resumo, introdução, metodologia e
  trabalhos relacionados.
- O corpus precisa de itens "enganoso" em quantidade: Estadão, AFP e UOL são
  as fontes mais ricas nessa classe.
- As métricas passam a ser binárias: precision, recall e F1 por classe, F1
  macro, e o baseline de classe majoritária.
- O prompt do piloto precisa ser reescrito para duas classes.
