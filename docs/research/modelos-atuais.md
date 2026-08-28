# Modelos atuais e opções de execução local

Pesquisa para o ticket `WF-003`, consultada em **28 de agosto de 2026**. O
mercado muda rapidamente; nomes, preços, licenças e disponibilidade abaixo são
um retrato dessa data, não uma escolha definitiva da pilha.

## Resposta curta

Uma comparação defensável e barata cabe no computador observado se o
experimento separar três camadas que não são intercambiáveis:

1. **LLM gerador:** comparar pelo menos um modelo open-weight local quantizado
   com um ou dois modelos hospedados via API;
2. **embedding:** fixar um único encoder multilíngue local para todas as células
   com RAG, sem mudar o espaço vetorial entre LLMs;
3. **armazenamento/recuperação:** para apenas 200--300 vetores, usar busca exata
   em memória e persistir vetores e metadados em arquivos/SQLite. Qdrant pode ser
   introduzido depois se filtros, concorrência ou operação como serviço forem
   requisitos, mas não é necessário para esta escala.

Os candidatos locais mais plausíveis são **Qwen3.5 4B** (opção folgada) e
**Qwen3.5 9B** ou **Ministral 3 8B** em Q4 (opções no limite confortável). Para
embedding, **EmbeddingGemma** é a opção de menor custo de memória; **BGE-M3** é
um comparador mais pesado e com contexto maior. Para APIs, **GPT-5.6 Luna** é o
baseline proprietário de baixo custo mais direto, e **Gemini 3.7 Flash** oferece
um segundo fornecedor atual, embora seu preço de lançamento expire em
31/12/2026. Nenhum modelo foi baixado, nenhuma API foi chamada e nenhum valor
foi gasto nesta pesquisa.

## Máquina realmente disponível

Inspeção local com `system_profiler SPHardwareDataType` e `sw_vers`, em
28/08/2026:

| Item | Observado |
|---|---|
| Equipamento | MacBook Air |
| SoC | Apple M5, 10 núcleos (4 de desempenho + 6 de eficiência) |
| Memória unificada | 16 GB |
| Sistema | macOS 26.5.2 |
| Runtimes já instalados | Ollama, `llama.cpp` e MLX-LM não instalados |

Números de série, UUIDs, UDID e outros identificadores pessoais foram
deliberadamente omitidos.

Em Apple Silicon, CPU e GPU compartilham os 16 GB. Portanto, o arquivo dos pesos
não pode ocupar quase toda a memória: sistema operacional, runtime, buffers,
KV cache e o próprio contexto também consomem memória. A documentação do
[`llama.cpp`](https://github.com/ggml-org/llama.cpp) declara Apple Silicon como
plataforma de primeira classe, com Metal, e suporta quantização de 1,5 a 8 bits;
o [MLX-LM](https://github.com/ml-explore/mlx-lm) é especificamente voltado à
inferência e quantização em Apple Silicon. Ollama é a rota operacional mais
simples, enquanto `llama.cpp` e MLX-LM dão mais controle para registrar
parâmetros e medir o experimento.

## LLMs open-weight locais

Os tamanhos de arquivo abaixo são os artefatos publicados pelo runtime, **não**
requisitos oficiais de RAM. Os autores não publicam um mínimo de memória para
essas quantizações neste Mac. As faixas de RAM são estimativas conservadoras
para contexto curto (aproximadamente 8k tokens) e precisam ser medidas em um
piloto.

| Modelo/versionamento | Português e licença | Contexto publicado | Artefato local publicado | Leitura para 16 GB |
|---|---|---:|---:|---|
| [Qwen3.5-4B](https://huggingface.co/Qwen/Qwen3.5-4B) | 201 idiomas/dialetos, incluindo português na [lista oficial](https://qwen.ai/blog?id=qwen3.5); Apache-2.0 | 262.144 nativo; extensão até 1.010.000 | Ollama `qwen3.5:4b-q4_K_M`, 3,4 GB; BF16, 9,3 GB, nos [tags oficiais](https://ollama.com/library/qwen3.5/tags) | Melhor margem. Estimar 5--8 GB totais com contexto curto; validar RSS/pressão de memória. |
| [Qwen3.5-9B](https://huggingface.co/Qwen/Qwen3.5-9B) | Mesmo suporte a 201 idiomas/dialetos; Apache-2.0 | 262.144 nativo; extensão até 1.010.000 | Ollama `qwen3.5:9b-q4_K_M`, 6,6 GB; BF16, 19 GB, nos [tags oficiais](https://ollama.com/library/qwen3.5/tags) | Q4 é plausível; BF16 não cabe. Estimar 9--13 GB com contexto curto e executar embedding e geração sequencialmente. |
| [Ministral 3 8B Instruct 2512](https://huggingface.co/mistralai/Ministral-3-8B-Instruct-2512) | A Mistral lista português entre os idiomas de desempenho forte; Apache-2.0 | 256k | Ollama `ministral-3:8b-instruct-2512-q4_K_M`, 6,0 GB; FP16, 18 GB, nos [tags oficiais](https://ollama.com/library/ministral-3/tags) | Alternativa independente à família Qwen. Q4 é plausível; FP16 não cabe. Estimar 9--13 GB com contexto curto. |
| [Gemma 4 E2B/E4B](https://ai.google.dev/gemma/docs/core/model_card_4) | suporte imediato a mais de 35 idiomas, pré-treino em mais de 140; Apache-2.0 | 128k | Ollama E2B 7,2 GB e E4B 9,6 GB nos [artefatos oficiais](https://ollama.com/library/gemma4) | Tecnicamente local, mas os embeddings por camada elevam o total de parâmetros (5,1B/8B) e os artefatos deixam menos margem que Qwen 4B; manter como reserva, não como primeira tentativa. |

O [model card do Qwen3.5-9B](https://huggingface.co/Qwen/Qwen3.5-9B)
inclusive orienta reduzir a janela diante de OOM. Os contextos máximos de
128k--262k são capacidades arquiteturais, não promessa de que caibam em 16 GB.
Para este experimento, começar em **8.192 tokens**, limitar o número e tamanho
dos trechos recuperados e só testar 16k após medir memória. Não há justificativa
para tentar 128k/256k em uma amostra de poucas centenas de itens.

Modelos cujos próprios artefatos já excedem a RAM foram excluídos do plano
local. Por exemplo, Qwen3.5 27B Q4 ocupa 17 GB e o Gemma 4 26B ocupa 19 GB nos
catálogos do Ollama. Isso também explica por que o Llama 3 8B citado no PCC deve
ser tratado como referência histórica, não como candidato congelado sem nova
triagem.

### Suporte por runtime

| Runtime | Evidência atual | Uso recomendado no experimento |
|---|---|---|
| Ollama | Publica tags Q4/BF16 para [Qwen3.5](https://ollama.com/library/qwen3.5/tags), [Ministral 3](https://ollama.com/library/ministral-3/tags) e [Gemma 4](https://ollama.com/library/gemma4). | Primeiro smoke test; fixar tag completa e digest, nunca `latest`. |
| `llama.cpp` | O repositório oficial mostra execução direta de Qwen3.5 GGUF, servidor compatível com OpenAI, Metal e quantizações inteiras. | Opção principal se forem necessários controle de seed, contexto, logs e binário versionado. |
| MLX-LM | Pacote oficial para geração/quantização em Apple Silicon; o repositório contém implementações de Qwen3.5 e Gemma. | Alternativa nativa a medir contra `llama.cpp`; fixar versão/commit e artefato MLX. |

Suporte no catálogo não garante equivalência numérica entre runtimes. O
congelamento deve registrar: hash/digest dos pesos, quantização exata, versão do
runtime, template de chat, tokenizer, contexto, modo de raciocínio, seed e
parâmetros de amostragem.

Revisões observadas pela API do Hugging Face em 28/08/2026:
[Qwen3.5-4B](https://huggingface.co/Qwen/Qwen3.5-4B/tree/851bf6e806efd8d0a36b00ddf55e13ccb7b8cd0a)
`851bf6e806efd8d0a36b00ddf55e13ccb7b8cd0a`,
[Qwen3.5-9B](https://huggingface.co/Qwen/Qwen3.5-9B/tree/c202236235762e1c871ad0ccb60c8ee5ba337b9a)
`c202236235762e1c871ad0ccb60c8ee5ba337b9a` e
[Ministral 3 8B](https://huggingface.co/mistralai/Ministral-3-8B-Instruct-2512/tree/5b26027e7b19eeb4b7352e1fed3926375dd2cb4d)
`5b26027e7b19eeb4b7352e1fed3926375dd2cb4d`. Os artefatos Q4 citados do Ollama
apareciam, respectivamente, com os digests curtos `2a654d98e6fb`,
`6488c96fa5fa` e `1922accd5827`. Essas revisões documentam a pesquisa; o
experimento deve repetir a resolução e guardar o hash completo do arquivo
efetivamente usado.

## Modelos atuais via API

Preços em USD por 1 milhão de tokens, modalidade texto, consultados em
28/08/2026. Impostos, câmbio, ferramentas pagas e descontos de batch/cache não
estão incluídos.

| Modelo/ID | Contexto | Entrada | Saída | Observação |
|---|---:|---:|---:|---|
| [GPT-5.6 Luna (`gpt-5.6-luna`)](https://developers.openai.com/api/docs/models/gpt-5.6-luna) | 1.050.000; saída máx. 128.000 | US$ 0,20 | US$ 1,20 | OpenAI o posiciona para alto volume e baixo custo; os modelos atuais são multilíngues. Prompts acima de 272k têm multiplicador, irrelevante para o desenho proposto. |
| [GPT-5.6 Terra (`gpt-5.6-terra`)](https://developers.openai.com/api/docs/models/gpt-5.6-terra) | 1.050.000; saída máx. 128.000 | US$ 2,00 | US$ 12,00 | Baseline proprietário mais forte, mas dez vezes mais caro que Luna no cenário abaixo. |
| [Gemini 3.7 Flash (`gemini-3.7-flash`)](https://ai.google.dev/gemini-api/docs/latest-model) | 1.000.000; saída máx. 64.000 | US$ 0,75 | US$ 3,75 | Preço introdutório até 31/12/2026; depois, US$ 1,50/US$ 7,50. É um risco explícito de custo e calendário. |
| [Mistral Small 4 (`mistral-small-2603`)](https://docs.mistral.ai/models/mistral-small-4-0-26-03) | 256k | US$ 0,15 | US$ 0,60 | API barata e pesos Apache-2.0, mas a [comparação oficial](https://docs.mistral.ai/getting-started/models/compare?models=mistral-small-4-0-26-03) informa 60--238 GB de GPU RAM; portanto é candidato hospedado, não local neste computador. |

O GPT-4o-mini do PCC ainda pode ser preservado apenas se a pergunta científica
exigir continuidade histórica. Para representar o estado da arte econômico em
2026, Luna é o sucessor comparativo mais coerente. Aliases mutáveis devem ser
evitados: se o fornecedor oferecer snapshot imutável, usar o snapshot; caso
contrário, registrar ID, data, cabeçalhos de versão e respostas brutas.

## Embeddings multilíngues

Embedding não deve variar junto com o LLM gerador: isso confundiria ganho do RAG
com mudança do recuperador. Primeiro selecionar um encoder em um pequeno
conjunto de consultas em português, depois congelá-lo para todas as células.

| Encoder | Parâmetros/licença | Idiomas | Dimensão/contexto | Papel possível |
|---|---|---:|---|---|
| [EmbeddingGemma](https://ai.google.dev/gemma/docs/embeddinggemma) | 308M; pesos abertos sob termos Gemma, com uso comercial permitido | mais de 100 | 768 redutível até 128 por Matryoshka; 2k tokens | Primeira opção para baixo consumo. O proprietário informa menos de 200 MB de RAM quando quantizado. |
| [Qwen3-Embedding-0.6B](https://huggingface.co/Qwen/Qwen3-Embedding-0.6B) | 0,6B; Apache-2.0 | mais de 100 | configurável de 32 a 1024; 32k tokens | Opção atual de contexto longo, compatível com Sentence Transformers, Transformers, vLLM e TEI. As consultas se beneficiam de instrução explícita, que deve ser congelada. |
| [BGE-M3](https://huggingface.co/BAAI/bge-m3) | MIT | mais de 100 | 1024; 8.192 tokens | Comparador mais pesado; oferece dense, sparse e multi-vector. Usar apenas dense no baseline ou declarar separadamente o híbrido. |
| [multilingual-e5-large](https://huggingface.co/intfloat/multilingual-e5-large) | 0,6B; MIT | 100 | 1024; 512 tokens | Mantém comparabilidade com o PCC, mas trunca textos longos em 512 tokens e exige os prefixos `query:`/`passage:`. |

EmbeddingGemma e Qwen3-Embedding atualizam a escolha do PCC sem invalidá-la: E5
continua sendo um baseline legítimo, mas é maior e tem contexto menor.
Qwen3-Embedding é a alternativa densa de contexto longo; BGE-M3 só deve
substituir o encoder compacto se um piloto de recuperação em português mostrar
ganho útil. Os modos sparse e ColBERT do BGE mudam mais de uma variável e
precisam ser uma ablação separada.

Revisões observadas em 28/08/2026:
[Qwen3-Embedding-0.6B](https://huggingface.co/Qwen/Qwen3-Embedding-0.6B/tree/97b0c614be4d77ee51c0cef4e5f07c00f9eb65b3)
`97b0c614be4d77ee51c0cef4e5f07c00f9eb65b3`,
[BGE-M3](https://huggingface.co/BAAI/bge-m3/tree/5617a9f61b028005a4858fdac845db406aefb181)
`5617a9f61b028005a4858fdac845db406aefb181` e
[multilingual-e5-large](https://huggingface.co/intfloat/multilingual-e5-large/tree/3d7cfbdacd47fdda877c5cd8a79fbcc4f2a574f3)
`3d7cfbdacd47fdda877c5cd8a79fbcc4f2a574f3`. Trocar revisão, dimensão ou
normalização exige reprocessar todo o corpus; vetores de espaços diferentes não
podem ser misturados.

## Armazenamento e busca para 200--300 itens

Trezentos vetores `float32` ocupam aproximadamente:

- 0,92 MB em 768 dimensões (`300 × 768 × 4` bytes);
- 1,23 MB em 1.024 dimensões (`300 × 1024 × 4` bytes).

Mesmo multiplicando o número de trechos, a escala continua pequena. O índice
[`IndexFlatIP` do FAISS](https://github.com/facebookresearch/faiss/wiki/Faiss-indexes)
faz busca exata por produto interno (ou cosseno após normalização), armazenando
`4 × dimensão` bytes por vetor. NumPy também basta: matriz normalizada,
multiplicação matriz-vetor e `argsort`; os textos/metadados podem ficar em JSONL
ou SQLite. Essa solução é mais fácil de inspecionar, versionar e reproduzir que
um serviço ANN.

O [Qdrant](https://qdrant.tech/documentation/frameworks/langchain/#local-mode)
oferece um modo Python embutido, em memória ou persistido em disco, sem
servidor; já seu fluxo servidor local usa contêiner, volumes, portas REST/gRPC
e configuração de segurança. Mesmo o modo embutido só passa a ser justificável
se filtros estruturados, compatibilidade futura com uma API remota ou
crescimento de ordens de magnitude compensarem a dependência adicional. Não
assumir essa necessidade agora evita introduzir complexidade sem benefício
mensurável.

## Três conjuntos candidatos

As faixas de RAM abaixo são **estimativas de planejamento**, derivadas dos
tamanhos de artefato e de margem para runtime/KV cache; não são requisitos
publicados. O piloto deve substituí-las por pico de RSS, pressão de memória,
swap, tokens/s e taxa de falha observados.

| Conjunto | LLM | Embedding | Busca | Custo e limite explícito |
|---|---|---|---|---|
| A — local folgado | Qwen3.5 4B Q4_K_M | EmbeddingGemma, inicialmente 768 dimensões | exata em NumPy/FAISS + JSONL/SQLite | US$ 0 de API; ~3,6 GB de artefatos; estimar 5--8 GB de RAM a 8k. Maior risco: qualidade insuficiente para decisão factual em PT-BR. |
| B — local de maior capacidade | Qwen3.5 9B Q4_K_M; Ministral 3 8B Q4_K_M é substituto pré-declarado | EmbeddingGemma; BGE-M3 somente como ablação | exata em FAISS + SQLite | US$ 0 de API; ~6,8 GB de artefatos com EmbeddingGemma; estimar 9--13 GB de RAM a 8k. Executar embedding e LLM em fases, não simultaneamente. Maior risco: pressão de memória/latência. |
| C — híbrido de baixo custo | GPT-5.6 Luna e Gemini 3.7 Flash como dois fornecedores externos | EmbeddingGemma local, idêntico ao conjunto A | mesma busca exata | No orçamento padrão abaixo: US$ 1,05 (Luna) + US$ 3,66 (Gemini) = **US$ 4,71** antes de impostos/câmbio; após 31/12, Gemini elevaria o total para ~US$ 8,36. Maior risco: preço/versão mudar e dados saírem da máquina. |

Ministral 3 8B também custa, via API oficial, US$ 0,15/M tanto na entrada quanto
na saída; no mesmo orçamento padrão, seriam aproximadamente **US$ 0,51**. Isso
é um fallback útil se o artefato local não couber, mas não deve ser misturado no
mesmo resultado como se fosse a mesma condição de hardware.

## Orçamento comparável e desenho experimental

Para tornar a estimativa auditável, adotar antes do piloto uma unidade padrão:

- 250 alegações;
- duas condições pareadas, sem RAG e com RAG;
- três repetições por condição quando houver amostragem não determinística;
- média máxima de 2.000 tokens de entrada e 250 tokens faturados de saída por
  chamada.

Isso dá 1.500 chamadas por modelo, 3 milhões de tokens de entrada e 375 mil de
saída. A fórmula é
`custo = 3 × preço_entrada + 0,375 × preço_saída`, resultando em:

| API | Custo estimado do protocolo |
|---|---:|
| Mistral Small 4 | US$ 0,68 |
| GPT-5.6 Luna | US$ 1,05 |
| Gemini 3.7 Flash, preço introdutório | US$ 3,66 |
| GPT-5.6 Terra | US$ 10,50 |

Tokens reais devem ser medidos no piloto e a planilha recalculada antes de
qualquer gasto. Como o mapa exige limite aprovado para cloud, uma sugestão
conservadora é pedir autorização para **no máximo US$ 15 mais impostos/câmbio**;
esta pesquisa não concede essa autorização.

Para a comparação ser defensável:

1. construir um piloto estratificado de 20 alegações em português brasileiro;
2. avaliar separadamente recuperação (`recall@k`, evidência relevante no top-k)
   e geração (rótulo factual, justificativa, fidelidade às evidências e formato);
3. manter corpus, chunks, embedding, top-k, prompt, saída máxima e critérios de
   correção constantes entre LLMs;
4. usar pares sem RAG/com RAG da mesma alegação e análise pareada, com intervalos
   de confiança por bootstrap; não inferir qualidade em português a partir dos
   benchmarks multilíngues dos fornecedores;
5. registrar latência, tokens, falha de formato, pico de memória e custo por
   chamada; preservar respostas brutas e versão dos artefatos;
6. se `temperature=0` não for suportado ou não produzir determinismo, manter
   três repetições e seed quando disponível; caso contrário, uma execução
   determinística pode ser suficiente e reduz o custo em dois terços.

## Caso adverso e regra de substituição

Sete dias antes do congelamento experimental, revalidar links, disponibilidade,
licença, preço, limites e suporte do runtime. Um candidato só entra no
congelamento se satisfizer todos estes critérios predefinidos:

- português explicitamente suportado pelo proprietário **e** desempenho mínimo
  no piloto de domínio;
- licença ainda compatível com pesquisa, redistribuição dos artefatos necessários
  e demonstração;
- modelo local: artefato imutável disponível, contexto de 8k, nenhuma OOM, pico
  de memória de no máximo 12 GB e sem swap sustentado no piloto;
- API: ID/snapshot registrável, região acessível, tratamento de dados aceitável
  e custo projetado dentro do teto previamente aprovado;
- saída estruturada e parâmetros necessários disponíveis de forma estável.

Se um modelo for descontinuado, mudar de licença/preço além do teto ou não
couber, substituí-lo pelo candidato da mesma categoria que passar os critérios:
Qwen3.5 4B para o local enxuto; Ministral 3 8B Q4 para o local maior; GPT-5.6
Luna por outro modelo econômico multilíngue de contexto suficiente; Gemini 3.7
Flash por uma versão GA Flash com custo recalculado. A troca deve ocorrer **antes**
do congelamento. Depois dele, não misturar versões: reiniciar todas as células
afetadas ou reportar a célula como indisponível. Guardar a tabela de preços e os
model cards consultados junto aos metadados do experimento reduz o risco de uma
mudança posterior apagar a justificativa original.

## Conclusão operacional

O primeiro piloto deveria confrontar **Qwen3.5 4B Q4** e **Qwen3.5 9B Q4** no
M5/16 GB, com **EmbeddingGemma + busca exata**, e medir se o ganho do 9B compensa
memória e latência. **Ministral 3 8B Q4** é o substituto de outra família e com
português explicitamente listado. Para a linha comercial, **GPT-5.6 Luna** é o
baseline econômico; **Gemini 3.7 Flash** acrescenta diversidade de fornecedor
por menos de US$ 4 no orçamento padrão durante o preço introdutório. Esta é uma
fila de candidatos e critérios de decisão, não a decisão final da pilha.

## Fontes primárias consultadas

- Qwen Team: [Qwen3.5-4B](https://huggingface.co/Qwen/Qwen3.5-4B),
  [Qwen3.5-9B](https://huggingface.co/Qwen/Qwen3.5-9B) e
  [lançamento/lista de idiomas](https://qwen.ai/blog?id=qwen3.5).
- Google DeepMind: [Gemma 4 model card](https://ai.google.dev/gemma/docs/core/model_card_4)
  e [EmbeddingGemma](https://ai.google.dev/gemma/docs/embeddinggemma).
- Mistral AI: [Ministral 3 8B](https://docs.mistral.ai/models/ministral-3-8b-25-12),
  [Mistral Small 4](https://docs.mistral.ai/models/mistral-small-4-0-26-03) e
  [idiomas suportados](https://docs.mistral.ai/resources/languages).
- OpenAI: [GPT-5.6 Luna](https://developers.openai.com/api/docs/models/gpt-5.6-luna)
  e [GPT-5.6 Terra](https://developers.openai.com/api/docs/models/gpt-5.6-terra).
- Google Gemini API: [Gemini 3.7 Flash](https://ai.google.dev/gemini-api/docs/latest-model)
  e [preços](https://ai.google.dev/gemini-api/docs/pricing).
- Runtimes: [Ollama Qwen3.5](https://ollama.com/library/qwen3.5/tags),
  [Ollama Ministral 3](https://ollama.com/library/ministral-3/tags),
  [Ollama Gemma 4](https://ollama.com/library/gemma4),
  [`llama.cpp`](https://github.com/ggml-org/llama.cpp) e
  [MLX-LM](https://github.com/ml-explore/mlx-lm).
- Embeddings/recuperação: [BGE-M3](https://huggingface.co/BAAI/bge-m3),
  [Qwen3-Embedding-0.6B](https://huggingface.co/Qwen/Qwen3-Embedding-0.6B),
  [multilingual-e5-large](https://huggingface.co/intfloat/multilingual-e5-large),
  [índices FAISS](https://github.com/facebookresearch/faiss/wiki/Faiss-indexes) e
  [Qdrant local](https://qdrant.tech/documentation/quickstart/).

Todas as páginas foram consultadas em 28/08/2026. Quando o proprietário não
publicou requisito de RAM para a combinação específica de modelo, quantização,
runtime e Apple M5, isso foi declarado como não publicado e substituído por
estimativa explicitamente marcada para validação, não por falsa precisão.
