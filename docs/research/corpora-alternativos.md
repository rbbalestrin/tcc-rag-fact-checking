# Corpora alternativos com licença compatível

- Ticket: WF-018
- Data de acesso de todas as fontes citadas: 2026-08-28
- Método: leitura direta de repositórios oficiais (GitHub, Hugging Face), artigos
  primários (arXiv, ACL Anthology, SBC, Springer) e arquivos `LICENSE` via GitHub
  API. Nenhum dataset grande foi baixado; nenhum site foi raspado.

## Como ler este documento

Cada candidato separa três tipos de conteúdo, na mesma convenção de
`fontes-brasileiras.md`:

- **Fato observado.** O que a fonte primária (repositório, artigo, arquivo de
  licença) diz, com URL e data de acesso.
- **Interpretação.** Leitura minha do que isso implica para uso como corpus.
- **Requer autorização humana.** Ponto em que a decisão cabe ao orientador ou
  a quem define o corpus, não a esta pesquisa.

## Distinção central: detecção de fake news x fact verification

Os candidatos abaixo respondem a duas tarefas diferentes, e confundi-las
distorce qualquer avaliação.

- **Detecção de fake news** classifica um artigo ou mensagem inteira como
  falsa ou verdadeira, sem estrutura de alegação isolada nem evidência
  associada. É um problema de classificação de documento. Fake.Br, FakeRecogna
  e FakeWhatsApp.Br são desse tipo.
- **Fact verification** (checagem de fatos) isola uma alegação pontual,
  associa evidência (o corpo da checagem, ou pelo menos a fonte) e atribui um
  veredito em escala de veracidade. É o formato que corresponde ao problema do
  TCC: avaliar RAG na checagem automatizada. FACTCK.BR, X-Fact e MultiClaim
  são desse tipo, com graus diferentes de evidência textual publicada.

Um dataset de detecção de fake news pode servir como dado auxiliar (pré-treino,
teste de robustez de classificador), mas não substitui um corpus de alegação
mais evidência para avaliar RAG em checagem de fatos.

## Tabela comparativa

| Candidato | Tarefa | Cobertura PT-BR | Evidência publicada | Licença | Utilidade |
|---|---|---|---|---|---|
| FACTCK.BR | Fact verification | Sim (Aos Fatos, Lupa, Truco) | `reviewBody` completo | MIT no repositório do código/dados; conteúdo subjacente é de terceiros (ver caso adverso) | Avaliação; auxiliar para RAG com ressalva |
| X-Fact (subconjunto `pt`) | Fact verification | Parcial: Lupa (treino), Aos Fatos (só zero-shot), Polígrafo é PT-PT | Não, só alegação, veredito e metadados, sem corpo da checagem | MIT | Avaliação de veracidade; não serve para RAG (sem evidência) |
| MultiClaim (kinit-sk) | Claim matching / retrieval | Presente, mas não quantificada para `pt-BR` especificamente nesta pesquisa | Alegação, título e URL da checagem; não o corpo integral | Código GPL-3.0; dataset é acesso restrito, uso apenas em pesquisa, mediante pedido | Auxiliar para retrieval; não confirmado para RAG por falta de corpo textual |
| Fake.Br-Corpus | Detecção de fake news | Sim (BR) | Não (artigo inteiro, sem alegação isolada) | Ausente, nenhum arquivo `LICENSE` no repositório | Auxiliar apenas; licença ausente bloqueia uso além de citação acadêmica |
| FakeRecogna / FakeRecogna 2.0 | Detecção de fake news | Sim (BR) | Não | Ambígua: cartão do Hugging Face declara MIT, repositório GitHub não tem `LICENSE` (ver caso adverso) | Auxiliar apenas, condicionado à confirmação da licença |
| FakeWhatsApp.Br | Detecção de fake news / desinformação | Sim (BR, WhatsApp) | Não | GPL-3.0 no repositório | Auxiliar apenas (dado de rede social, não de checagem) |
| COVID19.BR | Detecção de desinformação | Sim (BR, WhatsApp) | Não | Não localizada: artigo diz "público", mas nenhum repositório ou arquivo de licença foi encontrado (ver caso adverso) | Não autorizado até confirmação; tratar como indisponível |
| ClaimPT | Detecção de alegação (claim detection, não veracidade) | Não, português europeu (fonte: agência LUSA) | Não é esse o objetivo do dataset | CC-BY-NC-ND 4.0; conjunto completo exige Data Use Agreement | Auxiliar apenas, e só se o projeto aceitar português europeu como dado de treino de detector de alegação |
| Google Fact Check Tools API (via ClaimReview) | Fact verification (metadados) | Sim, para Aos Fatos e Estadão (confirmado em WF-001); não confirmado para Lupa | Normalmente só alegação + veredito, não o corpo da checagem | Depende dos termos de cada publisher que expõe `ClaimReview`; API do Google tem termos próprios não testados nesta pesquisa | Caminho técnico, não uma fonte nova; já registrado em WF-001, repetido aqui só como referência cruzada |

## FACTCK.BR

**Fato observado.** O repositório `jghm-f/FACTCK.BR` traz um arquivo `LICENSE`
com o texto padrão da licença MIT, copyright 2019 jghm-f[^factckbr-license].
O dataset é uma tabela de 1.309 linhas com 9 colunas: URL, autor
(agência), data, alegação (`claimReviewed`), corpo da checagem
(`reviewBody`), título, valor e escala da nota, e rótulo textual, extraída de
marcações `ClaimReview` publicadas por Aos Fatos, Lupa e Truco[^factckbr-repo].
O trabalho foi publicado no WebMedia 2019[^factckbr-repo].

**Interpretação.** É o candidato mais alinhado à tarefa do TCC: alegação mais
evidência textual mais veredito, em português brasileiro, com licença MIT
declarada explicitamente no repositório que hospeda os dados. Mas a licença
MIT aqui cobre o trabalho de curadoria e o script de coleta do autor do
repositório. Não é uma licença emitida pelas agências de checagem
(Aos Fatos, Lupa, Truco) sobre o texto que elas escreveram e publicaram. A
pesquisa WF-001 já registrou que Aos Fatos e Lupa proíbem scraping e coleta
automatizada em seus termos de uso, independentemente do que um terceiro
declare sobre os dados que redistribui.

**Requer autorização humana.** Usar o `reviewBody` (corpo da checagem) do
FACTCK.BR para treinar ou avaliar RAG expõe o mesmo problema de origem já
descrito em WF-001, um passo removido: o repositório de terceiro redistribui
conteúdo cuja fonte original proíbe exatamente esse uso. A licença MIT do
repositório não é evidência de que Aos Fatos e Lupa autorizaram a
redistribuição do `reviewBody`. Antes de adotar como corpus principal, é
preciso confirmar com o mantenedor do repositório se ele obteve autorização
das agências, ou tratar apenas os campos de metadado (alegação, veredito, URL,
data) como seguros, sem o corpo da checagem.

## X-Fact (subconjunto português)

**Fato observado.** O repositório `utahnlp/x-fact` tem `LICENSE` MIT,
copyright 2021 Utah NLP[^xfact-license]. A Tabela 6 do artigo original (ACL
2021) lista três fontes rotuladas `pt`: `piaui.folha.uol.com.br` (Lupa, no
conjunto de treino), `poligrafo.sapo.pt` (Portugal, no conjunto de treino) e
`aosfatos.org` (Brasil, presente **apenas** no conjunto zero-shot α3, não no
treino)[^xfact-paper]. O dataset publica alegação, rótulo de veracidade em
sete categorias, autor da alegação, fonte, data da alegação e data da
checagem; não publica o corpo da checagem[^xfact-paper].

**Interpretação.** A cobertura em português mistura duas variantes: Lupa é
Brasil, Polígrafo é Portugal. Isso significa que qualquer trabalho de
treinamento ou avaliação em X-Fact precisa filtrar por fonte, não só por
código de idioma `pt`, para isolar português brasileiro. A ausência de corpo
de checagem no dataset original torna X-Fact inadequado como corpus de RAG
(não há o texto que o RAG recuperaria); serve como conjunto de avaliação de
classificação de veracidade a partir da alegação isolada, com metadado.

**Requer autorização humana.** Não é necessária autorização adicional para o
uso do dataset em si (licença MIT, dados já publicados pelos autores
academicamente), mas o uso do subconjunto Aos Fatos dentro de X-Fact segue
sujeito à mesma ressalva de proveniência do FACTCK.BR. Aqui a ressalva é
mitigada pelo fato de que X-Fact não redistribui o corpo do texto, só
alegação e metadado.

## MultiClaim (kinit-sk)

**Fato observado.** O repositório `kinit-sk/multiclaim` tem `LICENSE`
GPL-3.0[^multiclaim-license]. O README não inclui os arquivos de dados
(três `.csv`) no próprio repositório: eles precisam ser copiados
manualmente para `drive/datasets/ours`, sem instrução de origem no README
público[^multiclaim-readme]. O artigo associado (EMNLP 2023, "Multilingual
Previously Fact-Checked Claim Retrieval") descreve um dataset de 205.751
checagens em 39 idiomas mais 28.092 publicações em redes sociais em 27
idiomas, publicado para uso em pesquisa e com acesso mediante
pedido[^multiclaim-search]. Português aparece entre os idiomas mais
frequentes no corpus, atrás de inglês, hindi e espanhol[^multiclaim-search].

**Interpretação.** Este é um recurso de recuperação de alegação (claim
matching), não de fact verification com veredito: o objetivo é encontrar,
dado um post, qual checagem já publicada corresponde a ele. Isso é adjacente
ao problema do TCC (recuperação), mas não fornece diretamente pares
alegação-evidência-veredito em português brasileiro sem trabalho adicional de
filtragem, e não fornece o corpo integral das checagens (só título, alegação e
URL, pelo que a documentação disponível declara).

**Requer autorização humana.** O acesso aos três arquivos CSV não está
documentado publicamente nesta pesquisa: não localizei um formulário de
pedido de acesso nem confirmação de que a cobertura em português é
majoritariamente brasileira. Esses dois pontos ficam como não verificados.
Qualquer decisão de uso exige contato direto com os autores (KInIT) para
confirmar termos de acesso e cobertura de idioma antes de comprometer tempo do
projeto.

## Fake.Br-Corpus

**Fato observado.** O repositório `roneysco/Fake.br-Corpus` não tem arquivo
`LICENSE`: a chamada à API do GitHub para licença retornou 404[^fakebr-404].
O corpus tem 7.200 instâncias de notícias verdadeiras e falsas em português
brasileiro, alinhadas em pares, publicado no PROPOR 2018[^fakebr-readme]. O
README pede citação acadêmica, mas não declara termos de uso ou
redistribuição[^fakebr-readme].

**Interpretação.** É um corpus de detecção de fake news (classificação de
artigo inteiro), não de fact verification: não tem alegação isolada nem
evidência. Ausência de licença não é permissão implícita. Por padrão, a
legislação de direitos autorais reserva todos os direitos ao autor na
ausência de licença explícita, o que o próprio ticket já assume como
princípio.

**Requer autorização humana.** Uso além de inspeção acadêmica exige contato
com os autores para obter uma licença explícita, ou decisão do orientador de
aceitar o risco de um dataset amplamente citado na literatura, mas sem termos
de uso publicados.

## FakeRecogna / FakeRecogna 2.0

**Fato observado.** O repositório `Gabriel-Lino-Garcia/FakeRecogna` não tem
`LICENSE` (404 na API do GitHub)[^fakerecogna-404]. O cartão do dataset no
Hugging Face (`recogna-nlp/FakeRecogna`) declara `license: mit` nos metadados
YAML[^fakerecogna-hf]. O dataset tem 11.902 amostras balanceadas (fake e
real), coletadas de seis agências de checagem e portais de notícia
brasileiros, com seis categorias temáticas[^fakerecogna-hf].

**Interpretação.** Este é o caso adverso central desta pesquisa: uma
distribuição (Hugging Face) declara MIT, a distribuição irmã (GitHub, mesmo
grupo de pesquisa) não declara licença nenhuma. As duas apontam para o mesmo
dataset, mas dão sinais contraditórios sobre o que é permitido fazer com ele.
Nenhuma das duas páginas é o artigo original (SciTePress, "FakeRecogna: A New
Brazilian Corpus for Fake News Detection", 2022) publicando os termos; não
confirmei o texto do artigo quanto a isso.

**Requer autorização humana.** Tratar como não autorizado até confirmação.
A declaração MIT no Hugging Face pode ser um metadado adicionado
informalmente pelos mantenedores sem correspondência a uma decisão de
licenciamento documentada. Não é suficiente para presumir permissão de uso
irrestrito, especialmente porque o próprio conteúdo (artigos de notícia
integrais) tem autoria de terceiros (G1, UOL, Extra, seis agências de
checagem), da mesma forma que o Fake.Br-Corpus.

## FakeWhatsApp.Br

**Fato observado.** O repositório `cabrau/FakeWhatsApp.Br` declara licença
GPL-3.0[^fakewhatsapp-repo]. O corpus reúne mensagens de grupos públicos de
WhatsApp durante a eleição presidencial brasileira de 2018, anonimizadas
(remoção de números de telefone), rotuladas como contendo ou não
desinformação[^fakewhatsapp-repo].

**Interpretação.** É desinformação em contexto de rede social, não checagem
de fatos: sem alegação isolada, sem evidência, sem veredito de agência. A
anonimização declarada reduz risco de dado pessoal, mas não resolve a
ausência de estrutura de alegação-evidência necessária para o problema do
TCC. Serve, no máximo, como dado auxiliar para avaliar robustez de um
classificador de desinformação fora do domínio de checagem formal.

**Requer autorização humana.** Nenhuma pendência de licença: GPL-3.0 é
explícita. A pendência é de adequação ao escopo do projeto, uma decisão de
método, não desta pesquisa.

## COVID19.BR

**Fato observado.** O artigo (SBC, III Dataset Showcase Workshop, 2021)
descreve o COVID19.BR como um dataset "público", com 228.061 mensagens de
WhatsApp em português brasileiro sobre a pandemia, anonimizado e
rotulado[^covid19br-search]. Não localizei um repositório oficial (GitHub,
Zenodo ou outro) com arquivo de licença associado a esse dataset nesta
pesquisa: as buscas retornaram apenas o artigo e citações de terceiros, sem
um link de distribuição com termos explícitos.

**Interpretação.** Este é o segundo caso adverso desta pesquisa, no formato
descrito no ticket: o texto do artigo caracteriza o dataset como público, mas
não encontrei o arquivo distribuído nem uma licença verificável que
acompanhe essa afirmação. "Público" na prosa de um artigo não é uma licença.
É uma alegação sem instrumento de verificação localizado.

**Requer autorização humana.** Tratar como não autorizado até confirmação.
Antes de qualquer uso, é preciso localizar a distribuição oficial (contato
com os autores, ou repositório que esta pesquisa não encontrou) e verificar
se ela vem acompanhada de termos de licença explícitos, sem presumir
disponibilidade a partir da palavra "público" no texto do artigo.

## ClaimPT

**Fato observado.** O repositório `LIAAD/ClaimPT` declara CC-BY-NC-ND 4.0.
Uma amostra de 20 artigos está disponível publicamente; o conjunto completo
(1.308 artigos, 6.875 anotações) exige um Data Use Agreement e é distribuído
via DOI[^claimpt-repo]. Os artigos vêm de um acordo oficial com a agência de
notícias LUSA: português europeu, não brasileiro[^claimpt-repo].

**Interpretação.** ClaimPT é o dataset mais rigorosamente licenciado desta
lista (CC explícita, DUA formal, parceria declarada com o detentor dos
direitos), mas resolve um problema diferente do da checagem: detecção de
alegação em texto jornalístico corrido, não veracidade nem evidência. E o
português é europeu, não brasileiro. A diferença lexical e de registro entre
PT-PT e PT-BR é relevante para qualquer modelo treinado ou avaliado com esse
material, especialmente em um corpus pequeno.

**Requer autorização humana.** O DUA é o instrumento correto para acesso ao
conjunto completo, sem ambiguidade. A decisão cabível ao projeto é se um
recurso de claim detection em PT-PT vale o esforço do DUA dado que o escopo
do TCC é PT-BR.

## Cobertura de português brasileiro

Só três candidatos têm cobertura documentada e majoritariamente brasileira
com alegação isolada: FACTCK.BR (Aos Fatos, Lupa, Truco), o subconjunto Lupa
de X-Fact, e, com evidência mais fraca de proporção, o componente
`aosfatos.org` de X-Fact (restrito ao conjunto zero-shot) e o corpus
MultiClaim (proporção de português não quantificada nesta pesquisa). O
único candidato de checagem explicitamente europeu é ClaimPT. Os candidatos
de detecção de fake news (Fake.Br, FakeRecogna, FakeWhatsApp.Br, COVID19.BR)
são todos brasileiros, mas não carregam estrutura de alegação-evidência.

## Presença de evidência

Apenas o FACTCK.BR publica o corpo textual da checagem (`reviewBody`), o
único candidato desta lista que, tecnicamente, poderia alimentar um corpus de
RAG sem trabalho adicional de coleta. X-Fact e MultiClaim publicam alegação e
metadado, mas não o texto de evidência integral; servem para avaliação de
classificação ou de recuperação de alegação equivalente, não para RAG sobre o
corpo da checagem. Os datasets de detecção de fake news não têm noção de
evidência: o rótulo é sobre o artigo inteiro, não sobre uma alegação
verificável dentro dele.

## Risco de vazamento

Um risco específico destes candidatos, ainda não coberto por WF-002:
FACTCK.BR e o componente `aosfatos.org` de X-Fact usam exatamente as mesmas
três agências (Aos Fatos, Lupa e, no caso do FACTCK.BR, Truco) cujo acesso
direto está bloqueado por termos de uso segundo WF-001. Se o projeto decidir,
no futuro, negociar autorização de coleta direta dessas agências para
construir uma base de teste própria, usar FACTCK.BR ou X-Fact/Aos Fatos como
corpus de treino ou RAG na mesma pesquisa cria sobreposição de fonte: o texto
que o sistema recupera pode ser textualmente idêntico ou muito próximo ao
texto que uma base de teste construída depois, a partir da mesma agência,
usaria como referência. Isso é uma forma adicional de vazamento por fonte
compartilhada, paralela às quatro formas já mapeadas em WF-002. A decisão de
protocolo precisa considerar isso ao escolher, entre os candidatos aqui, qual
entra como corpus de RAG e qual entra como conjunto de teste, para não usar a
mesma agência dos dois lados.

## Plano de contingência em camadas

Isto é uma sugestão de caminho, não uma autorização de uso. A decisão sobre
qual camada acionar, e quando, cabe a quem define o corpus.

1. **Camada 1: confirmar proveniência do FACTCK.BR.** Antes de qualquer
   outra coisa, contatar o mantenedor do repositório (ou, na falta de
   resposta, Aos Fatos, Lupa e Truco diretamente, no mesmo movimento já
   recomendado em WF-001) para confirmar se a redistribuição do `reviewBody`
   tem autorização das agências de origem. Se confirmada, este é o candidato
   mais forte da lista para RAG em português brasileiro.
2. **Camada 2: X-Fact como conjunto de avaliação, não como corpus de RAG.**
   Usar o subconjunto Lupa (treino) e Aos Fatos (zero-shot) de X-Fact para
   avaliar classificação de veracidade a partir da alegação, filtrando
   explicitamente Polígrafo (PT-PT) fora de qualquer análise rotulada como
   português brasileiro. Não depende de autorização adicional (MIT, dados já
   publicados academicamente).
3. **Camada 3: MultiClaim como candidato secundário de retrieval.** Somente
   se a Camada 1 falhar ou for insuficiente em volume, contatar KInIT para
   confirmar termos de acesso e proporção real de português brasileiro antes
   de investir tempo em integração.
4. **Camada 4: datasets de detecção de fake news como dado auxiliar de
   robustez.** Fake.Br-Corpus (com citação, sem uso comercial nem
   redistribuição, dada a ausência de licença), FakeRecogna (só após resolver
   a contradição de licença entre GitHub e Hugging Face) e FakeWhatsApp.Br
   (licença clara) servem para testar se um pipeline de checagem se comporta
   de forma sensata fora do domínio de checagem formal, não para treinar ou
   avaliar RAG diretamente.
5. **Camada 5: se nenhuma camada anterior render corpus suficiente, devolver
   ao orientador.** Revisar com o orientador se o projeto aceita escopo
   menor, se vale negociar autorização direta com as três agências
   brasileiras (caminho já apontado em WF-001) com prazo alocado antes da
   entrega de 23/11/2026, ou se um corpus misto PT-BR/PT-PT (aceitando
   ClaimPT via DUA) é aceitável dada a limitação de tempo.

## Não verificado / fora do escopo desta pesquisa

- Proporção exata de português brasileiro dentro do MultiClaim: a fonte
  primária disponível não quantifica isso por variante de português, só por
  idioma agregado.
- Processo formal de pedido de acesso ao MultiClaim (formulário, prazo,
  critério de aprovação); não localizado nesta pesquisa.
- Texto integral do artigo original do FakeRecogna (SciTePress 2022) quanto a
  termos de licença; só os metadados de repositório foram verificados.
- Localização de um repositório oficial para o COVID19.BR; as buscas não
  encontraram um. Isso não confirma que ele não existe, só que não foi
  encontrado nesta pesquisa.
- Teste de acesso real à Google Fact Check Tools API; WF-001 já registrou
  isso como pendente e não foi repetido aqui.
- Escolha final do corpus, edição do mapa ou dos tickets; fora do escopo
  desta pesquisa por instrução do ticket.

## Verificação de acessibilidade das URLs citadas

Todas as URLs abaixo foram acessadas com sucesso (HTTP 200 ou conteúdo válido
retornado) em 2026-08-28:

- `https://github.com/jghm-f/FACTCK.BR`
- `https://raw.githubusercontent.com/jghm-f/FACTCK.BR/master/LICENSE`
- `https://github.com/roneysco/Fake.br-Corpus`
- `https://github.com/Gabriel-Lino-Garcia/FakeRecogna`
- `https://huggingface.co/datasets/recogna-nlp/FakeRecogna`
- `https://github.com/kinit-sk/multiclaim`
- `https://raw.githubusercontent.com/kinit-sk/multiclaim/main/README.md`
- `https://github.com/LIAAD/ClaimPT`
- `https://github.com/utahnlp/x-fact`
- `https://raw.githubusercontent.com/utahnlp/x-fact/main/README.md`
- `https://arxiv.org/pdf/2106.09248`
- `https://github.com/cabrau/FakeWhatsApp.Br`
- `https://arxiv.org/abs/2601.19490`
- `https://arxiv.org/abs/2503.22280`

A API do GitHub retornou HTTP 404 para consultas de licença em
`roneysco/Fake.br-Corpus` e `Gabriel-Lino-Garcia/FakeRecogna`, registrado
como fato (ausência de arquivo `LICENSE`), não como falha de acesso.

[^factckbr-license]: jghm-f, `FACTCK.BR`, arquivo `LICENSE`, https://raw.githubusercontent.com/jghm-f/FACTCK.BR/master/LICENSE, acesso em 2026-08-28.
[^factckbr-repo]: jghm-f, `FACTCK.BR`, README e `FACTCKBR.tsv`, https://github.com/jghm-f/FACTCK.BR, acesso em 2026-08-28.
[^xfact-license]: utahnlp, `x-fact`, arquivo `LICENSE`, https://github.com/utahnlp/x-fact (via API do GitHub), acesso em 2026-08-28.
[^xfact-paper]: Ashim Gupta, Vivek Srikumar, "X-FACT: A New Benchmark Dataset for Multilingual Fact Checking", ACL 2021, Tabela 1 e Tabela 6, https://arxiv.org/pdf/2106.09248, acesso em 2026-08-28.
[^multiclaim-license]: kinit-sk, `multiclaim`, arquivo `LICENSE` (GPL-3.0), https://github.com/kinit-sk/multiclaim, acesso em 2026-08-28.
[^multiclaim-readme]: kinit-sk, `multiclaim`, README, https://raw.githubusercontent.com/kinit-sk/multiclaim/main/README.md, acesso em 2026-08-28.
[^multiclaim-search]: Panchendrarajan et al., "Multilingual Previously Fact-Checked Claim Retrieval", EMNLP 2023, resumo de busca sobre https://arxiv.org/abs/2305.07991, acesso em 2026-08-28.
[^fakebr-404]: roneysco/Fake.br-Corpus, resposta 404 da API de licença do GitHub, `https://api.github.com/repos/roneysco/Fake.br-Corpus/license`, acesso em 2026-08-28.
[^fakebr-readme]: roneysco, `Fake.br-Corpus`, README, https://github.com/roneysco/Fake.br-Corpus/blob/master/README.md, acesso em 2026-08-28.
[^fakerecogna-404]: Gabriel-Lino-Garcia/FakeRecogna, resposta 404 da API de licença do GitHub, `https://api.github.com/repos/Gabriel-Lino-Garcia/FakeRecogna/license`, acesso em 2026-08-28.
[^fakerecogna-hf]: recogna-nlp, `FakeRecogna`, cartão do dataset (metadados YAML), https://huggingface.co/datasets/recogna-nlp/FakeRecogna, acesso em 2026-08-28.
[^fakewhatsapp-repo]: cabrau, `FakeWhatsApp.Br`, README e licença declarada, https://github.com/cabrau/FakeWhatsApp.Br, acesso em 2026-08-28.
[^covid19br-search]: Martins, Cabral, Mourão, de Sá, Monteiro, Machado, "COVID19.BR: A Dataset of Misinformation about COVID-19 in Brazilian Portuguese WhatsApp Messages", III Dataset Showcase Workshop, SBC, 2021, https://sol.sbc.org.br/index.php/dsw/article/download/17422/17258/, acesso em 2026-08-28.
[^claimpt-repo]: LIAAD, `ClaimPT`, README e licença declarada (CC-BY-NC-ND 4.0), https://github.com/LIAAD/ClaimPT, acesso em 2026-08-28.
