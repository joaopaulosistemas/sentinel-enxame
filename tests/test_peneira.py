import io
import json
import tempfile
import unittest
from contextlib import redirect_stdout
from datetime import datetime, timedelta, timezone
from pathlib import Path

from enxame import peneira
from enxame.__main__ import main
from enxame.areas import MapaDeAreas
from enxame.quadro import ErroDeQuadro, Quadro
from enxame.rodada import Rodada
from tests.test_rodada import ARQ_PROF, ARQ_REGRAS, BOM, RAIZ, T0, projeto_temporario

AREAS = list(json.loads((RAIZ / "config/areas.json").read_text(encoding="utf-8"))["areas"])
PATCH_PEQUENO = "diff --git a/x.yml b/x.yml\n--- a/x.yml\n+++ b/x.yml\n@@ -1 +1,2 @@\n a\n+b\n"


def dados_da_proposta(lacuna: str, area="regras-precisao", arquivo=ARQ_REGRAS, prova=True, antes=None, depois=None,
                      nao_verificado=()) -> dict:
    return {"lacuna": lacuna, "titulo": "t", "area": area, "agente": f"trabalhador-{area}-1", "onda": 1, "base": "abc",
            "versao": f"v-{lacuna}", "arquivos": [arquivo], "testes": [{"comando": "true", "passou": True}],
            "metricas_antes": antes or BOM, "metricas_depois": depois or BOM, "nao_verificado": list(nao_verificado),
            "excecoes": {}, "prova_vermelha": prova, "criada_em": T0.isoformat()}


class TestPontuar(unittest.TestCase):
    def setUp(self):
        self.q = Quadro()
        self.l = self.q.adicionar("x", "regras-precisao", AREAS, prioridade=1, quando=T0.isoformat())

    def test_proposta_completa_vale_mais_que_a_sem_prova_e_sem_numero(self):
        boa = peneira.pontuar(self.l, dados_da_proposta("L-001"), PATCH_PEQUENO)
        fraca = peneira.pontuar(self.l, dados_da_proposta("L-001", prova=False, depois={"recall_validacao": 60.0},
                                                          nao_verificado=["e2e", "build"]), PATCH_PEQUENO)
        self.assertGreater(boa.nota, fraca.nota)
        self.assertTrue(any("prova vermelha" in r for r in boa.razoes))
        self.assertTrue(any("sem número" in r for r in fraca.razoes))

    def test_ganho_de_recall_e_queda_de_falso_positivo_somam(self):
        base = peneira.pontuar(self.l, dados_da_proposta("L-001"), PATCH_PEQUENO).nota
        melhor = peneira.pontuar(self.l, dados_da_proposta(
            "L-001", depois={**BOM, "recall_validacao": 63.0, "falso_positivo": 3.0}), PATCH_PEQUENO)
        self.assertGreater(melhor.nota, base)
        self.assertTrue(any("recall de validação subiu" in r for r in melhor.razoes))
        self.assertTrue(any("falso positivo caiu" in r for r in melhor.razoes))

    def test_nota_fica_entre_0_e_100(self):
        fraca = self.q.adicionar("z", "regras-precisao", AREAS, prioridade=5, quando=T0.isoformat())
        ruim = peneira.pontuar(fraca, dados_da_proposta("L-002", prova=False, depois={}, nao_verificado=list("abcdefgh")),
                               None, pesos={"base": 0})
        self.assertEqual(ruim.nota, 0.0)
        otima = peneira.pontuar(self.l, dados_da_proposta("L-001", depois={**BOM, "recall_validacao": 90.0, "falso_positivo": 0.0}),
                                PATCH_PEQUENO, pesos={"base": 90})
        self.assertEqual(otima.nota, 100.0)

    def test_prioridade_1_vale_mais_que_prioridade_5(self):
        outra = self.q.adicionar("y", "regras-precisao", AREAS, prioridade=5, quando=T0.isoformat())
        a = peneira.pontuar(self.l, dados_da_proposta("L-001"), PATCH_PEQUENO).nota
        b = peneira.pontuar(outra, dados_da_proposta("L-002"), PATCH_PEQUENO).nota
        self.assertGreater(a, b)

    def test_excecao_justificada_custa_pontos(self):
        com = dados_da_proposta("L-001")
        com["excecoes"] = {"proposta-grande": "mudança mecânica"}
        self.assertLess(peneira.pontuar(self.l, com, PATCH_PEQUENO).nota,
                        peneira.pontuar(self.l, dados_da_proposta("L-001"), PATCH_PEQUENO).nota)

    def test_aviso_de_arquivo_sensivel_custa_pontos(self):
        mapa = MapaDeAreas.carregar(RAIZ / "config/areas.json")
        sensivel = next(iter(mapa.sinalizar)).replace("**", "x").replace("*", "x")  # um caminho que casa o primeiro glob sinalizado
        self.assertTrue(mapa.sinais(sensivel), sensivel)
        d = dados_da_proposta("L-001", arquivo=sensivel)
        self.assertLess(peneira.pontuar(self.l, d, PATCH_PEQUENO, mapa).nota, peneira.pontuar(self.l, d, PATCH_PEQUENO).nota)


class TestDecidir(unittest.TestCase):
    def setUp(self):
        self.q = Quadro()
        self.cfg = peneira.configurar({"merito_minimo": 40, "vagas_por_rodada": 2})
        self.agora = T0 + timedelta(hours=1)

    def na_peneira(self, titulo, nota, disputa=None, prioridade=3):
        l = self.q.adicionar(titulo, "regras-precisao", AREAS, prioridade=prioridade, quando=T0.isoformat())
        l.disputa = disputa
        self.q.mover(l.id, "planejada", "", T0.isoformat(), onda=1)
        self.q.mover(l.id, "em-andamento", "", T0.isoformat())
        self.q.mover(l.id, "na-peneira", "", T0.isoformat())
        self.meritos[l.id] = peneira.Merito(l.id, nota)
        return l

    def decidir(self, vagas=None):
        return peneira.decidir(self.q, self.meritos, self.cfg, self.agora, vagas)

    def test_so_as_melhores_dentro_das_vagas_sobem(self):
        self.meritos = {}
        for n, nota in enumerate((50, 90, 70, 80), 1):
            self.na_peneira(f"i{n}", nota)
        d = self.decidir()
        self.assertEqual(d.sobe, ["L-002", "L-004"])  # 90 e 80
        self.assertEqual(set(d.espera), {"L-001", "L-003"})
        self.assertEqual(d.descarta, [])

    def test_abaixo_do_minimo_nao_sobe_mesmo_com_vaga(self):
        self.meritos = {}
        self.na_peneira("fraca", 30)
        d = self.decidir()
        self.assertEqual(d.sobe, [])
        self.assertIn("abaixo do mínimo", d.espera["L-001"])

    def test_stage_cheio_nao_deixa_ninguem_subir(self):
        self.meritos = {}
        self.na_peneira("boa", 95)
        self.assertEqual(self.decidir(vagas=0).sobe, [])
        self.assertEqual(self.decidir(vagas=1).sobe, ["L-001"])

    def test_empate_desempata_por_prioridade_e_depois_por_id(self):
        self.meritos = {}
        self.na_peneira("a", 60, prioridade=3)
        self.na_peneira("b", 60, prioridade=1)
        self.na_peneira("c", 60, prioridade=1)
        self.assertEqual(self.decidir().sobe, ["L-002", "L-003"])

    def test_disputa_so_a_de_maior_nota_passa_e_as_outras_sao_descartadas(self):
        self.meritos = {}
        self.na_peneira("variante A", 55, disputa="D-1")
        self.na_peneira("variante B", 85, disputa="D-1")
        self.na_peneira("variante C", 70, disputa="D-1")
        d = self.decidir()
        self.assertEqual(d.sobe, ["L-002"])
        self.assertEqual({i for i, _ in d.descarta}, {"L-001", "L-003"})
        self.assertIn("perdeu a disputa D-1 para L-002", d.descarta[0][1])

    def test_disputa_espera_a_variante_que_ainda_nao_entregou(self):
        self.meritos = {}
        self.na_peneira("variante A", 90, disputa="D-1")
        irma = self.q.adicionar("variante B", "regras-precisao", AREAS, quando=T0.isoformat())
        irma.disputa = "D-1"  # ainda no backlog
        d = self.decidir()
        self.assertEqual((d.sobe, d.descarta), ([], []))
        self.assertIn("esperando L-002", d.espera["L-001"])

    def test_disputa_decide_com_o_que_tem_depois_do_prazo_de_espera(self):
        self.meritos = {}
        self.na_peneira("variante A", 90, disputa="D-1")
        irma = self.q.adicionar("variante B", "regras-precisao", AREAS, quando=T0.isoformat())
        irma.disputa = "D-1"
        self.agora = T0 + timedelta(hours=49)
        self.assertEqual(self.decidir().sobe, ["L-001"])

    def test_variante_que_chega_depois_da_vencedora_ir_ao_stage_e_descartada(self):
        self.meritos = {}
        vencedora = self.na_peneira("A", 90, disputa="D-1")
        self.q.mover(vencedora.id, "aguardando-aprovacao", "", T0.isoformat())
        del self.meritos[vencedora.id]
        self.na_peneira("B", 99, disputa="D-1")
        d = self.decidir()
        self.assertEqual(d.sobe, [])
        self.assertIn("já decidida", d.descarta[0][1])

    def test_passou_da_validade_sem_subir_e_descartada(self):
        self.meritos = {}
        self.na_peneira("fraca", 30)
        self.agora = T0 + timedelta(hours=97)
        d = self.decidir()
        self.assertEqual([i for i, _ in d.descarta], ["L-001"])
        self.assertIn("validade", d.descarta[0][1])

    def test_ideias_sem_disputa_e_com_disputa_competem_pelas_mesmas_vagas(self):
        self.meritos = {}
        self.na_peneira("solta", 75)
        self.na_peneira("A", 95, disputa="D-1")
        self.na_peneira("B", 65, disputa="D-1")
        self.na_peneira("outra", 85)
        self.assertEqual(self.decidir().sobe, ["L-002", "L-004"])


class TestQuadroDaPeneira(unittest.TestCase):
    def test_transicoes(self):
        q = Quadro()
        l = q.adicionar("x", "regras-precisao", AREAS, quando=T0.isoformat())
        q.mover(l.id, "planejada", onda=1); q.mover(l.id, "em-andamento")
        q.mover(l.id, "na-peneira")
        q.mover(l.id, "descartada", "perdeu")
        q.mover(l.id, "backlog", "o João quis de volta")
        self.assertEqual((l.status, l.merito, l.onda), ("backlog", None, None))
        with self.assertRaises(ErroDeQuadro):
            q.mover(l.id, "na-peneira")  # do backlog não se entra na peneira

    def test_na_peneira_segura_arquivos_e_nao_impede_fechar_a_onda(self):
        q = Quadro()
        l = q.adicionar("x", "regras-precisao", AREAS, quando=T0.isoformat())
        l.arquivos_previstos = ["audit-rules/a"]
        q.mover(l.id, "planejada", onda=1); q.mover(l.id, "em-andamento"); q.mover(l.id, "na-peneira")
        outra = q.adicionar("y", "profundidade", AREAS, quando=T0.isoformat())
        outra.arquivos_previstos = ["audit-rules/a/b.yml"]
        self.assertEqual(q.planejar(5, q.abrir_onda(T0.isoformat())), [])  # espera: a peneira ainda segura o arquivo
        q.mover(l.id, "descartada")
        self.assertEqual([e["lacuna"] for e in q.planejar(5, q.onda_atual())], [outra.id])

    def test_carrega_quadro_antigo_sem_os_campos_novos(self):
        with tempfile.TemporaryDirectory() as d:
            caminho = Path(d) / "q.json"
            caminho.write_text(json.dumps({"ondas": [], "lacunas": [
                {"id": "L-001", "titulo": "x", "area": "regras-precisao", "status": "backlog"}]}), encoding="utf-8")
            l = Quadro.carregar(caminho).lacuna("L-001")
            self.assertEqual((l.disputa, l.merito), (None, None))


class TestPeneiraNaRodada(unittest.TestCase):
    """A rodada de verdade, com o funil ligado: a proposta passa nos portões e a peneira decide quem vai ao CEO."""

    def setUp(self):
        self._pasta = tempfile.TemporaryDirectory()
        self.raiz = projeto_temporario(Path(self._pasta.name), ativos=3)
        config = json.loads((self.raiz / "config/enxame.json").read_text(encoding="utf-8"))
        config["peneira"] = {"ativa": True, "merito_minimo": 40, "vagas_por_rodada": 1}
        config["portoes"]["conferir_main_atual"] = False
        (self.raiz / "config/enxame.json").write_text(json.dumps(config), encoding="utf-8")

    def tearDown(self):
        self._pasta.cleanup()

    def rodar(self, horas=0):
        return Rodada(self.raiz, True, T0 + timedelta(hours=horas)).rodar()

    def quadro(self):
        return Quadro.carregar(self.raiz / "estado/quadro.json")

    def entregar(self, lacuna, area, arquivo, **kw):
        pasta = self.raiz / "propostas" / lacuna
        pasta.mkdir(parents=True, exist_ok=True)
        (pasta / "proposta.json").write_text(json.dumps(dados_da_proposta(lacuna, area, arquivo, **kw)), encoding="utf-8")
        (pasta / "mudanca.patch").write_text(PATCH_PEQUENO, encoding="utf-8")

    def em_andamento(self):
        self.rodar()
        q = self.quadro()
        for l in q.lacunas:
            if l.status == "planejada":
                q.mover(l.id, "em-andamento", "", T0.isoformat())
        q.salvar(self.raiz / "estado/quadro.json")

    def test_so_a_melhor_vai_ao_stage_e_a_outra_espera_na_peneira(self):
        self.em_andamento()
        self.entregar("L-001", "regras-precisao", ARQ_REGRAS, antes=BOM, depois={**BOM, "recall_validacao": 64.0})
        self.entregar("L-002", "profundidade", ARQ_PROF, prova=False)
        rel = self.rodar(1)
        self.assertEqual(rel["stage"], ["L-001"])
        q = self.quadro()
        self.assertEqual((q.lacuna("L-001").status, q.lacuna("L-002").status), ("aguardando-aprovacao", "na-peneira"))
        self.assertGreater(q.lacuna("L-001").merito, q.lacuna("L-002").merito)
        ranking = (self.raiz / "stage/PENEIRA.md").read_text()
        self.assertIn("L-001", ranking)
        self.assertIn("sobe ao stage agora", ranking)
        self.assertIn("sem vaga no stage nesta rodada", ranking)
        self.assertIn("recall de validação subiu", (self.raiz / "propostas/L-001/merito.md").read_text())
        self.assertIn("entrou na peneira", (self.raiz / "propostas/L-002/parecer.md").read_text())
        foto = json.loads((self.raiz / "estado/estado.json").read_text())
        self.assertEqual((foto["metricas"]["no_stage"], foto["metricas"]["na_peneira"]), (1, 1))

    def test_a_proxima_rodada_promove_a_que_esperava_quando_abre_vaga(self):
        self.em_andamento()
        self.entregar("L-001", "regras-precisao", ARQ_REGRAS)
        self.entregar("L-002", "profundidade", ARQ_PROF, prova=False)
        self.rodar(1)
        q = self.quadro()
        q.mover("L-001", "feito", "João aprovou", T0.isoformat())
        q.salvar(self.raiz / "estado/quadro.json")
        self.rodar(2)
        self.assertEqual(self.quadro().lacuna("L-002").status, "aguardando-aprovacao")

    def test_disputa_descarta_a_variante_perdedora_e_solta_o_arquivo(self):
        self.em_andamento()
        q = self.quadro()
        q.lacuna("L-001").disputa = q.lacuna("L-002").disputa = "D-1"
        q.salvar(self.raiz / "estado/quadro.json")
        self.entregar("L-001", "regras-precisao", ARQ_REGRAS, prova=False)
        self.entregar("L-002", "profundidade", ARQ_PROF, antes=BOM, depois={**BOM, "falso_positivo": 3.0})
        rel = self.rodar(1)
        self.assertEqual(rel["stage"], ["L-002"])
        q = self.quadro()
        self.assertEqual(q.lacuna("L-001").status, "descartada")
        self.assertIn("perdeu a disputa D-1 para L-002", q.lacuna("L-001").historico[-1]["motivo"])
        self.assertIn("descartada", [e["tipo"] for e in rel["eventos"]])
        self.assertIn("L-001", (self.raiz / "stage/PENEIRA.md").read_text())

    def test_seca_nao_grava_nada(self):
        self.em_andamento()
        self.entregar("L-001", "regras-precisao", ARQ_REGRAS)
        (self.raiz / "stage/PENEIRA.md").unlink(missing_ok=True)  # a rodada do em_andamento já gravou um vazio
        Rodada(self.raiz, False, T0 + timedelta(hours=1)).rodar()
        self.assertEqual(self.quadro().lacuna("L-001").status, "em-andamento")
        self.assertFalse((self.raiz / "stage/PENEIRA.md").exists())

    def test_funil_desligado_mantem_o_caminho_direto(self):
        config = json.loads((self.raiz / "config/enxame.json").read_text(encoding="utf-8"))
        config["peneira"]["ativa"] = False
        (self.raiz / "config/enxame.json").write_text(json.dumps(config), encoding="utf-8")
        self.em_andamento()
        self.entregar("L-001", "regras-precisao", ARQ_REGRAS)
        self.assertEqual(self.rodar(1)["stage"], ["L-001"])


class TestComandosDaPeneira(unittest.TestCase):
    def setUp(self):
        self._pasta = tempfile.TemporaryDirectory()
        self.raiz = projeto_temporario(Path(self._pasta.name))

    def tearDown(self):
        self._pasta.cleanup()

    def cli(self, *args):
        with redirect_stdout(io.StringIO()) as saida:
            codigo = main(["--raiz", str(self.raiz), *args])
        return codigo, saida.getvalue()

    def test_disputar_e_adicionar_com_disputa(self):
        self.assertEqual(self.cli("quadro", "disputar", "D-7", "L-001", "L-002")[0], 0)
        q = Quadro.carregar(self.raiz / "estado/quadro.json")
        self.assertEqual((q.lacuna("L-001").disputa, q.lacuna("L-002").disputa, q.lacuna("L-003").disputa), ("D-7", "D-7", None))
        codigo, saida = self.cli("quadro", "adicionar", "--titulo", "variante", "--area", "profundidade", "--disputa", "D-7")
        self.assertEqual(codigo, 0)
        self.assertIn("Disputa D-7", saida)
        self.assertEqual(Quadro.carregar(self.raiz / "estado/quadro.json").lacuna("L-004").disputa, "D-7")

    def test_disputar_lacuna_inexistente_da_erro(self):
        self.assertEqual(self.cli("quadro", "disputar", "D-7", "L-099")[0], 2)

    def test_comando_peneira_lista_o_ranking_sem_gravar(self):
        self.assertIn("Peneira vazia", self.cli("peneira")[1])
        q = Quadro.carregar(self.raiz / "estado/quadro.json")
        q.mover("L-001", "planejada", onda=1); q.mover("L-001", "em-andamento"); q.mover("L-001", "na-peneira")
        q.salvar(self.raiz / "estado/quadro.json")
        pasta = self.raiz / "propostas/L-001"
        pasta.mkdir(parents=True)
        (pasta / "proposta.json").write_text(json.dumps(dados_da_proposta("L-001")), encoding="utf-8")
        (pasta / "mudanca.patch").write_text(PATCH_PEQUENO, encoding="utf-8")
        codigo, saida = self.cli("peneira")
        self.assertEqual(codigo, 0)
        self.assertIn("L-001", saida)
        self.assertIn("SOBE", saida)
        self.assertEqual(Quadro.carregar(self.raiz / "estado/quadro.json").lacuna("L-001").status, "na-peneira")


class TestGanhoSoValeInteiroMedidoComACI(unittest.TestCase):
    def setUp(self):
        q = Quadro()
        self.l = q.adicionar("x", "regras-precisao", AREAS, prioridade=3, quando=T0.isoformat())
        self.antes = {**BOM, "recall_validacao": 90.0, "falso_positivo": 20.0}
        self.depois = {**BOM, "recall_validacao": 92.0, "falso_positivo": 19.0}

    def nota(self, **extra):
        dados = {**dados_da_proposta("L-001", antes=self.antes, depois=self.depois), **extra}
        return peneira.pontuar(self.l, dados, PATCH_PEQUENO)

    def test_medicao_da_ci_vale_inteira_e_local_vale_metade(self):
        ci = self.nota(medido_com=peneira.FERRAMENTA_DA_CI)
        local = self.nota(medido_com="semgrep-local")
        sem_campo = self.nota()
        self.assertEqual(ci.nota - local.nota, (2 * 4 + 1 * 8) / 2)  # recall +2, falso positivo -1, metade do ganho
        self.assertEqual(local.nota, sem_campo.nota)  # proposta antiga, sem o campo, é tratada como local
        self.assertTrue(any("medido local" in r for r in local.razoes))
        self.assertFalse(any("medido local" in r for r in ci.razoes))

    def test_sem_ganho_o_fator_nao_muda_a_nota(self):
        igual = dados_da_proposta("L-001")
        self.assertEqual(peneira.pontuar(self.l, {**igual, "medido_com": peneira.FERRAMENTA_DA_CI}, PATCH_PEQUENO).nota,
                         peneira.pontuar(self.l, igual, PATCH_PEQUENO).nota)

    def test_o_fator_vem_da_config(self):
        dados = {**dados_da_proposta("L-001", antes=self.antes, depois=self.depois), "medido_com": "local"}
        zero = peneira.pontuar(self.l, dados, PATCH_PEQUENO, pesos={"ganho_so_local": 0})
        meio = peneira.pontuar(self.l, dados, PATCH_PEQUENO)
        self.assertEqual(meio.nota - zero.nota, (2 * 4 + 1 * 8) / 2)
        self.assertFalse(any("subiu" in r or "caiu" in r for r in zero.razoes))

if __name__ == "__main__":
    unittest.main()
