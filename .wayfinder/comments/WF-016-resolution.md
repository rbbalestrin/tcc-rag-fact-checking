# Resolução de Solicitar autorização acadêmica às agências de checagem

## Answer

Decisão do aluno em 23/09/2026: não pedir autorização prévia. A coleta do
texto das checagens é feita diretamente das páginas públicas, em escala
pequena (algumas centenas de páginas), para uso acadêmico, sem
redistribuição dos textos integrais. A justificativa dada é a finalidade de
pesquisa e o volume reduzido.

Ressalvas registradas pelo agente e mantidas para a orientação:

- Os termos de uso da Lupa, do Aos Fatos e do Estadão proíbem coleta
  automatizada; o do Estadão veda uso em sistemas de IA. Isso é contrato,
  não infração penal, mas é uma violação declarada.
- A decisão deve ser informada ao orientador na primeira reunião e
  registrada em `docs/orientacao/`.
- O artefato publicado com o TCC contém alegação, rótulo, agência, data e
  URL; nunca o corpo das checagens.
- O coletor identifica o projeto no `User-Agent`, respeita `robots.txt`,
  limita a taxa de requisições e guarda o HTML bruto fora do git.

## Consequências para o mapa

- O corpus deixa de estar bloqueado por autorização.
- A Lupa continua fora, por ausência na API do Google.

## Atualização em 13/10/2026

O aluno relatou que conversou com o professor sobre a coleta das páginas
públicas e que ele não viu problema na abordagem para uso acadêmico. A
decisão de 23/09 fica mantida, agora com conhecimento da orientação. As
salvaguardas do coletor e a regra de não redistribuir o corpo das checagens
continuam valendo. Falta formalizar a conversa em `docs/orientacao/` com
data e participantes.
