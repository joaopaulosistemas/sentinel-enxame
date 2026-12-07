import io
import contextlib
import shutil
import json
import tempfile
import unittest
from datetime import datetime, timedelta, timezone
from pathlib import Path

from enxame import escritorio, estado, extrair_regras, portoes, reivindicacoes
from enxame.__main__ import main
from enxame.areas import MapaDeAreas, se_sobrepoem
from enxame.reivindicacoes import AssinaturaDeRegra, Reivindicacao

RAIZ = Path(__file__).resolve().parent.parent
AGORA = datetime(2026, 12, 4, 12, 0, tzinfo=timezone.utc)
LIMITES = {"queda_max_recall_validacao_pontos": 1.0, "aumento_max_falso_positivo_pontos": 0.0, "duplicacao_max_pct": 3.0}


def mapa():
    return MapaDeAreas.carregar(RAIZ / "config/areas.json")


def reiv(id="R-1", agente="trab-1", area="regras-precisao", caminhos=None, regras=None, horas_atras=0):
    return Reivindicacao.de_dict({
        "id": id, "agente": agente, "area": area, "lacuna": "teste",
        "caminhos": caminhos or ["audit-rules/packs/java-cert-sonar/rules/sqli-jpa.yml"],
        "criada_em": (AGORA - timedelta(hours=horas_atras)).isoformat(),
        "regras": regras or [],
    })


def codigos(vetos):
    return [v.codigo for v in vetos]


class TestAreas(unittest.TestCase):
    def test_dono_de_arquivo_e_pasta(self):
        m = mapa()
        self.assertEqual(m.donos("audit-rules/packs/java-cert-sonar/rules/sqli.yml"), ["regras-precisao"])
        self.assertEqual(m.donos("audit-rules/packs/arq-hexagonal/"), ["arquitetura-dashboard"])
        self.assertEqual(m.donos("audit-rules/packs/market-tools/tools/taint.yml"), ["profundidade"])
        self.assertEqual(m.donos("README.md"), ["regras-precisao"])  # contadores de regras (conferir-numeros)
        self.assertEqual(m.donos("CLAUDE.md"), [])

    def test_areas_do_mapa_nao_se_sobrepoem(self):
        m = mapa()
        amostras = ["audit-rules/packs/java-cert-sonar/rules/a.yml", "audit-rules/packs/arq-hexagonal/b.yml", "audit-dashboard/src/App.tsx",
                    "audit-api/joern/consulta.sc", "audit-rules/packs/market-tools/tools/taint.yml"]
        for caminho in amostras:
            self.assertEqual(len(m.donos(caminho)), 1, caminho)

    def test_sobreposicao_de_caminhos(self):
        self.assertTrue(se_sobrepoem("audit-rules/packs/java-cert-sonar/rules/", "audit-rules/packs/java-cert-sonar/rules/a.yml"))
        self.assertTrue(se_sobrepoem("./a/b.yml", "a/b.yml"))
        self.assertFalse(se_sobrepoem("audit-rules/packs/java-cert-sonar/rules/a.yml", "audit-rules/packs/java-cert-sonar/rules/b.yml"))
        self.assertFalse(se_sobrepoem("audit-rules/java", "audit-rules/javascript/x.yml"))


class TestReivindicacoes(unittest.TestCase):
    def avaliar(self, nova, ativas=(), existentes=()):
        return reivindicacoes.avaliar(nova, list(ativas), mapa(), list(existentes), AGORA, 8)

    def test_libera_reivindicacao_limpa(self):
        self.assertEqual(self.avaliar(reiv()), [])

    def test_veta_caminho_de_outra_area(self):
        self.assertEqual(codigos(self.avaliar(reiv(caminhos=["audit-dashboard/src/App.tsx"]))), ["fora-da-area"])

    def test_veta_arquivo_quente(self):
        self.assertEqual(codigos(self.avaliar(reiv(caminhos=["docs/evolucao/LOG.md"]))), ["arquivo-quente"])

    def test_veta_area_desconhecida(self):
        self.assertEqual(codigos(self.avaliar(reiv(area="marketing"))), ["area-desconhecida"])

    def test_veta_sobreposicao_com_reivindicacao_ativa(self):
        ativa = reiv(id="R-1", agente="trab-1", caminhos=["audit-rules/packs/java-cert-sonar/rules/"])
        nova = reiv(id="R-2", agente="trab-2", caminhos=["audit-rules/packs/java-cert-sonar/rules/sqli-jpa.yml"])
        self.assertEqual(codigos(self.avaliar(nova, [ativa])), ["sobreposicao"])

    def test_reivindicacao_expirada_nao_bloqueia(self):
        velha = reiv(id="R-1", caminhos=["audit-rules/packs/java-cert-sonar/rules/"], horas_atras=9)
        nova = reiv(id="R-2", agente="trab-2")
        self.assertEqual(self.avaliar(nova, [velha]), [])
        self.assertEqual(reivindicacoes.expiradas([velha], AGORA, 8), [velha])

    def test_veta_regra_que_ja_existe_mesmo_com_grafia_diferente(self):
        existente = AssinaturaDeRegra.de_dict({"cwe": "CWE-79", "linguagem": "typescript", "ponto_de_risco": "innerHTML"})
        nova = reiv(caminhos=["audit-rules/packs/ts-clean-code/rules/xss.yml"],
                    regras=[{"cwe": "cwe-79", "linguagem": "TypeScript", "ponto_de_risco": "  innerhtml "}])
        self.assertEqual(codigos(self.avaliar(nova, existentes=[existente])), ["regra-duplicada"])

    def test_veta_regra_que_outro_agente_ja_esta_criando(self):
        regra = {"cwe": "CWE-89", "linguagem": "java", "ponto_de_risco": "EntityManager.createQuery"}
        ativa = reiv(id="R-1", agente="trab-1", caminhos=["audit-rules/packs/java-cert-sonar/rules/a.yml"], regras=[regra])
        nova = reiv(id="R-2", agente="trab-2", caminhos=["audit-rules/packs/java-cert-sonar/rules/b.yml"], regras=[regra])
        self.assertEqual(codigos(self.avaliar(nova, [ativa])), ["regra-em-andamento"])


def pr(**mudancas):
    base = {"lacuna": "L-010", "agente": "trab-1", "area": "regras-precisao", "testes_ok": True,
            "arquivos_alterados": ["audit-rules/packs/java-cert-sonar/rules/sqli-jpa.yml"],
            "recall_validacao_antes": 60.0, "recall_validacao_depois": 61.0,
            "falso_positivo_antes": 12.0, "falso_positivo_depois": 11.5,
            "regras_sem_teste": [], "duplicacao_pct": 1.0}
    base.update(mudancas)
    return portoes.ResultadoDaProposta.de_dict(base)


class TestPortoes(unittest.TestCase):
    def test_pr_bom_passa(self):
        self.assertEqual(portoes.avaliar(pr(), mapa(), LIMITES), [])

    def test_cada_portao_veta(self):
        casos = {
            "testes-falharam": pr(testes_ok=False),
            "proposta-vazia": pr(arquivos_alterados=[]),
            "fora-da-area": pr(arquivos_alterados=["audit-dashboard/src/App.tsx"]),
            "arquivo-quente": pr(arquivos_alterados=["docs/evolucao/LOG.md"]),
            "recall-caiu": pr(recall_validacao_depois=58.5),
            "falso-positivo-subiu": pr(falso_positivo_depois=12.5),
            "regra-sem-teste": pr(regras_sem_teste=["java-sqli-jpa"]),
            "codigo-duplicado": pr(duplicacao_pct=4.2),
        }
        for esperado, resultado in casos.items():
            with self.subTest(esperado):
                self.assertEqual(codigos(portoes.avaliar(resultado, mapa(), LIMITES)), [esperado])

    def test_metrica_sem_numero_e_pendencia_para_o_joao_nao_veto(self):
        resultado = pr(recall_validacao_depois=None, duplicacao_pct=None)
        self.assertEqual(portoes.avaliar(resultado, mapa(), LIMITES), [])
        self.assertEqual(portoes.pendencias(resultado), ["recall_validacao_depois", "duplicacao_pct", "prova_vermelha"])

    def test_queda_de_recall_no_limite_passa(self):
        self.assertEqual(portoes.avaliar(pr(recall_validacao_depois=59.0), mapa(), LIMITES), [])


class TestEstado(unittest.TestCase):
    def test_monta_e_grava(self):
        e = estado.montar(1, [{"id": "trab-1", "status": "codando"}], [], {"aprovadas": 0}, [{"msg": "x"}] * 60, AGORA)
        self.assertEqual((e["onda"], len(e["eventos"]), e["atualizado_em"]), (1, 50, AGORA.isoformat()))
        with tempfile.TemporaryDirectory() as d:
            alvo = Path(d) / "estado.json"
            estado.gravar(e, alvo)
            self.assertEqual(json.loads(alvo.read_text(encoding="utf-8"))["agentes"][0]["status"], "codando")

    def test_recusa_status_invalido(self):
        with self.assertRaises(ValueError):
            estado.montar(1, [{"id": "trab-1", "status": "dormindo"}], [], {}, [])


class TestProximaRodada(unittest.TestCase):
    AGORA = datetime(2026, 12, 4, 18, 0, tzinfo=timezone.utc)

    def test_agendada_mostra_o_horario(self):
        p = estado.proxima_rodada({}, self.AGORA, 60)
        self.assertEqual((p["em"], p["motivo"]), ("2026-12-04T19:00:00+00:00", "agendada"))

    def test_sem_agenda_diz_o_gatilho(self):
        self.assertIn("trabalhador entregar", estado.proxima_rodada({"em_andamento": 2, "no_stage": 5}, self.AGORA)["motivo"])
        self.assertIn("CEO aprovar", estado.proxima_rodada({"em_andamento": 0, "no_stage": 5}, self.AGORA)["motivo"])
        self.assertIn("lacuna nova", estado.proxima_rodada({}, self.AGORA)["motivo"])
        self.assertIsNone(estado.proxima_rodada({"no_stage": 1}, self.AGORA)["em"])

    def test_foto_e_escritorio_levam_a_proxima_rodada(self):
        foto = estado.montar(1, [], [], {}, [], self.AGORA, estado.proxima_rodada({"no_stage": 1}, self.AGORA))
        self.assertIn("CEO aprovar", foto["proxima_rodada"]["motivo"])
        self.assertIn("Próxima rodada", (RAIZ / "escritorio/modelo.html").read_text(encoding="utf-8"))


class TestCLI(unittest.TestCase):
    def preparar(self, d):
        raiz = Path(d)
        (raiz / "config").mkdir()
        for nome in ("enxame.json", "areas.json", "regras_existentes.json"):
            (raiz / "config" / nome).write_text((RAIZ / "config" / nome).read_text(encoding="utf-8"), encoding="utf-8")
        return raiz

    def test_escritorio_antes_da_primeira_rodada_vem_do_quadro(self):
        with tempfile.TemporaryDirectory() as d:
            raiz = self.preparar(d)
            (raiz / "escritorio").mkdir(exist_ok=True)
            shutil.copy(RAIZ / "escritorio/modelo.html", raiz / "escritorio/modelo.html")
            with contextlib.redirect_stdout(io.StringIO()):
                self.assertEqual(main(["--raiz", d, "quadro", "adicionar", "--titulo", "Lacuna de teste", "--area", "regras-precisao"]), 0)
                self.assertEqual(main(["--raiz", d, "escritorio"]), 0)
            html = (raiz / "escritorio/index.html").read_text(encoding="utf-8")
            self.assertNotIn(escritorio.MARCADOR, html)
            self.assertIn("regras-precisao", html)
            self.assertFalse((raiz / "estado/estado.json").exists())

    def test_reivindicar_liberar_e_vetar(self):
        with tempfile.TemporaryDirectory() as d:
            raiz = self.preparar(d)
            agora = datetime.now(timezone.utc).isoformat()
            a = raiz / "a.json"; b = raiz / "b.json"
            a.write_text(json.dumps({"id": "R-1", "agente": "trab-1", "area": "regras-precisao", "lacuna": "x",
                                     "caminhos": ["audit-rules/packs/java-cert-sonar/rules/"], "criada_em": agora}), encoding="utf-8")
            b.write_text(json.dumps({"id": "R-2", "agente": "trab-2", "area": "regras-precisao", "lacuna": "y",
                                     "caminhos": ["audit-rules/packs/java-cert-sonar/rules/sqli.yml"], "criada_em": agora}), encoding="utf-8")
            self.assertEqual(main(["--raiz", d, "reivindicar", str(a)]), 0)
            self.assertEqual(main(["--raiz", d, "reivindicar", str(b)]), 1)
            self.assertEqual(main(["--raiz", d, "liberar", "R-1"]), 0)
            self.assertEqual(main(["--raiz", d, "reivindicar", str(b)]), 0)

    def test_portoes_pela_cli(self):
        with tempfile.TemporaryDirectory() as d:
            raiz = self.preparar(d)
            arq = raiz / "pr.json"
            dados = {"lacuna": "L-007", "agente": "trab-1", "area": "regras-precisao", "testes_ok": True,
                     "arquivos_alterados": ["audit-rules/packs/java-cert-sonar/rules/a.yml"], "recall_validacao_antes": 60,
                     "recall_validacao_depois": 60, "falso_positivo_antes": 10, "falso_positivo_depois": 10,
                     "regras_sem_teste": [], "duplicacao_pct": 0.5}
            arq.write_text(json.dumps(dados), encoding="utf-8")
            self.assertEqual(main(["--raiz", d, "portoes", str(arq)]), 0)
            dados["testes_ok"] = False
            arq.write_text(json.dumps(dados), encoding="utf-8")
            self.assertEqual(main(["--raiz", d, "portoes", str(arq)]), 1)


class TestProibidos(unittest.TestCase):
    def test_reivindicacao_no_conjunto_de_validacao_e_vetada(self):
        vetos = reivindicacoes.avaliar(reiv(caminhos=["audit-rules/calibracao/gabaritos/x.json"]), [], mapa(), [], AGORA, 8)
        self.assertEqual(codigos(vetos), ["caminho-proibido"])

    def test_pr_que_toca_validacao_e_vetado(self):
        self.assertEqual(codigos(portoes.avaliar(pr(arquivos_alterados=["audit-rules/calibracao/esperado.json"]), mapa(), LIMITES)),
                         ["caminho-proibido"])


REGRAS_YML = """rules:
  - id: sql-taint
    mode: taint
    pattern-sources:
      - pattern: request.getParameter(...)
    pattern-sinks:
      - pattern: $EM.createQuery($Q, ...)
    languages: [java, kotlin]
    metadata:
      cwe: "CWE-89: SQL Injection"

  - id: xss-inner
    pattern: $EL.innerHTML = $X
    languages: [typescript]
    metadata:
      cwe: 'CWE-79: XSS'

  - id: estilo-sem-cwe
    pattern: console.log(...)
    languages: [javascript]
"""


class TestExtrairRegras(unittest.TestCase):
    def test_ponto_canonico(self):
        casos = {"$W.loadUrl($X, ...)": "loadurl", "EntityManager.createQuery": "createquery",
                 "$EL.innerHTML = $X": "innerhtml", "  innerhtml ": "innerhtml", "new File($P)": "file"}
        for texto, esperado in casos.items():
            with self.subTest(texto):
                self.assertEqual(extrair_regras.ponto_canonico(texto), esperado)

    def test_extrai_sink_de_taint_cwe_e_cada_linguagem(self):
        regras = extrair_regras.extrair_de_texto(REGRAS_YML)
        assinaturas = [(r["id"], r["cwe"], r["linguagem"], r["ponto_de_risco"]) for r in regras]
        self.assertEqual(assinaturas, [("sql-taint", "CWE-89", "java", "createquery"),
                                       ("sql-taint", "CWE-89", "kotlin", "createquery"),
                                       ("xss-inner", "CWE-79", "typescript", "innerhtml")])

    def test_regra_extraida_barra_reivindicacao_equivalente(self):
        existentes = [AssinaturaDeRegra.de_dict(r) for r in extrair_regras.extrair_de_texto(REGRAS_YML)]
        nova = reiv(regras=[{"cwe": "CWE-89", "linguagem": "Java", "ponto_de_risco": "EntityManager.createQuery"}])
        vetos = reivindicacoes.avaliar(nova, [], mapa(), existentes, AGORA, 8)
        self.assertEqual(codigos(vetos), ["regra-duplicada"])

    def test_cli_gera_arquivo_a_partir_do_sentinel(self):
        with tempfile.TemporaryDirectory() as d, tempfile.TemporaryDirectory() as s:
            pasta = Path(s) / "audit-rules/packs/core-security/rules"
            pasta.mkdir(parents=True)
            (pasta / "sentinel-injection.yml").write_text(REGRAS_YML, encoding="utf-8")
            (Path(d) / "config").mkdir()
            self.assertEqual(main(["--raiz", d, "extrair-regras", s]), 0)
            gerado = json.loads((Path(d) / "config/regras_existentes.json").read_text(encoding="utf-8"))
            self.assertEqual(len(gerado["regras"]), 3)
            self.assertEqual(gerado["regras"][0]["origem"], "audit-rules/packs/core-security/rules/sentinel-injection.yml")


class TestAreasNovas(unittest.TestCase):
    def setUp(self):
        self.mapa = MapaDeAreas.carregar(RAIZ / "config/areas.json")

    def test_cada_pasta_tem_um_dono(self):
        casos = {
            "audit-api/src/main/java/com/sentinel/audit/service/AuditService.java": ["backend-qualidade"],
            "audit-api/src/test/java/com/sentinel/audit/insights/XTest.java": ["backend-qualidade"],
            "audit-api/src/main/resources/db/migration/V9__x.sql": ["backend-qualidade"],
            "audit-api/src/main/java/com/sentinel/audit/mcp/Servidor.java": ["integracao-operacao"],
            "audit-cli/src/main/java/Cli.java": ["integracao-operacao"],
            "deploy/helm/values.yaml": ["integracao-operacao"],
            ".github/workflows/ci.yml": ["integracao-operacao"],
            "audit-api/src/main/java/com/sentinel/audit/analyzer/SarifReader.java": ["profundidade"],
            "scripts/medir.sh": [],
            "audit-api/src/test/java/com/sentinel/audit/pack/ArchitecturePackCasesTest.java": ["arquitetura-dashboard"],
            "audit-api/src/test/java/com/sentinel/audit/analyzer/SarifReaderTest.java": ["profundidade"],
            "audit-api/src/test/java/com/sentinel/audit/pack/FindingDeduplicatorTest.java": ["regras-precisao"],
        }
        for caminho, esperado in casos.items():
            self.assertEqual(self.mapa.donos(caminho), esperado, caminho)

    def test_sinais_para_o_ceo(self):
        self.assertTrue(self.mapa.sinais(".github/workflows/ci.yml"))
        self.assertTrue(self.mapa.sinais("audit-api/src/main/java/com/sentinel/audit/security/Oidc.java"))
        self.assertEqual(self.mapa.sinais("audit-cli/pom.xml"), [])


class TestConferirAreas(unittest.TestCase):
    def montar(self, s, arquivos):
        for a in arquivos:
            alvo = Path(s) / a
            alvo.parent.mkdir(parents=True, exist_ok=True)
            alvo.write_text("x", encoding="utf-8")

    def test_mapa_real_sem_conflito_passa(self):
        with tempfile.TemporaryDirectory() as s:
            self.montar(s, ["audit-rules/packs/core-security/rules/a.yml", "audit-api/joern/q.sc", "audit-dashboard/src/App.tsx",
                            "audit-api/src/main/java/com/sentinel/audit/service/S.java", "audit-cli/pom.xml"])
            self.assertEqual(main(["--raiz", str(RAIZ), "conferir-areas", s]), 0)

    def test_area_sem_arquivo_falha(self):
        with tempfile.TemporaryDirectory() as s:
            self.montar(s, ["audit-rules/packs/core-security/rules/a.yml"])
            self.assertEqual(main(["--raiz", str(RAIZ), "conferir-areas", s]), 1)

    def test_arquivo_com_dois_donos_falha(self):
        with tempfile.TemporaryDirectory() as d, tempfile.TemporaryDirectory() as s:
            (Path(d) / "config").mkdir()
            (Path(d) / "config/areas.json").write_text(json.dumps({"areas": {
                "a": {"nome": "A", "globs": ["src/**"]}, "b": {"nome": "B", "globs": ["src/x/**"]}}}), encoding="utf-8")
            self.montar(s, ["src/x/y.java"])
            self.assertEqual(main(["--raiz", d, "conferir-areas", s]), 1)


if __name__ == "__main__":
    unittest.main()


class SalaDoCacadorTest(unittest.TestCase):
    def test_foto_leva_as_lacunas_da_pesquisa_do_cacador(self):
        from enxame.quadro import Quadro
        q = Quadro()
        a = q.adicionar("Defeito X. Fonte: caçador backend-qualidade, 07/12", "backend-qualidade", ["backend-qualidade", "profundidade"], "9", 2)
        b = q.adicionar("Defeito Y. Fonte: caçador profundidade, 07/12", "profundidade", ["backend-qualidade", "profundidade"], "9", 2)
        q.adicionar("Lacuna sem pesquisa", "profundidade", ["profundidade"], "9", 2)
        b.status = "feito"
        r = estado.resumo_cacador(q)
        self.assertEqual(r["lacunas"], [a.id, b.id])
        self.assertEqual(r["abertas"], [a.id])

    def test_modelo_do_escritorio_tem_a_sala_do_cacador(self):
        self.assertIn("SALA DO CAÇADOR", (RAIZ / "escritorio/modelo.html").read_text(encoding="utf-8"))
