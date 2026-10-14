# Configuração congelada do experimento

Fixada em 13/10/2026, depois da calibração descrita em `CALIBRACAO.md`.
Nada abaixo muda antes ou durante a execução do conjunto de teste. Se
algo precisar mudar, o motivo entra aqui com data, e o teste reinicia.

## Parâmetros

| Parâmetro | Valor |
|---|---|
| Prompt | `prompts/v1.txt`, sha256 `dd6c28d50391d025c4446c90f26f5eb96e2ce009550d46855d813c01c851c496` |
| Condições | com RAG, sem RAG, controle com checagens sorteadas |
| k (checagens por prompt) | 3 |
| Texto por checagem | até 1.500 caracteres |
| Temperatura | 0 |
| Repetições | 1, semente do controle 1001 |
| Saída | JSON com `analise` e `veredito` em {falso, enganoso} |
| Limite de geração | 400 tokens |
| Partição | teste, 125 falsos e 125 enganosos, semente 2026 (WF-022) |

## Modelos

| Papel | Modelo | Identificação |
|---|---|---|
| Local | Qwen3.5 9B Q4_K_M via Ollama 0.34.2 | digest `6488c96fa5faab64bb65cbd30d4289e20e6130ef535a93ef9a49f42eda893ea7` |
| Comercial | GPT-5.6 Luna via OpenRouter | id `openai/gpt-5.6-luna`, corte de conhecimento 16/02/2026, sem raciocínio |
| Embedding | EmbeddingGemma via Ollama | digest `85462619ee721b466c5927d109d4cb765861907d5417b9109caebc4e614679f1`, busca exata por cosseno |

O modelo comercial não tem digest. O que fica registrado é o id, a data
da execução e os tokens de cada chamada.

## Base de recuperação

2.105 checagens de Aos Fatos, Estadão Verifica e Comprova anteriores a
1º/07/2025, em `dados/base_indice.jsonl`. Para cada item só entram
checagens com data anterior à do item, e a checagem do próprio item fica
fora.

## Código

| Arquivo | sha256 |
|---|---|
| `experimento/rodar.py` | `90b8cd95fbb09401eb557ca1f9a025e567214cee26aeb290802fde56ab313314` |

Commit anterior ao congelamento: `6abc42c`. O commit que introduz este
arquivo é o de congelamento.

## Comandos do teste

```sh
python3 experimento/rodar.py --modelo ollama:qwen3.5:9b-q4_K_M --particao teste --prompt v1
python3 experimento/rodar.py --modelo openai/gpt-5.6-luna --particao teste --prompt v1
```

Custo previsto do Luna: cerca de US$ 0,30 por 150 respostas na
calibração, então perto de US$ 1,50 para 750. Tempo previsto do Qwen:
perto de 2 h, extrapolando os 30 min por 150 respostas de 13/10.

## O que não está congelado

A análise. Métricas, estratos e testes estatísticos seguem o que WF-010
definiu, mas o texto da seção de resultados do artigo é escrito depois.
