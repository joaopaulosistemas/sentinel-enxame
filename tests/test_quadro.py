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
        q.abrir_onda("evolucao/onda-", "2026-12-04T10:00:00+00:00")
        with tempfile.TemporaryDirectory() as d:
            q.salvar(Path(d) / "quadro.json")
            de_volta = Quadro.carregar(Path(d) / "quadro.json")
        self.assertEqual((de_volta.lacuna("L-001").prioridade, de_volta.onda_atual().branch), (2, "evolucao/onda-1"))


class TestOndas(unittest.TestCase):
    def test_nao_abre_duas_ondas(self):
        q = Quadro()
        q.abrir_onda("evolucao/onda-")
        with self.assertRaises(ErroDeQuadro):
            q.abrir_onda("evolucao/onda-")

    def test_numera_depois_da_fechada(self):
        q = Quadro()
        q.abrir_onda("evolucao/onda-").status = "fechada"
        self.assertEqual(q.abrir_onda("evolucao/onda-").branch, "evolucao/onda-2")

    def test_pronta_para_fechar_so_com_tudo_feito(self):
        q = quadro_com(("a", "profundidade", 3))
        onda = q.abrir_onda("evolucao/onda-")
        self.assertFalse(q.onda_pronta_para_fechar(onda))
        q.mover("L-001", "planejada", onda=1)
        for status in ("em-andamento", "revisao"):
            q.mover("L-001", status)
        self.assertFalse(q.onda_pronta_para_fechar(onda))
        q.mover("L-001", "feito")
        self.assertTrue(q.onda_pronta_para_fechar(onda))


class TestPlanejar(unittest.TestCase):
    def test_uma_por_area_livre_por_prioridade_e_limite(self):
        q = quadro_com(("baixa", "regras-precisao", 4), ("alta", "regras-precisao", 1),
                       ("prof", "profundidade", 2), ("arq", "arquitetura-dashboard", 3))
        onda = q.abrir_onda("evolucao/onda-")
        plano = q.planejar(2, onda)
        self.assertEqual([p["titulo"] for p in plano], ["alta", "prof"])
        self.assertEqual(plano[0]["branch"], "enxame/regras-precisao/l-002")
        self.assertEqual(plano[0]["base"], "evolucao/onda-1")

    def test_area_ocupada_nao_recebe_outra(self):
        q = quadro_com(("a", "profundidade", 1), ("b", "profundidade", 1), ("c", "regras-precisao", 5))
        onda = q.abrir_onda("evolucao/onda-")
        q.mover("L-001", "planejada", onda=1)
        self.assertEqual([p["lacuna"] for p in q.planejar(3, onda)], ["L-003"])

    def test_sem_vaga_nao_planeja(self):
        q = quadro_com(("a", "profundidade", 1), ("b", "regras-precisao", 1))
        onda = q.abrir_onda("evolucao/onda-")
        q.mover("L-001", "planejada", onda=1)
        self.assertEqual(q.planejar(1, onda), [])


if __name__ == "__main__":
    unittest.main()
