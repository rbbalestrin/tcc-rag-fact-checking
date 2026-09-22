# Cobertura da Google Fact Check Tools API para checagens brasileiras

Medição feita em 21/09/2026 com uma chave gratuita, sem faturamento. Script:
`piloto/cobertura_google.py`. Dados brutos em `piloto/dados/` (fora do git).

## Método

30 consultas por termos genéricos em `pt-BR` (vacina, eleição, Lula,
governo, imposto, vídeo, WhatsApp e outros), 100 resultados por página,
até 15 páginas por termo. 71 chamadas, sem atingir cota. Deduplicação pela
URL da checagem. Isso é uma amostra do índice, não o índice inteiro: a API
não permite listar tudo sem termo de busca.

## Resultado

4.048 checagens únicas. Agências com mais itens:

| Agência | Itens | Observação |
|---|---|---|
| Aos Fatos | 1.176 | 156 em 2026 |
| Estadão Verifica | 746 | sem `reviewDate` na maioria; a data vem em `claimDate` |
| AFP Checamos | 659 | brasileira, não estava no PCC |
| UOL Confere | 627 | brasileira, não estava no PCC |
| Observador | 510 | Portugal, português europeu |
| Projeto Comprova | 188 | brasileira, coalizão |
| Agência Lupa | 5 | com filtro por site `lupa.uol.com.br`; ausente nas buscas |

Por ano de checagem: 2018 a 2026 têm entre 124 e 448 itens cada; 2026 tem
338, de 02/01 a 21/09. Outros 1.095 itens não têm `reviewDate`; 160 deles
têm `claimDate` em 2026.

Campos presentes: texto da alegação (100%), autor da alegação (98%), data
da alegação (88%), data da checagem (73%), rótulo textual (100%), título e
URL (100%). A mediana do texto da alegação é de 77 caracteres.

**Não há corpo da checagem.** A API devolve alegação, título, URL e rótulo.
O texto que sustenta o veredito está só na página da agência.

## Rótulos

Entre 4.048 itens: falso 2.423, enganoso 562, errado 416, distorcido 105,
fora de contexto 63, verdadeiro 24. Nas quatro agências brasileiras
principais, em 2025 e 2026: 361 itens, 323 "falso", 17 "não é bem assim", 8
"enganoso", 1 "verdadeiro". O Aos Fatos usa o campo de rótulo para uma
frase inteira em alguns casos ("Enganoso: o estudo não foi revisado por
pares...").

## Leitura para o mapa

1. A API resolve a coleta de itens de avaliação em 2026 sem raspagem: há
   centenas de alegações brasileiras rotuladas do ano corrente, com data e
   autor. Cobre Aos Fatos, Estadão, UOL, Comprova e AFP. Não cobre a Lupa.
2. A API não resolve a base de recuperação. O corpo das checagens exige
   acesso às páginas, o que depende da autorização das agências.
3. O esquema de três classes tem um problema de desequilíbrio grave: a
   classe "verdadeiro" quase não existe nas checagens publicadas via
   ClaimReview. Com 200 a 300 itens, a proporção esperada é de mais de 85%
   "falso". O ticket de rótulos precisa decidir entre aceitar duas classes
   efetivas, buscar "verdadeiro" em fontes específicas (Comprova, checagens
   de discurso) ou redesenhar a tarefa.
4. Estadão precisa de tratamento de data pela `claimDate`, porque
   `reviewDate` vem vazia.
5. Os termos da API do Google e dos publishers regem o uso dos metadados;
   isso continua registrado no relatório de acesso às fontes.
