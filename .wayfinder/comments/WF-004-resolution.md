# Resolução de Definir a unidade de avaliação e o papel da extração de alegações

## Answer

A unidade do experimento principal é a alegação já isolada, tal como a
agência a publicou. Cada item de avaliação reúne o texto literal da alegação,
os metadados (autor, data, agência) em campos separados e o veredito de
referência. Não há reescrita manual nem automática da alegação.

A extração de alegações sai do experimento. Ela permanece na demonstração
para a banca, que aceita dois modos: alegação direta, que reproduz o
experimento item a item, e texto de entrada, que passa pela extração com o
mesmo LLM que gera o veredito. O artigo declara que a extração não foi
avaliada. Um estudo secundário só entra se sobrar tempo depois do experimento
principal.

Alegações compostas, com mais de um fato sob um único veredito, ficam no
conjunto e recebem uma marca anotada manualmente durante a montagem do
dataset. O critério é binário: a alegação afirma mais de um fato que poderia
receber veredito diferente. A marca serve à análise de erros.

A condição sem RAG recebe exatamente o mesmo prompt da condição com RAG,
exceto pelo bloco de evidências. Isso corrige o PCC, em que a condição com RAG
partia de uma notícia e a condição sem RAG partia da alegação.

Motivos: a pergunta de pesquisa é sobre o efeito do RAG no veredito; todos os
corpora viáveis entregam alegações isoladas; não há corpus de extração de
alegações em português brasileiro com gabarito; e 200 a 300 itens não
comportam duas tarefas medidas.

## Assets

- [Glossário atualizado](../../CONTEXT.md): alegação, item de avaliação,
  texto de entrada, extração de alegações, condição sem RAG.

## Consequências para o mapa

- O protocolo experimental parte de itens de avaliação, não de textos.
- O esquema do dataset precisa do campo de alegação composta e dos metadados
  separados.
- A demonstração precisa dos dois modos de entrada.
- O piloto de modelos usa itens de avaliação e não mede extração.
- A migração do artigo deve reescrever a metodologia do PCC nesse ponto.
