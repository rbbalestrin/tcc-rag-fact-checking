# Resolução de Prototipar a comparação dos modelos no hardware disponível

## Answer

Pilha recomendada: Qwen3.5 9B Q4_K_M local via Ollama, GPT-5.6 Luna via
OpenRouter, EmbeddingGemma com busca exata em NumPy. Ministral 3 8B é o
substituto declarado do modelo local, não testado.

Medições no MacBook Air M5 de 16 GB: o 9B ocupa 5,4 GB e responde em 7 s
sem RAG e 12 s com três checagens de evidência. Uma execução completa de
250 itens em três condições leva cerca de 2,5 horas. O Luna responde em
menos de 3 s e custa cerca de US$ 0,30 por execução completa.

Qualidade, na amostra de 20 itens de 2026 com duas classes: sem evidência,
os dois modelos ficam no acaso; com três checagens anteriores recuperadas,
sobem para 12 e 13 acertos; com evidência irrelevante, não sobem. O ganho
concentra-se em itens "enganoso". O 9B mantém forte viés para "falso".

Decisões derivadas: três repetições por condição no Luna, uma no 9B; k = 3
e 1.500 caracteres por checagem como ponto de partida da calibração; o
prompt de duas classes com análise antes do veredito como versão inicial.

Modelos de 4B e raciocínio interno foram descartados: o 4B colapsa em uma
classe e o raciocínio estoura o orçamento de tokens sem convergir.

## Assets

- [README do piloto](../../piloto/README.md), com todas as execuções.
- Scripts `piloto/rag_smoke.py`, `smoke_api.py`, `smoke_sem_rag.py`.

## Consequências para o mapa

- A seleção de modelos e a arquitetura ficam desbloqueadas.
- Datas de corte de conhecimento do Qwen3.5 9B e do GPT-5.6 Luna precisam
  ser registradas na seleção de modelos.
