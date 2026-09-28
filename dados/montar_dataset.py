"""Monta o dataset no esquema decidido (WF-007) a partir da API e da coleta.

Entradas (fora do git): piloto/dados/google_claims_raw.jsonl,
                        piloto/dados/checagens_texto.jsonl
Saídas no git:   dados/itens.jsonl            itens de avaliação, sem texto
                 dados/base_indice.jsonl      metadados da base de recuperação
                 dados/revisao_candidatos.csv planilha para anotação manual
Saída fora do git: piloto/dados/base.jsonl    base com o corpo das checagens

Regras: mapeamento e data conforme dados/mapeamento_rotulos.md. Itens com
data_item >= CORTE e rótulo mapeável são candidatos; a partição final é
atribuída por finalizar_particoes.py depois da revisão manual.
"""
import json, csv, hashlib, re, os, collections, random

CORTE = "2025-07-01"
AGENCIAS = {"Aos Fatos": "Aos Fatos", "Estadão": "Estadão Verifica", "Projeto Comprova": "Comprova",
            "UOL Notícias": "UOL Confere", "AFP Checamos": "AFP Checamos"}
FALSO = {"falso", "errado", "fake"}
ENG = {"enganoso", "enganador", "distorcido", "fora de contexto", "sem contexto", "falta contexto", "não é bem assim",
       "não_é_bem_assim", "exagerado", "impreciso", "insustentável", "esticado", "contraditório"}
NT = re.compile(r"\b(vídeo|video|foto|fotos|imagem|imagens|montagem|fotomontagem|print|áudio|audio)\b", re.I)
R = os.path.dirname(os.path.abspath(__file__)); PD = os.path.join(R, "..", "piloto", "dados")

def classe(r):
    n = (r or "").strip().lower().split(":")[0].strip()
    return "falso" if n in FALSO else "enganoso" if n in ENG else None

raw = [json.loads(l) for l in open(os.path.join(PD, "google_claims_raw.jsonl"))]
textos = {}
for l in open(os.path.join(PD, "checagens_texto.jsonl")):
    d = json.loads(l)
    if len(d["texto"]) > 500: textos[d["url"]] = d

itens, base_idx, base_full, cand = [], [], [], []
for v in raw:
    if v["publisher"] not in AGENCIAS: continue
    dc, da = (v.get("reviewDate") or "")[:10], (v.get("claimDate") or "")[:10]
    data, origem = (dc, "checagem") if dc else (da, "alegacao") if da else (None, None)
    item = {"id": hashlib.sha1(v["url"].encode()).hexdigest()[:12], "alegacao": v["text"], "autor_alegacao": v.get("claimant") or "",
            "data_alegacao": da, "data_checagem": dc, "data_item": data, "origem_data": origem, "agencia": AGENCIAS[v["publisher"]],
            "url_checagem": v["url"], "titulo_checagem": v.get("title") or "", "rotulo_original": v.get("rating") or "",
            "rotulo": classe(v.get("rating")), "composta": None, "nao_textual": None,
            "fonte_coleta": "api_google", "particao": None}
    if v["url"] in textos:
        t = textos[v["url"]]
        base_idx.append({k: item[k] for k in ["id", "agencia", "data_item", "url_checagem", "titulo_checagem", "rotulo_original", "rotulo"]} | {"n_chars": len(t["texto"])})
        base_full.append(base_idx[-1] | {"alegacao": item["alegacao"], "texto": t["texto"]})
    if data and item["rotulo"] and data >= CORTE and len(item["alegacao"]) > 30:
        item["particao"] = "candidato"; item["nao_textual_sugestao"] = "sim" if NT.search(item["alegacao"]) else "nao"; cand.append(item)
    elif data:
        item["particao"] = "base" if v["url"] in textos else "fora"
    else:
        item["particao"] = "fora"
    itens.append(item)

# Para limitar a revisão manual, todos os "enganoso" entram e os "falso" são
# sorteados com semente fixa até N_FALSO; os demais "falso" ficam em reserva.
N_FALSO = 200; rng = random.Random(2026)
falsos = [c for c in cand if c["rotulo"] == "falso"]; rng.shuffle(falsos)
for c in falsos[N_FALSO:]: c["particao"] = "reserva"; c.pop("nao_textual_sugestao", None)
cand = [c for c in cand if c["particao"] == "candidato"]

with open(os.path.join(R, "itens.jsonl"), "w") as f:
    for it in itens: f.write(json.dumps(it, ensure_ascii=False) + "\n")
with open(os.path.join(R, "base_indice.jsonl"), "w") as f:
    for b in base_idx: f.write(json.dumps(b, ensure_ascii=False) + "\n")
with open(os.path.join(PD, "base.jsonl"), "w") as f:
    for b in base_full: f.write(json.dumps(b, ensure_ascii=False) + "\n")
cand.sort(key=lambda x: (x["rotulo"], x["data_item"]))
with open(os.path.join(R, "revisao_candidatos.csv"), "w", newline="") as f:
    w = csv.writer(f); w.writerow(["id", "rotulo", "agencia", "data_item", "alegacao", "url_checagem", "nao_textual_sugestao", "nao_textual", "composta"])
    for c in cand: w.writerow([c["id"], c["rotulo"], c["agencia"], c["data_item"], c["alegacao"], c["url_checagem"], c["nao_textual_sugestao"], "", ""])

print("itens:", len(itens), collections.Counter(i["particao"] for i in itens))
print("candidatos por classe:", collections.Counter(c["rotulo"] for c in cand), "| sugestão não textual:", sum(c["nao_textual_sugestao"] == "sim" for c in cand))
print("candidatos por agência:", dict(collections.Counter(c["agencia"] for c in cand)))
print("base:", len(base_idx), "| anteriores ao corte:", sum(1 for b in base_idx if b["data_item"] and b["data_item"] < CORTE))
