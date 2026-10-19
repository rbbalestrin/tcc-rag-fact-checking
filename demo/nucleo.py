"""Núcleo da demonstração: recuperação, montagem do prompt e chamada do modelo.

Reproduz o caminho do experimento item a item, com uma diferença declarada:
aqui não há filtro temporal. No experimento o corte existia para impedir que
um item recuperasse a própria checagem de referência. Na demonstração a
alegação é digitada por quem usa, não existe checagem de referência, e
esconder as checagens recentes só tornaria o sistema pior sem proteger nada.

A extração de alegações a partir de texto livre existe só aqui. O
experimento não a avalia, e a interface precisa dizer isso.
"""
import json, os, urllib.request, urllib.error
import numpy as np

R = os.path.dirname(os.path.abspath(__file__)); RAIZ = os.path.join(R, "..")
EXP = os.path.join(RAIZ, "experimento")
EMBEDDING = "embeddinggemma"
MODELO_LOCAL = "qwen3.5:9b-q4_K_M"
MODELO_API = "openai/gpt-5.6-luna"
MAXCH = 1500

PROMPT_VEREDITO = open(os.path.join(EXP, "prompts", "v1.txt")).read()

PROMPT_EXTRACAO = """Você recebe um texto que circulou publicamente. Sua tarefa é listar as alegações factuais verificáveis que ele contém.

Uma alegação verificável afirma um fato concreto que poderia ser confrontado com evidências: um número, um evento, uma declaração atribuída a alguém, uma decisão tomada. Não são alegações verificáveis: opiniões, juízos de valor, previsões sobre o futuro e perguntas retóricas.

Escreva cada alegação como uma frase única, autocontida, que faça sentido fora do texto. Não copie o texto inteiro. Se o texto não tiver nenhuma alegação verificável, devolva uma lista vazia.

Texto:
\"\"\"{texto}\"\"\"

Responda apenas com JSON no formato {{"alegacoes": ["primeira alegação", "segunda alegação"]}}."""


def carregar_env():
    p = os.path.join(RAIZ, "piloto", ".env")
    if os.path.exists(p):
        for l in open(p):
            if "=" in l and not l.startswith("#"):
                k, v = l.strip().split("=", 1); os.environ.setdefault(k, v)


def ollama(path, body, timeout=900):
    req = urllib.request.Request("http://localhost:11434/api/" + path, json.dumps(body).encode(),
                                 {"Content-Type": "application/json"})
    return json.loads(urllib.request.urlopen(req, timeout=timeout).read())


def ollama_vivo():
    try:
        urllib.request.urlopen(urllib.request.Request("http://localhost:11434/api/tags"), timeout=3)
        return True
    except Exception:
        return False


class Base:
    """A base de checagens e seu índice de embeddings, carregados uma vez."""

    def __init__(self):
        caminho = os.path.join(RAIZ, "piloto", "dados", "base.jsonl")
        self.docs = [json.loads(l) for l in open(caminho)]
        self.docs = [d for d in self.docs if d.get("data_item") and d.get("texto")]
        ep = os.path.join(RAIZ, "piloto", "dados", "emb_base.npy")
        up = ep + ".urls.json"
        if not os.path.exists(ep):
            raise SystemExit("índice de embeddings ausente. Rode o experimento uma vez para gerá-lo.")
        urls_idx = json.load(open(up))
        E = np.load(ep)
        pos = {u: i for i, u in enumerate(urls_idx)}
        linhas = [pos[d["url_checagem"]] for d in self.docs if d["url_checagem"] in pos]
        self.docs = [d for d in self.docs if d["url_checagem"] in pos]
        E = E[linhas]
        self.E = E / np.linalg.norm(E, axis=1, keepdims=True)

    def recuperar(self, alegacao, k=3):
        q = np.array(ollama("embed", {"model": EMBEDDING,
                                      "input": ("task: search result | query: " + alegacao)[:6000]},
                            timeout=60)["embeddings"][0], dtype=np.float32)
        q /= np.linalg.norm(q)
        sims = self.E @ q
        ordem = np.argsort(-sims)[:k]
        return [(self.docs[j], float(sims[j])) for j in ordem]


def montar_bloco(recuperadas):
    return "\n\n".join(
        f"[Checagem {i+1}] {d['agencia']}, {d['data_item']}. Veredito da agência: {d['rotulo_original']}\n"
        f"Alegação checada: {d['alegacao']}\nTítulo: {d['titulo_checagem']}\nTexto: {d['texto'][:MAXCH]}"
        for i, (d, _) in enumerate(recuperadas))


def montar_prompt(alegacao, autor, data, recuperadas):
    bloco = montar_bloco(recuperadas) if recuperadas else "(nenhuma evidência fornecida)"
    return PROMPT_VEREDITO.format(claim=alegacao, claimant=autor or "não informado",
                                  date=data or "não informada", evidencias=bloco)


def chamar(prompt, modelo, esquema=None, max_tokens=400):
    """Devolve (texto, custo_usd). esquema só vale para o modelo local."""
    if modelo == "local":
        corpo = {"model": MODELO_LOCAL, "prompt": prompt, "stream": False, "think": False,
                 "options": {"temperature": 0, "num_ctx": 8192, "num_predict": max_tokens}}
        if esquema: corpo["format"] = esquema
        return ollama("generate", corpo)["response"], 0.0
    carregar_env()
    chave = os.environ.get("OPENROUTER_API_KEY")
    if not chave:
        raise RuntimeError("OPENROUTER_API_KEY ausente em piloto/.env")
    corpo = {"model": MODELO_API, "temperature": 0, "max_tokens": max_tokens,
             "messages": [{"role": "user", "content": prompt}],
             "response_format": {"type": "json_object"}, "reasoning": {"effort": "none"},
             "usage": {"include": True}}
    req = urllib.request.Request("https://openrouter.ai/api/v1/chat/completions", json.dumps(corpo).encode(),
                                 {"Content-Type": "application/json", "Authorization": "Bearer " + chave})
    r = json.loads(urllib.request.urlopen(req, timeout=180).read())
    return r["choices"][0]["message"]["content"], float((r.get("usage") or {}).get("cost") or 0)


ESQUEMA_VEREDITO = {"type": "object", "properties": {"analise": {"type": "string"},
                                                     "veredito": {"type": "string", "enum": ["falso", "enganoso"]}},
                    "required": ["analise", "veredito"]}
ESQUEMA_EXTRACAO = {"type": "object", "properties": {"alegacoes": {"type": "array", "items": {"type": "string"}}},
                    "required": ["alegacoes"]}


def verificar(base, alegacao, autor, data, modelo, com_rag=True, k=3):
    recuperadas = base.recuperar(alegacao, k) if com_rag else []
    prompt = montar_prompt(alegacao, autor, data, recuperadas)
    bruto, custo = chamar(prompt, modelo, ESQUEMA_VEREDITO)
    try:
        d = json.loads(bruto)
        veredito, analise = d.get("veredito", "INVALIDO"), d.get("analise", "")
    except Exception:
        veredito, analise = "INVALIDO", bruto[:600]
    return {"alegacao": alegacao, "veredito": veredito, "analise": analise,
            "evidencias": [{"agencia": d["agencia"], "data": d["data_item"], "titulo": d["titulo_checagem"],
                            "url": d["url_checagem"], "veredito_agencia": d["rotulo_original"],
                            "similaridade": round(s, 3), "trecho": d["texto"][:400]}
                           for d, s in recuperadas],
            "prompt": prompt, "resposta_bruta": bruto, "custo_usd": round(custo, 5)}


def extrair(texto, modelo):
    bruto, custo = chamar(PROMPT_EXTRACAO.format(texto=texto[:6000]), modelo, ESQUEMA_EXTRACAO, max_tokens=800)
    try:
        als = json.loads(bruto).get("alegacoes", [])
    except Exception:
        als = []
    return [a.strip() for a in als if isinstance(a, str) and a.strip()][:8], round(custo, 5)
