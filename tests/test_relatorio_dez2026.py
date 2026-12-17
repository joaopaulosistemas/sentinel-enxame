"""Melhorias aplicadas a partir do relatório de engenharia de agentes (dez/2026).

Cobre: veto de caminho sensível, reexecução da verificação, parecer 'incerto', botão de parada, escalada por devoluções
repetidas, taxa de aprovação do João e rótulo de evidência fraca na retrospectiva.
"""
import json
import tempfile
import unittest
from datetime import timedelta
from pathlib import Path

from enxame import portoes, proposta, retro, verificacao
from enxame.areas import MapaDeAreas
from enxame.quadro import Quadro
from enxame.rodada import Rodada
from tests.test_rodada import RAIZ, T0, cli, copia_local, escrever, projeto_temporario, propor, reivindicar

LIMITES = json.loads((RAIZ / "config/enxame.json").read_text(encoding="utf-8"))["portoes"]
MAPA = MapaDeAreas.carregar(RAIZ / "config/areas.json")


def resultado(arquivos, **extra):
    base = {"lacuna": "L-001", "agente": "trabalhador-regras-precisao-1", "area": "regras-precisao", "testes_ok": True,
            "arquivos_alterados": arquivos, "recall_validacao_antes": 60.0, "recall_validacao_depois": 60.0,
            "falso_positivo_antes": 5.0, "falso_positivo_depois": 5.0, "regras_sem_teste": [], "duplicacao_pct": 1.0}
    base.update(extra)
    return portoes.ResultadoDaProposta.de_dict(base)


class TestCaminhoSensivel(unittest.TestCase):
    def codigos(self, arquivos, **extra):
        return [v.codigo for v in portoes.avaliar(resultado(arquivos, **extra), MAPA, LIMITES)]

    def test_configuracao_de_agente_no_patch_veta(self):
        for caminho in (".claude/settings.json", "x/.vscode/tasks.json", ".mcp.json", ".cursor/rules.md", ".husky/pre-commit"):
            self.assertIn("caminho-sensivel-no-patch", self.codigos([caminho]), caminho)

    def test_manifesto_em_qualquer_pasta_veta(self):
        self.assertIn("caminho-sensivel-no-patch", self.codigos(["audit-rules/packs/java-cert-sonar/package.json"]))

    def test_arquivo_parecido_nao_veta(self):
        self.assertNotIn("caminho-sensivel-no-patch", self.codigos(["audit-rules/packs/java-cert-sonar/rules/mcp.json.yml",
                                                                    "docs/claude-notas.md"]))

    def test_workflow_de_ci_nao_veta_pois_tem_segunda_leitura(self):
        self.assertEqual(portoes.caminhos_sensiveis([".github/workflows/pr.yml"]), [])

    def test_excecao_justificada_libera_e_vazia_nao(self):
        arquivo = "audit-rules/packs/java-cert-sonar/package.json"
        self.assertNotIn("caminho-sensivel-no-patch",
                         self.codigos([arquivo], excecoes={"caminho-sensivel-no-patch": "dependência do teste de pacote"}))
        self.assertIn("caminho-sensivel-no-patch", self.codigos([arquivo], excecoes={"caminho-sensivel-no-patch": "  "}))

    def test_lista_da_config_substitui_o_padrao(self):
        self.assertEqual(portoes.caminhos_sensiveis(["segredo/x.txt", ".claude/a"], {"caminhos_sensiveis": ["segredo/"]}),
                         ["segredo/x.txt"])


class TestReexecutar(unittest.TestCase):
    def setUp(self):
        self._pasta = tempfile.TemporaryDirectory()
        self.raiz = projeto_temporario(Path(self._pasta.name), ativos=6)
        Rodada(self.raiz, True, T0).rodar()
        reivindicar(self.raiz, "R-1", "L-001", "regras-precisao", "audit-rules/packs/java-cert-sonar/rules/nova.yml")
        escrever(copia_local(self.raiz, "L-001"), "audit-rules/packs/java-cert-sonar/rules/nova.yml", "rules: []\n")
        propor(self.raiz, "L-001", "true")
        self.dados = proposta.carregar(self.raiz, "L-001")

    def tearDown(self):
        self._pasta.cleanup()

    def test_relato_que_bate_nao_veta(self):
        vetos, notas = verificacao.reexecutar(self.raiz, self.dados)
        self.assertEqual((vetos, notas), ([], []))

    def test_teste_que_agora_falha_veta(self):
        vetos, _ = verificacao.reexecutar(self.raiz, self.dados, rodar=lambda comando, pasta: (1, "quebrou"))
        self.assertEqual([v.codigo for v in vetos], ["relato-nao-reproduz"])
        self.assertIn("reexecutar falhou", vetos[0].mensagem)

    def test_copia_que_mudou_depois_da_proposta_veta(self):
        escrever(self.raiz / "trabalho/L-001", "audit-rules/packs/java-cert-sonar/rules/nova.yml", "rules: [mudou]\n")
        vetos, _ = verificacao.reexecutar(self.raiz, self.dados)
        self.assertTrue(any("a cópia mudou" in v.mensagem for v in vetos))

    def test_sem_a_copia_vira_nota_e_nao_veto(self):
        import shutil
        shutil.rmtree(self.raiz / "trabalho/L-001")
        vetos, notas = verificacao.reexecutar(self.raiz, self.dados)
        self.assertEqual(vetos, [])
        self.assertIn("não reexecutei", notas[0])

    def test_cli_reexecutar_registra_veto_quando_nao_bate(self):
        dados = proposta.carregar(self.raiz, "L-001")
        dados["testes"][0]["comando"] = "false"  # o relato diz que `false` passou: não passa
        dados["testes"][0]["passou"] = True
        (self.raiz / "propostas/L-001/proposta.json").write_text(json.dumps(dados), encoding="utf-8")
        codigo, saida = cli(self.raiz, "verificar", "L-001", "--reexecutar", "--parecer", "ok")
        self.assertEqual(codigo, 1)
        self.assertIn("relato-nao-reproduz", saida)
        self.assertEqual(verificacao.ler(self.raiz, "L-001")["parecer"], "vetou")

    def test_cli_reexecutar_ok(self):
        codigo, saida = cli(self.raiz, "verificar", "L-001", "--reexecutar", "--parecer", "ok")
        self.assertEqual(codigo, 0)
        self.assertIn("o relato do trabalhador bate", saida)


class TestParecerIncerto(unittest.TestCase):
    def setUp(self):
        self._pasta = tempfile.TemporaryDirectory()
        self.raiz = projeto_temporario(Path(self._pasta.name), ativos=6)
        q = Quadro.carregar(self.raiz / "estado/quadro.json")
        q.adicionar("Workflow de PR", "integracao-operacao", ["integracao-operacao"], prioridade=1, quando=T0.isoformat())
        q.salvar(self.raiz / "estado/quadro.json")
        Rodada(self.raiz, True, T0).rodar()
        reivindicar(self.raiz, "R-4", "L-004", "integracao-operacao", ".github/workflows/pr.yml")
        escrever(copia_local(self.raiz, "L-004"), ".github/workflows/pr.yml", "on: pull_request\n")
        propor(self.raiz, "L-004")
        Rodada(self.raiz, True, T0 + timedelta(hours=1)).rodar()

    def tearDown(self):
        self._pasta.cleanup()

    def test_incerto_exige_motivo(self):
        self.assertEqual(cli(self.raiz, "verificar", "L-004", "--parecer", "incerto")[0], 2)

    def test_incerto_mantem_no_stage_com_aviso(self):
        self.assertEqual(cli(self.raiz, "verificar", "L-004", "--parecer", "incerto", "--motivo", "não consegui rodar o workflow")[0], 1)
        rel = Rodada(self.raiz, True, T0 + timedelta(hours=2)).rodar()
        self.assertIn("L-004", rel["stage"])
        self.assertNotIn("L-004", rel["devolvidas"])
        self.assertEqual(rel["verificar"], [])
        foto = json.loads((self.raiz / "estado/estado.json").read_text())
        self.assertEqual(foto["stage"][0]["segunda_leitura"], "incerto")
        self.assertEqual(foto["verificador"]["incertas"], ["L-004"])
        self.assertIn("incerta", (self.raiz / "stage/PILHA.md").read_text())


class TestParada(unittest.TestCase):
    def setUp(self):
        self._pasta = tempfile.TemporaryDirectory()
        self.raiz = projeto_temporario(Path(self._pasta.name))

    def tearDown(self):
        self._pasta.cleanup()

    def test_com_stop_a_rodada_nao_mexe_em_nada(self):
        (self.raiz / "estado/STOP").write_text("parado pelo João\n")
        rel = Rodada(self.raiz, True, T0).rodar()
        self.assertTrue(rel["parada"])
        self.assertEqual(rel["despachar"], [])
        self.assertFalse((self.raiz / "estado/estado.json").exists())
        quadro = Quadro.carregar(self.raiz / "estado/quadro.json")
        self.assertIsNone(quadro.onda_atual())
        self.assertIn("estado/STOP", (self.raiz / "estado/LOG.md").read_text())

    def test_sem_stop_a_rodada_segue(self):
        rel = Rodada(self.raiz, True, T0).rodar()
        self.assertNotIn("parada", rel)
        self.assertTrue(rel["despachar"])


class TestEscaladaPorDevolucoes(unittest.TestCase):
    def test_segunda_devolucao_escala_ao_joao(self):
        with tempfile.TemporaryDirectory() as pasta:
            raiz = projeto_temporario(Path(pasta), ativos=6)
            config = json.loads((raiz / "config/enxame.json").read_text(encoding="utf-8"))
            self.assertEqual(config["max_devolucoes_por_lacuna"], 2)
            Rodada(raiz, True, T0).rodar()
            reivindicar(raiz, "R-1", "L-001", "regras-precisao", "audit-rules/packs/java-cert-sonar/rules/nova.yml")
            cl = copia_local(raiz, "L-001")
            eventos = []
            for n in (1, 2):
                escrever(cl, "audit-rules/packs/java-cert-sonar/rules/nova.yml", f"rules: [v{n}]\n")
                propor(raiz, "L-001", "false")  # teste falha: veto 'testes-falharam'
                eventos += Rodada(raiz, True, T0 + timedelta(hours=n)).rodar()["eventos"]
            mensagens = " ".join(e["mensagem"] for e in eventos)
            self.assertIn("ESCALADA ao João: L-001", mensagens)
            self.assertEqual(mensagens.count("ESCALADA"), 1)  # só na segunda devolução


class TestRetroAprovacaoEEvidenciaFraca(unittest.TestCase):
    def quadro_com_decisoes(self, aprovadas, rejeitadas):
        q = Quadro()
        areas = ["regras-precisao"]
        for n in range(aprovadas + rejeitadas):
            l = q.adicionar(f"Lacuna {n}", "regras-precisao", areas, quando=T0.isoformat())
            q.mover(l.id, "planejada", "", T0.isoformat(), onda=1, agente="trabalhador-regras-precisao-1")
            q.mover(l.id, "em-andamento", "", T0.isoformat())
            q.mover(l.id, "aguardando-aprovacao", "ok", T0.isoformat(), versao="v")
            if n < aprovadas:
                q.mover(l.id, "feito", "aprovada", (T0 + timedelta(hours=2)).isoformat())
            else:
                q.mover(l.id, "devolvida", "não quero", (T0 + timedelta(hours=2)).isoformat(), versao_vetada="v")
        return q

    def test_taxa_de_aprovacao_do_joao(self):
        with tempfile.TemporaryDirectory() as pasta:
            m = retro.medir(self.quadro_com_decisoes(3, 1), Path(pasta))
        self.assertEqual((m["aprovadas_joao"], m["rejeitadas_joao"], m["aprovacao_joao_pct"]), (3, 1, 75.0))

    def test_sem_decisoes_a_taxa_fica_sem_amostra(self):
        with tempfile.TemporaryDirectory() as pasta:
            m = retro.medir(Quadro(), Path(pasta))
        self.assertIsNone(m["aprovacao_joao_pct"])

    def test_melhoria_com_poucos_casos_sai_rotulada_fraca(self):
        with tempfile.TemporaryDirectory() as pasta:
            m = retro.medir(self.quadro_com_decisoes(0, 6), Path(pasta))
        m["vetos_por_codigo"] = {"fora-da-area": 4}
        melhorias = retro.diagnosticar(m, json.loads((RAIZ / "config/enxame.json").read_text(encoding="utf-8")))
        self.assertTrue(melhorias)
        self.assertTrue(all("Evidência fraca" in i.evidencia for i in melhorias))

    def test_com_casos_suficientes_nao_rotula(self):
        with tempfile.TemporaryDirectory() as pasta:
            m = retro.medir(self.quadro_com_decisoes(0, 6), Path(pasta))
        m["vetos_por_codigo"], m["comecaram"] = {"fora-da-area": 4}, 30
        melhorias = retro.diagnosticar(m, json.loads((RAIZ / "config/enxame.json").read_text(encoding="utf-8")))
        self.assertTrue(melhorias)
        self.assertFalse(any("Evidência fraca" in i.evidencia for i in melhorias))



class TestProporGravaMedidoCom(unittest.TestCase):
    def test_medido_com_vai_para_o_proposta_json(self):
        with tempfile.TemporaryDirectory() as pasta:
            raiz = projeto_temporario(Path(pasta), ativos=6)
            Rodada(raiz, True, T0).rodar()
            reivindicar(raiz, "R-1", "L-001", "regras-precisao", "audit-rules/packs/java-cert-sonar/rules/nova.yml")
            escrever(copia_local(raiz, "L-001"), "audit-rules/packs/java-cert-sonar/rules/nova.yml", "rules: []\n")
            self.assertEqual(cli(raiz, "propor", "L-001", "--teste", "true", "--medido-com", "ci-opengrep")[0], 0)
            self.assertEqual(proposta.carregar(raiz, "L-001")["medido_com"], "ci-opengrep")
            self.assertEqual(cli(raiz, "propor", "L-001", "--teste", "true")[0], 0)
            self.assertIsNone(proposta.carregar(raiz, "L-001")["medido_com"])


if __name__ == "__main__":
    unittest.main()
