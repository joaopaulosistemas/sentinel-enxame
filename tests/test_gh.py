import json
import tempfile
import unittest
from pathlib import Path

from enxame import escritorio, log
from enxame.gh import ErroGh, GitHub
from enxame.verificador import verificar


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
        for prefixo, resposta in self.respostas.items():
            if " ".join(args).startswith(prefixo):
                if isinstance(resposta, Exception):
                    raise resposta
                return resposta if isinstance(resposta, str) else json.dumps(resposta)
        return ""


class TestGitHub(unittest.TestCase):
    def test_ci_por_balde(self):
        casos = {"verde": [{"bucket": "pass"}, {"bucket": "skipping"}], "vermelha": [{"bucket": "pass"}, {"bucket": "fail"}],
                 "pendente": [{"bucket": "pending"}, {"bucket": "fail"}]}
        for esperado, checks in casos.items():
            with self.subTest(esperado):
                self.assertEqual(GitHub("o/r", ExecutorFalso({"pr checks": checks})).ci(1), esperado)
        self.assertEqual(GitHub("o/r", ExecutorFalso({"pr checks": []})).ci(1), "pendente")

    def test_prs_abertos_e_arquivos(self):
        ex = ExecutorFalso({"pr list": [{"number": 5, "headRefName": "enxame/profundidade/l-001", "headRefOid": "abc"}],
                            "pr view 5 -R o/r --json files": {"files": [{"path": "a.java"}]}})
        gh = GitHub("o/r", ex)
        self.assertEqual(gh.prs_abertos("evolucao/onda-1"), [{"pr": 5, "branch": "enxame/profundidade/l-001", "sha": "abc"}])
        self.assertEqual(gh.arquivos(5), ["a.java"])

    def test_metricas_do_commit_e_ausentes(self):
        ex = ExecutorFalso({"run list": [{"databaseId": 77}]}, {"77": {"recall_validacao": 61.0}})
        self.assertEqual(GitHub("o/r", ex).metricas_do_commit("abc"), {"recall_validacao": 61.0})
        self.assertIsNone(GitHub("o/r", ExecutorFalso({"run list": []})).metricas_do_commit("abc"))
        self.assertIsNone(GitHub("o/r", ExecutorFalso({"run list": [{"databaseId": 9}]})).metricas_do_commit("abc"))

    def test_criar_branch_e_abrir_pr(self):
        ex = ExecutorFalso({"api repos/o/r/git/ref/heads/main": "f" * 40 + "\n",
                            "pr create": "https://github.com/o/r/pull/42\n"})
        gh = GitHub("o/r", ex)
        gh.criar_branch("evolucao/onda-1", "main")
        self.assertIn(f"sha={'f' * 40}", ex.chamadas[-1])
        self.assertEqual(gh.abrir_pr("evolucao/onda-1", "main", "t", "c"), 42)

    def test_branch_base_inexistente_e_erro(self):
        with self.assertRaises(ErroGh):
            GitHub("o/r", ExecutorFalso({"api": "nada"})).criar_branch("x", "main")


class TestVerificador(unittest.TestCase):
    def test_pendente_sem_numeros(self):
        gh = GitHub("o/r", ExecutorFalso({"pr checks": [{"bucket": "pending"}]}))
        self.assertEqual(verificar(gh, 1, "abc", "trab", "profundidade", "evolucao/onda-1").situacao, "pendente")

    def test_monta_resultado_com_antes_e_depois(self):
        ex = ExecutorFalso({"pr checks": [{"bucket": "pass"}], "pr view 1 -R o/r --json files": {"files": [{"path": "x"}]},
                            "run list -R o/r --workflow CI --commit": [{"databaseId": 2}],
                            "run list -R o/r --workflow CI --branch": [{"databaseId": 1}]},
                           {"1": {"recall_validacao": 60.0, "falso_positivo": 5.0},
                            "2": {"recall_validacao": 62.0, "falso_positivo": 4.0, "regras_sem_teste": [], "duplicacao_pct": 1.0}})
        r = verificar(GitHub("o/r", ex), 1, "abc", "trab", "profundidade", "evolucao/onda-1").resultado
        self.assertEqual((r.ci_verde, r.recall_validacao_antes, r.recall_validacao_depois, r.falso_positivo_depois),
                         (True, 60.0, 62.0, 4.0))

    def test_metricas_ausentes_viram_none(self):
        ex = ExecutorFalso({"pr checks": [{"bucket": "pass"}], "run list": []})
        r = verificar(GitHub("o/r", ex), 1, "abc", "trab", "profundidade", "evolucao/onda-1").resultado
        self.assertIsNone(r.recall_validacao_depois)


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
            escritorio.gerar({"onda": 3, "agentes": [], "fila": [], "metricas": {}, "eventos": []},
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
