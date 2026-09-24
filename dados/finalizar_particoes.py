"""Aplica a revisão manual e sorteia as partições de calibração e teste.

Lê dados/revisao_candidatos.csv (colunas nao_textual e composta preenchidas
com sim/nao), exclui nao_textual=sim, sorteia com semente fixa 125 falso e
125 enganoso para teste e 25 de cada para calibração, e grava a partição
em dados/itens.jsonl. Roda uma vez; depois disso as partições não mudam.
"""
import json, csv, random, os, sys, collections
R = os.path.dirname(os.path.abspath(__file__)); SEED = 2026; N_TESTE, N_CAL = 125, 25
rev = {r["id"]: r for r in csv.DictReader(open(os.path.join(R, "revisao_candidatos.csv")))}
faltam = [i for i, r in rev.items() if r["nao_textual"] not in ("sim", "nao") or r["composta"] not in ("sim", "nao")]
if faltam: sys.exit(f"revisão incompleta: {len(faltam)} candidatos sem sim/nao em nao_textual ou composta")
itens = [json.loads(l) for l in open(os.path.join(R, "itens.jsonl"))]
if any(i["particao"] in ("teste", "calibracao") for i in itens): sys.exit("partições já atribuídas; não reexecutar")
pool = collections.defaultdict(list)
for i in itens:
    if i["particao"] != "candidato": continue
    r = rev[i["id"]]; i["nao_textual"] = r["nao_textual"] == "sim"; i["composta"] = r["composta"] == "sim"
    if i["nao_textual"]: i["particao"] = "excluido"
    else: pool[i["rotulo"]].append(i)
rng = random.Random(SEED)
for c in ("falso", "enganoso"):
    rng.shuffle(pool[c])
    if len(pool[c]) < N_TESTE + N_CAL: sys.exit(f"classe {c}: {len(pool[c])} disponíveis, precisa {N_TESTE + N_CAL}")
    for i in pool[c][:N_TESTE]: i["particao"] = "teste"
    for i in pool[c][N_TESTE:N_TESTE + N_CAL]: i["particao"] = "calibracao"
    for i in pool[c][N_TESTE + N_CAL:]: i["particao"] = "reserva"
with open(os.path.join(R, "itens.jsonl"), "w") as f:
    for i in itens: f.write(json.dumps(i, ensure_ascii=False) + "\n")
print(collections.Counter((i["particao"], i["rotulo"]) for i in itens if i["particao"] in ("teste", "calibracao", "reserva", "excluido")))
