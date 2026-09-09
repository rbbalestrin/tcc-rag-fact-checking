# Glossário

## PCC

Proposta que definiu a pergunta de pesquisa e um desenho inicial do trabalho.
Suas escolhas técnicas são hipóteses revisáveis, não compromissos permanentes.

## TCC integral

Trabalho concluído, composto pelo protótipo experimental, dados, experimentos,
análise, artigo, demonstração, defesa e correções finais.

## Alegação

Afirmação objetiva cuja veracidade pode ser confrontada com evidências. No
experimento, é o texto publicado pela agência, sem reescrita. Autor, data e
agência ficam em campos separados. Uma alegação pode ser composta, quando
reúne mais de um fato verificável sob um único veredito; isso é registrado,
não corrigido.

## Item de avaliação

Uma alegação, seus metadados e o veredito de referência da agência. É a
unidade sobre a qual as métricas do experimento são calculadas.

## Texto de entrada

Texto livre recebido pela demonstração, do qual o sistema extrai alegações.
Existe apenas na demonstração; nunca entra no experimento.

## Evidência

Trecho ou registro proveniente de uma fonte identificável que sustenta ou
contradiz uma alegação.

## Veredito

Classificação atribuída a uma alegação com base nas evidências consideradas.

## Checagem jornalística

Publicação de uma agência profissional que identifica uma alegação, apresenta
evidências e registra um veredito editorial.

## Condição com RAG

Condição experimental em que o modelo recebe evidências recuperadas de uma
base externa antes de produzir o veredito.

## Condição sem RAG

Condição de comparação em que o modelo produz o veredito sem evidências
recuperadas pela base externa. Recebe o mesmo prompt da condição com RAG,
exceto pelo bloco de evidências.

## Extração de alegações

Etapa que identifica alegações verificáveis em um texto de entrada. Faz parte
da demonstração e não é avaliada pelo experimento.
