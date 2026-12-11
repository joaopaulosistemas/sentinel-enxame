import json
import tempfile
import unittest
from pathlib import Path

from enxame.quadro import ErroDeQuadro, Quadro

AREAS = {"regras-precisao", "profundidade", "arquitetura-dashboard"}


def quadro_com(*lacunas):
    q = Quadro()
    for titulo, area, prioridade in lacunas:
        q.adicionar(titulo, area, AREAS, prioridade=prioridade, quando="2026-12-04T10:00:00+00:00")
    return q


class TestQuadro(unittest.TestCase):
    def test_area_inexistente_e_recusada(self):
        with self.assertRaises(ErroDeQuadro):
            Quadro().adicionar("x", "area-fantasma", AREAS)

    def test_prioridade_fora_da_faixa_e_recusada(self):
        with self.assertRaises(ErroDeQuadro):
            Quadro().adicionar("x", "profundidade", AREAS, prioridade=9)

    def test_ids_sequenciais(self):
        q = quadro_com(("a", "profundidade", 3), ("b", "profundidade", 3))
        self.assertEqual([l.id for l in q.lacunas], ["L-001", "L-002"])

    def test_transicao_invalida_e_recusada(self):
        q = quadro_com(("a", "profundidade", 3))
        with self.assertRaises(ErroDeQuadro):
            q.mover("L-001", "feito")

    def test_historico_e_limpeza_ao_voltar_ao_backlog(self):
        q = quadro_com(("a", "profundidade", 3))
        q.mover("L-001", "planejada", "onda 1", onda=1, agente="trab")
        q.mover("L-001", "backlog", "sem reivindicação")
        l = q.lacuna("L-001")
        self.assertEqual([h["para"] for h in l.historico], ["backlog", "planejada", "backlog"])
        self.assertEqual((l.onda, l.agente), (None, None))

    def test_salva_e_recarrega(self):
        q = quadro_com(("a", "profundidade", 2))
        q.abrir_onda("2026-12-04T10:00:00+00:00")
        with tempfile.TemporaryDirectory() as d:
            q.salvar(Path(d) / "quadro.json")
            de_volta = Quadro.carregar(Path(d) / "quadro.json")
        self.assertEqual((de_volta.lacuna("L-001").prioridade, de_volta.onda_atual().numero), (2, 1))


class TestMigracao(unittest.TestCase):
    def test_le_quadro_do_tempo_dos_prs(self):
        antigo = {"ondas": [{"numero": 1, "status": "fechando", "branch": "evolucao/onda-1", "aberta_em": "x", "pr_main": 9,
                             "fechada_em": None}],
                  "lacunas": [{"id": "L-001", "titulo": "a", "area": "profundidade", "status": "revisao", "pr": 4,
                               "sha_vetado": "f" * 40, "historico": []}]}
        with tempfile.TemporaryDirectory() as d:
            (Path(d) / "q.json").write_text(json.dumps(antigo), encoding="utf-8")
            q = Quadro.carregar(Path(d) / "q.json")
        self.assertEqual((q.lacuna("L-001").status, q.lacuna("L-001").versao_vetada, q.onda_atual().numero),
                         ("aguardando-aprovacao", None, 1))


class TestAprovacao(unittest.TestCase):
    def test_so_o_joao_leva_a_feito_e_rejeicao_devolve(self):
        q = quadro_com(("a", "profundidade", 3))
        q.abrir_onda()
        q.mover("L-001", "planejada", onda=1); q.mover("L-001", "em-andamento")
        with self.assertRaises(ErroDeQuadro):
            q.mover("L-001", "feito")  # sem passar pela aprovação
        q.mover("L-001", "aguardando-aprovacao", versao="abc")
        q.mover("L-001", "devolvida", "rejeitada pelo João", versao_vetada="abc")
        q.mover("L-001", "aguardando-aprovacao", versao="def")
        q.mover("L-001", "feito", "aprovada pelo João")
        self.assertEqual(q.lacuna("L-001").status, "feito")


class TestOndas(unittest.TestCase):
    def test_nao_abre_duas_ondas(self):
        q = Quadro()
        q.abrir_onda()
        with self.assertRaises(ErroDeQuadro):
            q.abrir_onda()

    def test_numera_depois_da_fechada(self):
        q = Quadro()
        q.abrir_onda().status = "fechada"
        self.assertEqual(q.abrir_onda().numero, 2)

    def test_pronta_para_fechar_quando_tudo_esta_no_stage_ou_aprovado(self):
        q = quadro_com(("a", "profundidade", 3), ("b", "regras-precisao", 3))
        onda = q.abrir_onda()
        self.assertFalse(q.onda_pronta_para_fechar(onda))
        for id in ("L-001", "L-002"):
            q.mover(id, "planejada", onda=1); q.mover(id, "em-andamento")
        q.mover("L-001", "aguardando-aprovacao")
        self.assertFalse(q.onda_pronta_para_fechar(onda))  # L-002 ainda codando
        q.mover("L-002", "aguardando-aprovacao"); q.mover("L-002", "feito")
        self.assertTrue(q.onda_pronta_para_fechar(onda))  # L-001 no stage não segura a onda


class TestPlanejar(unittest.TestCase):
    def test_uma_por_area_livre_por_prioridade_e_limite(self):
        q = quadro_com(("baixa", "regras-precisao", 4), ("alta", "regras-precisao", 1),
                       ("prof", "profundidade", 2), ("arq", "arquitetura-dashboard", 3))
        onda = q.abrir_onda()
        plano = q.planejar(2, onda)
        self.assertEqual([p["titulo"] for p in plano], ["alta", "prof"])
        self.assertEqual((plano[0]["copia"], plano[0]["proposta"], plano[0]["onda"]), ("trabalho/L-002", "propostas/L-002", 1))

    def test_area_ocupada_nao_recebe_outra(self):
        q = quadro_com(("a", "profundidade", 1), ("b", "profundidade", 1), ("c", "regras-precisao", 5))
        onda = q.abrir_onda()
        q.mover("L-001", "planejada", onda=1)
        self.assertEqual([p["lacuna"] for p in q.planejar(3, onda)], ["L-003"])

    def test_lacuna_no_stage_libera_a_area(self):
        q = quadro_com(("a", "profundidade", 1), ("b", "profundidade", 2))
        onda = q.abrir_onda()
        q.mover("L-001", "planejada", onda=1); q.mover("L-001", "em-andamento")
        self.assertEqual(q.planejar(2, onda), [])
        q.mover("L-001", "aguardando-aprovacao")
        self.assertEqual([p["lacuna"] for p in q.planejar(2, onda)], ["L-002"])

    def test_sem_vaga_nao_planeja(self):
        q = quadro_com(("a", "profundidade", 1), ("b", "regras-precisao", 1))
        onda = q.abrir_onda()
        q.mover("L-001", "planejada", onda=1)
        self.assertEqual(q.planejar(1, onda), [])


class TestPlanejarSemConflitoDeArquivo(unittest.TestCase):
    def _q(self):
        q = quadro_com(("a", "profundidade", 1), ("b", "regras-precisao", 2), ("c", "arquitetura-dashboard", 3))
        return q

    def test_mesma_pasta_ou_arquivo_nao_vai_na_mesma_onda(self):
        q = self._q()
        q.lacuna("L-001").arquivos_previstos = ["audit-api/src/Sarif.java"]
        q.lacuna("L-002").arquivos_previstos = ["audit-api/src/Sarif.java"]
        q.lacuna("L-003").arquivos_previstos = ["dashboard/App.tsx"]
        plano = q.planejar(3, q.abrir_onda())
        self.assertEqual({p["lacuna"] for p in plano}, {"L-001", "L-003"})  # L-002 espera a L-001

    def test_pasta_inteira_conflita_com_arquivo_dentro_dela(self):
        q = self._q()
        q.lacuna("L-001").arquivos_previstos = ["audit-rules/pacotes"]
        q.lacuna("L-002").arquivos_previstos = ["audit-rules/pacotes/java/regra.yml"]
        plano = q.planejar(3, q.abrir_onda())
        self.assertNotIn("L-002", {p["lacuna"] for p in plano})

    def test_prefixo_de_nome_nao_e_conflito(self):
        q = self._q()
        q.lacuna("L-001").arquivos_previstos = ["audit-rules/pac"]
        q.lacuna("L-002").arquivos_previstos = ["audit-rules/pacotes/x.yml"]
        plano = q.planejar(3, q.abrir_onda())
        self.assertIn("L-002", {p["lacuna"] for p in plano})

    def test_lacuna_no_stage_ainda_segura_os_arquivos(self):
        q = self._q()
        q.lacuna("L-001").arquivos_previstos = ["a.java"]
        q.lacuna("L-002").arquivos_previstos = ["a.java"]
        onda = q.abrir_onda()
        q.mover("L-001", "planejada", onda=1); q.mover("L-001", "em-andamento"); q.mover("L-001", "aguardando-aprovacao")
        self.assertNotIn("L-002", {p["lacuna"] for p in q.planejar(3, onda)})
        q.mover("L-001", "feito")
        self.assertIn("L-002", {p["lacuna"] for p in q.planejar(3, onda)})

    def test_sem_arquivos_previstos_nada_muda(self):
        q = self._q()
        self.assertEqual(len(q.planejar(3, q.abrir_onda())), 3)

    def test_quadro_antigo_sem_o_campo_carrega(self):
        with tempfile.TemporaryDirectory() as d:
            c = Path(d) / "q.json"
            c.write_text(json.dumps({"ondas": [], "lacunas": [{"id": "L-001", "titulo": "x", "area": "profundidade"}]}))
            self.assertEqual(Quadro.carregar(c).lacuna("L-001").arquivos_previstos, [])


if __name__ == "__main__":
    unittest.main()


class TestDependencias(unittest.TestCase):
    def test_lacuna_que_depende_de_proposta_no_stage_nao_e_planejada(self):
        q = Quadro()
        q.adicionar("Base", "a", ["a", "b"], prioridade=1, quando="t")
        q.adicionar("Depende", "b", ["a", "b"], prioridade=1, quando="t")
        q.lacuna("L-002").depende_de = ["L-001"]
        onda = q.abrir_onda("t")
        self.assertEqual([e["lacuna"] for e in q.planejar(4, onda)], ["L-001"])
        q.lacuna("L-001").status = "feito"
        self.assertEqual([e["lacuna"] for e in q.planejar(4, onda)], ["L-002"])

    def test_quadro_antigo_sem_dependencias_carrega(self):
        import json, tempfile
        from pathlib import Path
        with tempfile.TemporaryDirectory() as d:
            c = Path(d) / "q.json"
            c.write_text(json.dumps({"ondas": [], "lacunas": [{"id": "L-001", "titulo": "x", "area": "a"}]}))
            self.assertEqual(Quadro.carregar(c).lacuna("L-001").depende_de, [])


class TestTravasDoPlanejador(unittest.TestCase):
    """Rodadas de 10 e 11/12 ficaram vazias: dependência vazia e lacuna sem como rodar segurando a área."""

    def _onda(self, q):
        return q.abrir_onda("2026-12-04T10:00:00+00:00")

    def test_dependencia_vazia_nao_trava_o_planejamento(self):
        q = quadro_com(("carga k6", "profundidade", 1))
        q.lacuna("L-001").depende_de = [""]
        escolhidas = q.planejar(4, self._onda(q))
        self.assertEqual([e["lacuna"] for e in escolhidas], ["L-001"])

    def test_dependencia_de_verdade_continua_esperando(self):
        q = quadro_com(("a", "profundidade", 1), ("b", "regras-precisao", 1))
        q.lacuna("L-002").depende_de = ["L-001"]
        escolhidas = q.planejar(4, self._onda(q))
        self.assertEqual([e["lacuna"] for e in escolhidas], ["L-001"])

    def test_carregar_limpa_dependencia_vazia(self):
        with tempfile.TemporaryDirectory() as d:
            caminho = Path(d) / "quadro.json"
            q = quadro_com(("a", "profundidade", 1))
            q.lacuna("L-001").depende_de = ["", " ", "L-009"]
            q.salvar(caminho)
            self.assertEqual(Quadro.carregar(caminho).lacuna("L-001").depende_de, ["L-009"])

    def test_bloqueada_solta_a_area(self):
        q = quadro_com(("maven", "profundidade", 1), ("sarif", "profundidade", 2))
        onda = self._onda(q)
        q.mover("L-001", "planejada", "onda 1", onda=1, agente="trabalhador-profundidade-1")
        self.assertEqual(q.planejar(4, onda), [])  # a área está ocupada pela L-001
        q.mover("L-001", "bloqueada", "Maven 403 no proxy")
        l = q.lacuna("L-001")
        self.assertIsNone(l.agente)
        self.assertIsNone(l.onda)
        self.assertEqual([e["lacuna"] for e in q.planejar(4, onda)], ["L-002"])

    def test_bloqueada_exige_motivo(self):
        q = quadro_com(("a", "profundidade", 1))
        with self.assertRaises(ErroDeQuadro):
            q.mover("L-001", "bloqueada", "")

    def test_bloqueada_so_volta_pelo_backlog(self):
        q = quadro_com(("a", "profundidade", 1))
        q.mover("L-001", "bloqueada", "sem Maven")
        with self.assertRaises(ErroDeQuadro):
            q.mover("L-001", "planejada")
        q.mover("L-001", "backlog", "Maven liberado")
        self.assertEqual(q.lacuna("L-001").status, "backlog")

    def test_bloqueada_nao_segura_o_fechamento_da_onda(self):
        q = quadro_com(("a", "profundidade", 1))
        onda = self._onda(q)
        q.mover("L-001", "planejada", "onda 1", onda=1, agente="t")
        q.mover("L-001", "bloqueada", "sem Maven")
        self.assertFalse(q.lacunas_da_onda(onda.numero))  # saiu da onda: não segura o fechamento
