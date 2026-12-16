import json, sys, threading, unittest, urllib.request
from http.server import ThreadingHTTPServer
from pathlib import Path
sys.path.insert(0,str(Path(__file__).resolve().parents[1]/"src"))
from lives_comunidade import core
from lives_comunidade.cli import main as cli
from lives_comunidade.server import fazer_handler

class TestNucleo(unittest.TestCase):
    def test_demo_valores(self):
        d=core.demo()
        self.assertEqual(d["roteiro"]["duracao_roteiro_min"],60)
        self.assertEqual(d["roteiro"]["diferenca_min"],0)
        self.assertEqual(len(d["fila_perguntas"]),4)
        self.assertEqual(d["perguntas_duplicadas_removidas"],1)
        self.assertEqual(d["resumo_chat"],{"total":7,"sinalizadas":5,"ocultar_e_revisar":2,"modo_lento_seg":5})
        self.assertEqual(d["prontidao"],90)
        self.assertTrue(d["simulacao_local"])
    def test_fila_ordenada_por_votos(self):
        d=core.demo()
        self.assertEqual([p["votos"] for p in d["fila_perguntas"]],[51,42,35,18])
        self.assertEqual(d["fila_perguntas"][0]["autor"],"bia")
        self.assertEqual(d["perguntas_por_tema"],{"acesso":1,"comunidade":1,"processo":2})
    def test_roteiro_cumulativo_e_estouro(self):
        d=core.analisar({"duracao_min":10,"blocos":[{"nome":"A","minutos":8},{"nome":"B","tipo":"perguntas","minutos":8}]})
        self.assertEqual(d["roteiro"]["blocos"][1]["inicio_min"],8)
        self.assertEqual(d["roteiro"]["diferenca_min"],6)
        self.assertLess(d["prontidao"],100)
    def test_sem_interacao_penaliza(self):
        d=core.analisar({"duracao_min":10,"blocos":[{"nome":"A","minutos":10}]})
        self.assertFalse(d["roteiro"]["tem_interacao"])
        self.assertTrue(any("interação" in r for r in d["recomendacoes"]))
    def test_moderacao_motivos(self):
        d=core.demo(); motivos=[tuple(m["motivos"]) for m in d["moderacao"]]
        self.assertIn(("link",),motivos); self.assertIn(("caixa_alta",),motivos)
        self.assertIn(("palavra_bloqueada",),motivos); self.assertIn(("segredo_exposto",),motivos)
        self.assertIn(("link","repeticao"),motivos)
    def test_segredo_mascarado(self):
        saida=json.dumps(core.demo(),ensure_ascii=False)
        self.assertNotIn("segredo123",saida); self.assertIn("token=••••",saida)
        self.assertEqual(core.mascarar("Bearer abc123 ok"),"Bearer •••• ok")
        self.assertIn("a•••@exemplo.com",core.mascarar("ana@exemplo.com"))
    def test_erros(self):
        with self.assertRaises(core.ErroLive): core.analisar({})
        with self.assertRaises(core.ErroLive): core.analisar({"blocos":[{"nome":"A","minutos":0}]})
        with self.assertRaises(core.ErroLive): core.analisar("x")
    def test_grafico_deterministico(self):
        g=core.grafico_svg(); self.assertEqual(g,core.grafico_svg())
        self.assertIn("prontidão 90/100",g); self.assertIn("4 perguntas",g)
    def test_cli_versao_e_demo(self):
        self.assertEqual(cli(["--version"]),0); self.assertEqual(cli(["demo"]),0)
        self.assertEqual(cli(["nada"]),2)

class TestServidor(unittest.TestCase):
    @classmethod
    def setUpClass(cls):
        cls.srv=ThreadingHTTPServer(("127.0.0.1",0),fazer_handler())
        cls.porta=cls.srv.server_address[1]
        threading.Thread(target=cls.srv.serve_forever,daemon=True).start()
    @classmethod
    def tearDownClass(cls): cls.srv.shutdown()
    def _get(self,rota):
        with urllib.request.urlopen(f"http://127.0.0.1:{self.porta}{rota}") as r:
            return r.status,r.read().decode()
    def test_health_demo_pagina(self):
        s,b=self._get("/api/health"); self.assertEqual(s,200)
        self.assertEqual(json.loads(b),{"ok":True,"agente":"ara241","porta":2410})
        s,b=self._get("/api/demo"); self.assertEqual(json.loads(b)["prontidao"],90)
        s,b=self._get("/"); self.assertIn("AO VIVO",b); self.assertIn("Fila de perguntas",b)
    def test_post_analisar_e_erro(self):
        corpo=json.dumps(core.DEMO).encode()
        req=urllib.request.Request(f"http://127.0.0.1:{self.porta}/api/analisar",data=corpo,
            headers={"Content-Type":"application/json"},method="POST")
        with urllib.request.urlopen(req) as r:
            self.assertEqual(json.loads(r.read())["prontidao"],90)
        req=urllib.request.Request(f"http://127.0.0.1:{self.porta}/api/analisar",data=b"{}",
            headers={"Content-Type":"application/json"},method="POST")
        with self.assertRaises(urllib.error.HTTPError) as ctx:
            urllib.request.urlopen(req)
        self.assertEqual(ctx.exception.code,400)

if __name__=="__main__": unittest.main()
