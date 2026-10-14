# Resolução de Concluir a calibração e congelar o experimento

## Answer

Configuração congelada em 13/10/2026: prompt v1, k=3, 1.500 caracteres
por checagem, temperatura 0, uma repetição, Qwen3.5 9B Q4_K_M e GPT-5.6
Luna, EmbeddingGemma com busca exata. Detalhes, digests e hashes em
`experimento/CONGELADO.md`.

Critério de seleção do prompt, decidido pelo aluno antes de abrir os
números do Qwen com v2 e v3: F1 macro médio das condições com RAG e sem
RAG, com o mesmo peso para cada modelo, controle fora, desempate por
respostas inválidas. Resultado: v1 0,510; v3 0,478; v2 0,435. A
alternativa discutida, usar só a condição sem RAG, foi descartada por
poder fixar um prompt que lê mal o bloco de evidências.

Calibração completa: seis execuções, 900 respostas, zero inválidas,
US$ 0,18 de API. No Qwen, só o v1 mostrou ganho de RAG; v2 e v3
achataram as condições. No Luna nenhum prompt mostrou ganho consistente.
Isso fica como aviso para a leitura do teste, não como resultado.

Rastreabilidade do runner concluída: prompt completo, bloco de evidências
e resposta inteira por registro; digests, hash do prompt e do runner no
meta; retomada aborta se algo divergir. Sete testes de regressão.

## Consequências para o mapa

- O conjunto de teste pode ser executado. Abre tarefa própria para a
  execução, com autorização explícita do aluno para o gasto no Luna.
- A seção de resultados do artigo depende dessa execução.
- A hipótese concorrente, de que modelos atuais dispensam RAG, ganhou
  peso na calibração do Luna e precisa aparecer na discussão.
