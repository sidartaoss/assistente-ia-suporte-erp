import csv
import unittest
from unittest.mock import Mock, patch
from suporte import ROOT, responder, verificar, ambigua


class TestQualidade(unittest.TestCase):
    def test_matriz(self):
        with (ROOT / "casos.csv").open(encoding="utf8") as arq:
            casos = list(csv.DictReader(arq, delimiter=";"))
        self.assertEqual(len(set(c["pergunta"] for c in casos)), 40)
        self.assertEqual(sum(bool(c["linhas"]) for c in casos), 30)
        for c in casos:
            self.assertEqual(ambigua(c["pergunta"]), c["area"] == "Ambígua")

    def test_numeros(self):
        self.assertFalse(verificar("Informe 300 caracteres [1]", [(1,"","Informe 250 caracteres")]))

    def test_citacao_ausente(self):
        self.assertFalse(verificar("Abra o menu [1]", [(1,"","Abra o menu"),(2,"","Confirme")]))

    def test_estorno_incompleto(self):
        self.assertFalse(verificar("Confirmar estorno [1]", [(1,"","Justificativa e Confirmar estorno")]))

    @patch("suporte.sintetizar", side_effect=OSError)
    def test_falha_local(self, modelo):
        busca = Mock()
        busca.consultar.return_value = [(1, "Manual", "Abra o menu")]
        r = responder(busca, "Como abrir o menu financeiro?", True)
        self.assertEqual(r["modo"], "Indisponível")
        self.assertIn("Abra o menu", r["texto"])

    @patch("suporte.sintetizar")
    def test_sem_geracao(self, modelo):
        busca = Mock()
        busca.consultar.return_value = []
        for p in ["Como cancelar?", "Como configurar o Spotify?"]:
            responder(busca, p, True)
        modelo.assert_not_called()


    @patch("suporte.sintetizar")
    def test_regras_preservadas(self, modelo):
        busca = Mock()
        for linha in (23, 202, 413, 414, 415, 452):
            busca.consultar.return_value = [(linha, "Manual", "Texto integral")]
            r = responder(busca, "Como consultar um título?", True)
            self.assertEqual("Procedimento original", r["modo"])
            self.assertIn("Texto integral", r["texto"])
        modelo.assert_not_called()

    @patch("suporte.sintetizar", return_value="Use 999 parcelas [1]")
    def test_exibe_original_se_inventar_numero(self, modelo):
        busca = Mock()
        busca.consultar.return_value = [(24, "Manual", "Use 120 parcelas")]
        r = responder(busca, "Qual o limite de parcelas?", True)
        self.assertIn("120", r["texto"])
        self.assertNotIn("999", r["texto"])
