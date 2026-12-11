import json
import tempfile
import unittest
from pathlib import Path

from enxame import ganho
from enxame.gh import GitHub
from enxame.quadro import Quadro
from tests.test_gh import ExecutorFalso

AREAS = {"regras-precisao", "profundidade"}
LIMITES = {"queda_max_recall_validacao_pontos": 1.0, "aumento_max_falso_positivo_pontos": 0.0, "duplicacao_max_pct": 3.0}


def commit(sha, pai, mensagem):
    return {"sha": sha, "parents": [{"sha": pai}], "commit": {"message": mensagem, "committer": {"date": "2026-12-11T05:25:00Z"}}}


def metricas_por_sha(numeros: dict):
    """Respostas do gh para: execuções de CI por sha -> job de métricas -> anotação com os números."""
    r = {}
    for n, (sha, m) in enumerate(numeros.items(), start=1):
        r[f"api repos/o/r/actions/runs?head_sha={sha}"] = {"workflow_runs": [
            {"id": 100 + n, "name": "CI", "event": "push", "status": "completed", "conclusion": "success"}]}
        r[f"api repos/o/r/actions/runs/{100 + n}/jobs"] = {"jobs": [{"id": 200 + n, "name": "Métricas para o enxame"}]}
        r[f"api repos/o/r/check-runs/{200 + n}/annotations"] = [{"title": "metricas-enxame", "message": json.dumps(m)}]
    return r


BASE = {"recall_validacao": 88.0, "falso_positivo": 25.0, "duplicacao_pct": 0.0, "regras_sem_teste": []}


def cancelada(sha, n):
    return {f"api repos/o/r/actions/runs?head_sha={sha}": {"workflow_runs": [
        {"id": 900 + n, "name": "CI", "event": "push", "status": "completed", "conclusion": "cancelled"}]}}


class TestGanho(unittest.TestCase):
    def setUp(self):
        # main, do mais novo para o mais velho: s4 (L-004, lote 2 sozinho), s3 (L-003 no stage, já na main),
        # s2 (L-002) e s1 (L-001) mesclados juntos (CI de s1 cancelada), s0 base.
        commits = [commit("s4", "s3", "enxame: L-004 sozinha (#13)"),
                   commit("s3", "s2", "docs: registra no LOG (#12)"),
                   commit("s2", "s1", "enxame: L-002 outra (#11)\n\ncorpo"),
                   commit("s1", "s0", "enxame: L-001 primeira (#10)"),
                   commit("s0", "sx", "docs: nada do enxame (#9)")]
        respostas = {"api repos/o/r/commits?sha=main&per_page=100&page=1": commits}
        respostas.update(metricas_por_sha({
            "s0": BASE,
            "s2": {**BASE, "recall_validacao": 90.2},                         # lote 1 (L-001+L-002): recall +2.2 -> vale
            "s3": {**BASE, "recall_validacao": 90.2},
            "s4": {**BASE, "recall_validacao": 90.2},                         # lote 2 (L-004): nada mudou -> neutro
        }))
        respostas.update(cancelada("s1", 1))
        self.ex = ExecutorFalso(respostas)
        self.gh = GitHub("o/r", self.ex)

    def quadro(self):
        q = Quadro()
        for titulo in ("a", "b", "c", "d", "e"):
            q.adicionar(titulo, "profundidade", AREAS, quando="2026-12-04T10:00:00+00:00")
        for i in ("L-001", "L-002", "L-004"):
            q.lacuna(i).status = "feito"
        q.lacuna("L-005").status = "aguardando-aprovacao"
        return q

    def test_acha_as_mesclagens_do_enxame_pelo_titulo(self):
        m = ganho.mesclagens(self.gh, "main", paginas=3)
        self.assertEqual(set(m), {"L-001", "L-002", "L-004"})
        self.assertEqual(m["L-001"], {"sha": "s1", "pai": "s0", "pr": 10, "em": "2026-12-11T05:25:00Z"})

    def test_mesclagens_seguidas_viram_um_lote(self):
        r = ganho.medir(self.gh, self.quadro(), LIMITES)
        self.assertEqual([l["lacunas"] for l in r["lotes"]], [["L-001", "L-002"], ["L-004"]])
        lote1, lote2 = r["lotes"]
        self.assertEqual(lote1["veredito"], "vale")
        self.assertEqual(lote1["delta"]["recall_validacao"], 2.2)
        self.assertFalse(lote1["isolado"])
        self.assertEqual(lote2["veredito"], "neutro")
        self.assertEqual(r["contagem"], {"vale": 1, "neutro": 1})
        self.assertEqual({x["lacuna"]: x["lote"] for x in r["lacunas"]}, {"L-001": "lote-1", "L-002": "lote-1", "L-004": "lote-2"})

    def test_commit_de_fora_do_enxame_no_lote_e_listado(self):
        r = ganho.medir(self.gh, self.quadro(), LIMITES)
        self.assertEqual(r["lotes"][1]["antes_sha"], "s3")
        self.assertEqual(r["lotes"][1]["outros"], [])
        self.assertTrue(r["lotes"][1]["isolado"])

    def test_avisa_stage_que_ja_esta_na_main_sem_aprovar(self):
        respostas = dict(self.ex.respostas)
        respostas["api repos/o/r/commits?sha=main&per_page=100&page=1"] = [commit("s5", "s4", "enxame: L-005 no stage (#14)")] + \
            respostas["api repos/o/r/commits?sha=main&per_page=100&page=1"]
        q = self.quadro()
        r = ganho.medir(GitHub("o/r", ExecutorFalso(respostas)), q, LIMITES)
        self.assertEqual(r["no_stage_ja_na_main"], [{"lacuna": "L-005", "sha": "s5", "pr": 14}])
        self.assertEqual(q.lacuna("L-005").status, "aguardando-aprovacao")  # só o João aprova

    def test_acumulado_do_primeiro_antes_ao_ultimo_depois(self):
        r = ganho.medir(self.gh, self.quadro(), LIMITES)
        self.assertEqual(r["acumulado"]["recall_validacao"], {"antes": 88.0, "depois": 90.2, "delta": 2.2})

    def test_sem_ci_fica_sem_numero(self):
        ex = ExecutorFalso({"api repos/o/r/commits?sha=main&per_page=100&page=1": [commit("s1", "s0", "enxame: L-001 x (#1)")],
                            "api repos/o/r/actions/runs?head_sha=": {"workflow_runs": []}})
        r = ganho.medir(GitHub("o/r", ex), self.quadro(), LIMITES)
        self.assertEqual(r["lotes"][0]["veredito"], "sem-numero")

    def test_so_le_o_github(self):
        ganho.medir(self.gh, self.quadro(), LIMITES)
        for args in self.ex.chamadas:
            self.assertEqual(args[0], "api")
            self.assertNotIn("-X", args)

    def test_gravar_escreve_json_e_relatorio(self):
        r = ganho.medir(self.gh, self.quadro(), LIMITES)
        with tempfile.TemporaryDirectory() as d:
            ganho.gravar(Path(d), r, "2026-12-11T06:00:00+00:00")
            dados = json.loads((Path(d) / "estado/ganho.json").read_text(encoding="utf-8"))
            self.assertEqual(dados["contagem"], {"vale": 1, "neutro": 1})
            texto = (Path(d) / "melhorias/GANHO.md").read_text(encoding="utf-8")
            self.assertIn("L-001, L-002", texto)
            self.assertIn("recall", texto)


if __name__ == "__main__":
    unittest.main()
