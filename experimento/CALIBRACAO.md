# Calibração do experimento

Atualizado em 13/10/2026, 22h. Estes resultados orientam a escolha dos parâmetros.
A avaliação da hipótese do TCC fica para o conjunto de teste.

## Configuração

A calibração usa 50 alegações, com 25 itens falsos e 25 enganosos. Cada
execução tem três condições: com RAG, sem RAG e controle com checagens
sorteadas. O baseline que sempre responde falso tem 50% de acurácia.

As execuções abaixo usam k=3, até 1.500 caracteres do corpo de cada checagem,
temperatura zero e repetição 1. A própria checagem é excluída da recuperação;
as demais precisam ser anteriores à data do item. O sorteio do controle usa
semente 1001. A configuração congelada está em `CONGELADO.md`.

## Luna

Cada célula de acurácia corresponde a 50 respostas. O F1 macro atribui o
mesmo peso às duas classes.

| Prompt | Acurácia com RAG | Sem RAG | Controle | F1 macro com RAG | Sem RAG | Controle |
|---|---:|---:|---:|---:|---:|---:|
| v1 | 52% | 60% | 64% | 0,517 | 0,554 | 0,618 |
| v2 | 56% | 48% | 50% | 0,476 | 0,381 | 0,366 |
| v3 | 58% | 58% | 50% | 0,525 | 0,525 | 0,393 |

A acurácia com RAG sobe de v1 para v2, mas o F1 macro cai. O v2 acerta
24 dos 25 itens falsos e apenas 4 dos 25 enganosos. O v3 acerta 23 falsos
e 6 enganosos. O problema persiste na classe enganoso.

No v3, o RAG corrige cinco erros da condição sem RAG e introduz outros
cinco. A acurácia permanece em 58%, e o McNemar exato resulta em p=1,0.
As evidências recuperadas e sorteadas são idênticas entre v1, v2 e v3;
as diferenças observadas acompanham a mudança de prompt.

O custo registrado das três execuções existentes do Luna é US$ 0,18107.
Esta retomada não fez chamadas ao modelo comercial.

## Qwen

A execução v1 terminou com 150 respostas válidas, 50 por condição. As
28 respostas que faltavam foram geradas em 13/10, sem custo de API.

| Condição | Acertos | Acurácia | IC95% da acurácia | F1 falso | F1 enganoso | F1 macro |
|---|---:|---:|---:|---:|---:|---:|
| Com RAG | 31/50 | 62% | 48% a 76% | 0,698 | 0,486 | 0,592 |
| Sem RAG | 26/50 | 52% | 38% a 66% | 0,676 | 0,077 | 0,376 |
| Controle | 23/50 | 46% | 32% a 60% | 0,620 | 0,069 | 0,344 |

O RAG melhora a acurácia em 10 pontos percentuais frente à condição sem
RAG. Corrige oito erros e introduz três, com McNemar exato p=0,2266.
Frente ao controle, corrige dez erros e introduz dois, com p=0,0386.
Essas comparações são exploratórias, feitas no conjunto de calibração.
Os intervalos usam 2.000 reamostras de itens, conforme `avaliar.py`.

Sem RAG, o Qwen responde falso em 49 das 50 alegações e acerta só um dos
25 itens enganosos. Com RAG, acerta nove enganosos e 22 falsos. Há melhora
na distinção das classes, mas ainda erra 16 dos 25 itens enganosos.

Com o mesmo prompt v1, o Luna obtém 52% com RAG e 60% sem RAG. A diferença
de comportamento entre os modelos reforça a necessidade de avaliar a
configuração nos dois antes de congelá-la.

O digest do Qwen é
`6488c96fa5faab64bb65cbd30d4289e20e6130ef535a93ef9a49f42eda893ea7`,
e a versão do Ollama é 0.34.2. O servidor iniciado para esta retomada foi
encerrado após a conclusão.

## Retomada e verificação

Em 09/10, o runner recebeu duas correções. O sorteio das evidências de
controle passou a consumir a mesma sequência mesmo quando pula itens já
concluídos. Falhas de inferência passaram a registrar custo desconhecido,
sem herdar o custo da chamada anterior nem interromper o programa por uma
variável não inicializada.

Os testes em `test_rodar.py` cobrem retomada entre itens, retomada no meio
de um item e falha de inferência. Passaram com o runner corrigido e falharam
com a versão anterior. Usam dados sintéticos e respostas simuladas.

O registro `execucoes/calibracao_qwen_retomada_2026-10-13.json` guarda
digests, versão do Ollama e hashes do runner e do JSONL antes da retomada.
Os metadados originais foram preservados. A execução combina sessões de
setembro e outubro, por isso sua latência média não representa uma medição
isolada de desempenho do hardware.

A verificação final confirmou os 150 pares esperados de item e condição,
sem duplicatas nem vereditos inválidos. Os 122 registros anteriores à
retomada foram preservados byte a byte. Rótulos, acertos, sorteios e filtro
temporal conferem com os dados de origem. As evidências coincidem com as
do Luna v1 nos mesmos itens e condições. Não houve novas inferências sobre
o conjunto de teste.

## Qwen com v2 e v3

As duas execuções rodaram em 13/10 à noite, em sequência, com a máquina
ociosa: 27 min para v2 e 33 min para v3, 150 respostas válidas cada, sem
custo de API. O registro de proveniência está em
`execucoes/calibracao_qwen_v2_v3_2026-10-13.json`.

| Prompt | Acurácia com RAG | Sem RAG | Controle | F1 macro com RAG | Sem RAG | Controle |
|---|---:|---:|---:|---:|---:|---:|
| v1 | 62% | 52% | 46% | 0,592 | 0,376 | 0,344 |
| v2 | 52% | 54% | 50% | 0,465 | 0,417 | 0,393 |
| v3 | 50% | 52% | 52% | 0,435 | 0,429 | 0,405 |

O ganho de RAG que o v1 mostrou no Qwen desaparece em v2 e v3. Nos dois,
o McNemar entre com RAG e sem RAG dá p=1,0, com 4 ou 5 correções contra
5 ou 6 erros novos. Isso é pouco confortável. Os prompts v2 e v3 foram
escritos olhando o comportamento do Luna, e no Qwen eles achataram as
condições em vez de melhorar a classe enganoso. Com 50 itens não dá para
separar efeito real de ruído, e é por isso que a escolha do prompt não
pode olhar esse ganho.

## Seleção do prompt

Critério adotado pelo aluno em 13/10/2026 e registrado em WF-023: F1 macro
médio das condições com RAG e sem RAG, com o mesmo peso para cada modelo.
O controle fica fora. Desempate por menor número de respostas inválidas.
O script `selecionar_prompt.py` aplica a regra e grava
`execucoes/selecao_prompt_calibracao.json`.

| Prompt | Critério | Inválidos |
|---|---:|---:|
| v1 | 0,510 | 0 |
| v2 | 0,435 | 0 |
| v3 | 0,478 | 0 |

O v1 vence nos dois modelos somados. Vale dizer que ele também é o prompt
com a maior diferença entre com e sem RAG no Qwen, e isso não entrou na
conta. A regra foi fixada antes de abrir os números de v2 e v3 do Qwen.

## Pendências fechadas

O runner passou a gravar o prompt completo, o bloco de evidências e a
resposta inteira em cada registro, além dos digests do modelo e do
embedding, do hash do arquivo de prompt e do hash do próprio runner no
`meta.json`. Uma retomada aborta se qualquer um desses valores divergir.
As execuções de calibração anteriores a essa mudança não têm os campos
novos; os digests delas estão nos registros de proveniência de 13/10.
