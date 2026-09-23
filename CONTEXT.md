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
unidade sobre a qual as métricas do experimento são calculadas. Sua data é a
da checagem ou, na falta dela, a da alegação.

## Texto de entrada

Texto livre recebido pela demonstração, do qual o sistema extrai alegações.
Existe apenas na demonstração; nunca entra no experimento.

## Evidência

Trecho ou registro proveniente de uma fonte identificável que sustenta ou
contradiz uma alegação.

## Veredito

Classificação atribuída a uma alegação com base nas evidências consideradas.
No experimento, uma de duas classes: falso, quando a alegação não tem base
real, ou enganoso, quando tem base real distorcida, exagerada ou fora de
contexto. "Verdadeiro" não é classe do experimento porque as agências quase
não publicam checagens com esse veredito.

## Checagem jornalística

Publicação de uma agência profissional que identifica uma alegação, apresenta
evidências e registra um veredito editorial.

## Condição com RAG

Condição experimental em que o modelo recebe evidências recuperadas de uma
base externa antes de produzir o veredito.

## Base de recuperação

Conjunto de checagens jornalísticas anteriores à data de corte, inteiras,
que a condição com RAG consulta.

## Corte temporal

Data que separa a base de recuperação dos itens de avaliação. Itens
anteriores compõem a base; itens posteriores compõem calibração e teste.

## Conjunto de calibração

Itens de avaliação usados para ajustar prompt, número de evidências e formato
de saída. Nada ajustado nele é alterado depois.

## Conjunto de teste

Itens de avaliação sobre os quais os resultados são reportados. Nenhum ajuste
é feito com base neles.

## Checagem anterior relacionada

Checagem da base que trata da mesma narrativa de um item de teste, com outra
redação. Não é vazamento; é marcada e reportada como estrato.

## Condição sem RAG

Condição de comparação em que o modelo produz o veredito sem evidências
recuperadas pela base externa. Recebe o mesmo prompt da condição com RAG,
exceto pelo bloco de evidências.

## Condição com evidência irrelevante

Condição de controle em que o modelo recebe checagens sorteadas da base, sem
relação com a alegação. Mede quanto do efeito vem da evidência e quanto vem
de apenas ter contexto.

## Extração de alegações

Etapa que identifica alegações verificáveis em um texto de entrada. Faz parte
da demonstração e não é avaliada pelo experimento.
