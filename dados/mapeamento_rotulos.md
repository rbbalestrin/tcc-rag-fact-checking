# Mapeamento de rótulos e regra de data

Decidido em 23/09/2026 (ticket WF-007). Qualquer mudança aqui é uma mudança
de protocolo e precisa de nova versão.

## Classes do experimento

- **falso**: a alegação não tem base real; fato inventado, número errado por
  larga margem ou atribuição falsa.
- **enganoso**: a alegação tem base real, mas a conclusão que sugere não se
  sustenta: omissão de contexto, exageros, comparação indevida.

## Tabela de mapeamento

Comparação sem distinção de maiúsculas, acentos preservados. Quando o campo
de rótulo traz uma frase, vale a palavra antes dos dois-pontos.

| Rótulo original | Classe |
|---|---|
| falso, errado, fake | falso |
| enganoso, enganador, distorcido, fora de contexto, sem contexto, falta contexto, não é bem assim, não_é_bem_assim, exagerado, impreciso, insustentável, esticado, contraditório | enganoso |
| montagem, sátira, impossível provar, sem registro, discutível, ainda é cedo, verdadeiro, certo, comprovado, praticamente certo | excluído |
| qualquer outro | excluído, registrado para revisão |

## Exclusões manuais

- `nao_textual = sim`: o veredito depende de imagem, áudio ou vídeo.
- `composta = sim` não exclui; só marca.

## Data do item

`data_item` = `data_checagem` se existir; senão `data_alegacao`.
`origem_data` registra qual foi usada. Item sem nenhuma das duas é excluído.

## Esquema (JSONL, um objeto por linha)

id, alegacao, autor_alegacao, data_alegacao, data_checagem, data_item,
origem_data, agencia, url_checagem, titulo_checagem, rotulo_original, rotulo,
composta, nao_textual, fonte_coleta, particao.

`particao` recebe base, calibracao ou teste no sorteio e não muda depois.
