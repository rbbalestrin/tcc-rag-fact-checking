# Resolução de Definir métricas e análise estatística

## Answer

Para cada modelo e condição, sobre o conjunto de teste de 250 itens:
acurácia, precision, recall e F1 por classe (falso, enganoso), F1 macro e
matriz de confusão. Saída inválida (sem JSON, veredito fora das duas
classes, erro de API) conta como erro e é contada à parte.

Baselines: classe majoritária ("falso" sempre), calculada sobre o teste
estratificado (50%) e sobre a distribuição natural dos candidatos (cerca
de 70% falso).

Comparações entre condições do mesmo modelo (com RAG contra sem RAG, com
RAG contra evidência irrelevante) usam o teste de McNemar sobre os pares
de acertos por item, porque as condições são medidas nos mesmos itens.
Intervalos de confiança de 95% por bootstrap de itens (2.000 reamostras)
para acurácia e F1 macro.

Estratos, reportados com acurácia e F1 macro por condição: (a) data do
item anterior ou posterior a 16/02/2026, o corte de conhecimento dos
modelos; (b) com ou sem checagem anterior relacionada, definida pela
similaridade do melhor documento recuperado acima de 0,70, marcada
automaticamente e revisável; (c) alegação composta ou não.

Repetições: três execuções por condição no modelo comercial, com média e
desvio; uma no modelo local, e uma segunda se houver tempo. O teste de
McNemar usa a primeira execução de cada condição.

Análise qualitativa: amostra de erros da condição com RAG classificada em
quatro tipos (sem checagem relevante na base; relevante recuperada e
ignorada; relevante recuperada e mal interpretada; veredito de referência
discutível).
