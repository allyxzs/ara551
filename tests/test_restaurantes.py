import json
import os
import sys
import threading
import unittest
import urllib.request
from http.server import ThreadingHTTPServer

sys.path.insert(0, os.path.join(os.path.dirname(__file__), "..", "src"))
from restaurantes import core, server  # noqa: E402


class TestCardapio(unittest.TestCase):
    def test_margem_e_lucro(self):
        itens = core.analisar_cardapio(core.dados_demo()["cardapio"])
        feijoada = next(i for i in itens if i["prato"] == "Feijoada completa")
        self.assertEqual(feijoada["margem"], 25.2)
        self.assertEqual(feijoada["margem_pct"], 60.0)
        self.assertEqual(feijoada["lucro_dia"], 957.6)
        self.assertFalse(feijoada["alerta_margem"])

    def test_alerta_margem_apertada(self):
        itens = core.analisar_cardapio(core.dados_demo()["cardapio"])
        camarao = next(i for i in itens if "Camarão" in i["prato"])
        self.assertTrue(camarao["alerta_margem"])
        self.assertEqual(camarao["margem_pct"], 31.25)

    def test_ordenado_por_lucro_e_estrela(self):
        resumo = core.analisar(core.dados_demo())
        lucros = [i["lucro_dia"] for i in resumo["cardapio"]]
        self.assertEqual(lucros, sorted(lucros, reverse=True))
        self.assertEqual(resumo["prato_estrela"], "Feijoada completa")

    def test_item_invalido(self):
        with self.assertRaises(core.ErroRestaurante):
            core.analisar_cardapio([{"prato": "X", "preco": 0, "custo": 1}])
        with self.assertRaises(core.ErroRestaurante):
            core.analisar({"cardapio": []})


class TestSalaoDeliveryEquipe(unittest.TestCase):
    def setUp(self):
        self.resumo = core.analisar(core.dados_demo())

    def test_mesas(self):
        m = self.resumo["mesas"]
        self.assertEqual((m["ocupadas"], m["livres"]), (5, 3))
        self.assertEqual(m["numeros_livres"], [3, 5, 7])
        self.assertEqual(m["consumo_aberto"], 936.0)
        self.assertEqual(m["ticket_medio_mesa"], 187.2)
        self.assertEqual(m["ocupacao_pct"], 62.5)

    def test_delivery_atrasado(self):
        d = self.resumo["delivery"]
        self.assertEqual(d["por_status"],
                         {"entregue": 1, "preparando": 2, "saiu": 2})
        self.assertEqual([a["id"] for a in d["atrasados"]], ["D-103"])
        self.assertEqual(d["receita"], 483.0)

    def test_equipe(self):
        e = self.resumo["equipe"]
        self.assertEqual(e["escalados"], 5)
        self.assertEqual(e["de_folga"], ["Fábio"])
        self.assertIn("Ana (garçom)", e["por_turno"]["almoço"])

    def test_alertas(self):
        texto = " ".join(self.resumo["alertas"])
        self.assertIn("Camarão", texto)
        self.assertIn("D-103", texto)


class TestDemoGrafico(unittest.TestCase):
    def test_demo_deterministica(self):
        self.assertEqual(core.demo(), core.demo())
        self.assertEqual(core.demo()["dados"]["data"], "2026-12-15")

    def test_grafico_deterministico(self):
        svg = core.grafico_svg()
        self.assertEqual(svg, core.grafico_svg())
        self.assertIn("Feijoada completa", svg)
        self.assertTrue(svg.startswith("<svg"))


class TestServidor(unittest.TestCase):
    @classmethod
    def setUpClass(cls):
        cls.httpd = ThreadingHTTPServer(("127.0.0.1", 0),
                                        server.fazer_handler())
        cls.porta = cls.httpd.server_address[1]
        cls.thread = threading.Thread(target=cls.httpd.serve_forever,
                                      daemon=True)
        cls.thread.start()

    @classmethod
    def tearDownClass(cls):
        cls.httpd.shutdown()

    def _get(self, caminho):
        with urllib.request.urlopen(
                f"http://127.0.0.1:{self.porta}{caminho}") as r:
            return r.status, r.read().decode("utf-8")

    def test_health(self):
        _, corpo = self._get("/api/health")
        dados = json.loads(corpo)
        self.assertEqual(dados, {"ok": True, "agente": "ara551",
                                 "porta": 5510, "versao": core.VERSAO})

    def test_demo_e_pagina(self):
        _, corpo = self._get("/api/demo")
        self.assertEqual(json.loads(corpo)["resumo"]["prato_estrela"],
                         "Feijoada completa")
        _, pagina = self._get("/")
        self.assertIn("CARDÁPIO DO DIA", pagina)
        self.assertIn("MESAS DO SALÃO", pagina)

    def test_post_analisar(self):
        corpo = json.dumps(core.dados_demo()).encode("utf-8")
        req = urllib.request.Request(
            f"http://127.0.0.1:{self.porta}/api/analisar", data=corpo,
            headers={"Content-Type": "application/json"}, method="POST")
        with urllib.request.urlopen(req) as r:
            resumo = json.loads(r.read().decode("utf-8"))
        self.assertEqual(resumo["mesas"]["ocupadas"], 5)


if __name__ == "__main__":
    unittest.main()
