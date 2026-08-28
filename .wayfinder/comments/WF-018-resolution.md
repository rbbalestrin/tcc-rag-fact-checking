# Resolução de Investigar corpora alternativos com licença compatível

## Answer

FACTCK.BR é o candidato mais próximo de um corpus RAG em português brasileiro:
publica 1.309 alegações, vereditos, metadados e o corpo da checagem em
`reviewBody`. O repositório declara licença MIT, mas os textos vieram de Aos
Fatos, Lupa e Truco. A licença do autor do dataset não comprova autorização das
agências para redistribuir ou usar o conteúdo em sistemas de IA.

X-Fact tem licença MIT e subconjuntos em português, incluindo Lupa e Aos Fatos.
Ele fornece alegações, vereditos e metadados, sem o corpo integral das
evidências. É candidato para avaliação de classificação, não para alimentar o
RAG diretamente. MultiClaim é próprio para recuperação de checagens anteriores,
mas o dataset requer pedido de acesso e sua proporção de português brasileiro
não foi confirmada.

Fake.Br, FakeRecogna, FakeWhatsApp.Br e COVID19.BR são conjuntos de detecção de
fake news ou desinformação. Não substituem dados de verificação baseada em
alegação e evidência. ClaimPT detecta alegações em português europeu, portanto
só pode ajudar se a extração de alegações entrar no experimento.

A escolha do corpus deve manter cada fonte em um único papel experimental para
evitar sobreposição entre a base de recuperação e o conjunto de teste.

## Assets

- [Relatório completo](../../docs/research/corpora-alternativos.md)

## Verification notes

- O parent confirmou que o commit alterou somente o relatório e passou em
  `git diff --check`.
- O parent verificou as licenças e descrições primárias de FACTCK.BR, X-Fact,
  MultiClaim, FakeRecogna e ClaimPT.
- A autorização de origem do FACTCK.BR e a proporção de português brasileiro
  no MultiClaim permanecem não verificadas.
