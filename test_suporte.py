import unittest
from unittest.mock import patch
from suporte import Busca, sintetizar


class TestSuporte(unittest.TestCase):
    @classmethod
    def setUpClass(cls):
        cls.busca = Busca()

    def verificar(self, pergunta, esperado):
        resultado = self.busca.consultar(pergunta)
        linhas = [i for i, _, _ in resultado]
        self.assertTrue(set(linhas).intersection(esperado), linhas)

    def test_estorno(self):
        self.verificar("Como estornar uma baixa?", [413, 414])

    def test_cep(self):
        self.verificar("Como funciona a consulta de CEP?", [123])

    def test_fiscal(self):
        self.verificar("Como consultar rejeições de NF-e?", [204])

    def test_pedido(self):
        self.verificar("Como gerar contas a receber pelo pedido?", range(445, 456))

    def test_manual(self):
        self.verificar("Como cadastrar um novo título manual?", [23, 24])

    def test_sem_evidencia(self):
        for pergunta in ["", "Como?", "Qual a capital da França?", "Como configurar o Spotify?"]:
            self.assertEqual([], self.busca.consultar(pergunta))

    @patch("suporte.urlopen")
    def test_citacao_invalida(self, abrir):
        abrir.return_value.__enter__.return_value.read.return_value = b'{"response":"Teste [4]"}'
        self.assertIn("sem referências", sintetizar("teste", [(1, "A", "B")], "local"))

    @patch("suporte.urlopen")
    def test_sem_envio(self, abrir):
        sintetizar("teste", [], "local")
        abrir.assert_not_called()

    def test_codigos_fiscais(self):
        for codigo, linha in [(203, 261), (204, 268), (539, 277)]:
            docs = self.busca.consultar(f"Rejeição {codigo}")
            self.assertEqual([linha], [d[0] for d in docs])
            self.assertIn(str(codigo), docs[0][2])
        self.assertFalse(self.busca.consultar("Rejeição 9999 da NF-e"))
