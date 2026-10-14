"""Aplica o critério de seleção do prompt registrado em WF-023.

Critério: F1 macro médio das condições com RAG e sem RAG, com o mesmo peso
para cada modelo. O controle fica fora da seleção. Desempate por menor
número de respostas inválidas. Usa só a partição de calibração.

Uso: python3 experimento/selecionar_prompt.py
"""
import json, os, sys
sys.path.insert(0, os.path.dirname(os.path.abspath(__file__)))
from avaliar import metricas

R = os.path.join(os.path.dirname(os.path.abspath(__file__)), "execucoes")
MODELOS = {"qwen": "calibracao_qwen3.5_9b-q4_K_M_{v}_k3_r1", "luna": "calibracao_openai_gpt-5.6-luna_{v}_k3_r1"}
PROMPTS = ["v1", "v2", "v3"]

def carregar(nome):
    return [json.loads(l) for l in open(os.path.join(R, nome + ".jsonl"))]

tabela = {}
for v in PROMPTS:
    tabela[v] = {}
    for m, padrao in MODELOS.items():
        rows = carregar(padrao.format(v=v))
        por = {c: metricas([r for r in rows if r["condicao"] == c]) for c in ("com_rag", "sem_rag", "irrelevante")}
        tabela[v][m] = {c: {"acc": por[c]["acuracia"], "f1": por[c]["f1_macro"], "inv": por[c]["invalidos"]} for c in por}
    f1_modelo = {m: (tabela[v][m]["com_rag"]["f1"] + tabela[v][m]["sem_rag"]["f1"]) / 2 for m in MODELOS}
    tabela[v]["criterio"] = sum(f1_modelo.values()) / len(f1_modelo)
    tabela[v]["invalidos"] = sum(tabela[v][m][c]["inv"] for m in MODELOS for c in ("com_rag", "sem_rag"))

print("prompt | critério (F1 macro médio com/sem RAG, 2 modelos) | inválidos")
for v in PROMPTS:
    print(f"{v} | {tabela[v]['criterio']:.3f} | {tabela[v]['invalidos']}")
print()
print("prompt | modelo | acc RAG | acc sem | acc ctrl | F1 RAG | F1 sem | F1 ctrl")
for v in PROMPTS:
    for m in MODELOS:
        t = tabela[v][m]
        print(f"{v} | {m} | {t['com_rag']['acc']:.0%} | {t['sem_rag']['acc']:.0%} | {t['irrelevante']['acc']:.0%} | {t['com_rag']['f1']:.3f} | {t['sem_rag']['f1']:.3f} | {t['irrelevante']['f1']:.3f}")
escolhido = sorted(PROMPTS, key=lambda v: (-tabela[v]["criterio"], tabela[v]["invalidos"]))[0]
print(f"\nescolhido: {escolhido}")
json.dump({"criterio": "F1 macro médio de com_rag e sem_rag, média dos modelos; desempate por inválidos", "tabela": tabela, "escolhido": escolhido},
          open(os.path.join(R, "selecao_prompt_calibracao.json"), "w"), ensure_ascii=False, indent=1)
