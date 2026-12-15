"""O comando `veredito` de ponta a ponta, sem rede (quebrou em 14/12 com UnboundLocalError)."""
import io
import json
import tempfile
import unittest
from contextlib import redirect_stdout
from pathlib import Path
from unittest import mock

from enxame import subida
from enxame.__main__ import main
from tests.test_rodada import projeto_temporario

METRICAS = {"recall_validacao": 88.0, "falso_positivo": 25.0, "duplicacao_pct": 0.0, "regras_sem_teste": []}


class LeitorFalso:
    def __init__(self, repositorio, *args, **kwargs):
        pass

    def metricas_do_commit(self, sha):
        return METRICAS

    def metricas_da_branch(self, branch):
        return METRICAS


class TestComandoVeredito(unittest.TestCase):
    def test_le_a_ci_e_grava_o_veredito(self):
        with tempfile.TemporaryDirectory() as pasta:
            raiz = projeto_temporario(Path(pasta))
            (raiz / "propostas/L-001").mkdir(parents=True)
            subida.gravar(raiz, {"lacuna": "L-001", "head": "abc", "pr": {"numero": 9, "url": "u"}})
            ci = {"status": "completed", "conclusao": "success"}
            with mock.patch("enxame.__main__.GitHub", LeitorFalso), \
                    mock.patch("enxame.__main__.subida.ci_do_commit", return_value=ci), \
                    redirect_stdout(io.StringIO()):
                codigo = main(["--raiz", str(raiz), "veredito", "L-001"])
            self.assertEqual(codigo, 0)
            self.assertEqual(json.loads(subida.arquivo(raiz, "L-001").read_text(encoding="utf-8"))["veredito"], "neutro")


if __name__ == "__main__":
    unittest.main()
