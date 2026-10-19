"""Condição de recuperação ideal, fora do protocolo congelado.

Mede o teto do pipeline quando a checagem de referência está no bloco de
evidências. Não substitui nenhuma condição do experimento principal, que
continua intacto em rodar.py; este arquivo é separado justamente para não
tocar no executor congelado.

Duas variantes:
  oraculo       a checagem de referência entra no formato normal, com o
                veredito da agência visível. É o teto do pipeline com a
                resposta presente no contexto.
  oraculo_cego  a mesma checagem entra sem a linha de veredito e sem o
                título, só com o corpo truncado. É o teto da leitura, sem
                o rótulo entregue de bandeja.

Em ambas, as posições 2 e 3 do bloco são as duas melhores checagens que a
recuperação normal traria, com o mesmo filtro temporal.

Cobertura: só os 200 itens de teste cuja checagem de referência foi
coletada. AFP Checamos e UOL Confere bloqueiam coleta automatizada, e seus
50 itens ficam de fora. A comparação no artigo usa esses mesmos 200 itens
nas outras condições.

Uso:
  python3 experimento/oraculo.py --modelo ollama:qwen3.5:9b-q4_K_M --variante oraculo_cego
"""
import argparse, hashlib, json, os, sys, time, urllib.request, urllib.error
import numpy as np

R = os.path.dirname(os.path.abspath(__file__)); RAIZ = os.path.join(R, "..")
ap = argparse.ArgumentParser()
ap.add_argument("--modelo", required=True)
ap.add_argument("--variante", required=True, choices=["oraculo", "oraculo_cego"])
ap.add_argument("--k", type=int, default=3); ap.add_argument("--maxch", type=int, default=1500)
ap.add_argument("--prompt", default="v1"); ap.add_argument("--limite", type=int, default=0)
A = ap.parse_args()

slug = A.modelo.replace("ollama:", "").replace("/", "_").replace(":", "_")
RUN = f"{A.variante}_{slug}_{A.prompt}_k{A.k}"
OUT = os.path.join(R, "execucoes", RUN + ".jsonl"); META = os.path.join(R, "execucoes", RUN + ".meta.json")
PROMPT = open(os.path.join(R, "prompts", A.prompt + ".txt")).read()
PROMPT_SHA = hashlib.sha256(PROMPT.encode()).hexdigest()
RUNNER_SHA = hashlib.sha256(open(os.path.abspath(__file__), "rb").read()).hexdigest()
EMBEDDING = "embeddinggemma:latest"


def carregar_env():
    p = os.path.join(RAIZ, "piloto", ".env")
    if os.path.exists(p):
        for l in open(p):
            if "=" in l and not l.startswith("#"):
                k, v = l.strip().split("=", 1); os.environ.setdefault(k, v)


carregar_env()

itens = [json.loads(l) for l in open(os.path.join(RAIZ, "dados", "itens.jsonl"))]
itens = [i for i in itens if i["particao"] == "teste"]; itens.sort(key=lambda i: i["id"])
base = [json.loads(l) for l in open(os.path.join(RAIZ, "piloto", "dados", "base.jsonl"))]
base = [b for b in base if b.get("data_item")]
por_url = {b["url_checagem"]: b for b in base}
itens = [i for i in itens if i["url_checagem"] in por_url]
if A.limite: itens = itens[:A.limite]


def ollama(path, body):
    req = urllib.request.Request("http://localhost:11434/api/" + path, json.dumps(body).encode(),
                                 {"Content-Type": "application/json"})
    return json.loads(urllib.request.urlopen(req, timeout=900).read())


def ollama_get(path):
    return json.loads(urllib.request.urlopen(urllib.request.Request("http://localhost:11434/api/" + path), timeout=60).read())


def digests():
    try: tags = {m["name"]: m["digest"] for m in ollama_get("tags")["models"]}
    except Exception: tags = {}
    nome = A.modelo[7:] if A.modelo.startswith("ollama:") else None
    return (tags.get(nome) or tags.get(nome + ":latest") if nome else None), tags.get(EMBEDDING)


def embed(texts, kind):
    out = []
    for t in texts:
        pre = ("task: search result | text: " if kind == "doc" else "task: search result | query: ") + t
        out.append(ollama("embed", {"model": "embeddinggemma", "input": pre[:6000]})["embeddings"][0])
    return np.array(out, dtype=np.float32)


ep = os.path.join(RAIZ, "piloto", "dados", "emb_base.npy"); up = ep + ".urls.json"
urls = [b["url_checagem"] for b in base]
if os.path.exists(ep) and json.load(open(up)) == urls:
    E = np.load(ep)
else:
    sys.exit("índice de embeddings ausente ou desatualizado; rode o experimento principal antes")
E = E / np.linalg.norm(E, axis=1, keepdims=True)


def chamar(prompt):
    if A.modelo.startswith("ollama:"):
        r = ollama("generate", {"model": A.modelo[7:], "prompt": prompt, "stream": False, "think": False,
                                "format": {"type": "object", "properties": {"analise": {"type": "string"},
                                                                            "veredito": {"type": "string", "enum": ["falso", "enganoso"]}},
                                           "required": ["analise", "veredito"]},
                                "options": {"temperature": 0, "num_ctx": 8192, "num_predict": 400}})
        return r["response"], r.get("prompt_eval_count"), r.get("eval_count"), 0.0
    b = {"model": A.modelo, "temperature": 0, "max_tokens": 400,
         "messages": [{"role": "user", "content": prompt}], "response_format": {"type": "json_object"},
         "reasoning": {"effort": "none"}, "usage": {"include": True}}
    req = urllib.request.Request("https://openrouter.ai/api/v1/chat/completions", json.dumps(b).encode(),
                                 {"Content-Type": "application/json", "Authorization": f"Bearer {os.environ['OPENROUTER_API_KEY']}"})
    for tent in range(4):
        try:
            r = json.loads(urllib.request.urlopen(req, timeout=180).read()); u = r.get("usage", {})
            return r["choices"][0]["message"]["content"], u.get("prompt_tokens"), u.get("completion_tokens"), float(u.get("cost") or 0)
        except (urllib.error.URLError, urllib.error.HTTPError, TimeoutError):
            if tent == 3: raise
            time.sleep(5 * (tent + 1))


def bloco_normal(d, i):
    return (f"[Checagem {i}] {d['agencia']}, {d['data_item']}. Veredito da agência: {d['rotulo_original']}\n"
            f"Alegação checada: {d['alegacao']}\nTítulo: {d['titulo_checagem']}\nTexto: {d['texto'][:A.maxch]}")


def bloco_cego(d, i):
    """A checagem de referência sem o veredito e sem o título, que costumam dizer a resposta."""
    return (f"[Checagem {i}] {d['agencia']}, {d['data_item']}.\n"
            f"Alegação checada: {d['alegacao']}\nTexto: {d['texto'][:A.maxch]}")


feitos = set()
if os.path.exists(OUT):
    for l in open(OUT):
        feitos.add(json.loads(l)["id"])
DIG_MODELO, DIG_EMB = digests()
if not os.path.exists(META):
    import subprocess
    commit = subprocess.run(["git", "rev-parse", "--short", "HEAD"], capture_output=True, text=True, cwd=RAIZ).stdout.strip()
    json.dump({"id": RUN, "inicio": time.strftime("%Y-%m-%dT%H:%M:%S"), "modelo": A.modelo,
               "variante": A.variante, "particao": "teste", "k": A.k, "maxch": A.maxch, "prompt": A.prompt,
               "prompt_sha256": PROMPT_SHA, "digest_modelo": DIG_MODELO, "digest_embedding": DIG_EMB,
               "n_itens": len(itens), "n_base": len(base), "commit": commit, "runner": "oraculo.py",
               "runner_sha256": RUNNER_SHA,
               "nota": "condicao de teto, fora do protocolo congelado; vazamento deliberado"},
              open(META, "w"), ensure_ascii=False, indent=1)

print(f"execução {RUN}: {len(itens)} itens, {len(feitos)} já feitos", flush=True)
custo = 0.0
with open(OUT, "a") as out:
    for n, it in enumerate(itens, 1):
        if it["id"] in feitos: continue
        ref = por_url[it["url_checagem"]]
        cand = [j for j, b in enumerate(base) if b["data_item"] < it["data_item"] and b["url_checagem"] != it["url_checagem"]]
        q = embed([it["alegacao"]], "query")[0]; q /= np.linalg.norm(q)
        sims = E[cand] @ q; ordem = np.argsort(-sims)
        top = [cand[j] for j in ordem[:A.k - 1]]; top_sims = [float(sims[j]) for j in ordem[:A.k - 1]]
        primeiro = bloco_normal(ref, 1) if A.variante == "oraculo" else bloco_cego(ref, 1)
        ev = "\n\n".join([primeiro] + [bloco_normal(base[j], i + 2) for i, j in enumerate(top)])
        p = PROMPT.format(claim=it["alegacao"], claimant=it["autor_alegacao"] or "não informado",
                          date=it["data_item"], evidencias=ev)
        t = time.time()
        try:
            txt, ptok, otok, cu = chamar(p); custo += cu
            try: v = json.loads(txt)["veredito"]
            except Exception: v = "INVALIDO"
        except Exception as e:
            txt, ptok, otok, v, cu = "ERRO: " + str(e)[:300], None, None, "INVALIDO", None
        out.write(json.dumps({"id": it["id"], "condicao": A.variante, "rotulo": it["rotulo"], "veredito": v,
                              "acerto": v == it["rotulo"], "data_item": it["data_item"], "composta": it["composta"],
                              "agencia": it["agencia"],
                              "evidencias": [it["url_checagem"]] + [base[j]["url_checagem"] for j in top],
                              "sim_top": top_sims, "prompt_tokens": ptok, "out_tokens": otok, "custo_usd": cu,
                              "latencia_s": round(time.time() - t, 2), "resposta": txt, "prompt": p,
                              "bloco_evidencias": ev, "n_base": len(cand)}, ensure_ascii=False) + "\n")
        out.flush()
        if n % 20 == 0 or n == len(itens):
            print(f"{n}/{len(itens)} custo acumulado US$ {custo:.3f}", flush=True)
print("fim", flush=True)
