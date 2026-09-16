# Resolução de Produzir a versão 0.1 do TCC

## Answer

O artigo está em `artigo/Artigo.tex`, com o template SBC de 2026 em
`artigo/article-config/` e a bibliografia em `artigo/Referencias/`. Compila
localmente com `tectonic -X compile Artigo.tex` e gera 10 páginas.

Conteúdo da versão 0.1: resumo e abstract estruturados; introdução com a
pergunta neutra, as duas hipóteses, objetivos, escopo, contribuições e
estrutura; fundamentação teórica nas três subseções, com dois parágrafos novos
sobre viés de alegação e vazamento; trabalhos relacionados em rascunho, com
quadro comparativo de sete recursos; metodologia completa com o protocolo
decidido; implementação provisória. Resultados e conclusão estão marcados.
Trechos pendentes aparecem em vermelho no PDF por meio do comando
`\pendente`.

A bibliografia ganhou cinco entradas: Schuster et al. (2021), Schlichtkrull
et al. (2023), Pikuliak et al. (2023), Gupta e Srikumar (2021) e Moreno e
Bressan (2019). Os dados bibliográficos de Moreno e Bressan foram escritos de
memória e precisam de conferência contra a fonte antes da entrega.

Dois ajustes no template: uma linha em branco removida de
`pages-style.sty`, porque o fancyhdr atual rejeita parágrafo dentro do
cabeçalho, e o ano em `event-info.tex` corrigido para 2026.

`docs/orientacao/` recebe um arquivo por reunião com o orientador.

## Assets

- [Artigo.tex](../../artigo/Artigo.tex)
- [Artigo.pdf](../../artigo/Artigo.pdf)

## Verification notes

- Compilação sem erros; nenhuma citação não resolvida no PDF.
- Páginas 1 e 5 conferidas visualmente.
- Os fatos bibliográficos novos vêm dos relatórios de pesquisa do mapa, exceto
  Moreno e Bressan (2019), a conferir.
