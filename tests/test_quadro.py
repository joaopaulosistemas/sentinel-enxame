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


if __name__ == "__main__":
    unittest.main()
