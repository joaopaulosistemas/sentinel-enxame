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
        for prefixo, resposta in sorted(self.respostas.items(), key=lambda kv: -len(kv[0])):
            if " ".join(args).startswith(prefixo):
                if isinstance(resposta, Exception):
                    raise resposta
                return resposta if isinstance(resposta, str) else json.dumps(resposta)
        return ""


def checks(*pares):
    return {"check_runs": [{"status": s, "conclusion": c} for s, c in pares]}


PR1 = {"head": {"sha": "abc", "ref": "enxame/profundidade/l-001"}}


class TestGitHub(unittest.TestCase):
    def test_ci_pelos_check_runs(self):
        casos = {"verde": checks(("completed", "success"), ("completed", "skipped")),
                 "vermelha": checks(("completed", "success"), ("completed", "failure")),
                 "pendente": checks(("in_progress", None), ("completed", "failure"))}
        for esperado, resposta in casos.items():
            with self.subTest(esperado):
                ex = ExecutorFalso({"api repos/o/r/pulls/1": PR1, "api repos/o/r/commits/abc/check-runs": resposta})
                self.assertEqual(GitHub("o/r", ex).ci(1), esperado)
        ex = ExecutorFalso({"api repos/o/r/pulls/1": PR1, "api repos/o/r/commits/abc/check-runs": {"check_runs": []}})
        self.assertEqual(GitHub("o/r", ex).ci(1), "pendente")

    def test_so_rest_nada_de_graphql(self):
        ex = ExecutorFalso({"api repos/o/r/pulls/1": PR1, "api repos/o/r/commits/abc/check-runs": checks(("completed", "success"))})
        gh = GitHub("o/r", ex)
        gh.ci(1); gh.arquivos(1); gh.prs_abertos("evolucao/onda-1"); gh.estado_pr(1); gh.comentar(1, "oi")
        for chamada in ex.chamadas:
            self.assertIn(chamada[0], ("api", "run"), chamada)

    def test_prs_abertos_e_arquivos(self):
        ex = ExecutorFalso({"api repos/o/r/pulls?state=open&base=evolucao/onda-1": [{"number": 5, "head": {"ref": "enxame/p/l-001", "sha": "abc"}}],
                            "api --paginate repos/o/r/pulls/5/files": "a.java\nb/c.ts\n"})
        gh = GitHub("o/r", ex)
        self.assertEqual(gh.prs_abertos("evolucao/onda-1"), [{"pr": 5, "branch": "enxame/p/l-001", "sha": "abc"}])
        self.assertEqual(gh.arquivos(5), ["a.java", "b/c.ts"])

    def test_estado_pr(self):
        for resposta, esperado in (({"state": "open"}, "OPEN"), ({"state": "closed", "merged": True}, "MERGED"),
                                   ({"state": "closed", "merged": False}, "CLOSED")):
            self.assertEqual(GitHub("o/r", ExecutorFalso({"api repos/o/r/pulls/7": resposta})).estado_pr(7), esperado)

    def test_metricas_pela_anotacao(self):
        ex = ExecutorFalso({"run list": [{"databaseId": 77}],
                            "api repos/o/r/actions/runs/77/jobs": {"jobs": [{"id": 5, "name": "Dashboard"}, {"id": 9, "name": "Métricas para o enxame"}]},
                            "api repos/o/r/check-runs/9/annotations": [{"title": "outro", "message": "x"},
                                                                       {"title": "metricas-enxame", "message": json.dumps({"recall_validacao": 61.0})}]})
        self.assertEqual(GitHub("o/r", ex).metricas_do_commit("abc"), {"recall_validacao": 61.0})
        self.assertFalse(any(c[:2] == ["run", "download"] for c in ex.chamadas))

    def test_metricas_pelo_artefato_quando_falta_anotacao(self):
        ex = ExecutorFalso({"run list": [{"databaseId": 77}], "api repos/o/r/actions/runs/77/jobs": {"jobs": []}},
                           {"77": {"recall_validacao": 61.0}})
        self.assertEqual(GitHub("o/r", ex).metricas_do_commit("abc"), {"recall_validacao": 61.0})
        self.assertIsNone(GitHub("o/r", ExecutorFalso({"run list": []})).metricas_do_commit("abc"))
        self.assertIsNone(GitHub("o/r", ExecutorFalso({"run list": [{"databaseId": 9}]})).metricas_do_commit("abc"))

    def test_criar_branch_e_abrir_pr(self):
        ex = ExecutorFalso({"api repos/o/r/git/ref/heads/main": "f" * 40 + "\n", "api repos/o/r/pulls -X POST": {"number": 42}})
        gh = GitHub("o/r", ex)
        gh.criar_branch("evolucao/onda-1", "main")
        self.assertIn(f"sha={'f' * 40}", ex.chamadas[-1])
        self.assertEqual(gh.abrir_pr("evolucao/onda-1", "main", "t", "c"), 42)

    def test_merge_squash_e_branch_que_nao_apaga_nao_bloqueia(self):
        ex = ExecutorFalso({"api repos/o/r/pulls/1/merge": {"merged": True}, "api repos/o/r/pulls/1": PR1,
                            "api -X DELETE": ErroGh("proxy recusou")})
        GitHub("o/r", ex).merge(1)
        self.assertIn("merge_method=squash", ex.chamadas[1])
        with self.assertRaises(ErroGh):
            GitHub("o/r", ExecutorFalso({"api repos/o/r/pulls/2/merge": {"merged": False, "message": "conflito"}})).merge_onda(2)

    def test_branch_base_inexistente_e_erro(self):
        with self.assertRaises(ErroGh):
            GitHub("o/r", ExecutorFalso({"api": "nada"})).criar_branch("x", "main")


class TestVerificador(unittest.TestCase):
    def test_pendente_sem_numeros(self):
        ex = ExecutorFalso({"api repos/o/r/pulls/1": PR1, "api repos/o/r/commits/abc/check-runs": checks(("queued", None))})
        self.assertEqual(verificar(GitHub("o/r", ex), 1, "abc", "trab", "profundidade", "evolucao/onda-1").situacao, "pendente")

    def test_monta_resultado_com_antes_e_depois(self):
        ex = ExecutorFalso({"api repos/o/r/pulls/1": PR1, "api repos/o/r/commits/abc/check-runs": checks(("completed", "success")),
                            "api --paginate repos/o/r/pulls/1/files": "x\n",
                            "run list -R o/r --workflow CI --commit": [{"databaseId": 2}],
                            "run list -R o/r --workflow CI --branch": [{"databaseId": 1}]},
                           {"1": {"recall_validacao": 60.0, "falso_positivo": 5.0},
                            "2": {"recall_validacao": 62.0, "falso_positivo": 4.0, "regras_sem_teste": [], "duplicacao_pct": 1.0}})
        r = verificar(GitHub("o/r", ex), 1, "abc", "trab", "profundidade", "evolucao/onda-1").resultado
        self.assertEqual((r.ci_verde, r.recall_validacao_antes, r.recall_validacao_depois, r.falso_positivo_depois),
                         (True, 60.0, 62.0, 4.0))

    def test_metricas_ausentes_viram_none(self):
        ex = ExecutorFalso({"api repos/o/r/pulls/1": PR1, "api repos/o/r/commits/abc/check-runs": checks(("completed", "success")),
                            "run list": []})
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
