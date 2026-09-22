# Resolução de Testar a cobertura da Google Fact Check Tools API

## Answer

Chave gratuita criada e testada em 21/09/2026. Com 30 termos genéricos e 71
chamadas, a API devolveu 4.048 checagens únicas em português, sendo 338 de
2026. Aos Fatos, Estadão Verifica, UOL Confere, AFP Checamos e Projeto
Comprova têm cobertura ampla. A Agência Lupa tem 5 itens no total.

A API entrega alegação, autor, data, rótulo textual, título e URL. Não
entrega o corpo da checagem. Portanto serve para montar os itens de
avaliação, não a base de recuperação.

Os rótulos são dominados por "falso": 60% no total e quase 90% nas agências
brasileiras em 2025 e 2026. "Verdadeiro" aparece em 24 de 4.048 itens.

## Assets

- [Relatório](../../docs/research/cobertura-google-api.md)
- Script `piloto/cobertura_google.py`; dados brutos em `piloto/dados/`.

## Consequências para o mapa

- O corpus pode vir da API para os itens de avaliação; a base de recuperação
  continua dependendo da autorização das agências.
- O esquema de rótulos precisa enfrentar o desequilíbrio de classes.
- UOL Confere, AFP Checamos e Comprova entram como fontes candidatas.
