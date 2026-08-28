# Acesso e condições de uso das fontes brasileiras (Lupa, Aos Fatos, Estadão Verifica)

- Ticket: WF-001
- Data de acesso de todas as fontes citadas: 2026-08-28
- Método: leitura direta de `robots.txt`, termos de uso, páginas institucionais, sitemaps
  e artigos de amostra de cada agência (via `curl` com user-agent de navegador e via
  fetch de página renderizada). Nenhuma automação passou de controles de acesso.

## Como ler este documento

Cada seção separa três tipos de conteúdo:

- **Fato observado** — o que o documento primário diz ou o que a requisição HTTP retornou,
  com URL, data de acesso e, quando relevante, o trecho citado.
- **Interpretação** — leitura minha do que o fato implica para coleta.
- **Requer autorização humana** — ponto em que a ausência de proibição explícita não deve
  ser tratada como permissão, ou em que só uma pessoa (orientador, agência, jurídico da
  universidade) pode decidir.

## Tabela comparativa

| Critério | Lupa (agencialupa.org) | Aos Fatos (aosfatos.org) | Estadão Verifica (estadao.com.br) |
|---|---|---|---|
| `robots.txt` para agente genérico (`User-agent: *`) | `Allow: /`, com `Content-Signal: ai-train=no, use=reference`[^lupa-robots] | Sem regra para `*`; lista nomeada de bots com `Disallow: /`[^af-robots] | `Allow: /`, mas com disallows pontuais (busca de eleições, feeds `$`, diretórios internos)[^ed-robots] |
| `robots.txt` para bots de IA nomeados (GPTBot, Google-Extended, ClaudeBot etc.) | `Disallow: /` para todos eles, incluindo `ClaudeBot`[^lupa-robots] | `Disallow: /` para todos eles, incluindo `ClaudeBot` e `anthropic-ai`[^af-robots] | `Disallow: /` para GPTBot, ClaudeBot, PerplexityBot, anthropic-ai, CCBot, Bytespider, OAI-SearchBot, PetalBot; `Google-Extended` bloqueado só em `/opiniao/*`[^ed-robots] |
| Termos de uso bloqueiam scraping/coleta automatizada? | Sim, explícito: proíbe "softwares ou scripts para extração de dados (scraping), automação ou mineração de dados"[^lupa-termos] | Sim, explícito: proíbe "scraping", "mineração de dados", "extração de dados e data harvesting", uso de "robôs, spider, crawler, scraper"[^af-termos] | Sim, explícito e mais detalhado: proíbe extração automatizada por "robôs, web spiders ou scripts" e nomeia "treinamento de sistemas de aprendizado de máquina ou de inteligência artificial" como uso vedado[^ed-termos] |
| Licença de uso do conteúdo | Uso pessoal e não comercial; reprodução/adaptação/distribuição exigem autorização prévia por escrito[^lupa-termos] | Licença pessoal, intransferível, não exclusiva; uso fora disso exige autorização e crédito[^af-termos] | Cessão de direitos ao Estadão sobre comentários de usuário; conteúdo editorial segue regime de direitos autorais tradicional, sem licença aberta identificada[^ed-termos] |
| Sitemap/feed acessível sem autenticação | Múltiplos sitemaps WordPress (posts, notícias, taxonomias)[^lupa-sitemap] | `sitemap.xml` com índice por seção (`sitemap-noticias.xml` etc.) e feed RSS de notícias[^af-sitemap] | Sitemaps por dia e por seção, mais feeds RSS por editoria[^ed-robots] |
| Marcação `ClaimReview` (schema.org) nos artigos | Não encontrada na amostra verificada (1 artigo)[^lupa-artigo] | Presente na amostra verificada[^af-artigo] | Presente na amostra verificada[^ed-artigo] |
| Paywall observável | Não identificado na amostra verificada | Não identificado na amostra verificada | Estrutura de paywall presente no site (`"paywall":"ativo"`); o artigo de amostra tinha `"paywallStatus":"0"` (não bloqueado), mas isso varia por matéria[^ed-artigo] |
| API oficial dedicada a fact-checks | Não encontrada | Não encontrada | Não encontrada |
| Caminho oficial indireto de acesso estruturado | ClaimReview ausente na amostra; a via seria negociação direta (e-mail de licenciamento)[^lupa-termos] | Google Fact Check Tools API, que indexa `ClaimReview` publicado publicamente[^google-fc-api] | Google Fact Check Tools API, pela mesma via[^google-fc-api] |

## Lupa (agencialupa.org)

**Fato observado.** O domínio histórico `lupa.uol.com.br` redireciona (301) para
`https://www.agencialupa.org/`[^lupa-robots-redirect]; qualquer coleta deve mirar o novo
domínio. O `robots.txt` do novo domínio libera `User-agent: *` para `/`, mas anexa um
`Content-Signal: search=yes, ai-train=no, use=reference` — um sinal recente (formato ainda
em adoção pela indústria) que reserva expressamente o direito de recusar treinamento de IA
mesmo quando o crawl técnico não é bloqueado. Em seguida, bloqueia por nome uma lista longa
de crawlers, incluindo `ClaudeBot`, `anthropic-ai`, `GPTBot`, `Google-Extended`,
`CCBot` e `Bytespider`[^lupa-robots]. Um bloco adicional, datado "2026-01" no próprio
arquivo, proíbe ainda `/?s=` e `/search` para qualquer agente[^lupa-robots].

Os Termos de Uso (atualizados em 4 de novembro de 2025) classificam o conteúdo como
protegido por direitos autorais, autorizam apenas "uso estritamente pessoal e não
comercial" e proíbem explicitamente, na cláusula 3.3, "utilizar softwares ou scripts para
extração de dados (scraping), automação ou mineração de dados"[^lupa-termos]. Reprodução,
adaptação, distribuição ou comercialização do conteúdo dependem de autorização prévia.

Um artigo de amostra não trouxe marcação `ClaimReview` nem paywall aparente[^lupa-artigo].

**Interpretação.** Lupa é a fonte com a barreira mais explícita: bloqueio nomeado de
crawlers de IA no `robots.txt` e proibição textual de scraping nos termos, sem alternativa
de API pública ou marcação estruturada de fact-checks. O `Content-Signal` recusa uso de
IA mesmo onde o crawl técnico é permitido — ou seja, mesmo coletar via um agente de
user-agent genérico, sem se identificar como bot de IA, entraria em conflito com o termo
publicado, não só com o `robots.txt`.

**Requer autorização humana.** Qualquer coleta sistemática do conteúdo da Lupa para este
projeto — mesmo limitada a poucas centenas de páginas, mesmo sem redistribuição — colide
com cláusula contratual explícita. Isso não é uma zona cinzenta de "ausência de regra":
é proibição escrita. Prosseguir exige contato prévio com a agência (e-mail
`lupa@lupa.news`, conforme cadastro no JSON-LD institucional[^lupa-schema]) e autorização
por escrito, ou decisão do orientador de excluir a Lupa do corpus.

## Aos Fatos (aosfatos.org)

**Fato observado.** O `robots.txt` não define regra para `User-agent: *`; lista, em vez
disso, um bloco extenso de crawlers nomeados (`GPTBot`, `ChatGPT-User`, `Google-Extended`,
`PerplexityBot`, `ClaudeBot`, `anthropic-ai`, `Bytespider`, `Claude-Web`, `Diffbot`,
`DeepSeekBot`, entre outros) com `Disallow: /` compartilhado[^af-robots]. Como não há
regra para `*`, um agente com user-agent próprio e não listado tecnicamente não é
bloqueado pelo protocolo `robots.txt` — mas ver a ressalva abaixo.

Os Termos de Uso proíbem, em linguagem quase idêntica à da Lupa, "conduzir atividade de
coleta de dados sistemática ou automatizada (inclusive, sem limitação, 'scraping',
mineração de dados, extração de dados e 'data harvesting')" sem consentimento expresso por
escrito, e vedam uso de "robôs, 'spider', 'crawler', 'scraper' ou outros meios ou
interfaces automatizadas"[^af-termos]. A licença concedida ao usuário é "pessoal,
mundial, intransferível, limitada, não passível de sublicenciamento, não exclusiva".

Sitemaps (`sitemap.xml`, com índice por seção) e um feed RSS (`/noticias/feed/`) estão
publicamente acessíveis[^af-sitemap]. Um artigo de amostra trouxe marcação `ClaimReview`
completa em JSON-LD, incluindo afiliação à International Fact-Checking Network[^af-artigo].
Não foi identificado paywall na amostra verificada.

**Interpretação.** O `robots.txt` da Aos Fatos é tecnicamente mais permissivo que o da
Lupa para um agente não identificado como bot de IA conhecido, mas isso é uma lacuna do
arquivo, não uma autorização. Os termos de uso proíbem a mesma atividade
(scraping/coleta automatizada) que o `robots.txt` deixa de nomear explicitamente para
agentes genéricos. A presença de `ClaimReview` estruturado é o diferencial mais relevante
para viabilidade técnica: permite, em tese, consumir os fact-checks por uma via oficial
de terceiro (Google Fact Check Tools API) em vez de coleta direta do site.

**Requer autorização humana.** A omissão de `User-agent: *` no `robots.txt` não pode ser
lida como "coleta liberada" — os termos de uso, que são o instrumento contratual, proíbem
a atividade de forma explícita e mais ampla que o protocolo técnico. Coleta sistemática
segue exigindo autorização por escrito, apesar da porta técnica aparentemente aberta.

## Estadão Verifica (estadao.com.br/estadao-verifica)

**Fato observado.** O Estadão Verifica é uma editoria dentro do domínio geral
`estadao.com.br`, não um site dedicado — as condições de uso são as do portal inteiro. O
`robots.txt` do domínio libera `User-agent: *` para a maior parte do site, com disallows
pontuais (arquivos de eleição, diretórios internos, feed raiz), e explicita
`Allow: /estadao-verifica`[^ed-robots]. Na sequência, bloqueia por nome `GPTBot`,
`ChatGPT-User`, `CCBot`, `Bytespider`, `OAI-SearchBot`, `ClaudeBot`, `PerplexityBot`,
`anthropic-ai` e `PetalBot` com `Disallow: /`; `Google-Extended` é bloqueado apenas em
`/opiniao/*`[^ed-robots].

Os Termos de Uso gerais do portal (`estadao.com.br/termo-de-uso`) são os mais explícitos
das três fontes quanto a mineração e IA: o item 3, xiv, proíbe "extrair, coletar, acessar
ou usar de forma automatizada os Conteúdos do Portal ou do Acervo Estadão, por meio de
processos, tais como, mas não limitados a mineração ou raspagem de dados, seja através de
robôs, web spiders ou scripts, sendo especialmente vedada a utilização dos Conteúdos para
desenvolvimento de softwares, treinamento de sistemas de aprendizado de máquina ou de
inteligência artificial"[^ed-termos]. Esse trecho nomeia diretamente o caso de uso deste
projeto (RAG/treinamento com sistemas de ML).

Há um documento separado, "Termos de Uso do Portal Estadão Conteúdo"
(`estadaoconteudo.com.br/servicos/termosdeuso.pdf`), que rege um serviço de licenciamento
comercial B2B distinto (conteúdo por assinatura paga, com login e tabela de preços) — não
é a via aplicável a este projeto e não altera os termos gerais do portal[^ed-conteudo-termos].

Sitemaps por dia e por seção e feeds RSS por editoria estão publicados no `robots.txt`.
Um artigo de amostra da editoria trouxe `ClaimReview` completo em JSON-LD (incluindo nota
de avaliação "Enganoso") e também os campos internos `"paywall":"ativo"` e
`"paywallStatus":"0"` no `dataLayer` da página — ou seja, o site mantém infraestrutura de
paywall ativa, e o artigo específico testado não estava bloqueado por ela no momento do
acesso[^ed-artigo].

**Interpretação.** O Estadão é o caso mais claro dos três: proibição textual explícita de
uso do conteúdo para treinar sistemas de aprendizado de máquina, o que cobre diretamente
qualquer pipeline de RAG que armazene ou processe o texto para inferência — não apenas
treinamento de pesos. A leitura restritiva da cláusula (falar em "treinamento") não deve
ser usada para justificar uso em RAG sem indexação de pesos: o mesmo item já veda,
antes disso, "extrair, coletar, acessar ou usar de forma automatizada" o conteúdo por
qualquer processo automatizado, o que cobre RAG independentemente da interpretação sobre
"treinamento".

Como o Estadão Verifica não é um produto separado, mas uma editoria do jornal, o paywall
geral do Estadão é uma variável por matéria: nada garante que a amostra de artigos que o
projeto viesse a usar estaria fora do paywall. Isso é uma observação técnica, não uma
inferência sobre intenção editorial — não investiguei quantos artigos do Verifica estão
efetivamente abertos.

**Requer autorização humana.** Mesmo limitando a coleta a metadados de `ClaimReview`
(que o próprio site publica para consumo por terceiros como o Google), usar o corpo do
texto do Estadão Verifica para RAG esbarra na proibição textual mais específica das três
fontes. Qualquer uso além do que o `ClaimReview` público expõe exige autorização por
escrito do Grupo Estado.

## Caminho comum às três fontes: Google Fact Check Tools API

**Fato observado.** A Google Fact Check Tools API expõe endpoints de busca de reivindicações
(`claims:search`) que indexam marcações `ClaimReview` publicadas publicamente pelos sites,
segundo a documentação oficial do Google[^google-fc-api]. Confirmei, por amostragem direta
nas páginas HTML, que Aos Fatos e Estadão Verifica publicam `ClaimReview` em JSON-LD nos
artigos verificados[^af-artigo][^ed-artigo]. Não confirmei o mesmo para a Lupa: o único
artigo de amostra verificado não trouxe essa marcação[^lupa-artigo] — isso é uma amostra de
tamanho um, não uma varredura do site inteiro, então não decide a questão para a Lupa.

**Interpretação.** Para Aos Fatos e Estadão, consumir os metadados estruturados de
fact-check (afirmação, avaliação, autor, data, URL) via essa API do Google é uma via mais
segura que raspar o HTML diretamente: os publishers optaram por expor esse dado em formato
estruturado voltado a consumo por terceiros. Ainda assim, `ClaimReview` normalmente carrega
metadados da checagem (afirmação, veredito), não o corpo integral do artigo — para o
texto completo da explicação, a barreira contratual descrita acima permanece.

**Requer autorização humana.** Não testei a API do Google com chave de projeto (fora do
escopo desta pesquisa) nem verifiquei a cobertura real por fonte — isso é uma
interpretação de viabilidade, não um fato observado sobre o conteúdo retornado. Decidir se
essa via cobre a necessidade do projeto (afirmação + veredito, sem o texto corrido da
checagem) é uma escolha de método a ser feita por quem define o corpus, não algo que esta
pesquisa resolve.

## Caso adverso: bloqueio por robots/termos, conteúdo dinâmico, paywall

- **Bloqueio por termos de uso.** As três fontes proíbem scraping/coleta automatizada em
  seus termos de uso, independentemente do que o `robots.txt` técnico permite. Não contornei
  esse controle em nenhum momento desta pesquisa: toda verificação usou requisições pontuais
  de leitura (menos de 20 por site), sem repetição sistemática, e nenhuma tentativa de
  autenticação, burla de paywall ou alteração de user-agent para se passar por navegador
  humano além do necessário para evitar bloqueio genérico por ausência de user-agent.
- **Conteúdo dinâmico.** As páginas React/Next do Estadão carregam parte do estado em
  `dataLayer` JSON embutido no HTML server-rendered, o que permitiu leitura sem executar
  JavaScript. Não testei se todo o conteúdo (comentários, elementos interativos) depende de
  hidratação client-side — isso é uma lacuna da pesquisa, não uma afirmação de que o site é
  totalmente estático.
- **Paywall.** Confirmado como infraestrutura ativa no Estadão (campo `paywall:"ativo"` no
  `dataLayer`); não confirmado nos outros dois. Alternativa sem contornar controle: usar
  apenas artigos que o próprio site sinaliza como abertos (`paywallStatus:"0"` ou
  equivalente), ou negociar acesso via Estadão Conteúdo — o que volta a exigir autorização
  humana e orçamento, fora do escopo desta pesquisa.

## Recomendações (caminhos viáveis, não autorização)

Estas são sugestões de caminho, não uma autorização para agir. Nenhuma delas dispensa a
decisão humana descrita nas seções acima.

1. **Não coletar por scraping direto de nenhuma das três fontes sem autorização por
   escrito.** As três proíbem a atividade em termos de uso vigentes; a ausência de bloqueio
   técnico equivalente no `robots.txt` da Aos Fatos não supre essa exigência contratual.
2. **Escrever para as três agências pedindo autorização de uso acadêmico, sem fins
   comerciais, com citação de fonte.** Todas têm contato institucional público (Lupa:
   `lupa@lupa.news`[^lupa-schema]; Aos Fatos: `ouvidoria@aosfatos.org`[^af-artigo]; Estadão:
   via formulário/ouvidoria do portal). Esse é o caminho que resolve a questão de forma
   limpa, mas depende de resposta e prazo fora do controle do projeto.
3. **Investigar a cobertura real da Google Fact Check Tools API para as três fontes antes de
   descartar essa via.** Se a API cobrir afirmação + veredito + data com qualidade
   suficiente para o experimento, ela evita o problema de origem por completo — mas isso
   exige uma segunda rodada de investigação técnica (chave de API, teste de cobertura),
   que está fora do escopo desta pesquisa.
4. **Se autorização for negada ou não vier a tempo, revisar o corpus do experimento com o
   orientador** — inclusive a hipótese de restringir a análises de fontes com termos mais
   permissivos, ou fontes que ofereçam explicitamente um caminho de dados aberto (parcerias
   de pesquisa, datasets publicados por essas agências, se existirem — não verificado nesta
   pesquisa).

## Verificação de acessibilidade das URLs citadas

Todas as URLs abaixo retornaram HTTP 200 em 2026-08-28 (`curl -A "Mozilla/5.0" -L`):

- `https://www.agencialupa.org/robots.txt`
- `https://www.agencialupa.org/termos-de-uso/`
- `https://www.agencialupa.org/sobre-a-lupa/`
- `https://www.agencialupa.org/wp-content/sitemaps/posts/page-sitemap-index.xml`
- `https://www.aosfatos.org/robots.txt`
- `https://www.aosfatos.org/termos-de-uso/`
- `https://www.aosfatos.org/politica-editorial/`
- `https://www.aosfatos.org/politica-ia/`
- `https://www.aosfatos.org/sitemap.xml`
- `https://www.aosfatos.org/noticias/feed/`
- `https://www.estadao.com.br/robots.txt`
- `https://www.estadao.com.br/termo-de-uso/`
- `https://www.estadao.com.br/estadao-verifica/`
- `https://www.estadaoconteudo.com.br/servicos/termosdeuso.pdf`
- `https://developers.google.com/fact-check/tools/api`

O domínio antigo `https://lupa.uol.com.br/robots.txt` retorna HTTP 301 para
`https://www.agencialupa.org/robots.txt` — registrado como fato, não como falha de acesso.

## Não verificado / fora do escopo desta pesquisa

- Cobertura real (número de checagens, completude de metadados) da Google Fact Check Tools
  API para cada uma das três fontes.
- Existência de datasets ou parcerias de pesquisa acadêmica já oferecidos por essas agências
  fora do site público (não pesquisado).
- Confirmação de que `Google-Extended` bloqueado apenas em `/opiniao/*` no robots do Estadão
  não afeta a editoria Verifica — a checagem de fatos não está sob `/opiniao/`, então a
  leitura direta do arquivo já responde isso, mas não testei o comportamento de crawlers
  reais além da leitura do texto do `robots.txt`.
- Amostragem da Lupa foi de um único artigo para `ClaimReview`/paywall; não é conclusiva
  sobre o site inteiro.
- Aconselhamento jurídico sobre a Lei de Direitos Autorais brasileira ou sobre bases legais
  de tratamento de dados — fora do escopo desta pesquisa por instrução do ticket.

[^lupa-robots]: Agência Lupa, `robots.txt`, https://www.agencialupa.org/robots.txt, acesso em 2026-08-28.
[^lupa-robots-redirect]: Agência Lupa, redirecionamento 301 do domínio antigo, https://lupa.uol.com.br/robots.txt → https://www.agencialupa.org/robots.txt, acesso em 2026-08-28.
[^lupa-termos]: Agência Lupa, "Termos de Uso", https://www.agencialupa.org/termos-de-uso/, última atualização declarada 4 de novembro de 2025, acesso em 2026-08-28.
[^lupa-schema]: Agência Lupa, dados institucionais em JSON-LD (`NewsMediaOrganization`), https://www.agencialupa.org/termos-de-uso/, acesso em 2026-08-28.
[^lupa-sitemap]: Agência Lupa, índice de sitemaps, https://www.agencialupa.org/wp-content/sitemaps/posts/page-sitemap-index.xml, acesso em 2026-08-28.
[^lupa-artigo]: Agência Lupa, artigo de amostra, https://www.agencialupa.org/eleicoes/2026/08/27/reportagem-da-globo-nao-liga-flavio-bolsonaro-a-desvio-de-verbas-da-saude/, acesso em 2026-08-28.
[^af-robots]: Aos Fatos, `robots.txt`, https://www.aosfatos.org/robots.txt, acesso em 2026-08-28.
[^af-termos]: Aos Fatos, "Termos de Uso", https://www.aosfatos.org/termos-de-uso/, acesso em 2026-08-28.
[^af-sitemap]: Aos Fatos, índice de sitemap e feed de notícias, https://www.aosfatos.org/sitemap.xml e https://www.aosfatos.org/noticias/feed/, acesso em 2026-08-28.
[^af-artigo]: Aos Fatos, artigo de amostra com marcação `ClaimReview`, https://www.aosfatos.org/noticias/tse-preso-eleicoes-2026/, acesso em 2026-08-28.
[^ed-robots]: Estadão, `robots.txt`, https://www.estadao.com.br/robots.txt, acesso em 2026-08-28.
[^ed-termos]: Estadão, "Termo de Uso", https://www.estadao.com.br/termo-de-uso/, acesso em 2026-08-28.
[^ed-conteudo-termos]: S.A. "O Estado de S. Paulo" (OESP), "Condições Gerais de Licenciamento de Conteúdo On-line" (Estadão Conteúdo, v.final 05.10.16), https://www.estadaoconteudo.com.br/servicos/termosdeuso.pdf, acesso em 2026-08-28.
[^ed-artigo]: Estadão Verifica, artigo de amostra com marcação `ClaimReview` e campos de paywall, https://www.estadao.com.br/estadao-verifica/fechamentos-de-agencias-de-banco-e-de-lojas-de-rede-varejista-nao-ilustram-crise-na-economia/, acesso em 2026-08-28.
[^google-fc-api]: Google for Developers, "Fact Check Tools API", https://developers.google.com/fact-check/tools/api, acesso em 2026-08-28.
