import unittest
import suporte


class GuiaDemo(unittest.TestCase):
    def test_guia_local(self):
        for tema, _, texto in suporte.GUIA_DEMO:
            with self.subTest(tema=tema):
                r = suporte.responder(None, "Como usar " + tema + " na Demo?", True, cloud=True)
                self.assertEqual(r["texto"], texto)
                self.assertEqual(r["docs"], [(0, tema, texto)])
