# Resolução de Selecionar modelos, embeddings e infraestrutura

## Answer

Modelo local: Qwen3.5-9B, quantização Q4_K_M, Ollama 0.34.2, tag
`qwen3.5:9b-q4_K_M`, digest `6488c96fa5fa`. Data de corte de conhecimento:
não declarada pelo fornecedor; a publicação do modelo é de fevereiro de
2026 (citação oficial no Hugging Face), usada como limite superior.

Modelo comercial: GPT-5.6 Luna, via OpenRouter, id `openai/gpt-5.6-luna`.
Data de corte de conhecimento declarada pela OpenAI: 16 de fevereiro de
2026. Lançamento: 9 de julho de 2026. Preço em 24/09/2026: US$ 0,20 por
milhão de tokens de entrada e US$ 1,20 de saída.

Como os dois cortes caem em fevereiro de 2026, o estrato "posterior ao
corte de conhecimento" usa um único limiar, 16/02/2026, para os dois
modelos. No teste, isso separa cerca de 110 itens anteriores e 140
posteriores, a confirmar no relatório.

Embeddings: EmbeddingGemma via Ollama (`embeddinggemma:latest`, 621 MB),
768 dimensões, com os prefixos oficiais de consulta e documento. Busca
exata por cosseno em NumPy sobre a base inteira, com filtro temporal item
a item. Sem banco vetorial.

Substitutos declarados, caso algum modelo fique indisponível: Ministral 3
8B Q4 para o local; Mistral Small 4 via API para o comercial.

Raciocínio interno desligado nos dois modelos; temperatura 0; saída em
JSON com análise curta e veredito.

## Consequências para o mapa

- A arquitetura do pipeline usa estes identificadores fixos.
- O relatório de execução registra digest, versão do Ollama, id do modelo
  na API e preço na data.
