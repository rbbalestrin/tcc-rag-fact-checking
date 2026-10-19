# Demonstração

Protótipo executável do pipeline, para a defesa. Mostra, para cada alegação,
quais checagens foram recuperadas, com que similaridade, qual prompt exato
foi montado e qual veredito o modelo devolveu.

## Rodar

Precisa do Ollama no ar e do índice de embeddings já gerado em
`piloto/dados/emb_base.npy`, que o experimento cria na primeira execução.

```sh
ollama serve                       # em outro terminal, se ainda não estiver rodando
.venv/bin/python demo/servidor.py  # abre em http://localhost:8765
```

O modelo comercial aparece na lista só se `OPENROUTER_API_KEY` estiver em
`piloto/.env`. Sem chave e sem internet, a demonstração roda inteira no
modelo local, que é o caso a ensaiar para a banca.

A primeira resposta do modelo local demora mais, porque o Ollama carrega os
5,4 GB do modelo na memória. Vale disparar uma consulta de aquecimento antes
de começar a apresentar.

## Os dois modos

**Alegação direta** reproduz o experimento item a item. É o modo que deve
ser usado para mostrar o que o trabalho mediu. A caixa "sem recuperação"
roda a condição sem RAG na mesma alegação, o que torna a comparação visível
ao vivo.

**Texto livre** recebe um texto qualquer, pede ao mesmo modelo que extraia
as alegações verificáveis e passa cada uma pelo fluxo anterior. A extração
não foi avaliada pelo experimento, e a interface diz isso na tela. Os erros
dela não entram em nenhum número do trabalho.

## Uma diferença em relação ao experimento

A demonstração não aplica corte temporal. No experimento o corte existia
para impedir que um item recuperasse a própria checagem de referência, que é
um problema de avaliação. Aqui a alegação é digitada por quem usa, não há
checagem de referência, e esconder as checagens recentes tornaria o sistema
pior sem proteger nada. O aviso no topo da página declara isso.

Consequência prática para a defesa: se alguém digitar uma alegação que já
foi checada por Aos Fatos, Estadão Verifica ou Comprova, o sistema vai
recuperar essa checagem e acertar com facilidade. Isso demonstra o
funcionamento, não o desempenho. Os números de desempenho são os da seção de
resultados do artigo, medidos sob corte temporal.

## Arquivos

| Arquivo | Papel |
|---|---|
| `nucleo.py` | recuperação, montagem do prompt, chamada do modelo, extração |
| `servidor.py` | servidor HTTP da biblioteca padrão, sem framework |
| `pagina.html` | interface |

Sem dependência nova. O núcleo repete a lógica de `experimento/rodar.py` em
vez de importá-la, porque aquele arquivo está congelado por soma de
verificação e não deve ser tocado.
