# Desenhos experimentais sem vazamento entre base e teste

Pergunta orientadora (WF-002): quais desenhos de avaliação, apoiados por
literatura e benchmarks primários de checagem de fatos e RAG, evitam que o
sistema recupere no corpus a própria checagem usada como resposta de
referência?

## 1. Quatro problemas distintos, não um só

A literatura trata "vazamento" como guarda-chuva para pelo menos quatro
mecanismos que exigem controles diferentes.

**Vazamento de rótulo.** O rótulo (ou a evidência que o justifica) está
acessível no material que o sistema recupera para decidir sobre esse mesmo
rótulo. É o problema central do ticket: se o corpus de recuperação contém a
checagem de fatos que originou o rótulo do item de teste, o sistema pode
"colar" em vez de verificar. O FEVER, construído a partir de sentenças da
Wikipedia alteradas e depois verificadas contra o artigo de origem, ilustra a
vulnerabilidade contrária, de viés só-pela-alegação: Schuster et al.
mostraram que um classificador que ignora a evidência e olha apenas o texto
da alegação já acerta acima do acaso no FEVER, porque padrões sintáticos
(negação correlacionada com "refuted") vazam o rótulo pela própria alegação
([Get Your Vitamin C! Robust Fact Verification with Contrastive Evidence](https://aclanthology.org/2021.naacl-main.52/),
Schuster, Fisch e Barzilay, NAACL 2021; DOI
[10.18653/v1/2021.naacl-main.52](https://doi.org/10.18653/v1/2021.naacl-main.52)).
VitaminC responde com pares de evidência quase idênticos em texto, mas com
rótulos opostos, forçando o modelo a usar a evidência de fato.

**Sobreposição textual (paráfrase e near-duplicate).** Um item de teste e um
item de base compartilham conteúdo quase literal, com reformulação leve,
tradução ou edição de data/número. Detecção por hash exato falha aqui porque
o texto não é idêntico byte a byte.

**Contaminação temporal.** A evidência usada para checar uma alegação foi
publicada depois da alegação (vazamento retrospectivo) ou o modelo já viu,
durante pré-treinamento, fatos posteriores ao corte de conhecimento
declarado, invalidando a suposição de que a checagem testa raciocínio e não
memória. O AVeriTeC nomeia esse problema explicitamente como "temporal leak":
evidência que pós-data a alegação, e o corrige coletando evidência da web
anterior à alegação, com processo de anotação em múltiplas rodadas
([AVeriTeC: A Dataset for Real-world Claim Verification with Evidence from
the Web](https://arxiv.org/abs/2305.13117), Schlichtkrull et al., NeurIPS
2023 Datasets and Benchmarks; arXiv:2305.13117).

**Memorização paramétrica.** Independentemente do corpus de recuperação, o
modelo de linguagem já armazenou o fato nos pesos durante pré-treinamento, e
responde corretamente mesmo com recuperação desligada ou com um corpus vazio
— o que invalida qualquer conclusão sobre o efeito do RAG. Trabalho recente
sobre benchmarks de RAG chama isso de "knowledge leakage": casos em que a
tarefa é solúvel sem recuperação, agravado porque benchmarks reutilizados
para treino ficam absorvidos nos parâmetros do modelo com o tempo
([Generating Leakage-Free Benchmarks for Robust RAG Evaluation](https://arxiv.org/abs/2605.08838),
2026; arXiv:2605.08838).

Essas quatro categorias interagem, mas pedem diagnósticos e controles
distintos — um split temporal resolve contaminação temporal, não resolve
paráfrase; deduplicação por hash resolve cópia exata, não resolve
memorização paramétrica.

## 2. Desenhos experimentais candidatos

### 2.1 Split temporal com corte de publicação (evidence cutoff)

Particiona alegações e o corpus de recuperação por data de publicação: o
conjunto de teste contém apenas alegações posteriores a uma data de corte, e
o corpus de recuperação disponível ao sistema no momento do teste é
restrito a documentos anteriores a essa mesma data (ou à data da própria
alegação, replicando o AVeriTeC). É o desenho com maior apoio em benchmark
publicado.

- **Vantagens.** Ataca diretamente vazamento de rótulo (a checagem
  publicada não pode existir ainda) e contaminação temporal em conjunto.
  Auditável de forma objetiva, porque a data de publicação é metadado
  verificável, não uma inferência de similaridade.
- **Limitações.** Não resolve memorização paramétrica: um LLM comercial
  pode ter sido pré-treinado com dados posteriores ao corte "de teste" que
  o pesquisador define, sem que o pesquisador consiga auditar isso (corte de
  conhecimento dos modelos comerciais raramente é preciso ou verificável).
  Também não resolve paráfrase: uma alegação antiga pode ser reformulada e
  recirculada depois do corte, deixando pistas literais no corpus mesmo
  supostamente "anterior".
- **Requisitos de dados.** Metadado de data confiável para alegação, para
  evidência e para cada documento do corpus de recuperação; corpus
  particionável por tempo (não um índice único e estático).
- **Achado metodológico relevante.** Há controvérsia sobre a validade de
  splits temporais como proxy de ausência de contaminação: "concurrent work
  questioning the validity of membership inference attacks on time-splits of
  Wikipedia" — ou seja, o próprio ato de particionar por tempo pode
  introduzir vieses de distribuição que confundem "o modelo não viu isto"
  com "isto é sistematicamente diferente" ([A Comprehensive Survey of
  Contamination Detection Methods in Large Language
  Models](https://arxiv.org/abs/2404.00699), 2024; arXiv:2404.00699).

### 2.2 Split por evento, tópico ou família de alegação (cluster holdout)

Agrupa alegações por evento subjacente, entidade central ou "família de
narrativa" (o mesmo boato reformulado várias vezes) usando clusterização por
similaridade semântica, e força que cada cluster inteiro caia inteiramente
em base OU em teste, nunca dividido entre os dois. É o desenho que a tarefa
de "Previously Fact-Checked Claim Retrieval" (PFCR) formaliza como problema
de pesquisa por si: dado um post, recuperar a checagem de fatos já publicada
que trata da mesma alegação, inclusive entre idiomas — o MultiClaim reúne
205.751 checagens em 39 idiomas e 31.305 pares post-checagem, incluindo pares
cross-lingual, para essa tarefa ([Multilingual Previously Fact-Checked Claim
Retrieval](https://aclanthology.org/2023.emnlp-main.1027/), Pikuliak et al.,
EMNLP 2023; DOI
[10.18653/v1/2023.emnlp-main.1027](https://doi.org/10.18653/v1/2023.emnlp-main.1027);
dataset em [Zenodo, SemEval-2025 Task
7](https://zenodo.org/records/14989177)).

- **Vantagens.** É o único dos três desenhos que ataca sobreposição textual
  por paráfrase de frente, porque agrupa por narrativa e não por data ou por
  string exata. Mapeia diretamente ao caso adverso do ticket (mesma
  narrativa, redação ou data diferentes).
- **Limitações.** Exige um passo de clusterização com julgamento humano ou
  um classificador auxiliar (ele mesmo sujeito a erro e a viés), então a
  qualidade do split depende da qualidade desse classificador de
  similaridade — um problema de segunda ordem que precisa de validação
  própria. Não resolve contaminação temporal isoladamente (pode-se compor
  os dois desenhos).
- **Requisitos de dados.** Metadado de evento/tópico ou embeddings de boa
  qualidade para clusterizar; volume suficiente de alegações por cluster
  para não esvaziar a base de treino ao remover clusters inteiros.

### 2.3 Corpus de recuperação com evidência golden mascarada (leave-one-out / retrieval ablation)

Mantém o split de alegações como estiver (aleatório, temporal ou por
cluster), mas modifica o corpus de recuperação em tempo de teste,
removendo, para cada alegação, o documento fonte que originou seu rótulo (e
qualquer near-duplicate dele) antes de rodar a recuperação — um leave-one-out
por item. Compara-se então o desempenho com o corpus completo (mede quanto o
sistema "cola" na fonte) contra o desempenho com a fonte mascarada (mede
capacidade de generalização).

- **Vantagens.** Não exige reconstruir o dataset nem re-splitar nada;
  funciona como diagnóstico complementar sobre um split já definido. Isola
  numericamente o efeito do vazamento de rótulo: a diferença de acurácia
  entre corpus completo e corpus mascarado é uma estimativa direta de
  quanto do desempenho decorre de recuperar a própria resposta.
  Metodologicamente, é o desenho mais próximo ao "knowledge-leakage filter"
  que o SeedRG propõe para excluir instâncias respondíveis sem recuperação
  ([Generating Leakage-Free Benchmarks for Robust RAG
  Evaluation](https://arxiv.org/abs/2605.08838), arXiv:2605.08838).
- **Limitações.** Caro computacionalmente (uma passada de recuperação por
  item, no mínimo duas condições). Precisa de um identificador confiável de
  "qual documento é a fonte" para cada alegação — se esse vínculo faltar ou
  for impreciso, o mascaramento erra por omissão e o vazamento sobrevive
  disfarçado de paráfrase (ver seção 4).
- **Requisitos de dados.** Rastreabilidade explícita entre item de teste e
  documento(s) de origem no corpus (um campo "gold source id"), não apenas
  o rótulo final.

### Comparação resumida

| Desenho | Ataca vazamento de rótulo | Ataca paráfrase | Ataca contaminação temporal | Ataca memorização paramétrica | Custo de implementação |
|---|---|---|---|---|---|
| 2.1 Split temporal | Sim, parcial | Não | Sim | Não | Médio |
| 2.2 Split por cluster/narrativa | Sim, parcial | Sim | Não | Não | Alto (exige clusterização validada) |
| 2.3 Leave-one-out no corpus | Sim, direto | Parcial (se dedup acompanhar) | Não | Não | Alto (custo computacional) |

Nenhum desenho isolado cobre as quatro categorias da seção 1; a prática
recomendada nos benchmarks revisados é compor pelo menos dois (tipicamente
2.1 + 2.2, como fez o AVeriTeC ao combinar corte temporal com anotação
manual de independência de contexto, ou 2.2 + 2.3 quando o objetivo central é
medir o efeito isolado do RAG).

## 3. Controles negativos para a comparação com/sem RAG

Comparar desempenho com RAG contra desempenho sem RAG só é informativo se
existir uma condição que isole o que a recuperação está de fato
contribuindo:

- **Corpus vazio ou corpus irrelevante.** Roda o pipeline completo, mas com
  o retriever alimentado por um corpus embaralhado ou por um domínio
  não relacionado à alegação. Se o desempenho não cai em relação à condição
  "sem RAG", o ganho atribuído à recuperação é suspeito de vir de
  memorização paramétrica, não da evidência recuperada.
- **Alegações não respondíveis sem evidência externa (verificador cego).**
  Roda o modelo sem qualquer acesso a corpus, apenas com a alegação. O
  MIRAGE, por exemplo, reconhece explicitamente esse risco: "models
  evaluated may have been exposed to parts of the dataset during
  pre-training or fine-tuning" ([MIRAGE: A Metric-Intensive Benchmark for
  Retrieval-Augmented Generation Evaluation](https://arxiv.org/abs/2504.17137),
  2025; arXiv:2504.17137). Um desempenho "sem RAG" muito alto em alegações
  específicas de eventos recentes é o sinal de alarme para excluir esses
  itens do conjunto de comparação.
- **Alegação com fato trocado (contraste tipo VitaminC).** Para pares de
  alegações quase idênticas com rótulos opostos, o sistema com RAG deveria
  mudar de veredito quando a evidência recuperada muda; se não muda, o
  "RAG" está decorando a alegação e ignorando a evidência (o mesmo defeito
  que Schuster et al. documentaram no FEVER).

## 4. Testes de detecção de duplicatas e paráfrases

Hash exato (MD5/SHA sobre o texto normalizado) captura apenas cópia
literal e é insuficiente sozinho — a literatura de deduplicação de corpora
para treino de LLM já tratou isso como passo inicial descartável, seguido de
estágios mais sofisticados: "global exact deduplication based on document
content hashes, [...] MinHash deduplication [...] to remove near-duplicate
documents" ([Blu-WERP: A Scalable Pipeline for Preprocessing Large Language
Model Datasets](https://arxiv.org/abs/2511.18054), 2026; arXiv:2511.18054).

Para este projeto, uma bateria de testes em camadas, da mais barata à mais
cara:

1. **Hash exato pós-normalização** (minúsculas, pontuação e espaços
   colapsados) — captura cópia literal e reformatação trivial.
2. **MinHash / LSH sobre shingles de n-gramas** — aproxima similaridade de
   Jaccard em escala e captura paráfrase leve, reordenação de frase e
   pequenas edições, sem exigir comparação par a par exaustiva. É a técnica
   documentada na prática por pipelines públicos de deduplicação como o
   [text-dedup](https://github.com/ChenghaoMou/text-dedup) e usada em
   estágios de deduplicação de corpora de treino de LLM, como descrito no
   Blu-WERP citado no início desta seção. Serve como filtro intermediário
   antes de qualquer comparação semântica cara.
3. **Similaridade de embeddings multilíngues (ex. LaBSE) sobre pares
   alegação-checagem.** É a técnica que a tarefa de PFCR usa para
   recuperação: "the distance between the vector representation was used as
   a similarity function to retrieve fact-checked claims, with results
   showing that multilingual embedding representations such as LaBSE
   retrieve similar claims effectively" ([Multilingual Previously
   Fact-Checked Claim Retrieval](https://aclanthology.org/2023.emnlp-main.1027/),
   Pikuliak et al., 2023). Aplicado como teste de vazamento, em vez de como
   feature de produto: qualquer par teste-base acima de um limiar de
   similaridade de embedding é candidato a vazamento e precisa de revisão
   manual antes de compor o split.
4. **N-gram overlap de alto grau, no padrão que relatórios técnicos de LLM
   usam para contaminação** (GPT-3 usou sobreposição de 13-gramas; GPT-4
   passou a usar sobreposição de 50 caracteres) — útil como segunda
   confirmação barata, mas documentadamente frágil: "both rephrased and
   translated samples successfully evade the n-gram overlap detection"
   ([A Survey on Data Contamination for Large Language
   Models](https://arxiv.org/abs/2502.14425), 2025; arXiv:2502.14425). Não
   deve ser o único teste.
5. **Min-K% Prob como sonda de memorização paramétrica do modelo, não do
   dataset.** Diferente dos itens 1 a 4 (que comparam texto contra texto),
   esta técnica testa se o próprio LLM memorizou um texto específico,
   olhando a log-verossimilhança média dos tokens de menor probabilidade
   ("Min-k% leverages the k% of tokens with minimum token probabilities of
   a text for detection, assuming that trained data tends to contain fewer
   outlier tokens") ([Detecting Pretraining Data from Large Language
   Models](https://arxiv.org/abs/2310.16789), Shi et al., 2023;
   arXiv:2310.16789). Relevante para a categoria "memorização paramétrica"
   da seção 1, que os testes 1-4 não alcançam porque não olham para dentro
   do modelo.

Nenhum teste isolado é suficiente; a combinação recomendada é 1 → 2 como
filtro barato de descarte, 3 para paráfrase semântica e cross-lingual, e 5
como sonda complementar de memorização quando o objetivo é atribuir o
ganho de desempenho à recuperação e não ao pré-treinamento.

## 5. Caso adverso: mesma narrativa, redação ou data diferentes, sobrevive à deduplicação literal

Cenário concreto: uma alegação falsa sobre um evento específico circula em
março, é checada e publicada por uma agência de checagem. Em outubro do
mesmo ano, a mesma narrativa reaparece com números levemente diferentes,
outro nome de suposta fonte e sem menção explícita ao evento de março — mas
é, na essência, a mesma desinformação recirculada. Um pipeline de
deduplicação por hash exato (item 1 da seção 4) não encontra sobreposição
alguma entre as duas: strings diferentes, datas diferentes, produzem hashes
diferentes. Se a alegação de março está na base e a de outubro cai no
teste, o corpus de recuperação contém a checagem "irmã" de março, que
resolve a de outubro por analogia direta, não por raciocínio sobre
evidência nova — um vazamento de rótulo mascarado de paráfrase, que sobrevive
exatamente ao controle mais barato e mais comum.

Isso não é hipotético: é o problema que a tarefa de "Previously
Fact-Checked Claim Retrieval" (PFCR) formaliza e cujo dataset MultiClaim foi
construído para medir "reliably identify previously fact-checked claims for
various social media posts across multiple languages" — ou seja, a
comunidade de checagem de fatos já trata "encontrar a checagem anterior da
mesma história reformulada" como tarefa de recuperação nomeada, não como
ruído a eliminar ([Multilingual Previously Fact-Checked Claim
Retrieval](https://aclanthology.org/2023.emnlp-main.1027/), Pikuliak et al.,
2023).

Consequência para o desenho de avaliação: um split que dependa só de hash
exato (2.1 combinado com deduplicação literal) deixa esse caso passar. Os
únicos desenhos da seção 2 que alcançam esse caso são 2.2 (split por
cluster de narrativa, desde que a clusterização use similaridade semântica
e não apenas metadado de evento) e 2.3 combinado com o teste 3 da seção 4
(similaridade de embeddings) para identificar a "fonte golden" de forma
robusta a reformulação antes de mascará-la. Um split puramente temporal
(2.1) sozinho não resolve, porque a segunda ocorrência pode estar dentro da
mesma janela temporal que a primeira, do lado do teste.

## 6. Síntese para a decisão pendente

O ticket não pede a escolha do protocolo final, mas a pesquisa aponta três
implicações que a decisão precisará endereçar:

- Um desenho único não basta: pelo menos dois dos três desenhos da seção 2
  precisam ser compostos para cobrir vazamento de rótulo, paráfrase e
  contaminação temporal ao mesmo tempo.
- A comparação com/sem RAG exige controle negativo (seção 3) para não
  confundir efeito de recuperação com memorização paramétrica do modelo
  comercial — risco que a literatura de RAG já nomeia como "knowledge
  leakage" e que cresce com o tempo à medida que benchmarks públicos são
  absorvidos em treinos futuros.
- Deduplicação literal sozinha deixa passar o caso adverso da seção 5, que é
  precisamente o tipo de alegação mais comum em desinformação real —
  narrativas recicladas. Qualquer protocolo final precisa incluir pelo menos
  uma camada de detecção por similaridade semântica, não apenas hash.

## Fontes primárias consultadas

- Schlichtkrull, M. et al. [AVeriTeC: A Dataset for Real-world Claim
  Verification with Evidence from the Web](https://arxiv.org/abs/2305.13117).
  NeurIPS 2023 Datasets and Benchmarks. arXiv:2305.13117.
- Thorne, J. et al. [FEVER: a large-scale dataset for Fact Extraction and
  VERification](https://arxiv.org/abs/1803.05355). NAACL-HLT 2018.
  arXiv:1803.05355.
- Schuster, T., Fisch, A., Barzilay, R. [Get Your Vitamin C! Robust Fact
  Verification with Contrastive Evidence](https://aclanthology.org/2021.naacl-main.52/).
  NAACL 2021. DOI: 10.18653/v1/2021.naacl-main.52.
- Pikuliak, M. et al. [Multilingual Previously Fact-Checked Claim
  Retrieval](https://aclanthology.org/2023.emnlp-main.1027/). EMNLP 2023.
  DOI: 10.18653/v1/2023.emnlp-main.1027. Dataset MultiClaim/SemEval-2025
  Task 7 em [Zenodo](https://zenodo.org/records/14989177).
- Alnabhan, M. et al. [MIRAGE: A Metric-Intensive Benchmark for
  Retrieval-Augmented Generation Evaluation](https://arxiv.org/abs/2504.17137).
  2025. arXiv:2504.17137.
- [Generating Leakage-Free Benchmarks for Robust RAG Evaluation](https://arxiv.org/abs/2605.08838).
  2026. arXiv:2605.08838.
- Shi, W. et al. [Detecting Pretraining Data from Large Language
  Models](https://arxiv.org/abs/2310.16789). 2023. arXiv:2310.16789.
- [A Survey on Data Contamination for Large Language Models](https://arxiv.org/abs/2502.14425).
  2025. arXiv:2502.14425.
- [A Comprehensive Survey of Contamination Detection Methods in Large
  Language Models](https://arxiv.org/abs/2404.00699). 2024. arXiv:2404.00699.
- Alam, F. et al. [The CLEF-2025 CheckThat! Lab: Subjectivity,
  Fact-Checking, Claim Normalization, and Retrieval](https://arxiv.org/abs/2503.14828).
  CLEF 2025. arXiv:2503.14828.
- [Blu-WERP: A Scalable Pipeline for Preprocessing Large Language Model
  Datasets](https://arxiv.org/abs/2511.18054). 2026. arXiv:2511.18054.

## Não verificado / fora do alcance desta pesquisa

- Não abri o PDF completo do AVeriTeC além do abstract (o parser de texto
  falhou no binário); os detalhes de tamanho exato dos splits (3.068/500/1000
  claims) vêm de um resumo de busca, não de leitura direta do PDF —
  recomendo confirmar contra o paper antes de citar o número em texto
  publicável.
- Não testei nenhum dos métodos de detecção (MinHash, Min-K%, embeddings)
  neste repositório; a seção 4 é uma síntese de literatura, não um
  benchmark próprio.
- Não avaliei datasets em português brasileiro especificamente (o escopo do
  domínio do projeto); os benchmarks citados são majoritariamente em inglês
  ou multilíngues, e a aplicabilidade dos mesmos desenhos a um corpus
  brasileiro não foi verificada aqui.
