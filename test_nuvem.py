import csv
import json
import unittest
from unittest.mock import patch

from streamlit.testing.v1 import AppTest

import nuvem
import suporte


CEP = "Como funciona a consulta de CEP?"


class TestNuvem(unittest.TestCase):
    @classmethod
    def setUpClass(cls):
        cls.busca = suporte.Busca(cloud=True)

    def setUp(self):
        self.enterContext(patch("nuvem.global_api", nuvem.Limite()))
        self.http = self.enterContext(patch("nuvem.HTTPSConnection"))
        self.conn = self.http.return_value
        self.resp = self.conn.getresponse.return_value
        self.resp.status = 200
        self.simular("A consulta envia apenas o CEP. [1]")

    def simular(self, texto):
        self.resp.read.return_value = json.dumps({"choices": [
            {"message": {"content": texto}, "finish_reason": "stop"}
        ]}).encode()

    def perguntar(self, pergunta=CEP, chave="teste", gerar=True):
        return suporte.responder(self.busca, pergunta, gerar, cloud=True, chave=chave)

    def test_marcadores(self):
        self.simular("A consulta envia **apenas o CEP**. [1]")
        r = self.perguntar()
        self.assertEqual(r["modo"], "Groq")
        self.assertEqual(r["texto"], "A consulta envia apenas o CEP. [1]")

    def test_referencia_ausente(self):
        self.simular("A consulta envia apenas o CEP.")
        self.assertEqual(self.perguntar()["motivo"], "Referências incorretas")

    def test_numero_novo(self):
        self.simular("A consulta envia apenas o CEP 12345678. [1]")
        self.assertEqual(self.perguntar()["motivo"], "Número ausente na fonte")

    def test_vigencia_sem_condicao(self):
        self.simular("A data final é inclusiva. [1]")
        r = self.perguntar("Como deixar a vigência aberta na tributação?")
        self.assertEqual(r["modo"], "Trecho verificado")
        self.assertIn("vazia", r["texto"])

    def test_boleto_sem_documentos(self):
        self.simular("Com um título a receber em aberto, clique em Preparar boleto. [1]")
        r = self.perguntar("Como preparar um boleto?")
        self.assertEqual(r["modo"], "Trecho verificado")
        self.assertIn("CPF ou CNPJ", r["texto"])

    def test_baixa_sem_alerta(self):
        self.simular("Clique em Baixar título. [1] Marque Informar baixa parcial e clique em Revisar baixa. [2]")
        r = self.perguntar("Como informar uma baixa parcial?")
        self.assertEqual(r["modo"], "Trecho verificado")
        self.assertIn("total atualizado", r["texto"])

    def test_baixa_duas_fontes(self):
        self.simular("Clique em Baixar título. [1] Marque Informar baixa parcial e clique em Revisar baixa. Sem a marcação, a baixa quita o total atualizado. [2]")
        self.assertEqual(self.perguntar("Como informar uma baixa parcial?")["modo"], "Groq")

    def test_resposta_incompleta(self):
        self.resp.read.return_value = json.dumps({"choices": [
            {"message": {"content": "A consulta envia o CEP. [1]"}, "finish_reason": "length"}
        ]}).encode()
        self.assertEqual(self.perguntar()["modo"], "Trecho verificado")

    def test_vocabulario(self):
        self.simular("Acesse o navegador do aplicativo remoto. [1]")
        self.assertEqual(self.perguntar()["motivo"], "Vocabulário distante do manual")

    def test_codigo_inline(self):
        self.assertEqual(suporte.normalizar_sintese("Veja \x60[Fiscal]\x60. [1]"), "Veja [Fiscal]. [1]")

    def test_equivalencia_data(self):
        from avaliar_groq import ausentes
        self.assertFalse(ausentes("vazia", "Deixe a data final em branco."))
        self.assertEqual(ausentes("vazia", "Deixe outro campo em branco."), ["vazia"])

    def test_contrato(self):
        self.assertEqual(self.perguntar()["modo"], "Groq")
        self.http.assert_called_once_with("api.groq.com", timeout=15)
        metodo, caminho, corpo, headers = self.conn.request.call_args.args
        self.assertEqual((metodo, caminho), ("POST", "/openai/v1/chat/completions"))
        self.assertEqual(headers["Authorization"], "Bearer teste")
        payload = json.loads(corpo)
        self.assertEqual(payload["model"], nuvem.MODELO)
        self.assertEqual(len(payload["messages"]), 2)
        self.assertIn(CEP, payload["messages"][1]["content"])
        self.assertNotIn(b"Bearer", corpo)
        self.conn.close.assert_called_once()

    def test_sem_chave(self):
        self.assertEqual(self.perguntar(chave="")["modo"], "Indisponível")
        self.http.assert_not_called()

    def test_sem_envio(self):
        self.assertEqual(self.perguntar(gerar=False)["modo"], "Documentação")
        for p in ("Como cancelar?", "Qual a capital da França?", "Como estornar uma baixa?",
                  "Rejeição 204", "Rejeição 539", "Rejeição 999"):
            self.perguntar(p)
        self.http.assert_not_called()

    def test_falha_http(self):
        for status in (401, 403, 500, 302, 429):
            self.resp.status = status
            r = self.perguntar()
            self.assertEqual(r["modo"], "Limite atingido" if status == 429 else "Indisponível")
            self.assertIn("ViaCEP", r["texto"])

    def test_timeout(self):
        self.conn.getresponse.side_effect = TimeoutError
        self.assertEqual(self.perguntar()["modo"], "Indisponível")
        self.conn.close.assert_called_once()

    def test_invalida(self):
        self.resp.read.return_value = b"{}"
        self.assertEqual(self.perguntar()["modo"], "Indisponível")

    def test_validacao(self):
        for texto in ("CEP [2]", "CEP 99999 [1]", "SEM_BASE"):
            self.simular(texto)
            self.assertEqual(self.perguntar()["modo"], "Trecho verificado")

    def test_janelas(self):
        limite = nuvem.Limite(1, 2)
        with patch("nuvem.monotonic", side_effect=[0, 5, 60, 120, 86400]):
            self.assertEqual([limite.permitir() for _ in range(5)], [True, False, True, False, True])

    def test_global(self):
        with patch("nuvem.global_api", nuvem.Limite(0)):
            self.assertEqual(self.perguntar()["modo"], "Limite atingido")
        self.http.assert_not_called()

    def test_sem_download(self):
        with patch("preparar.preparar", side_effect=TimeoutError):
            busca = suporte.Busca(cloud=True)
        self.assertIsNone(busca.db)
        self.assertEqual(busca.consultar(CEP)[0][0], 123)

    def test_40_consultas(self):
        self.assertIsNotNone(self.busca.db)
        with (suporte.ROOT / "casos.csv").open(encoding="utf8") as arquivo:
            casos = list(csv.DictReader(arquivo, delimiter=";"))
        self.assertEqual(len(casos), 40)
        for caso in casos:
            with self.subTest(p=caso["pergunta"]):
                docs = self.perguntar(caso["pergunta"], gerar=False)["docs"]
                esperado = set(filter(None, caso["linhas"].split(",")))
                if caso["pergunta"] == "Como informar uma baixa parcial?":
                    esperado.add("384")  # Passo anterior exigido por PASSOS.
                self.assertEqual({str(d[0]) for d in docs}, esperado)
        self.http.assert_not_called()

    def tela(self, chave):
        self.enterContext(patch("suporte.situacao_ollama", side_effect=AssertionError))
        app = AppTest.from_file("app.py", default_timeout=120)
        app.secrets["ERP_AMBIENTE"] = "cloud"
        app.secrets["GROQ_API_KEY"] = chave
        app.run()
        self.assertFalse(app.exception)
        return app

    def test_tela_sem_chave(self):
        app = self.tela("")
        self.assertTrue(app.toggle[0].disabled)
        app.chat_input[0].set_value(CEP).run()
        self.assertFalse(app.exception)
        self.assertEqual(app.session_state["conversas"][0][-1]["modo"], "Documentação")
        self.http.assert_not_called()

    def test_tela_consentimento(self):
        app = self.tela("teste")
        self.assertFalse(app.toggle[0].value)
        app.chat_input[0].set_value("Como estornar uma baixa?").run()
        self.http.assert_not_called()
        app.toggle[0].set_value(True).run()
        app.chat_input[0].set_value(CEP).run()
        self.assertFalse(app.exception)
        self.assertEqual(app.session_state["conversas"][0][-1]["modo"], "Groq")
        self.assertNotIn(b"estornar", self.conn.request.call_args.args[2])
