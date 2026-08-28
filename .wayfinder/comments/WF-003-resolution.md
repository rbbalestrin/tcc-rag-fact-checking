# Resolução de Investigar modelos atuais e opções de execução local

## Answer

O hardware disponível é um MacBook Air com Apple M5, 10 núcleos e 16 GB de
memória unificada. Os candidatos locais mais plausíveis são Qwen3.5 4B em Q4
como opção folgada e Qwen3.5 9B ou Ministral 3 8B em Q4 como opções de maior
capacidade. As estimativas de RAM ainda precisam ser medidas no runtime real.

EmbeddingGemma é o primeiro candidato de baixo consumo para recuperação. Em um
corpus de poucas centenas de itens, busca exata com NumPy ou FAISS e metadados
em JSONL ou SQLite devem ser comparados antes de justificar Qdrant.

GPT-5.6 Luna, Gemini 3.7 Flash e Mistral Small 4 são candidatos comerciais de
baixo custo na tabela consultada em 28/08/2026. Nomes, aliases e preços devem ser
revalidados e congelados antes do experimento. A pesquisa estima poucos dólares
para um piloto, mas nenhum gasto está autorizado por esta resolução.

A pilha final depende de um piloto que use a unidade de avaliação e o protocolo
definidos pelo mapa. O piloto deve medir qualidade em português brasileiro,
memória, latência, falhas, tokens e custo.

## Assets

- [Relatório completo](../../docs/research/modelos-atuais.md)

## Verification notes

- O parent confirmou que o commit alterou somente o relatório e passou em
  `git diff --check`.
- O parent verificou o hardware local e conferiu páginas oficiais de Qwen,
  OpenAI, Google e EmbeddingGemma.
- Qualidade em português, consumo de memória e latência permanecem não
  verificados até o piloto.
