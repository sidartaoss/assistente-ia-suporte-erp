import json
import unittest
from unittest.mock import patch

from streamlit.testing.v1 import AppTest

import suporte
from interface import duracao, grupos, link, nome_conversa, sincronizar


class TestApresentacao(unittest.TestCase):
    def test_agrupa_consecutivas(self):
        docs = [(413,"Estorno","A"), (414,"Estorno","B"), (416,"Estorno","C")]
        fontes = grupos(docs)
        self.assertEqual(len(fontes), 2)
        self.assertEqual(link(fontes[0]), ("linhas 413–414", "#L413-L414"))
        self.assertEqual(link(fontes[1]), ("linha 416", "#L416"))

    def test_secoes_distintas(self):
        self.assertEqual(len(grupos([(1,"A",""), (2,"B","")])), 2)

    def test_remove_marcadores_sem_apagar_codigo(self):
        self.assertEqual(suporte.limpar("2. Clique em Aplicar"), "Clique em Aplicar")
        self.assertEqual(suporte.limpar("539 — Duplicidade"), "539 — Duplicidade")

    def test_hora_e_mensagens(self):
        self.assertEqual(nome_conversa([]), "Nova conversa")
        nome = nome_conversa([dict(pergunta="Teste", hora="09:00"), dict(hora="09:01")])
        self.assertIn("09:01 · 4 mensagens", nome)

    def test_duracoes(self):
        self.assertEqual(duracao(.001), "< 0,01 s")
        self.assertEqual(duracao(1.567), "1,57 s")

    @patch("suporte.urlopen")
    def test_modelo_local(self, abrir):
        resposta = abrir.return_value.__enter__.return_value
        resposta.read.return_value = json.dumps({"models":[{"name":suporte.MODELO}]}).encode()
        self.assertEqual(suporte.situacao_ollama(), "Ollama conectado")
        resposta.read.return_value = b'{"models":[]}'
        self.assertEqual(suporte.situacao_ollama(), "Modelo ausente")

    @patch("suporte.urlopen", side_effect=TimeoutError)
    def test_offline(self, abrir):
        self.assertEqual(suporte.situacao_ollama(), "Ollama indisponível")

    def test_modulo_antigo(self):
        atual = sincronizar()
        with patch.object(suporte, "CODIGO", "anterior"):
            self.assertEqual(sincronizar(), atual)
            self.assertEqual(suporte.CODIGO, atual[1])


class TestTela(unittest.TestCase):
    @classmethod
    def setUpClass(cls):
        cls.app = AppTest.from_file("app.py", default_timeout=120)
        cls.app.secrets["ERP_AMBIENTE"] = "local"
        cls.app.run()

    def perguntar(self, pergunta):
        self.app.chat_input[0].set_value(pergunta).run()
        self.assertFalse(self.app.exception)
        r = self.app.session_state["conversas"][0][-1]
        self.assertEqual(r["versao"], sincronizar())
        return r

    def test_cep(self):
        self.app.toggle[0].set_value(False).run()
        r = self.perguntar("Como funciona a consulta de CEP?")
        self.assertEqual([d[0] for d in r["docs"]], [123])
        self.app.toggle[0].set_value(True).run()

    def test_estorno(self):
        r = self.perguntar("Como estornar uma baixa?")
        self.assertEqual([d[0] for d in r["docs"]], [413, 414])
        self.assertTrue(any("#L413-L414" in m.value for m in self.app.markdown))
        self.assertNotIn("[1] 1.", r["texto"])

    @patch("suporte.sintetizar")
    def test_rejeicoes(self, modelo):
        for codigo, linha, termo in [(203,261,"habilitado"), (204,268,"protocolo"), (539,277,"CNPJ")]:
            r = self.perguntar(f"Como resolver a rejeição {codigo} da NF-e?")
            self.assertEqual([d[0] for d in r["docs"]], [linha])
            self.assertIn(termo, r["texto"])
            self.assertIn(str(codigo), r["texto"])
        modelo.assert_not_called()

    def test_sem_codigo_conhecido(self):
        self.assertEqual(self.perguntar("Rejeição 9999 da NF-e")["modo"], "Sem fonte")

    def test_atualizacao(self):
        anterior = self.perguntar("Como estornar uma baixa?")
        next(b for b in self.app.button if b.label == "Atualizar").click().run()
        self.assertFalse(self.app.exception)
        self.assertEqual(self.app.session_state["conversas"][0][-1], anterior)
        self.assertIn("protocolo", self.perguntar("Rejeição 204")["texto"])
