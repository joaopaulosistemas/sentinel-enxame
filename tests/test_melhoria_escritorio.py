"""Medição do escritório (17/12): tolerância de FP com recall, pausa da caça, área de deps e aprovação em lote."""
import json
import tempfile
import unittest
from pathlib import Path

from enxame import ganho, portoes
from enxame.areas import MapaDeAreas
from tests.test_enxame import LIMITES, pr
from tests.test_rodada import RAIZ, T0, Rodada, projeto_temporario

COM_TOLERANCIA = {**LIMITES, "falso_positivo_tolerado_com_recall_pontos": 0.3}
MAPA = MapaDeAreas.carregar(RAIZ / "config/areas.json")


def codigos(resultado, limites):
    return [v.codigo for v in portoes.avaliar(resultado, MAPA, limites)]


class TestToleranciaDeFalsoPositivo(unittest.TestCase):
    def test_fp_sobe_pouco_mas_recall_sobe_mais_passa(self):
        r = pr(recall_validacao_antes=90.2, recall_validacao_depois=90.9, falso_positivo_antes=21.4, falso_positivo_depois=21.6)
        self.assertEqual(codigos(r, COM_TOLERANCIA), [])

    def test_sem_a_tolerancia_continua_vetando(self):
        r = pr(recall_validacao_antes=90.2, recall_validacao_depois=90.9, falso_positivo_antes=21.4, falso_positivo_depois=21.6)
        self.assertIn("falso-positivo-subiu", codigos(r, LIMITES))

    def test_recall_que_nao_compensa_veta(self):
        r = pr(recall_validacao_antes=90.0, recall_validacao_depois=90.1, falso_positivo_antes=21.0, falso_positivo_depois=21.2)
        self.assertIn("falso-positivo-subiu", codigos(r, COM_TOLERANCIA))

    def test_aumento_acima_da_tolerancia_veta_mesmo_com_recall_alto(self):
        r = pr(recall_validacao_antes=80.0, recall_validacao_depois=85.0, falso_positivo_antes=21.0, falso_positivo_depois=21.5)
        self.assertIn("falso-positivo-subiu", codigos(r, COM_TOLERANCIA))


class TestAreaDeDependencias(unittest.TestCase):
    def test_analyzer_deps_tem_dono(self):
        for caminho in ("audit-api/src/main/java/com/sentinel/audit/analyzer/deps/OsvClient.java",
                        "audit-api/src/test/java/com/sentinel/audit/analyzer/deps/DependencyExtractorTest.java"):
            self.assertEqual(MAPA.donos(caminho), ["profundidade"])


class TestPausaDaCaca(unittest.TestCase):
    def _ganho(self, raiz, vereditos):
        (raiz / "estado/ganho.json").write_text(json.dumps({"lotes": [{"id": f"lote-{i}", "veredito": v} for i, v in enumerate(vereditos)]}),
                                                encoding="utf-8")

    def test_conta_neutros_do_mais_novo_para_tras(self):
        with tempfile.TemporaryDirectory() as pasta:
            raiz = Path(pasta)
            (raiz / "estado").mkdir()
            self.assertEqual(ganho.lotes_neutros_seguidos(raiz), 0)
            self._ganho(raiz, ["vale", "neutro", "sem-numero", "neutro", "neutro"])
            self.assertEqual(ganho.lotes_neutros_seguidos(raiz), 3)
            self._ganho(raiz, ["neutro", "neutro", "vale"])
            self.assertEqual(ganho.lotes_neutros_seguidos(raiz), 0)

    def test_tres_neutros_pausam_a_caca_de_regras(self):
        with tempfile.TemporaryDirectory() as pasta:
            raiz = projeto_temporario(Path(pasta), ativos=6)
            self._ganho(raiz, ["neutro", "neutro", "neutro"])
            r = Rodada(raiz, False, T0)
            r.quadro.lacunas.clear()
            r.pedir_caca()
            self.assertNotIn("regras-precisao", r.cacar)
            self.assertTrue(any(e["tipo"] == "caca-pausada" for e in r.eventos))

    def test_sem_neutros_a_caca_segue(self):
        with tempfile.TemporaryDirectory() as pasta:
            raiz = projeto_temporario(Path(pasta), ativos=6)
            self._ganho(raiz, ["vale"])
            r = Rodada(raiz, False, T0)
            r.quadro.lacunas.clear()
            r.pedir_caca()
            self.assertIn("regras-precisao", r.cacar)


if __name__ == "__main__":
    unittest.main()
