"""Extrai os erros da condição com RAG para a classificação qualitativa.

Uso: python3 experimento/erros.py execucoes/teste_<modelo>_v1_k3_r1.jsonl [--amostra 40]

Escreve experimento/erros_<modelo>.csv com uma linha por erro e a coluna
`tipo` em branco, para preenchimento manual com um dos quatro valores que a
metodologia define:

  sem_relevante   nenhuma checagem relevante na base
  ignorada        checagem relevante recuperada e ignorada pelo modelo
  mal_interpretada checagem relevante recuperada e mal interpretada
  referencia      veredito de referência discutível

A amostra é sorteada com semente fixa para que a mesma lista saia de novo.
"""
import argparse, csv, json, os, random, re, sys

R = os.path.dirname(os.path.abspath(__file__))
ap = argparse.ArgumentParser()
ap.add_argument("execucao")
ap.add_argument("--amostra", type=int, default=40)
ap.add_argument("--semente", type=int, default=2026)
A = ap.parse_args()

itens = {i["id"]: i for i in (json.loads(l) for l in open(os.path.join(R, "..", "dados", "itens.jsonl")))}
rows = [json.loads(l) for l in open(A.execucao)]
erros = [r for r in rows if r["condicao"] == "com_rag" and not r["acerto"]]
print(f"erros na condição com RAG: {len(erros)} de {sum(r['condicao']=='com_rag' for r in rows)}")

rng = random.Random(A.semente)
amostra = sorted(rng.sample(erros, min(A.amostra, len(erros))), key=lambda r: r["id"])

base = os.path.splitext(os.path.basename(A.execucao))[0].replace("teste_", "", 1)
slug = re.sub(r"[^a-z0-9]+", "_", base.lower()).strip("_")
saida = os.path.join(R, f"erros_{slug}.csv")
with open(saida, "w", newline="") as f:
    w = csv.writer(f)
    w.writerow(["id", "tipo", "rotulo", "veredito", "sim_top1", "data_item", "composta",
                "alegacao", "analise_do_modelo", "evidencia_1", "url_checagem"])
    for r in amostra:
        it = itens[r["id"]]
        try:
            analise = json.loads(r["resposta"]).get("analise", "")
        except Exception:
            analise = r["resposta"][:400]
        ev = (r["evidencias"] or [""])[0]
        w.writerow([r["id"], "", r["rotulo"], r["veredito"], round((r["sim_top"] or [0])[0], 3),
                    r["data_item"], "sim" if r["composta"] else "nao", it["alegacao"],
                    analise, ev, it["url_checagem"]])
print(f"amostra de {len(amostra)} erros em {saida}")
print("preencha a coluna 'tipo' com: sem_relevante, ignorada, mal_interpretada ou referencia")
