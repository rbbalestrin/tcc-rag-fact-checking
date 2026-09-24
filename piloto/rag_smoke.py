"""Piloto das três condições (com RAG, sem RAG, evidência irrelevante).

Uso: python3 rag_smoke.py <modelo> <amostra.json> <saida.json>
Modelo com prefixo 'ollama:' usa o servidor local; caso contrário, OpenRouter.
Base: checagens coletadas com data anterior à do item, excluída a própria.
Embeddings ficam em dados/emb_gemma.npy e são reaproveitados.
"""
import json, os, sys, time, random, urllib.request, numpy as np

MODEL, SAMPLE, OUT = sys.argv[1], sys.argv[2], sys.argv[3]
K = int(os.environ.get("K", "3")); MAXCH = int(os.environ.get("MAXCH", "1500"))
D = os.path.join(os.path.dirname(__file__), "dados")
PROMPT = open(os.path.join(os.path.dirname(__file__), "prompt_2classes_rag_v1.txt")).read()

meta = {json.loads(l)["url"]: json.loads(l) for l in open(os.path.join(D, "google_claims_raw.jsonl"))}
docs = [json.loads(l) for l in open(os.path.join(D, "checagens_texto.jsonl"))]
docs = [d for d in docs if len(d["texto"]) > 500]
for d in docs:
    m = meta[d["url"]]; d["data"] = (m.get("reviewDate") or m.get("claimDate") or d.get("data_pagina") or "")[:10]
    d["alegacao"] = m["text"]; d["rotulo"] = m["rating"]; d["titulo"] = m.get("title") or d.get("titulo_pagina") or ""

def ollama_embed(texts, kind):
    out = []
    for t in texts:
        pre = ("task: search result | text: " if kind == "doc" else "task: search result | query: ") + t
        b = json.dumps({"model": "embeddinggemma", "input": pre[:6000]}).encode()
        r = json.loads(urllib.request.urlopen(urllib.request.Request("http://localhost:11434/api/embed", b, {"Content-Type": "application/json"}), timeout=300).read())
        out.append(r["embeddings"][0])
    return np.array(out, dtype=np.float32)

ep, up = os.path.join(D, "emb_gemma.npy"), os.path.join(D, "emb_gemma_urls.json")
if os.path.exists(ep) and json.load(open(up)) == [d["url"] for d in docs]:
    E = np.load(ep)
else:
    t = time.time(); E = ollama_embed([f"{d['alegacao']}\n{d['texto']}" for d in docs], "doc"); print(f"indexados {len(docs)} em {time.time()-t:.0f}s", flush=True)
    np.save(ep, E); json.dump([d["url"] for d in docs], open(up, "w"))
E /= np.linalg.norm(E, axis=1, keepdims=True)

def chat(prompt):
    if MODEL.startswith("ollama:"):
        b = json.dumps({"model": MODEL[7:], "prompt": prompt, "stream": False, "think": False,
                        "format": {"type": "object", "properties": {"analise": {"type": "string"}, "veredito": {"type": "string", "enum": ["falso", "enganoso"]}}, "required": ["analise", "veredito"]},
                        "options": {"temperature": 0, "num_ctx": 8192, "num_predict": 400}}).encode()
        r = json.loads(urllib.request.urlopen(urllib.request.Request("http://localhost:11434/api/generate", b, {"Content-Type": "application/json"}), timeout=900).read())
        return r["response"], r.get("prompt_eval_count"), 0.0
    b = {"model": MODEL, "temperature": 0, "max_tokens": 400, "messages": [{"role": "user", "content": prompt}],
         "response_format": {"type": "json_object"}, "reasoning": {"effort": "none"}, "usage": {"include": True}}
    req = urllib.request.Request("https://openrouter.ai/api/v1/chat/completions", json.dumps(b).encode(),
                                 {"Content-Type": "application/json", "Authorization": f"Bearer {os.environ['OPENROUTER_API_KEY']}"})
    r = json.loads(urllib.request.urlopen(req, timeout=120).read())
    return r["choices"][0]["message"]["content"], r.get("usage", {}).get("prompt_tokens"), float(r.get("usage", {}).get("cost", 0) or 0)

def bloco(ds):
    return "\n\n".join(f"[Checagem {i+1}] {d['agencia'] if 'agencia' in d else d['publisher']}, {d['data']}. Título: {d['titulo']}\nAlegação checada: {d['alegacao']}\nTexto: {d['texto'][:MAXCH]}" for i, d in enumerate(ds))

items = json.load(open(SAMPLE)); random.seed(3); results = []; cost = 0.0
for it in items:
    cand = [i for i, d in enumerate(docs) if d["data"] and d["data"] < it["date"] and d["url"] != it["url"]]
    q = ollama_embed([it["claim"]], "query")[0]; q /= np.linalg.norm(q)
    sims = E[cand] @ q; top = [cand[j] for j in np.argsort(-sims)[:K]]
    irrel = random.sample(cand, K)
    row = {**it, "n_base": len(cand), "top_urls": [docs[j]["url"] for j in top], "top_sims": [round(float(E[j] @ q), 3) for j in top]}
    for cond, ds in [("com_rag", [docs[j] for j in top]), ("sem_rag", None), ("irrelevante", [docs[j] for j in irrel])]:
        ev = bloco(ds) if ds else "(nenhuma evidência fornecida)"
        p = PROMPT.format(claim=it["claim"], claimant=it.get("claimant", "não informado"), date=it["date"], evidencias=ev)
        t = time.time()
        try:
            txt, ptok, c = chat(p); cost += c; v = json.loads(txt)["veredito"]
        except Exception as e:
            txt, ptok, v = str(e)[:200], None, "INVALIDO"
        row[cond] = {"pred": v, "ok": v == it["gold"], "wall_s": round(time.time() - t, 1), "prompt_tokens": ptok, "raw": txt[:400]}
    results.append(row)
    print(f"{it['gold']:<9} rag={row['com_rag']['pred']:<9} sem={row['sem_rag']['pred']:<9} irr={row['irrelevante']['pred']:<9} base={len(cand)} sim1={row['top_sims'][0]}  {it['claim'][:50]}", flush=True)

summ = {"model": MODEL, "n": len(results), "k": K, "cost_usd": round(cost, 4)}
for cond in ["com_rag", "sem_rag", "irrelevante"]:
    summ[cond] = {"acc": round(sum(r[cond]["ok"] for r in results) / len(results), 3), "invalid": sum(r[cond]["pred"] == "INVALIDO" for r in results),
                  "pred_falso": sum(r[cond]["pred"] == "falso" for r in results), "mean_wall_s": round(sum(r[cond]["wall_s"] for r in results) / len(results), 1)}
print(json.dumps(summ, ensure_ascii=False, indent=1))
json.dump({"summary": summ, "results": results}, open(OUT, "w"), ensure_ascii=False, indent=1)
