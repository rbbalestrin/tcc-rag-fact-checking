"""Baixa e extrai o texto das checagens listadas pela API do Google.

Entrada: piloto/dados/google_claims_raw.jsonl (uma checagem por linha).
Saída:   piloto/dados/checagens_texto.jsonl (uma linha por URL, com texto).
Cache:   piloto/dados/html/<sha1 da URL>.html (bruto, fora do git).

Regras: identifica o projeto no User-Agent, uma requisição a cada
INTERVALO segundos por host, três tentativas com espera crescente, nunca
baixa de novo o que já está no cache. Reexecutar retoma de onde parou.
"""
import hashlib, json, os, sys, time, urllib.request, urllib.error
import trafilatura

RAIZ = os.path.join(os.path.dirname(__file__), "..", "piloto", "dados")
ENTRADA = os.path.join(RAIZ, "google_claims_raw.jsonl")
SAIDA = os.path.join(RAIZ, "checagens_texto.jsonl")
HTML = os.path.join(RAIZ, "html"); os.makedirs(HTML, exist_ok=True)
AGENCIAS = set(sys.argv[1:]) or {"Aos Fatos", "Estadão", "Projeto Comprova"}
UA = "Mozilla/5.0 (compatible; tcc-uri-erechim/0.1; pesquisa academica; 103440@aluno.uricer.edu.br)"
INTERVALO = 2.5

feitas = set()
if os.path.exists(SAIDA):
    for l in open(SAIDA): feitas.add(json.loads(l)["url"])

def baixar(url):
    h = hashlib.sha1(url.encode()).hexdigest(); p = os.path.join(HTML, h + ".html")
    if os.path.exists(p): return open(p, encoding="utf-8", errors="ignore").read(), 200, True
    for tent in range(3):
        try:
            req = urllib.request.Request(url, headers={"User-Agent": UA, "Accept-Language": "pt-BR", "Accept": "text/html"})
            with urllib.request.urlopen(req, timeout=40) as r:
                html = r.read().decode("utf-8", "ignore")
            open(p, "w", encoding="utf-8").write(html)
            return html, 200, False
        except urllib.error.HTTPError as e:
            if e.code in (404, 410, 403): return "", e.code, False
            time.sleep(5 * (tent + 1))
        except Exception:
            time.sleep(5 * (tent + 1))
    return "", 0, False

itens = [json.loads(l) for l in open(ENTRADA)]
itens = [v for v in itens if v["publisher"] in AGENCIAS and v["url"] not in feitas]
print(f"a coletar: {len(itens)} (já feitas: {len(feitas)})", flush=True)
ultimo = {}
with open(SAIDA, "a") as out:
    for i, v in enumerate(itens, 1):
        host = v["url"].split("/")[2]
        espera = INTERVALO - (time.time() - ultimo.get(host, 0))
        if espera > 0: time.sleep(espera)
        html, status, cache = baixar(v["url"])
        if not cache: ultimo[host] = time.time()
        texto = trafilatura.extract(html, include_comments=False, favor_precision=True) if html else None
        meta = trafilatura.extract_metadata(html) if html else None
        out.write(json.dumps({"url": v["url"], "publisher": v["publisher"], "status": status,
                              "texto": texto or "", "titulo_pagina": (meta.title if meta else None),
                              "data_pagina": (meta.date if meta else None), "coletado_em": time.strftime("%Y-%m-%dT%H:%M:%S")},
                             ensure_ascii=False) + "\n"); out.flush()
        if i % 25 == 0 or i == len(itens):
            print(f"{i}/{len(itens)} {v['publisher']:<16} status={status} texto={len(texto or '')}", flush=True)
