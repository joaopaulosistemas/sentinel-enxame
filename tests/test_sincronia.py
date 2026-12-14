"""PRs do Sentinel no escritório, rodada sem novidade, textos do painel, cartões curtos e ganho por prova."""
import json
import tempfile
import unittest
from datetime import timedelta
from pathlib import Path

from enxame import estado, ganho, prs, stage
from enxame.gh import ErroGh, GitHub
from enxame.quadro import Quadro
from enxame.rodada import Rodada
from tests.test_gh import ExecutorFalso
from tests.test_rodada import T0, projeto_temporario


def pr(numero, branch, *, draft=True, aberto=True, mesclado=None, repo="o/r"):
    return {"number": numero, "state": "open" if aberto else "closed", "draft": draft, "merged_at": mesclado,
            "html_url": f"https://github.com/o/r/pull/{numero}", "head": {"ref": branch, "repo": {"full_name": repo}}}


def encher_o_stage(raiz: Path) -> None:
    """Uma lacuna no stage e o limite em 1: a rodada só tem a dizer que a fila está cheia."""
    config = json.loads((raiz / "config/enxame.json").read_text(encoding="utf-8"))
    config["stage_max_para_despachar"] = 1
    (raiz / "config/enxame.json").write_text(json.dumps(config), encoding="utf-8")
    q = Quadro.carregar(raiz / "estado/quadro.json")
    onda = q.abrir_onda(T0.isoformat())
    q.mover("L-001", "planejada", "teste", T0.isoformat(), onda=onda.numero, agente="trabalhador-regras-precisao-1")
    q.mover("L-001", "em-andamento", "teste", T0.isoformat())
    q.mover("L-001", "aguardando-aprovacao", "teste", T0.isoformat(), versao="abc")
    q.salvar(raiz / "estado/quadro.json")


class Base(unittest.TestCase):
    def setUp(self):
        pasta = tempfile.TemporaryDirectory()
        self.addCleanup(pasta.cleanup)
        self.raiz = projeto_temporario(Path(pasta.name))
        encher_o_stage(self.raiz)

    def rodar(self, horas=0, leitor=None):
        return Rodada(self.raiz, executar=True, agora=T0 + timedelta(hours=horas), leitor_prs=leitor).rodar()


class TestPrs(Base):
    def test_le_so_os_branches_do_enxame_do_proprio_repositorio(self):
        gh = GitHub("o/r", ExecutorFalso({"api repos/o/r/pulls?state=all": [
            pr(10, "enxame/L-001"), pr(9, "enxame/L-001", aberto=False), pr(11, "feature/x"),
            pr(12, "enxame/L-002", repo="intruso/r"), pr(13, "enxame/L-003", aberto=False, mesclado="2026-12-11T00:00:00Z"),
            pr(14, "enxame/L-004", draft=False), pr(15, "enxame/L-005", aberto=False)]}))
        lidos = prs.ler_do_github(gh)
        self.assertEqual({k: (v["numero"], v["estado"]) for k, v in lidos.items()},
                         {"L-001": (10, "rascunho"), "L-003": (13, "mesclado"), "L-004": (14, "aberto"),
                          "L-005": (15, "fechado")})

    def test_a_rodada_mostra_o_pr_sem_aprovar_nada(self):
        relatorio = self.rodar(leitor=lambda: {"L-001": {"numero": 495, "estado": "rascunho", "url": "u"}})
        self.assertEqual(relatorio["estado"]["stage"][0]["pr"]["numero"], 495)
        self.assertEqual(Quadro.carregar(self.raiz / "estado/quadro.json").lacuna("L-001").status, "aguardando-aprovacao")
        self.assertIn("#495", " ".join(e["mensagem"] for e in relatorio["eventos"]))
        self.assertIn("PR #495", (self.raiz / "stage/PILHA.md").read_text(encoding="utf-8"))

    def test_o_mesmo_pr_so_e_avisado_uma_vez(self):
        leitor = lambda: {"L-001": {"numero": 495, "estado": "rascunho", "url": "u"}}
        self.rodar(leitor=leitor)
        relatorio = self.rodar(2, leitor)
        self.assertNotIn("#495", " ".join(e["mensagem"] for e in relatorio["eventos"]))

    def test_falha_de_leitura_mantem_o_que_ja_sabia(self):
        self.rodar(leitor=lambda: {"L-001": {"numero": 495, "estado": "rascunho", "url": "u"}})

        def cai():
            raise ErroGh("sem rede")
        relatorio = self.rodar(2, cai)
        self.assertEqual(relatorio["estado"]["stage"][0]["pr"]["numero"], 495)
        self.assertIn("sem rede", relatorio["prs_nao_lidos"])


class TestSemNovidade(Base):
    def test_segunda_rodada_igual_nao_grava_nada(self):
        self.assertFalse(self.rodar()["sem_novidade"])
        antes = {p: p.read_bytes() for p in (self.raiz / "estado").iterdir() if p.is_file()}
        relatorio = self.rodar(2)
        self.assertTrue(relatorio["sem_novidade"])
        self.assertEqual({p: p.read_bytes() for p in (self.raiz / "estado").iterdir() if p.is_file()}, antes)

    def test_pr_que_muda_de_estado_e_novidade(self):
        self.rodar(leitor=lambda: {"L-001": {"numero": 495, "estado": "rascunho", "url": "u"}})
        relatorio = self.rodar(2, lambda: {"L-001": {"numero": 495, "estado": "mesclado", "url": "u"}})
        self.assertFalse(relatorio["sem_novidade"])


class TestPainel(Base):
    def test_aprovadas_conta_o_quadro_inteiro_e_nao_so_a_onda_atual(self):
        q = Quadro.carregar(self.raiz / "estado/quadro.json")
        q.mover("L-001", "feito", "teste", T0.isoformat())
        q.ondas[-1].status = "fechada"
        q.salvar(self.raiz / "estado/quadro.json")
        self.assertEqual(self.rodar()["estado"]["metricas"]["aprovadas"], 1)

    def test_proxima_rodada_diz_a_agenda_quando_ela_esta_configurada(self):
        proxima = estado.proxima_rodada({"no_stage": 8}, T0, None, "a cada 2 h")
        self.assertEqual(proxima, {"em": None, "motivo": "a cada 2 h"})

    def test_resumo_do_cartao_corta_a_evidencia_e_limita_o_tamanho(self):
        self.assertEqual(stage.resumo("Detalhe mostra 'nada' quando a API falha: Page.tsx:371 lê só data"),
                         "Detalhe mostra 'nada' quando a API falha")
        longo = stage.resumo("regra " * 60)
        self.assertLessEqual(len(longo), stage.MAX_RESUMO)
        self.assertTrue(longo.endswith("…"))


class TestGanhoPorProva(Base):
    def test_conta_as_mescladas_cujo_teste_falhava_antes(self):
        for lacuna, prova in (("L-001", True), ("L-002", False)):
            (self.raiz / "propostas" / lacuna).mkdir(parents=True)
            (self.raiz / "propostas" / lacuna / "proposta.json").write_text(json.dumps({"prova_vermelha": prova}))
        self.assertEqual(ganho.provas(self.raiz, ["L-001", "L-002", "L-003"]),
                         {"total": 3, "com_prova": 1, "sem_prova": ["L-002", "L-003"]})

    def test_o_painel_recebe_o_ganho_gravado(self):
        (self.raiz / "estado/ganho.json").write_text(json.dumps(
            {"contagem": {"neutro": 3}, "prova": {"total": 21, "com_prova": 21, "sem_prova": []}}))
        self.assertEqual(self.rodar()["estado"]["ganho"], {"total": 21, "com_prova": 21, "lotes": {"neutro": 3}})


if __name__ == "__main__":
    unittest.main()
