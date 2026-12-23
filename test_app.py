import unittest
from unittest.mock import patch
from streamlit.testing.v1 import AppTest


class TestInterface(unittest.TestCase):
    def test_historico(self):
        app = AppTest.from_file("app.py", default_timeout=90)
        app.secrets['ERP_AMBIENTE'] = 'local'
        app.run()
        self.assertTrue(app.toggle[0].value)
        app.toggle[0].set_value(False).run()
        app.button(key="ex0").click().run()
        self.assertFalse(app.exception)
        self.assertTrue(any("Estornar baixa" in t.value for t in app.text))
        self.assertTrue(app.session_state["conversas"][0][0]["segundos"] > 0)
        app.chat_input[0].set_value("Qual a capital da França?").run()
        self.assertTrue(app.info)
        self.assertEqual(len(app.session_state["conversas"][0]), 2)

        def clicar(rotulo):
            next(b for b in app.button if b.label == rotulo).click().run()

        clicar("Nova conversa")
        self.assertFalse(app.info)
        with patch("suporte.sintetizar") as modelo:
            app.toggle[0].set_value(True).run()
            app.button(key="chat0").click().run()
            self.assertTrue(app.info)
            modelo.assert_not_called()
        clicar("Limpar histórico")
        clicar("Manter conversas")
        self.assertTrue(app.info)
        clicar("Limpar histórico")
        clicar("Apagar conversas")
        self.assertEqual(app.session_state["conversas"], [[]])
        self.assertFalse(app.exception)


    def test_retorno_ia_e_fonte(self):
        app = AppTest.from_file("app.py", default_timeout=90)
        app.secrets['ERP_AMBIENTE'] = 'local'
        app.run()
        with patch("suporte.sintetizar", return_value="Clique em Tornar principal [1]") as modelo:
            app.chat_input[0].set_value("Como trocar o endereço principal?").run()
            self.assertFalse(app.exception)
            self.assertTrue(app.session_state["conversas"][0][0]["modo"] == "IA local")
            self.assertTrue(any("#L124" in m.value for m in app.markdown))
            app.toggle[0].set_value(False).run()
            modelo.assert_called_once()
