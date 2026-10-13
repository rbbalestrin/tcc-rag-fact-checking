"""Executa as condições do experimento sobre uma partição do dataset.

Uso:
  python3 experimento/rodar.py --modelo ollama:qwen3.5:9b-q4_K_M --particao calibracao \
      --condicoes com_rag,sem_rag,irrelevante --k 3 --maxch 1500 --prompt v1 --rep 1

Saída: experimento/execucoes/<id>.jsonl (uma linha por item e condição) e
<id>.meta.json com todos os parâmetros. Reexecutar com o mesmo id retoma.
"""
import argparse, hashlib, json, os, sys, time, random, subprocess, urllib.request, urllib.error
import numpy as np

R = os.path.dirname(os.path.abspath(__file__)); RAIZ = os.path.join(R, "..")
ap = argparse.ArgumentParser()
ap.add_argument("--modelo", required=True); ap.add_argument("--particao", default="calibracao")
ap.add_argument("--condicoes", default="com_rag,sem_rag,irrelevante"); ap.add_argument("--k", type=int, default=3)
ap.add_argument("--maxch", type=int, default=1500); ap.add_argument("--prompt", default="v1")
ap.add_argument("--rep", type=int, default=1); ap.add_argument("--id", default=None); ap.add_argument("--limite", type=int, default=0)
A = ap.parse_args()
CONDS = A.condicoes.split(",")
slug = A.modelo.replace("ollama:", "").replace("/", "_").replace(":", "_")
RUN = A.id or f"{A.particao}_{slug}_{A.prompt}_k{A.k}_r{A.rep}"
OUT = os.path.join(R, "execucoes", RUN + ".jsonl"); META = os.path.join(R, "execucoes", RUN + ".meta.json")
PROMPT = open(os.path.join(R, "prompts", A.prompt + ".txt")).read()
PROMPT_SHA = hashlib.sha256(PROMPT.encode()).hexdigest()
RUNNER_SHA = hashlib.sha256(open(os.path.abspath(__file__), "rb").read()).hexdigest()
EMBEDDING = "embeddinggemma:latest"

def carregar_env():
    p = os.path.join(RAIZ, "piloto", ".env")
    if os.path.exists(p):
        for l in open(p):
            if "=" in l and not l.startswith("#"): k, v = l.strip().split("=", 1); os.environ.setdefault(k, v)
carregar_env()

itens = [json.loads(l) for l in open(os.path.join(RAIZ, "dados", "itens.jsonl"))]
itens = [i for i in itens if i["particao"] == A.particao]; itens.sort(key=lambda i: i["id"])
if A.limite: itens = itens[:A.limite]
base = [json.loads(l) for l in open(os.path.join(RAIZ, "piloto", "dados", "base.jsonl"))]
base = [b for b in base if b.get("data_item")]

def ollama(path, body):
    req = urllib.request.Request("http://localhost:11434/api/" + path, json.dumps(body).encode(), {"Content-Type": "application/json"})
    return json.loads(urllib.request.urlopen(req, timeout=900).read())

def digests():
    """Digest dos modelos no Ollama local; None para modelos de API."""
    try: tags = {m["name"]: m["digest"] for m in ollama_get("tags")["models"]}
    except Exception: tags = {}
    nome = A.modelo[7:] if A.modelo.startswith("ollama:") else None
    return (tags.get(nome) or tags.get(nome + ":latest") if nome else None), tags.get(EMBEDDING)

def ollama_get(path):
    return json.loads(urllib.request.urlopen(urllib.request.Request("http://localhost:11434/api/" + path), timeout=60).read())

def embed(texts, kind):
    out = []
    for t in texts:
        pre = ("task: search result | text: " if kind == "doc" else "task: search result | query: ") + t
        out.append(ollama("embed", {"model": "embeddinggemma", "input": pre[:6000]})["embeddings"][0])
    return np.array(out, dtype=np.float32)

ep = os.path.join(RAIZ, "piloto", "dados", "emb_base.npy"); up = ep + ".urls.json"
urls = [b["url_checagem"] for b in base]
if os.path.exists(ep) and json.load(open(up)) == urls: E = np.load(ep)
else:
    t = time.time(); E = embed([f"{b['alegacao']}\n{b['texto']}" for b in base], "doc"); np.save(ep, E); json.dump(urls, open(up, "w"))
    print(f"base indexada: {len(base)} em {time.time()-t:.0f}s", flush=True)
E = E / np.linalg.norm(E, axis=1, keepdims=True)

def chamar(prompt):
    if A.modelo.startswith("ollama:"):
        r = ollama("generate", {"model": A.modelo[7:], "prompt": prompt, "stream": False, "think": False,
                                "format": {"type": "object", "properties": {"analise": {"type": "string"}, "veredito": {"type": "string", "enum": ["falso", "enganoso"]}}, "required": ["analise", "veredito"]},
                                "options": {"temperature": 0, "num_ctx": 8192, "num_predict": 400}})
        return r["response"], r.get("prompt_eval_count"), r.get("eval_count"), 0.0
    b = {"model": A.modelo, "temperature": 0, "max_tokens": 400, "messages": [{"role": "user", "content": prompt}],
         "response_format": {"type": "json_object"}, "reasoning": {"effort": "none"}, "usage": {"include": True}}
    req = urllib.request.Request("https://openrouter.ai/api/v1/chat/completions", json.dumps(b).encode(),
                                 {"Content-Type": "application/json", "Authorization": f"Bearer {os.environ['OPENROUTER_API_KEY']}"})
    for tent in range(4):
        try:
            r = json.loads(urllib.request.urlopen(req, timeout=180).read()); u = r.get("usage", {})
            return r["choices"][0]["message"]["content"], u.get("prompt_tokens"), u.get("completion_tokens"), float(u.get("cost") or 0)
        except (urllib.error.URLError, urllib.error.HTTPError, TimeoutError) as e:
            if tent == 3: raise
            time.sleep(5 * (tent + 1))

def bloco(ds):
    return "\n\n".join(f"[Checagem {i+1}] {d['agencia']}, {d['data_item']}. Veredito da agência: {d['rotulo_original']}\nAlegação checada: {d['alegacao']}\nTítulo: {d['titulo_checagem']}\nTexto: {d['texto'][:A.maxch]}" for i, d in enumerate(ds))

feitos = set()
if os.path.exists(OUT):
    for l in open(OUT): d = json.loads(l); feitos.add((d["id"], d["condicao"]))
DIG_MODELO, DIG_EMB = digests()
PARAMS = {"modelo": A.modelo, "particao": A.particao, "condicoes": CONDS, "k": A.k, "maxch": A.maxch, "prompt": A.prompt, "rep": A.rep,
          "prompt_sha256": PROMPT_SHA, "digest_modelo": DIG_MODELO, "digest_embedding": DIG_EMB}
if os.path.exists(META):
    meta = json.load(open(META))
    # Numa retomada, qualquer parâmetro já registrado precisa coincidir. Chaves ausentes em metadados antigos são só avisadas.
    divergentes = {k: (meta[k], v) for k, v in PARAMS.items() if k in meta and meta[k] != v}
    if divergentes:
        sys.exit(f"retomada abortada: parâmetros diferentes do registrado em {META}: {divergentes}")
    for k in [k for k in PARAMS if k not in meta]: print(f"aviso: metadado antigo sem '{k}'; valor atual: {PARAMS[k]}", flush=True)
else:
    commit = subprocess.run(["git", "rev-parse", "--short", "HEAD"], capture_output=True, text=True, cwd=RAIZ).stdout.strip()
    ver = subprocess.run(["ollama", "--version"], capture_output=True, text=True).stdout.strip()
    json.dump({"id": RUN, "inicio": time.strftime("%Y-%m-%dT%H:%M:%S"), **PARAMS, "n_itens": len(itens), "n_base": len(base), "commit": commit,
               "ollama": ver, "embedding": EMBEDDING, "runner_sha256": RUNNER_SHA, "semente_irrelevante": 1000 + A.rep},
              open(META, "w"), ensure_ascii=False, indent=1)
rng = random.Random(1000 + A.rep)
print(f"execução {RUN}: {len(itens)} itens, {len(CONDS)} condições, {len(feitos)} já feitas", flush=True)
custo = 0.0
with open(OUT, "a") as out:
    for n, it in enumerate(itens, 1):
        pend = [c for c in CONDS if (it["id"], c) not in feitos]
        cand = [j for j, b in enumerate(base) if b["data_item"] < it["data_item"] and b["url_checagem"] != it["url_checagem"]]
        # Consome o mesmo sorteio por item, inclusive ao retomar uma execução.
        irr = rng.sample(cand, A.k)
        if not pend: continue
        q = embed([it["alegacao"]], "query")[0]; q /= np.linalg.norm(q)
        sims = E[cand] @ q; ordem = np.argsort(-sims); top = [cand[j] for j in ordem[:A.k]]; top_sims = [float(sims[j]) for j in ordem[:A.k]]
        for c in pend:
            ds = [base[j] for j in top] if c == "com_rag" else [base[j] for j in irr] if c == "irrelevante" else None
            ev = bloco(ds) if ds else "(nenhuma evidência fornecida)"
            p = PROMPT.format(claim=it["alegacao"], claimant=it["autor_alegacao"] or "não informado", date=it["data_item"], evidencias=ev)
            t = time.time()
            try:
                txt, ptok, otok, cu = chamar(p); custo += cu
                try: v = json.loads(txt)["veredito"]
                except Exception: v = "INVALIDO"
            except Exception as e:
                txt, ptok, otok, v, cu = "ERRO: " + str(e)[:300], None, None, "INVALIDO", None
            out.write(json.dumps({"id": it["id"], "condicao": c, "rotulo": it["rotulo"], "veredito": v, "acerto": v == it["rotulo"],
                                  "data_item": it["data_item"], "composta": it["composta"], "agencia": it["agencia"],
                                  "evidencias": [base[j]["url_checagem"] for j in (top if c == "com_rag" else irr)] if ds else [],
                                  "sim_top": top_sims, "prompt_tokens": ptok, "out_tokens": otok, "custo_usd": cu, "latencia_s": round(time.time() - t, 2),
                                  "resposta": txt, "prompt": p, "bloco_evidencias": ev, "n_base": len(cand)}, ensure_ascii=False) + "\n"); out.flush()
        if n % 10 == 0 or n == len(itens):
            print(f"{n}/{len(itens)} custo acumulado US$ {custo:.3f}", flush=True)
print("fim", flush=True)
