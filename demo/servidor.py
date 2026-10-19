"""Servidor da demonstração. Biblioteca padrão apenas, sem framework.

Uso:
  python3 demo/servidor.py            abre em http://localhost:8765
  python3 demo/servidor.py --porta N

A base e o índice são carregados uma vez, na subida. O primeiro veredito do
modelo local demora mais, porque o Ollama carrega o modelo na memória.
"""
import argparse, json, os, sys, threading, traceback
from http.server import BaseHTTPRequestHandler, ThreadingHTTPServer

sys.path.insert(0, os.path.dirname(os.path.abspath(__file__)))
import nucleo

R = os.path.dirname(os.path.abspath(__file__))
BASE = None
TRAVA = threading.Lock()


class Handler(BaseHTTPRequestHandler):
    def log_message(self, fmt, *a):
        sys.stderr.write("  %s\n" % (fmt % a))

    def _envia(self, codigo, corpo, tipo="application/json; charset=utf-8"):
        dados = corpo if isinstance(corpo, bytes) else corpo.encode("utf-8")
        self.send_response(codigo)
        self.send_header("Content-Type", tipo)
        self.send_header("Content-Length", str(len(dados)))
        self.end_headers()
        self.wfile.write(dados)

    def do_GET(self):
        if self.path in ("/", "/index.html"):
            with open(os.path.join(R, "pagina.html"), "rb") as f:
                return self._envia(200, f.read(), "text/html; charset=utf-8")
        if self.path == "/api/estado":
            return self._envia(200, json.dumps({
                "checagens": len(BASE.docs),
                "ollama": nucleo.ollama_vivo(),
                "modelo_local": nucleo.MODELO_LOCAL,
                "modelo_api": nucleo.MODELO_API,
                "tem_chave": bool(os.environ.get("OPENROUTER_API_KEY")),
            }))
        return self._envia(404, json.dumps({"erro": "rota desconhecida"}))

    def do_POST(self):
        tam = int(self.headers.get("Content-Length") or 0)
        try:
            dados = json.loads(self.rfile.read(tam) or b"{}")
        except Exception:
            return self._envia(400, json.dumps({"erro": "corpo inválido"}))
        try:
            if self.path == "/api/verificar":
                alegacao = (dados.get("alegacao") or "").strip()
                if not alegacao:
                    return self._envia(400, json.dumps({"erro": "alegação vazia"}))
                with TRAVA:
                    r = nucleo.verificar(BASE, alegacao, dados.get("autor"), dados.get("data"),
                                         dados.get("modelo", "local"), dados.get("com_rag", True))
                return self._envia(200, json.dumps(r, ensure_ascii=False))
            if self.path == "/api/extrair":
                texto = (dados.get("texto") or "").strip()
                if not texto:
                    return self._envia(400, json.dumps({"erro": "texto vazio"}))
                with TRAVA:
                    als, custo = nucleo.extrair(texto, dados.get("modelo", "local"))
                return self._envia(200, json.dumps({"alegacoes": als, "custo_usd": custo}, ensure_ascii=False))
        except Exception as e:
            traceback.print_exc()
            return self._envia(500, json.dumps({"erro": str(e)[:300]}, ensure_ascii=False))
        return self._envia(404, json.dumps({"erro": "rota desconhecida"}))


def main():
    global BASE
    ap = argparse.ArgumentParser()
    ap.add_argument("--porta", type=int, default=8765)
    a = ap.parse_args()
    nucleo.carregar_env()
    if not nucleo.ollama_vivo():
        print("aviso: Ollama não responde em localhost:11434. O modelo local não vai funcionar.")
        print("       suba com `ollama serve` em outro terminal.")
    print("carregando a base de checagens e o índice...")
    BASE = nucleo.Base()
    print(f"base pronta: {len(BASE.docs)} checagens")
    srv = ThreadingHTTPServer(("127.0.0.1", a.porta), Handler)
    print(f"demonstração em http://localhost:{a.porta}  (ctrl+c encerra)")
    try:
        srv.serve_forever()
    except KeyboardInterrupt:
        print("\nencerrado")


if __name__ == "__main__":
    main()
