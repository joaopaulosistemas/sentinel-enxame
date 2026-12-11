import io
import json
import tempfile
import unittest
from contextlib import redirect_stdout
from datetime import datetime, timedelta, timezone
from pathlib import Path

from enxame import log, retro
from enxame.__main__ import main
from enxame.quadro import Quadro
from enxame.rodada import Rodada
from tests.test_peneira import AREAS, dados_da_proposta
from tests.test_rodada import ARQ_REGRAS, RAIZ, T0, projeto_temporario

CONFIG = {"trabalhadores_ativos": 10, "stage_max_para_despachar": 8, "prazo_reivindicacao_horas": 8,
          "peneira": {"merito_minimo": 40, "vagas_por_rodada": 3, "espera_max_horas": 48, "validade_horas": 96}}


def em(horas):
    return (T0 + timedelta(hours=horas)).isoformat()


def lacuna_entregue(q, horas_ciclo=4.0, decisao=None, horas_ceo=5.0, motivo="aprovada", onda=1):
    """Lacuna que foi planejada, entregue ao stage e decidida pelo João."""
    l = q.adicionar("x", "regras-precisao", AREAS, quando=em(0))
    q.mover(l.id, "planejada", f"onda {onda}", em(0), onda=onda)
    q.mover(l.id, "em-andamento", "", em(0.1))
    q.mover(l.id, "aguardando-aprovacao", "ok", em(horas_ciclo))
    if decisao:
        q.mover(l.id, decisao, motivo, em(horas_ciclo + horas_ceo))
    return l


def metricas_vazias(**kw):
    base = {"lacunas": 0, "comecaram": 0, "ciclo_h": None, "amostra_ciclo": 0, "latencia_ceo_h": None, "latencia_ceo_max_h": None,
            "amostra_latencia": 0, "pilha_no_stage": 0, "na_peneira": 0, "descartadas": 0, "retrabalho_pct": None,
            "causas_de_devolucao": {}, "vetos_por_codigo": {}, "despachadas": 0, "recolhidas": 0, "recolhidas_pct": None,
            "entregas": 0, "metricas_ausentes": {}, "vereditos": {}, "amostra_vereditos": 0, "neutro_pct": None,
            "nao_vale_pct": None}
    base.update(kw)
    return base


class TestMedir(unittest.TestCase):
    def setUp(self):
        self._p = tempfile.TemporaryDirectory()
        self.raiz = Path(self._p.name)

    def tearDown(self):
        self._p.cleanup()

    def test_ciclo_e_latencia_do_ceo(self):
        q = Quadro()
        lacuna_entregue(q, horas_ciclo=4, decisao="feito", horas_ceo=10)
        lacuna_entregue(q, horas_ciclo=2, decisao="feito", horas_ceo=2)
        m = retro.medir(q, self.raiz)
        self.assertEqual((m["ciclo_h"], m["latencia_ceo_h"], m["latencia_ceo_max_h"]), (3.0, 6.0, 10.0))
        self.assertEqual(m["amostra_latencia"], 2)

    def test_classifica_as_causas_de_devolucao(self):
        q = Quadro()
        lacuna_entregue(q, decisao="devolvida", motivo="fora-da-area; testes-falharam")
        lacuna_entregue(q, decisao="devolvida", motivo="não gostei do nome da função")
        l = lacuna_entregue(q, decisao="feito")
        q.mover(l.id, "devolvida", "CI do PR: Playwright estourou", em(30))
        m = retro.medir(q, self.raiz)
        self.assertEqual(m["causas_de_devolucao"], {"portao": 1, "rejeicao-do-joao": 1, "ci-do-pr": 1})
        self.assertEqual(m["vetos_por_codigo"], {"fora-da-area": 1, "testes-falharam": 1})
        self.assertEqual(m["retrabalho_pct"], 100.0)

    def test_anotacao_solta_no_historico_nao_quebra(self):
        q = Quadro()
        l = lacuna_entregue(q, decisao="feito")
        l.historico.append({"em": em(1), "nota": "área trocada"})
        self.assertEqual(retro.medir(q, self.raiz)["lacunas"], 1)

    def test_le_o_log_e_as_subidas(self):
        q = Quadro()
        for n in range(3):
            log.registrar(self.raiz / "estado/LOG.md", em(n), 1, f"L-00{n} (regras) despachada para trabalhador-regras-1.")
        log.registrar(self.raiz / "estado/LOG.md", em(4), 1, "Reivindicação R-1 de x recolhida: sem sinal de vida há mais de 8h.")
        log.registrar(self.raiz / "estado/LOG.md", em(5), 1, "Proposta L-001 entrou no stage: espera o CEO.",
                      "propostas/L-001/ (versão a); sem número: duplicacao_pct, recall_validacao_antes")
        (self.raiz / "subida").mkdir()
        for n, v in enumerate(("vale", "neutro", "neutro", "nao-vale", "aguardando"), 1):
            (self.raiz / f"subida/L-00{n}.json").write_text(json.dumps({"veredito": v}))
        m = retro.medir(q, self.raiz)
        self.assertEqual((m["despachadas"], m["recolhidas"], m["recolhidas_pct"]), (3, 1, 33.3))
        self.assertEqual(m["metricas_ausentes"], {"duplicacao_pct": 1, "recall_validacao_antes": 1})
        self.assertEqual((m["amostra_vereditos"], m["neutro_pct"], m["nao_vale_pct"]), (4, 50.0, 25.0))

    def test_sem_dados_nao_inventa_numero(self):
        m = retro.medir(Quadro(), self.raiz)
        self.assertEqual((m["ciclo_h"], m["latencia_ceo_h"], m["retrabalho_pct"], m["neutro_pct"]), (None,) * 4)


class TestDiagnosticar(unittest.TestCase):
    def chaves(self, **kw):
        return {i.chave: i for i in retro.diagnosticar(metricas_vazias(**kw), CONFIG)}

    def test_sem_amostra_minima_nao_propoe_nada(self):
        self.assertEqual(self.chaves(comecaram=2, retrabalho_pct=100.0, despachadas=3, recolhidas_pct=100.0,
                                     amostra_latencia=2, latencia_ceo_h=99.0, pilha_no_stage=9, entregas=2,
                                     metricas_ausentes={"duplicacao_pct": 2}), {})

    def test_veto_que_se_repete_vira_licao(self):
        c = self.chaves(vetos_por_codigo={"fora-da-area": 3, "proposta-vazia": 1})
        self.assertEqual(list(c), ["veto:fora-da-area"])
        self.assertIn("fora-da-area", c["veto:fora-da-area"].texto)

    def test_retrabalho_e_ci_reprovando(self):
        c = self.chaves(comecaram=10, retrabalho_pct=40.0, causas_de_devolucao={"ci-do-pr": 2})
        self.assertEqual(set(c), {"retrabalho", "ci-reprova"})

    def test_muitas_recolhidas_reduzem_trabalhadores(self):
        i = self.chaves(despachadas=20, recolhidas=6, recolhidas_pct=30.0)["recolhidas"]
        self.assertEqual((i.tipo, i.alvo, i.atual, i.proposto), ("config", "trabalhadores_ativos", 10, 8))

    def test_joao_lento_pede_menos_vagas_e_joao_rapido_pede_mais(self):
        lento = self.chaves(amostra_latencia=8, latencia_ceo_h=30.0, latencia_ceo_max_h=60.0, pilha_no_stage=5)["ceo-lento"]
        self.assertEqual((lento.alvo, lento.atual, lento.proposto), ("peneira.vagas_por_rodada", 3, 2))
        rapido = self.chaves(amostra_latencia=8, latencia_ceo_h=2.0, pilha_no_stage=0, na_peneira=3)["ceo-rapido"]
        self.assertEqual(rapido.proposto, 4)

    def test_ci_reprovando_endurece_a_peneira_e_neutras_viram_licao(self):
        c = self.chaves(amostra_vereditos=10, nao_vale_pct=30.0, neutro_pct=70.0)
        self.assertEqual((c["nao-vale"].alvo, c["nao-vale"].proposto), ("peneira.merito_minimo", 45))
        self.assertEqual(c["neutro"].tipo, "licao")

    def test_metricas_ausentes_viram_uma_melhoria_so(self):
        c = self.chaves(entregas=10, metricas_ausentes={"duplicacao_pct": 9, "regras_sem_teste": 8, "prova_vermelha": 1})
        self.assertEqual(list(c), ["metricas-ausentes"])
        self.assertIn("duplicacao_pct", c["metricas-ausentes"].texto)
        self.assertNotIn("prova_vermelha", c["metricas-ausentes"].texto)

    def test_ajuste_respeita_o_intervalo_seguro(self):
        config = {**CONFIG, "trabalhadores_ativos": 2}
        i = {x.chave: x for x in retro.diagnosticar(metricas_vazias(despachadas=20, recolhidas=9, recolhidas_pct=45.0), config)}["recolhidas"]
        self.assertEqual(i.proposto, 1)  # nunca abaixo do mínimo da chave


class TestAplicarEEfeito(unittest.TestCase):
    def setUp(self):
        self._p = tempfile.TemporaryDirectory()
        self.raiz = Path(self._p.name)
        (self.raiz / "config").mkdir()
        (self.raiz / "config/enxame.json").write_text(json.dumps({**CONFIG, "portoes": {"duplicacao_max_pct": 3.0}}))

    def tearDown(self):
        self._p.cleanup()

    def config(self):
        return json.loads((self.raiz / "config/enxame.json").read_text())

    def melhoria(self, **kw):
        base = dict(id="M-001", tipo="config", chave="k", titulo="t", evidencia="e", alvo="peneira.vagas_por_rodada",
                    atual=3, proposto=2, metrica="latencia_ceo_h")
        base.update(kw)
        return retro.Melhoria(**base)

    def test_aplica_chave_aninhada_e_guarda_o_valor_de_antes(self):
        i = self.melhoria()
        retro.aplicar(self.raiz, i, {"latencia_ceo_h": 30.0}, 3, em(0), "ok")
        self.assertEqual(self.config()["peneira"]["vagas_por_rodada"], 2)
        self.assertEqual((i.status, i.onda_aplicada, i.valor_antes, i.atual), ("aplicada", 3, 30.0, 3))
        self.assertEqual(self.config()["portoes"], {"duplicacao_max_pct": 3.0})  # o resto não muda

    def test_chave_fora_da_lista_segura_nao_se_aplica_nem_com_aprovacao(self):
        for alvo in ("portoes.duplicacao_max_pct", "alvo.repositorio"):
            with self.assertRaises(retro.ErroDeMelhoria):
                retro.aplicar(self.raiz, self.melhoria(alvo=alvo, proposto=9), {}, 1, em(0))
        self.assertEqual(self.config()["portoes"], {"duplicacao_max_pct": 3.0})

    def test_valor_fora_do_intervalo_ou_nao_numerico_e_recusado(self):
        for valor in (0, 99, "dez", None):
            with self.assertRaises(retro.ErroDeMelhoria):
                retro.aplicar(self.raiz, self.melhoria(proposto=valor), {}, 1, em(0))

    def test_licao_vai_para_o_arquivo_de_licoes(self):
        i = self.melhoria(tipo="licao", alvo="docs/licoes-aprendidas.md", texto="Rode os portões antes de propor.", metrica=None)
        retro.aplicar(self.raiz, i, {}, 1, em(0))
        texto = (self.raiz / "docs/licoes-aprendidas.md").read_text()
        self.assertIn("Rode os portões antes de propor.", texto)
        self.assertIn("(M-001,", texto)

    def test_so_se_aplica_uma_vez(self):
        i = self.melhoria()
        retro.aplicar(self.raiz, i, {}, 1, em(0))
        with self.assertRaises(retro.ErroDeMelhoria):
            retro.aplicar(self.raiz, i, {}, 1, em(0))

    def test_mede_o_efeito_e_propoe_reverter_quando_piora(self):
        i = self.melhoria()
        retro.aplicar(self.raiz, i, {"latencia_ceo_h": 10.0}, 2, em(0))
        ms = retro.Melhorias([i])
        self.assertEqual(retro.conferir_efeitos(ms, {"latencia_ceo_h": 30.0}, 3, self.config()), [])  # cedo: 1 onda só
        rev = retro.conferir_efeitos(ms, {"latencia_ceo_h": 30.0}, 4, self.config())
        self.assertIn("piorou", i.efeito)
        self.assertEqual((rev[0].alvo, rev[0].atual, rev[0].proposto), ("peneira.vagas_por_rodada", 2, 3))

    def test_efeito_bom_ou_neutro_nao_propoe_reverter(self):
        i = self.melhoria()
        retro.aplicar(self.raiz, i, {"latencia_ceo_h": 10.0}, 2, em(0))
        self.assertEqual(retro.conferir_efeitos(retro.Melhorias([i]), {"latencia_ceo_h": 5.0}, 5, self.config()), [])
        self.assertIn("melhorou", i.efeito)
        j = self.melhoria(id="M-002")
        retro.aplicar(self.raiz, j, {"latencia_ceo_h": 10.0}, 2, em(0))
        retro.conferir_efeitos(retro.Melhorias([j]), {"latencia_ceo_h": 10.5}, 5, self.config())
        self.assertIn("sem mudança relevante", j.efeito)

    def test_sem_dado_para_medir_diz_isso(self):
        i = self.melhoria()
        retro.aplicar(self.raiz, i, {}, 2, em(0))  # a métrica não existia na hora de aplicar
        retro.conferir_efeitos(retro.Melhorias([i]), {"latencia_ceo_h": 5.0}, 5, self.config())
        self.assertEqual(i.efeito, "sem dados para medir")

    def test_nao_repete_nem_insiste_em_rejeitada(self):
        ms = retro.Melhorias()
        c = lambda: retro.Melhoria("", "licao", "veto:x", "t", "e", texto="x")
        self.assertEqual(len(ms.adicionar_novas([c()], em(0))), 1)
        ms.itens[0].status = "rejeitada"
        self.assertEqual(ms.adicionar_novas([c()], em(1)), [])
        self.assertEqual([i.id for i in ms.itens], ["M-001"])


class TestRetroNaRodadaECli(unittest.TestCase):
    def setUp(self):
        self._p = tempfile.TemporaryDirectory()
        self.raiz = projeto_temporario(Path(self._p.name), ativos=3)

    def tearDown(self):
        self._p.cleanup()

    def cli(self, *args):
        with redirect_stdout(io.StringIO()) as saida:
            codigo = main(["--raiz", str(self.raiz), *args])
        return codigo, saida.getvalue()

    def historico_ruim(self):
        """Quadro com 6 lacunas devolvidas por 'fora-da-area': a retro tem o que dizer."""
        q = Quadro.carregar(self.raiz / "estado/quadro.json")
        for _ in range(6):
            lacuna_entregue(q, decisao="devolvida", motivo="fora-da-area", onda=9)  # onda antiga: não segura a onda 1
        q.salvar(self.raiz / "estado/quadro.json")

    def onda_pronta_para_fechar(self):
        self.historico_ruim()
        q = Quadro.carregar(self.raiz / "estado/quadro.json")
        q.abrir_onda(em(0))
        for l in q.lacunas:
            if l.status == "backlog":
                q.mover(l.id, "planejada", "", em(1), onda=1)
                q.mover(l.id, "em-andamento", "", em(1)); q.mover(l.id, "aguardando-aprovacao", "", em(2))
        q.salvar(self.raiz / "estado/quadro.json")

    def test_onda_fechada_dispara_a_retrospectiva_e_grava(self):
        self.onda_pronta_para_fechar()
        rel = Rodada(self.raiz, True, T0 + timedelta(hours=3)).rodar()
        self.assertIn("retro", [e["tipo"] for e in rel["eventos"]])
        self.assertTrue((self.raiz / "melhorias/RETRO.md").exists())
        itens = retro.Melhorias.carregar(self.raiz / "estado/melhorias.json").itens
        self.assertIn("veto:fora-da-area", [i.chave for i in itens])
        self.assertTrue(all(i.status == "proposta" for i in itens))  # nada se aplica sozinho

    def test_rodada_seca_fecha_a_onda_mas_nao_grava_a_retrospectiva(self):
        self.onda_pronta_para_fechar()
        rel = Rodada(self.raiz, False, T0 + timedelta(hours=3)).rodar()
        self.assertIn("onda-fechada", [e["tipo"] for e in rel["eventos"]])
        self.assertFalse((self.raiz / "estado/melhorias.json").exists())
        self.assertFalse((self.raiz / "melhorias/RETRO.md").exists())

    def test_retro_desligada_na_config_nao_faz_nada(self):
        config = json.loads((self.raiz / "config/enxame.json").read_text())
        config["retro"] = {"ativa": False}
        (self.raiz / "config/enxame.json").write_text(json.dumps(config))
        self.historico_ruim()
        r = Rodada(self.raiz, True, T0)
        r.retrospectiva(1)
        self.assertFalse((self.raiz / "estado/melhorias.json").exists())

    def test_cli_retro_so_mostra_e_com_gravar_guarda(self):
        self.historico_ruim()
        codigo, saida = self.cli("retro")
        self.assertEqual(codigo, 0)
        self.assertIn("veto:fora-da-area".split(":")[1], saida)
        self.assertFalse((self.raiz / "estado/melhorias.json").exists())
        self.cli("retro", "--gravar")
        self.assertTrue((self.raiz / "estado/melhorias.json").exists())
        self.assertIn("M-001", self.cli("melhorias")[1])

    def test_cli_aprovar_aplica_e_registra_no_log(self):
        self.historico_ruim()
        self.cli("retro", "--gravar")
        codigo, saida = self.cli("melhoria", "aprovar", "M-001", "--motivo", "faz sentido")
        self.assertEqual(codigo, 0, saida)
        self.assertIn("aplicada", self.cli("melhorias")[1])
        self.assertTrue((self.raiz / "docs/licoes-aprendidas.md").exists())
        self.assertIn("João aprovou a melhoria M-001", (self.raiz / "estado/LOG.md").read_text())
        self.assertEqual(self.cli("melhoria", "aprovar", "M-001")[0], 2)  # já aplicada

    def test_cli_rejeitar_e_erros(self):
        self.historico_ruim()
        self.cli("retro", "--gravar")
        self.assertEqual(self.cli("melhoria", "rejeitar", "M-001", "--motivo", "não")[0], 0)
        antes = [i.chave for i in retro.Melhorias.carregar(self.raiz / "estado/melhorias.json").itens]
        self.cli("retro", "--gravar")  # a rejeitada não volta
        depois = [i.chave for i in retro.Melhorias.carregar(self.raiz / "estado/melhorias.json").itens]
        self.assertEqual(antes, depois)
        self.assertEqual(self.cli("melhoria", "aprovar", "M-099")[0], 2)
        self.assertEqual(self.cli("melhoria", "aprovar", "M-001")[0], 2)  # rejeitada não se aprova


class TestConfigDoRepositorio(unittest.TestCase):
    def test_a_config_real_so_lista_chaves_seguras_que_existem(self):
        config = json.loads((RAIZ / "config/enxame.json").read_text(encoding="utf-8"))
        for chave in retro.CHAVES_SEGURAS:
            self.assertIsNotNone(retro._config_get(config, chave), chave)
        self.assertNotIn("portoes", {c.split(".")[0] for c in retro.CHAVES_SEGURAS})  # portões nunca mudam sozinhos


if __name__ == "__main__":
    unittest.main()


class TestEscritorioComPeneiraEMelhorias(unittest.TestCase):
    def setUp(self):
        self._p = tempfile.TemporaryDirectory()
        self.raiz = projeto_temporario(Path(self._p.name))

    def tearDown(self):
        self._p.cleanup()

    def test_resumo_lista_peneira_descartadas_e_melhorias(self):
        q = Quadro.carregar(self.raiz / "estado/quadro.json")
        for lid, destino in (("L-001", "na-peneira"), ("L-002", "descartada")):
            q.mover(lid, "planejada", "", em(0), onda=1); q.mover(lid, "em-andamento", "", em(1)); q.mover(lid, "na-peneira", "", em(2))
        q.lacuna("L-001").merito = 72.5
        q.mover("L-002", "descartada", "perdeu a disputa D-1 para L-001", em(3))
        ms = retro.Melhorias([retro.Melhoria("M-001", "licao", "k", "Lição X", "ev"),
                              retro.Melhoria("M-002", "config", "k2", "Config Y", "ev", status="aplicada", efeito="melhorou: x 5 → 2")])
        ms.salvar(self.raiz / "estado/melhorias.json")
        r = retro.resumo_para_o_escritorio(q, self.raiz)
        self.assertEqual([(p["lacuna"], p["nota"]) for p in r["peneira"]["esperando"]], [("L-001", 72.5)])
        self.assertEqual(r["peneira"]["total_descartadas"], 1)
        self.assertIn("perdeu a disputa", r["peneira"]["descartadas"][0]["motivo"])
        self.assertEqual([m["id"] for m in r["melhorias"]["propostas"]], ["M-001"])
        self.assertEqual(r["melhorias"]["aplicadas"][0]["efeito"], "melhorou: x 5 → 2")

    def test_rodada_e_comando_escritorio_embutem_os_paineis(self):
        Rodada(self.raiz, True, T0).rodar()
        foto = json.loads((self.raiz / "estado/estado.json").read_text())
        self.assertEqual(set(foto["peneira"]), {"esperando", "descartadas", "total_descartadas"})
        self.assertEqual(set(foto["melhorias"]), {"propostas", "aplicadas"})
        retro.Melhorias([retro.Melhoria("M-001", "licao", "k", "Lição nova", "ev")]).salvar(self.raiz / "estado/melhorias.json")
        with redirect_stdout(io.StringIO()):
            main(["--raiz", str(self.raiz), "escritorio"])
        html = (self.raiz / "escritorio/index.html").read_text()
        self.assertIn("Lição nova", html)  # o comando atualiza as melhorias sem esperar outra rodada
        self.assertIn('id="peneira"', html)
        self.assertIn('id="melhorias"', html)


class TestRetroLeGanho(unittest.TestCase):
    def test_vereditos_do_ganho_entram_na_retro_sem_duplicar_a_subida(self):
        import json as _json
        import tempfile as _tempfile
        from pathlib import Path as _Path
        from enxame import retro as _retro
        from enxame.quadro import Quadro as _Quadro
        with _tempfile.TemporaryDirectory() as d:
            raiz = _Path(d)
            (raiz / "estado").mkdir()
            (raiz / "subida").mkdir()
            (raiz / "subida/L-001.json").write_text(_json.dumps({"veredito": "vale"}), encoding="utf-8")
            (raiz / "estado/ganho.json").write_text(_json.dumps({"lotes": [
                {"lacunas": ["L-001", "L-009"], "veredito": "neutro"}, {"lacunas": ["L-002", "L-003"], "veredito": "vale"},
                {"lacunas": ["L-004"], "veredito": "sem-numero"}]}), encoding="utf-8")
            m = _retro.medir(_Quadro(), raiz)
            self.assertEqual(m["vereditos"], {"vale": 2})
            self.assertEqual(m["amostra_vereditos"], 2)
