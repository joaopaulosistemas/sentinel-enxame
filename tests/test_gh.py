import json
import tempfile
import unittest
from pathlib import Path

from enxame import escritorio, log
from enxame.gh import ErroGh, GitHub


class ExecutorFalso:
    """Responde aos comandos do gh pelo prefixo; guarda tudo que foi chamado."""

    def __init__(self, respostas: dict, artefatos: dict | None = None):
        self.respostas = respostas
        self.artefatos = artefatos or {}
        self.chamadas: list[list[str]] = []

    def __call__(self, args):
        self.chamadas.append(args)
        if args[:2] == ["run", "download"]:
            dados = self.artefatos.get(args[2])
            if dados is None:
                raise ErroGh("sem artefato")
            pasta = Path(args[args.index("-D") + 1])
            (pasta / "metricas-enxame.json").write_text(json.dumps(dados), encoding="utf-8")
            return ""
        for prefixo, resposta in sorted(self.respostas.items(), key=lambda kv: -len(kv[0])):
            if " ".join(args).startswith(prefixo):
                if isinstance(resposta, Exception):
                    raise resposta
                return resposta if isinstance(resposta, str) else json.dumps(resposta)
        return ""


class TestGitHub(unittest.TestCase):
    def test_somente_leitura_recusa_qualquer_escrita(self):
        ex = ExecutorFalso({})
        gh = GitHub("o/r", ex)
        escritas = [["api", "-X", "POST", "repos/o/r/git/refs"], ["api", "--method", "put", "repos/o/r/pulls/1/merge"],
                    ["api", "repos/o/r/issues/1/comments", "-f", "body=x"], ["api", "repos/o/r/pulls", "--input", "x.json"],
                    ["api", "--method=DELETE", "repos/o/r/git/refs/heads/x"], ["pr", "create"], ["run", "rerun", "1"]]
        for args in escritas:
            with self.subTest(args), self.assertRaises(ErroGh):
                gh.executar(args)
        self.assertEqual(ex.chamadas, [])  # nada chegou ao gh
        for nome in ("criar_branch", "abrir_pr", "comentar", "merge", "merge_onda"):
            self.assertFalse(hasattr(gh, nome), nome)

    def test_leitura_passa(self):
        ex = ExecutorFalso({"api": {"ok": True}})
        self.assertEqual(GitHub("o/r", ex).executar(["api", "-X", "GET", "repos/o/r/actions/runs"]), json.dumps({"ok": True}))

    def test_metricas_pela_anotacao(self):
        ex = ExecutorFalso({"run list": [{"databaseId": 77}],
                            "api repos/o/r/actions/runs/77/jobs": {"jobs": [{"id": 5, "name": "Dashboard"}, {"id": 9, "name": "Métricas para o enxame"}]},
                            "api repos/o/r/check-runs/9/annotations": [{"title": "outro", "message": "x"},
                                                                       {"title": "metricas-enxame", "message": json.dumps({"recall_validacao": 61.0})}]})
        self.assertEqual(GitHub("o/r", ex).metricas_da_branch("main"), {"recall_validacao": 61.0})
        self.assertFalse(any(c[:2] == ["run", "download"] for c in ex.chamadas))
        for chamada in ex.chamadas:
            self.assertIn(chamada[0], ("api", "run"), chamada)

    def test_metricas_pelo_artefato_quando_falta_anotacao(self):
        ex = ExecutorFalso({"run list": [{"databaseId": 77}], "api repos/o/r/actions/runs/77/jobs": {"jobs": []}},
                           {"77": {"recall_validacao": 61.0}})
        self.assertEqual(GitHub("o/r", ex).metricas_do_commit("abc"), {"recall_validacao": 61.0})
        self.assertIsNone(GitHub("o/r", ExecutorFalso({"run list": []})).metricas_do_commit("abc"))
        self.assertIsNone(GitHub("o/r", ExecutorFalso({"run list": [{"databaseId": 9}]})).metricas_do_commit("abc"))


class TestEscritorioELog(unittest.TestCase):
    def test_estado_embutido_nao_fecha_o_script(self):
        perigoso = {"eventos": [{"mensagem": "</script><script>alert(1)</script> &  "}]}
        texto = escritorio.embutir(perigoso)
        self.assertNotIn("</", texto)
        self.assertNotIn(" ", texto)
        self.assertEqual(json.loads(texto), perigoso)

    def test_gera_a_partir_do_modelo_real(self):
        raiz = Path(__file__).resolve().parent.parent
        with tempfile.TemporaryDirectory() as d:
            destino = Path(d) / "index.html"
            escritorio.gerar({"onda": 3, "agentes": [], "propostas": [], "metricas": {}, "eventos": []},
                             raiz / "escritorio/modelo.html", destino)
            html = destino.read_text(encoding="utf-8")
        self.assertNotIn(escritorio.MARCADOR, html)
        self.assertIn('"onda": 3', html)

    def test_modelo_sem_marcador_e_erro(self):
        with tempfile.TemporaryDirectory() as d:
            modelo = Path(d) / "m.html"; modelo.write_text("<html></html>", encoding="utf-8")
            with self.assertRaises(ValueError):
                escritorio.gerar({}, modelo, Path(d) / "i.html")

    def test_log_cria_cabecalho_e_escapa_barra(self):
        with tempfile.TemporaryDirectory() as d:
            alvo = Path(d) / "LOG.md"
            log.registrar(alvo, "2026-12-04T12:00:00+00:00", 1, "PR a|b", "")
            log.registrar(alvo, "2026-12-04T13:00:00+00:00", 1, "segundo", "CI verde")
            linhas = alvo.read_text(encoding="utf-8").splitlines()
        self.assertEqual(linhas[0], "# LOG do enxame")
        self.assertIn("| 2026-12-04 12:00 | 1 | PR a\\|b | — |", linhas)
        self.assertEqual(len([l for l in linhas if l.startswith("| 2026")]), 2)


if __name__ == "__main__":
    unittest.main()
