# Resolução de Definir o protocolo experimental e a prevenção de vazamento

## Answer

A base de recuperação contém checagens jornalísticas anteriores, inteiras:
alegação, corpo e veredito. A verificação autônoma do PCC, que consultava
Wikipédia e portais de dados abaixo de um limiar de similaridade, foi
descartada. Sem ela, o limiar deixa de existir: o retriever devolve sempre as
k checagens mais próximas e o modelo decide se servem.

O split é temporal. A base recebe as checagens anteriores a uma data de
corte; calibração e teste são sorteados entre as posteriores. Isso remove por
construção a checagem de referência de cada item e imita o uso real. A data de
corte e as proporções dependem do corpus. A calibração usa cerca de 50 itens e
ajusta prompt, k e formato de saída; tudo é congelado e versionado antes do
teste.

O experimento tem três condições por modelo: com RAG, sem RAG e com evidência
irrelevante, esta última com checagens sorteadas da base. O prompt é o mesmo
nas três, exceto o bloco de evidências, e inclui data e autor da alegação, mas
não agência nem URL. O número de repetições por condição será decidido após o
piloto, com preferência por três execuções e média.

Alegações de teste com uma checagem anterior relacionada na base, a mesma
narrativa com outra redação, permanecem no teste. Elas são marcadas por
similaridade de embeddings com revisão manual dos pares acima de um limiar, e
os resultados são reportados por estrato. Se o RAG só ajudar nesse estrato,
isso é achado.

Cada modelo tem sua data de corte de conhecimento registrada, e o teste é
estratificado em alegações anteriores e posteriores a ela. O corpus precisa
de checagens recentes para o estrato posterior. O FACTCK.BR, de 2019, só pode
servir como base histórica, nunca como teste.

O artigo declara duas hipóteses antes dos resultados: a do PCC, de que a base
de checagens melhora o veredito, e a concorrente, levantada nesta sessão, de
que os modelos atuais já não precisam de recuperação. O controle negativo e a
estratificação por data existem para distinguir "o modelo raciocina" de "o
modelo decorou".

## Assets

- [Glossário atualizado](../../CONTEXT.md): base de recuperação, corte
  temporal, conjunto de calibração, conjunto de teste, condição com evidência
  irrelevante, checagem anterior relacionada.

## Consequências para o mapa

- O corpus precisa de metadado de data confiável e de checagens de 2026.
- A seleção de modelos registra a data de corte de conhecimento de cada um.
- O piloto mede latência e custo para decidir o número de repetições.
- A arquitetura remove o fallback externo e o limiar de similaridade.
- As métricas incluem estratos por checagem relacionada e por data de corte,
  e tratam saída inválida como erro reportado à parte.
- A migração do artigo reescreve metodologia e resultados esperados com as
  duas hipóteses.
