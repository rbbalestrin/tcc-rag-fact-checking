"""Teste de fumaça do piloto: condição sem RAG, modelo local via Ollama.

Uso: python3 smoke_sem_rag.py <modelo> <amostra.json> <saida.json>
Mede latência, tokens, memória residente do servidor e acerto sobre uma
amostra pequena. Não é o experimento; serve para escolher modelos.
"""
import json, sys, time, subprocess, urllib.request

MODEL, SAMPLE, OUT = sys.argv[1], sys.argv[2], sys.argv[3]
PROMPT = """Você é um verificador de fatos. Classifique a alegação abaixo em exatamente uma das categorias: "verdadeiro", "enganoso" ou "falso".
- verdadeiro: a alegação é correta.
- enganoso: a alegação tem base real, mas está exagerada, distorcida, sem contexto ou imprecisa.
- falso: a alegação é incorreta ou inventada.

Alegação: "{claim}"
Data em que circulou: {date}

Responda apenas com JSON no formato {{"veredito": "...", "justificativa": "uma frase"}}."""

SCHEMA = {"type": "object", "properties": {"veredito": {"type": "string", "enum": ["verdadeiro", "enganoso", "falso"]}, "justificativa": {"type": "string"}}, "required": ["veredito", "justificativa"]}

def call(claim, date):
    body = json.dumps({"model": MODEL, "prompt": PROMPT.format(claim=claim, date=date), "stream": False,
                       "think": False, "format": SCHEMA, "options": {"temperature": 0, "num_ctx": 4096, "num_predict": 200}}).encode()
    req = urllib.request.Request("http://localhost:11434/api/generate", body, {"Content-Type": "application/json"})
    t = time.time(); r = json.loads(urllib.request.urlopen(req, timeout=600).read()); wall = time.time() - t
    return r, wall

def mem_mb():
    ps = subprocess.run(["ollama", "ps"], capture_output=True, text=True).stdout
    return ps.strip().splitlines()[-1] if ps.strip() else ""

items = json.load(open(SAMPLE))
results = []
for it in items:
    r, wall = call(it["claim"], it["date"])
    try:
        v = json.loads(r["response"])["veredito"]
    except Exception:
        v = "INVALIDO"
    results.append({**it, "pred": v, "ok": v == it["gold"], "wall_s": round(wall, 2),
                    "prompt_tokens": r.get("prompt_eval_count"), "out_tokens": r.get("eval_count"),
                    "eval_tok_s": round(r.get("eval_count", 0) / max(r.get("eval_duration", 1) / 1e9, 1e-9), 1),
                    "raw": r["response"][:300]})
    print(f"{it['gold']:<11} {v:<11} {'OK ' if v == it['gold'] else 'ERR'} {wall:5.1f}s  {it['claim'][:60]}")

acc = sum(x["ok"] for x in results) / len(results)
summary = {"model": MODEL, "n": len(results), "acc": round(acc, 3), "invalid": sum(x["pred"] == "INVALIDO" for x in results),
           "mean_wall_s": round(sum(x["wall_s"] for x in results) / len(results), 2),
           "mean_eval_tok_s": round(sum(x["eval_tok_s"] for x in results) / len(results), 1), "ollama_ps": mem_mb()}
print(json.dumps(summary, ensure_ascii=False, indent=1))
json.dump({"summary": summary, "results": results}, open(OUT, "w"), ensure_ascii=False, indent=1)
