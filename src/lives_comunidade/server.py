import json
from http.server import BaseHTTPRequestHandler, ThreadingHTTPServer
from . import core
from .web import PAGINA

def fazer_handler():
    class Handler(BaseHTTPRequestHandler):
        def log_message(self,*a): pass
        def _enviar(self,codigo,corpo,tipo="application/json; charset=utf-8"):
            dados=corpo.encode() if isinstance(corpo,str) else corpo
            self.send_response(codigo);self.send_header("Content-Type",tipo)
            self.send_header("Content-Length",str(len(dados)));self.end_headers()
            self.wfile.write(dados)
        def do_GET(self):
            if self.path=="/": self._enviar(200,PAGINA,"text/html; charset=utf-8")
            elif self.path=="/api/health":
                self._enviar(200,json.dumps({"ok":True,"agente":"ara241","porta":2410}))
            elif self.path=="/api/demo":
                self._enviar(200,json.dumps(core.demo(),ensure_ascii=False))
            else: self._enviar(404,json.dumps({"erro":"rota não encontrada"},ensure_ascii=False))
        def do_POST(self):
            if self.path!="/api/analisar":
                self._enviar(404,json.dumps({"erro":"rota não encontrada"},ensure_ascii=False));return
            try:
                n=int(self.headers.get("Content-Length",0))
                corpo=json.loads(self.rfile.read(n) or b"{}")
                dados=corpo.get("dados",corpo) if isinstance(corpo,dict) else corpo
                self._enviar(200,json.dumps(core.analisar(dados),ensure_ascii=False))
            except (ValueError,core.ErroLive) as e:
                self._enviar(400,json.dumps({"erro":str(e)},ensure_ascii=False))
    return Handler

def servir(porta=2410):
    s=ThreadingHTTPServer(("127.0.0.1",porta),fazer_handler())
    print(f"ARA 241 Lives com a Comunidade em http://127.0.0.1:{porta} (Ctrl+C para parar)")
    try: s.serve_forever()
    except KeyboardInterrupt: pass
