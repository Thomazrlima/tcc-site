"""python3 -m unittest scripts/v178/test_aplicar_trocas.py"""
import importlib.util
import json
import tempfile
import unittest
from pathlib import Path

AQUI = Path(__file__).parent
spec = importlib.util.spec_from_file_location("aplicar_trocas", AQUI / "aplicar-trocas.py")
at = importlib.util.module_from_spec(spec)
spec.loader.exec_module(at)


def troca(de, para, n=1, arquivo="a.mjs"):
    return {"arquivo_fonte": arquivo, "de": de, "para": para, "ocorrencias": n, "motivo": "teste"}


class Aplicar(unittest.TestCase):
    def setUp(self):
        self.tmp = tempfile.TemporaryDirectory()
        self.raiz = Path(self.tmp.name)
        (self.raiz / "a.mjs").write_bytes("x='Score';y='Score';z='nota'\r\n".encode())
        (self.raiz / "b.mjs").write_text("ok='José'")

    def tearDown(self):
        self.tmp.cleanup()

    def test_aplica_e_preserva_o_resto(self):
        erros, _ = at.executar(self.raiz, [troca("Score", "Nota", 2), troca("José", "Zé", 1, "b.mjs")])
        self.assertEqual(erros, [])
        self.assertEqual((self.raiz / "a.mjs").read_bytes().decode(), "x='Nota';y='Nota';z='nota'\r\n")
        self.assertEqual((self.raiz / "b.mjs").read_text(), "ok='Zé'")

    def test_contagem_errada_nao_grava_nenhum_arquivo(self):
        erros, _ = at.executar(self.raiz, [troca("José", "Zé", 1, "b.mjs"), troca("Score", "Nota", 1)])
        self.assertEqual(len(erros), 1)
        self.assertIn("José", (self.raiz / "b.mjs").read_text())

    def test_ordem_nao_encadeia(self):
        at.executar(self.raiz, [troca("Score", "nota", 2), troca("nota", "Score", 1)])
        self.assertEqual((self.raiz / "a.mjs").read_text().strip(), "x='nota';y='nota';z='Score'")

    def test_sobreposicao_ausencia_e_segunda_passada_falham(self):
        self.assertTrue(at.executar(self.raiz, [troca("x='Sc", "a"), troca("Score';y", "b")])[0])
        self.assertTrue(at.executar(self.raiz, [troca("a", "b", 1, "nao-existe.mjs")])[0])
        lista = [troca("Score", "Nota", 2)]
        self.assertEqual(at.executar(self.raiz, lista)[0], [])
        self.assertTrue(at.executar(self.raiz, lista)[0])

    def test_mapa_so_e_conferir(self):
        (self.raiz / "a2.mjs").write_text("Score Score")
        lista = [troca("Score", "Nota", 2), troca("José", "Zé", 9, "b.mjs")]
        self.assertEqual(at.executar(self.raiz, lista, {"a.mjs": "a2.mjs"}, ["a.mjs"], False)[0], [])
        self.assertEqual((self.raiz / "a2.mjs").read_text(), "Score Score")

    def test_lista_entregue_e_valida(self):
        for nome in ("trocas.json", "correcoes-sugeridas.json"):
            lista = at.carregar([AQUI / nome])
            self.assertEqual(len({(t["arquivo_fonte"], t["de"]) for t in lista}), len(lista))

    def test_lista_malformada_e_recusada(self):
        ruim = self.raiz / "ruim.json"
        ruim.write_text(json.dumps([{"arquivo_fonte": "a", "de": "", "para": "b", "ocorrencias": 1, "motivo": ""}]))
        with self.assertRaises(SystemExit):
            at.carregar([ruim])


if __name__ == "__main__":
    unittest.main()
