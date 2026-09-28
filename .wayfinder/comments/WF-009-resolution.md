# Resolução de Definir a arquitetura reprodutível do pipeline

## Answer

Pacote `experimento/` em Python, sem framework de orquestração:

- `rodar.py`: lê `dados/itens.jsonl` e `piloto/dados/base.jsonl`, gera ou
  reaproveita os embeddings da base, e para cada item da partição pedida
  executa as condições escolhidas. Filtro temporal item a item; a própria
  checagem é sempre excluída. Cada chamada grava uma linha em
  `experimento/execucoes/<id>.jsonl` com prompt, resposta bruta, veredito
  extraído, evidências usadas, tokens, latência e custo. Reexecutar retoma
  do ponto em que parou.
- `avaliar.py`: lê uma ou mais execuções e produz as métricas, estratos,
  McNemar, bootstrap e a tabela em Markdown.
- `prompts/`: versões numeradas dos prompts; a execução registra qual usou.
- Cada execução registra: id, data, partição, modelo, digest ou id de API,
  versão do Ollama, k, tamanho do trecho, prompt, semente da condição
  irrelevante, versão do código (commit).

Calibração: apenas a partição `calibracao` pode ser usada para ajustar
prompt, k e tamanho do trecho. Depois do congelamento, o arquivo
`experimento/CONGELADO.md` registra os parâmetros e o commit, e o teste roda
uma vez por repetição.

Segredos em `piloto/.env`; dados brutos e base com texto fora do git;
execuções ficam no git porque contêm apenas alegações, trechos curtos de
evidência e respostas do modelo.
