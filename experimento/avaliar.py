"""Métricas de uma ou mais execuções.

Uso: python3 experimento/avaliar.py execucoes/<id>.jsonl [...]
Produz acurácia, P/R/F1 por classe, F1 macro, matriz de confusão, baseline
majoritário, McNemar entre condições, bootstrap e estratos.
"""
import json, sys, os, collections, math, random
import numpy as np

CORTE_CONHECIMENTO = "2026-02-16"; LIMIAR_RELACIONADA = 0.70; CLASSES = ["falso", "enganoso"]

def metricas(rows):
    n = len(rows); acc = sum(r["acerto"] for r in rows) / n if n else 0
    out = {"n": n, "acuracia": acc, "invalidos": sum(r["veredito"] == "INVALIDO" for r in rows)}
    f1s = []
    for c in CLASSES:
        tp = sum(r["veredito"] == c and r["rotulo"] == c for r in rows); fp = sum(r["veredito"] == c and r["rotulo"] != c for r in rows)
        fn = sum(r["veredito"] != c and r["rotulo"] == c for r in rows)
        p = tp / (tp + fp) if tp + fp else 0; rc = tp / (tp + fn) if tp + fn else 0; f1 = 2 * p * rc / (p + rc) if p + rc else 0
        out[c] = {"precision": p, "recall": rc, "f1": f1}; f1s.append(f1)
    out["f1_macro"] = sum(f1s) / len(f1s)
    out["confusao"] = {f"{r}->{v}": sum(x["rotulo"] == r and x["veredito"] == v for x in rows) for r in CLASSES for v in CLASSES + ["INVALIDO"]}
    return out

def bootstrap(rows, B=2000, seed=0):
    rng = random.Random(seed); accs = []; f1s = []
    for _ in range(B):
        s = [rows[rng.randrange(len(rows))] for _ in rows]; m = metricas(s); accs.append(m["acuracia"]); f1s.append(m["f1_macro"])
    return (np.percentile(accs, [2.5, 97.5]).round(3).tolist(), np.percentile(f1s, [2.5, 97.5]).round(3).tolist())

def mcnemar(a, b):
    pa = {r["id"]: r["acerto"] for r in a}; pb = {r["id"]: r["acerto"] for r in b}
    ids = sorted(set(pa) & set(pb)); b01 = sum(pa[i] and not pb[i] for i in ids); b10 = sum(pb[i] and not pa[i] for i in ids)
    n = b01 + b10
    if n == 0: return {"discordantes": 0, "p": 1.0}
    k = min(b01, b10); p = min(1.0, 2 * sum(math.comb(n, j) for j in range(k + 1)) / 2 ** n)
    return {"so_a_acerta": b01, "so_b_acerta": b10, "p_exato": round(p, 4)}

def main(paths):
    for f in paths:
        rows = [json.loads(l) for l in open(f)]; meta = json.load(open(f.replace(".jsonl", ".meta.json")))
        print(f"\n# {meta['id']}  modelo={meta['modelo']} partição={meta['particao']} k={meta['k']} prompt={meta['prompt']} commit={meta['commit']}")
        por = collections.defaultdict(list)
        for r in rows: por[r["condicao"]].append(r)
        print("| condição | n | acurácia | IC95 | F1 falso | F1 enganoso | F1 macro | IC95 | inválidos | pred. falso | latência média | custo |")
        print("|---|---|---|---|---|---|---|---|---|---|---|---|")
        for c, rs in por.items():
            m = metricas(rs); ic = bootstrap(rs)
            print(f"| {c} | {m['n']} | {m['acuracia']:.3f} | {ic[0]} | {m['falso']['f1']:.3f} | {m['enganoso']['f1']:.3f} | {m['f1_macro']:.3f} | {ic[1]} | {m['invalidos']} | {sum(r['veredito']=='falso' for r in rs)} | {np.mean([r['latencia_s'] for r in rs]):.1f}s | US$ {sum(r['custo_usd'] or 0 for r in rs):.3f} |")
        maj = sum(r["rotulo"] == "falso" for r in rows) / len(rows) if rows else 0
        print(f"\nbaseline 'sempre falso' neste conjunto: {maj:.3f}")
        if "com_rag" in por:
            for o in ("sem_rag", "irrelevante"):
                if o in por: print(f"McNemar com_rag vs {o}: {mcnemar(por['com_rag'], por[o])}")
        print("\n## Estratos (acurácia por condição)")
        estratos = {"data >= corte de conhecimento": lambda r: r["data_item"] >= CORTE_CONHECIMENTO, "data < corte": lambda r: r["data_item"] < CORTE_CONHECIMENTO,
                    "com checagem relacionada (sim>=0.70)": lambda r: (r["sim_top"] or [0])[0] >= LIMIAR_RELACIONADA, "sem checagem relacionada": lambda r: (r["sim_top"] or [0])[0] < LIMIAR_RELACIONADA,
                    "composta": lambda r: r["composta"], "não composta": lambda r: not r["composta"]}
        print("| estrato | n | " + " | ".join(por) + " |"); print("|---|---|" + "---|" * len(por))
        for nome, fn in estratos.items():
            ns = [r for r in por[list(por)[0]] if fn(r)]
            print(f"| {nome} | {len(ns)} | " + " | ".join(f"{metricas([r for r in rs if fn(r)])['acuracia']:.3f}" if any(fn(r) for r in rs) else "-" for rs in por.values()) + " |")


if __name__ == "__main__":
    main(sys.argv[1:])
