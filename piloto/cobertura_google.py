"""Mede a cobertura da Google Fact Check Tools API para checagens em pt-BR.

Faz consultas por termos genéricos, pagina até o fim ou até o limite, e
resume: agências, anos, campos preenchidos, tamanho dos textos. Guarda o
bruto em piloto/dados/google_claims_raw.jsonl (fora do git).
"""
import json, os, sys, time, urllib.parse, urllib.request, collections

KEY = os.environ["GOOGLE_FACTCHECK_API_KEY"]
OUT_DIR = os.path.join(os.path.dirname(__file__), "dados"); os.makedirs(OUT_DIR, exist_ok=True)
RAW = os.path.join(OUT_DIR, "google_claims_raw.jsonl")
TERMS = sys.argv[1:] or ["vacina", "eleição", "Lula", "Bolsonaro", "governo", "presidente", "STF", "Congresso",
                         "imposto", "economia", "saúde", "educação", "segurança", "PIX", "Petrobras", "Amazônia",
                         "vídeo", "foto", "mensagem", "WhatsApp", "prefeito", "ministro", "deputado", "senador",
                         "polícia", "escola", "dinheiro", "banco", "Copa", "Globo"]
MAX_PAGES = 15

seen = {}; calls = 0
def search(q, tok=None):
    global calls
    p = {"languageCode": "pt-BR", "query": q, "pageSize": 100, "key": KEY}
    if tok: p["pageToken"] = tok
    url = "https://factchecktools.googleapis.com/v1alpha1/claims:search?" + urllib.parse.urlencode(p)
    calls += 1
    return json.loads(urllib.request.urlopen(url, timeout=60).read())

for t in TERMS:
    tok = None; n_t = 0
    for _ in range(MAX_PAGES):
        d = search(t, tok)
        for c in d.get("claims", []):
            for r in c.get("claimReview", []):
                k = r.get("url")
                if k and k not in seen:
                    seen[k] = {"term": t, "text": c.get("text"), "claimant": c.get("claimant"), "claimDate": c.get("claimDate"),
                               "publisher": r.get("publisher", {}).get("name"), "site": r.get("publisher", {}).get("site"),
                               "url": k, "title": r.get("title"), "reviewDate": r.get("reviewDate"), "rating": r.get("textualRating"),
                               "languageCode": r.get("languageCode")}
                    n_t += 1
        tok = d.get("nextPageToken")
        if not tok: break
        time.sleep(0.2)
    print(f"{t:<12} +{n_t:4d}  total únicos {len(seen)}", flush=True)

with open(RAW, "w") as f:
    for v in seen.values(): f.write(json.dumps(v, ensure_ascii=False) + "\n")

vals = list(seen.values())
print("\nchamadas:", calls, "| checagens únicas:", len(vals))
print("\nPor agência:"); [print(f"  {k:<28}{v}") for k, v in collections.Counter(v["publisher"] for v in vals).most_common(20)]
print("\nPor ano da checagem:"); [print(f"  {k} {v}") for k, v in sorted(collections.Counter((v["reviewDate"] or "????")[:4] for v in vals).items())]
br = [v for v in vals if v["publisher"] in ("Aos Fatos", "Lupa", "Agência Lupa", "Estadão", "Estadão Verifica", "UOL Notícias", "UOL Confere", "Boatos.org", "e-farsas", "G1", "Fato ou Fake", "Projeto Comprova", "AFP Checamos", "Comprova")]
print("\nBrasileiras identificadas por ano:"); [print(f"  {k} {v}") for k, v in sorted(collections.Counter((v["reviewDate"] or "????")[:4] for v in br).items())]
print("\nCampos preenchidos (%):")
for fld in ["text", "claimant", "claimDate", "reviewDate", "rating", "title"]:
    print(f"  {fld:<11}{100*sum(1 for v in vals if v.get(fld))/len(vals):5.1f}")
L = [len(v["text"] or "") for v in vals]; L.sort()
print(f"\nTamanho do texto da alegação: mediana {L[len(L)//2]} máx {L[-1]}")
print("\nRótulos mais comuns:"); [print(f"  {k:<28}{v}") for k, v in collections.Counter((v["rating"] or "").strip().lower() for v in vals).most_common(20)]
print("\nRótulos por agência brasileira principal:")
for pub in ["Aos Fatos", "Lupa", "Estadão", "UOL Notícias"]:
    c = collections.Counter((v["rating"] or "").strip().lower() for v in vals if v["publisher"] == pub)
    if c: print(f"  {pub}: {dict(c.most_common(8))}")
