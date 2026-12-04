import io
import json
import shutil
import tempfile
import unittest
from contextlib import redirect_stdout
from datetime import datetime, timedelta, timezone
from pathlib import Path

from enxame.__main__ import main
from enxame.quadro import Quadro
from enxame.rodada import Rodada

RAIZ = Path(__file__).resolve().parent.parent
T0 = datetime(2026, 12, 4, 12, 0, tzinfo=timezone.utc)
BOM = {"recall_validacao": 60.0, "falso_positivo": 5.0, "regras_sem_teste": [], "duplicacao_pct": 1.0}


class GitHubFalso:
    """Simula o Sentinel no GitHub: PRs da onda, CI, arquivos e métricas por commit."""

    def __init__(self):
        self.prs: dict[int, dict] = {}
        self.chamadas: list[tuple] = []
        self.proximo_pr = 100
        self.ci_main = "pendente"

    def abrir_pr_de_trabalho(self, numero, branch, sha, arquivos, ci="verde", metricas=BOM):
        self.prs[numero] = {"branch": branch, "sha": sha, "arquivos": arquivos, "ci": ci, "metricas": metricas, "aberto": True}

    def ci(self, pr):
        return self.ci_main if pr not in self.prs else self.prs[pr]["ci"]

    def arquivos(self, pr):
        return self.prs[pr]["arquivos"]

    def prs_abertos(self, base):
        return [{"pr": n, "branch": p["branch"], "sha": p["sha"]} for n, p in self.prs.items() if p["aberto"]]

    def estado_pr(self, pr):
        return "OPEN"

    def metricas_do_commit(self, sha):
        return next((p["metricas"] for p in self.prs.values() if p["sha"] == sha), None)

    def metricas_da_branch(self, branch):
        return BOM

    def comentar(self, pr, texto):
        self.chamadas.append(("comentar", pr, texto))

    def merge(self, pr):
        self.chamadas.append(("merge", pr)); self.prs[pr]["aberto"] = False

    def merge_onda(self, pr):
        self.chamadas.append(("merge_onda", pr))

    def criar_branch(self, nome, base):
        self.chamadas.append(("criar_branch", nome, base))

    def abrir_pr(self, head, base, titulo, corpo):
        self.chamadas.append(("abrir_pr", head, base)); self.proximo_pr += 1
        return self.proximo_pr


def projeto_temporario(pasta: Path) -> Path:
    for sub in ("config", "escritorio"):
        shutil.copytree(RAIZ / sub, pasta / sub)
    (pasta / "estado").mkdir()
    q = Quadro()
    areas = json.loads((RAIZ / "config/areas.json").read_text(encoding="utf-8"))["areas"].keys()
    q.adicionar("Precisão de SQLi em JPA", "regras-precisao", areas, prioridade=1, quando=T0.isoformat())
    q.adicionar("Taint entre classes", "profundidade", areas, prioridade=2, quando=T0.isoformat())
    q.adicionar("Camadas hexagonais", "arquitetura-dashboard", areas, prioridade=3, quando=T0.isoformat())
    q.salvar(pasta / "estado/quadro.json")
    return pasta


def cli(raiz, *args):
    with redirect_stdout(io.StringIO()) as saida:
        codigo = main(["--raiz", str(raiz), *args])
    return codigo, saida.getvalue()


def reivindicar(raiz, id, lacuna, area, caminho):
    arquivo = raiz / f"{id}.json"
    arquivo.write_text(json.dumps({"id": id, "agente": f"trabalhador-{area}", "area": area, "lacuna": "x",
                                   "lacuna_id": lacuna, "caminhos": [caminho], "criada_em": T0.isoformat()}))
    return cli(raiz, "reivindicar", str(arquivo))


class TestRodada(unittest.TestCase):
    def setUp(self):
        self._pasta = tempfile.TemporaryDirectory()
        self.raiz = projeto_temporario(Path(self._pasta.name))
        self.gh = GitHubFalso()

    def tearDown(self):
        self._pasta.cleanup()

    def rodar(self, horas=0, executar=True):
        return Rodada(self.raiz, self.gh, executar, T0 + timedelta(hours=horas)).rodar()

    def quadro(self):
        return Quadro.carregar(self.raiz / "estado/quadro.json")

    def test_seca_nao_escreve_nada(self):
        rel = self.rodar(executar=False)
        self.assertEqual(self.gh.chamadas, [])
        self.assertIn("criar branch evolucao/onda-1 a partir de main", rel["acoes_github"])
        self.assertEqual(len(rel["despachar"]), 2)
        self.assertIsNone(self.quadro().onda_atual())
        self.assertFalse((self.raiz / "estado/estado.json").exists())

    def test_ciclo_completo_da_onda(self):
        rel = self.rodar()
        self.assertEqual(self.gh.chamadas, [("criar_branch", "evolucao/onda-1", "main")])
        self.assertEqual([d["lacuna"] for d in rel["despachar"]], ["L-001", "L-002"])
        self.assertTrue((self.raiz / "escritorio/index.html").exists())

        # trabalhadores reivindicam as lacunas planejadas
        self.assertEqual(reivindicar(self.raiz, "R-1", "L-001", "regras-precisao",
                                     "audit-rules/packs/java-cert-sonar/rules/nova.yml")[0], 0)
        self.assertEqual(reivindicar(self.raiz, "R-2", "L-002", "profundidade", "audit-api/joern/nova.sc")[0], 0)
        self.assertEqual(self.quadro().lacuna("L-001").status, "em-andamento")

        # PR 1 com CI rodando: entra na fila e a fila espera
        self.gh.abrir_pr_de_trabalho(1, "enxame/regras-precisao/l-001", "a" * 40,
                                     ["audit-rules/packs/java-cert-sonar/rules/nova.yml"], ci="pendente")
        rel = self.rodar(1)
        self.assertEqual(self.quadro().lacuna("L-001").status, "revisao")
        self.assertEqual([e["tipo"] for e in rel["eventos"]], ["fila", "aguardando-ci"])

        # PR 2 invade outra área; PR 1 fica verde e é mesclado (um merge por rodada)
        self.gh.prs[1]["ci"] = "verde"
        self.gh.abrir_pr_de_trabalho(2, "enxame/profundidade/l-002", "b" * 40, ["audit-dashboard/src/App.tsx"])
        self.rodar(2)
        self.assertIn(("merge", 1), self.gh.chamadas)
        self.assertEqual(self.quadro().lacuna("L-001").status, "feito")
        self.assertEqual(self.quadro().lacuna("L-003").status, "planejada")  # vaga liberada

        self.rodar(3)
        comentario = [c for c in self.gh.chamadas if c[0] == "comentar"][0]
        self.assertIn("fora-da-area", comentario[2])
        self.assertEqual(self.quadro().lacuna("L-002").status, "devolvida")

        # mesmo commit não volta à fila; commit novo volta
        self.rodar(4)
        self.assertNotEqual(self.quadro().lacuna("L-002").status, "revisao")
        self.gh.prs[2].update(sha="c" * 40, arquivos=["audit-api/joern/nova.sc"])
        self.rodar(5)
        self.assertEqual(self.quadro().lacuna("L-002").status, "feito")

        log = (self.raiz / "estado/LOG.md").read_text(encoding="utf-8")
        self.assertIn("PR #1 (regras-precisao) mesclado", log)
        estado = json.loads((self.raiz / "estado/estado.json").read_text(encoding="utf-8"))
        self.assertEqual(estado["metricas"]["mergeados"], 2)

    def test_fecha_a_onda_quando_tudo_esta_feito(self):
        q = self.quadro()
        onda = q.abrir_onda("evolucao/onda-", T0.isoformat())
        for l in q.lacunas:
            for status in ("planejada", "em-andamento", "revisao", "feito"):
                q.mover(l.id, status, quando=T0.isoformat(), onda=onda.numero)
        q.salvar(self.raiz / "estado/quadro.json")

        self.rodar()
        self.assertIn(("abrir_pr", "evolucao/onda-1", "main"), self.gh.chamadas)
        self.assertEqual(self.quadro().onda_atual().status, "fechando")

        self.rodar(1)  # CI da onda ainda pendente
        self.assertEqual(self.quadro().onda_atual().status, "fechando")
        self.gh.ci_main = "verde"
        self.rodar(2)
        self.assertIn(("merge_onda", 101), self.gh.chamadas)
        self.assertIsNone(self.quadro().onda_atual())

    def test_recolhe_reivindicacao_velha_e_devolve_a_lacuna(self):
        self.rodar()
        reivindicar(self.raiz, "R-1", "L-001", "regras-precisao", "audit-rules/packs/java-cert-sonar/rules/nova.yml")
        rel = self.rodar(9)
        l = self.quadro().lacuna("L-001")
        self.assertIn("sem sinal de vida", " ".join(h["motivo"] for h in l.historico))
        self.assertEqual(l.status, "planejada")  # volta ao backlog e é despachada de novo na mesma rodada
        self.assertIn("recolhida", [e["tipo"] for e in rel["eventos"]])
        self.assertEqual(json.loads((self.raiz / "estado/reivindicacoes.json").read_text())["ativas"], [])

    def test_planejada_sem_reivindicacao_volta_ao_backlog(self):
        self.rodar()
        rel = self.rodar(9, executar=False)
        self.assertIn("recolhida", [e["tipo"] for e in rel["eventos"]])


class TestCLINova(unittest.TestCase):
    def setUp(self):
        self._pasta = tempfile.TemporaryDirectory()
        self.raiz = projeto_temporario(Path(self._pasta.name))

    def tearDown(self):
        self._pasta.cleanup()

    def test_quadro_adicionar_mover_listar(self):
        self.assertEqual(cli(self.raiz, "quadro", "adicionar", "--titulo", "Nova", "--area", "profundidade")[0], 0)
        self.assertEqual(cli(self.raiz, "quadro", "adicionar", "--titulo", "X", "--area", "nada")[0], 2)
        self.assertEqual(cli(self.raiz, "quadro", "mover", "L-004", "feito")[0], 2)
        codigo, saida = cli(self.raiz, "quadro", "listar", "--status", "backlog")
        self.assertEqual((codigo, saida.count("\n")), (0, 4))

    def test_onda_e_planejar(self):
        self.assertIn("Nenhuma onda", cli(self.raiz, "planejar")[1])
        self.assertIn("(seco)", cli(self.raiz, "onda", "abrir")[1])
        self.assertIsNone(Quadro.carregar(self.raiz / "estado/quadro.json").onda_atual())

    def test_reivindicar_lacuna_fora_do_lugar_e_vetado(self):
        codigo, saida = reivindicar(self.raiz, "R-1", "L-001", "regras-precisao", "audit-rules/packs/java-cert-sonar/rules/nova.yml")
        self.assertEqual(codigo, 1)
        self.assertIn("lacuna-indisponivel", saida)
        codigo, saida = reivindicar(self.raiz, "R-1", "L-002", "regras-precisao", "audit-rules/packs/java-cert-sonar/rules/nova.yml")
        self.assertIn("lacuna-de-outra-area", saida)

    def test_renovar(self):
        q = Quadro.carregar(self.raiz / "estado/quadro.json")
        q.abrir_onda("evolucao/onda-"); q.mover("L-001", "planejada", onda=1); q.salvar(self.raiz / "estado/quadro.json")
        reivindicar(self.raiz, "R-1", "L-001", "regras-precisao", "audit-rules/packs/java-cert-sonar/rules/nova.yml")
        self.assertEqual(cli(self.raiz, "renovar", "R-1")[0], 0)
        ativa = json.loads((self.raiz / "estado/reivindicacoes.json").read_text())["ativas"][0]
        self.assertIsNotNone(ativa["renovada_em"])
        self.assertEqual(cli(self.raiz, "renovar", "R-9")[0], 2)

    def test_escritorio_sem_estado_usa_o_quadro(self):
        codigo, saida = cli(self.raiz, "escritorio")[:2]
        self.assertEqual(codigo, 0)
        self.assertIn("montado direto do quadro", saida)


if __name__ == "__main__":
    unittest.main()
