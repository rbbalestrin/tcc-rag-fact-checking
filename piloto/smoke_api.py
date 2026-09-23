"""Teste de fumaça, condição sem RAG, modelo via OpenRouter.

Uso: OPENROUTER_API_KEY=... python3 smoke_api.py <modelo> <amostra.json> <saida.json>
Mesmo prompt de smoke_sem_rag.py, temperatura 0, saída JSON, raciocínio
desligado quando o modelo permitir. Registra tokens e custo informado pela API.
"""
import json, os, sys, time, urllib.request

MODEL, SAMPLE, OUT = sys.argv[1], sys.argv[2], sys.argv[3]
CLASSES = os.environ.get("CLASSES", "verdadeiro,enganoso,falso").split(",")
KEY = os.environ["OPENROUTER_API_KEY"]
PROMPT = open(os.environ.get("PROMPT_FILE", os.path.join(os.path.dirname(__file__), "prompt_semrag_v0.txt"))).read()
EFFORT = os.environ.get("REASONING", "none")

def call(claim, date, claimant="não informado"):
    body = {"model": MODEL, "temperature": 0, "max_tokens": 400,
            "messages": [{"role": "user", "content": PROMPT.format(claim=claim, date=date, claimant=claimant)}],
            "response_format": {"type": "json_object"}, "reasoning": {"effort": EFFORT}, "usage": {"include": True}}
    req = urllib.request.Request("https://openrouter.ai/api/v1/chat/completions", json.dumps(body).encode(),
                                 {"Content-Type": "application/json", "Authorization": f"Bearer {KEY}"})
    t = time.time()
    try:
        r = json.loads(urllib.request.urlopen(req, timeout=120).read())
    except urllib.error.HTTPError as e:
        return {"error": e.read().decode()[:300]}, time.time() - t
    return r, time.time() - t

items = json.load(open(SAMPLE)); results = []; cost = 0.0
for it in items:
    r, wall = call(it["claim"], it["date"], it.get("claimant", "não informado"))
    txt = r.get("choices", [{}])[0].get("message", {}).get("content", "") if "error" not in r else ""
    try: v = json.loads(txt)["veredito"]
    except Exception: v = "INVALIDO"
    u = r.get("usage", {}); cost += float(u.get("cost", 0) or 0)
    results.append({**it, "pred": v, "ok": v == it["gold"], "wall_s": round(wall, 2), "prompt_tokens": u.get("prompt_tokens"),
                    "out_tokens": u.get("completion_tokens"), "raw": (txt or r.get("error", ""))[:300]})
    print(f"{it['gold']:<11} {v:<11} {'OK ' if v == it['gold'] else 'ERR'} {wall:5.1f}s  {it['claim'][:60]}")
summary = {"model": MODEL, "n": len(results), "acc": round(sum(x["ok"] for x in results) / len(results), 3),
           "invalid": sum(x["pred"] == "INVALIDO" for x in results), "mean_wall_s": round(sum(x["wall_s"] for x in results) / len(results), 2),
           "cost_usd": round(cost, 5), "pred_dist": {k: sum(x["pred"] == k for x in results) for k in CLASSES + ["INVALIDO"]}}
print(json.dumps(summary, ensure_ascii=False, indent=1))
json.dump({"summary": summary, "results": results}, open(OUT, "w"), ensure_ascii=False, indent=1)
