# Resolução de Investigar desenhos experimentais sem vazamento entre base e teste

## Answer

A pesquisa separou quatro riscos que exigem controles diferentes: vazamento do
rótulo pela própria checagem, sobreposição textual ou semântica entre exemplos,
uso de evidência publicada depois da alegação e memorização paramétrica do LLM.

Um único split não cobre os quatro riscos. A decisão de protocolo deve avaliar
uma composição de corte temporal, separação por família de narrativa e remoção
da checagem de referência, junto de suas paráfrases próximas, do corpus usado
para recuperar evidências durante o teste. Controles negativos devem medir o
quanto o resultado depende da recuperação da fonte de referência.

O relatório não escolhe o protocolo final. Essa escolha depende de
[Definir a unidade de avaliação e o papel da extração de alegações](../issues/WF-004-unidade-avaliacao.md)
e será feita em
[Definir o protocolo experimental e a prevenção de vazamento](../issues/WF-005-protocolo-experimental.md).

## Assets

- [Relatório completo](../../docs/research/avaliacao-sem-vazamento.md)

## Verification notes

- O parent conferiu que o commit de pesquisa alterou somente o relatório e
  passou em `git diff --check`.
- O parent confirmou nas páginas primárias do AVeriTeC e MultiClaim que
  vazamento temporal e recuperação de checagens anteriores são riscos
  pertinentes ao desenho.
- Os tamanhos exatos dos splits do AVeriTeC não foram confirmados no artigo e
  não devem ser citados no TCC antes dessa verificação.
