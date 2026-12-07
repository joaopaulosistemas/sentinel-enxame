import unittest

from enxame import patch, portoes
from enxame.areas import MapaDeAreas
from pathlib import Path

RAIZ = Path(__file__).resolve().parent.parent
MAPA = MapaDeAreas.carregar(RAIZ / "config/areas.json")
LIMITES = {"queda_max_recall_validacao_pontos": 1.0, "aumento_max_falso_positivo_pontos": 0.0,
           "duplicacao_max_pct": 3.0, "linhas_max_patch_codigo": 400}


def diff(caminho, removidas=(), adicionadas=(), novo=False, apagado=False):
    cab = f"diff --git a/{caminho} b/{caminho}\n"
    if novo:
        cab += "new file mode 100644\n--- /dev/null\n" + f"+++ b/{caminho}\n"
    elif apagado:
        cab += "deleted file mode 100644\n" + f"--- a/{caminho}\n+++ /dev/null\n"
    else:
        cab += f"--- a/{caminho}\n+++ b/{caminho}\n"
    corpo = "@@ -1,3 +1,3 @@\n" + "".join(f"-{l}\n" for l in removidas) + "".join(f"+{l}\n" for l in adicionadas)
    return cab + corpo


class TestAnalisar(unittest.TestCase):
    def test_separa_arquivos_e_linhas(self):
        texto = diff("a/Main.java", ["x"], ["y", "z"]) + diff("a/MainTest.java", [], ["@Test"], novo=True)
        arqs = patch.analisar(texto)
        self.assertEqual([a.caminho for a in arqs], ["a/Main.java", "a/MainTest.java"])
        self.assertEqual((arqs[0].removidas, arqs[0].adicionadas), (["x"], ["y", "z"]))
        self.assertTrue(arqs[1].novo)

    def test_cabecalhos_de_arquivo_nao_viram_linhas(self):
        arqs = patch.analisar(diff("a.py", ["um"], ["dois"]))
        self.assertEqual(arqs[0].removidas, ["um"])  # '--- a/a.py' não conta

    def test_arquivo_apagado(self):
        arqs = patch.analisar(diff("src/test/FooTest.java", ["@Test"], [], apagado=True))
        self.assertTrue(arqs[0].apagado)

    def test_eh_teste(self):
        for c in ("audit-api/src/test/java/FooTest.java", "tests/test_x.py", "scripts/test_testar_pacote.py",
                  "dashboard/src/App.test.tsx", "audit-rules/packs/core/tests/regra.java"):
            self.assertTrue(patch.eh_teste(c), c)
        for c in ("audit-api/src/main/java/Foo.java", "scripts/testar-pacote.py", "audit-rules/packs/core/rules/r.yml"):
            self.assertFalse(patch.eh_teste(c), c)


def resultado(texto, **extra):
    base = dict(lacuna="L-1", agente="a", area="regras-precisao", testes_ok=True,
                arquivos_alterados=["audit-rules/packs/core-security/rules/x.yml"], recall_validacao_antes=None,
                recall_validacao_depois=None, falso_positivo_antes=None, falso_positivo_depois=None,
                regras_sem_teste=[], duplicacao_pct=1.0, patch=texto)
    base.update(extra)
    return portoes.ResultadoDaProposta(**base)


def codigos(vetos):
    return {v.codigo for v in vetos}


class TestVetoDeTesteAlterado(unittest.TestCase):
    def avaliar(self, texto, **extra):
        return codigos(portoes.avaliar(resultado(texto, **extra), MAPA, LIMITES))

    def test_remover_assercao_de_teste_existente_veta(self):
        t = diff("audit-rules/packs/core-security/tests/x.java", ["// ruleid: regra"], ["// nada"])
        self.assertIn("teste-existente-alterado", self.avaliar(t))

    def test_apagar_arquivo_de_teste_veta(self):
        t = diff("audit-rules/packs/core-security/tests/x.java", ["a"], [], apagado=True)
        self.assertIn("teste-existente-alterado", self.avaliar(t))

    def test_desativar_teste_veta_mesmo_em_arquivo_novo(self):
        t = diff("audit-api/src/test/java/FooTest.java", [], ["@Disabled", "@Test"], novo=True)
        self.assertIn("teste-existente-alterado", self.avaliar(t))

    def test_so_acrescentar_teste_nao_veta(self):
        t = diff("audit-rules/packs/core-security/tests/x.java", [], ["// ruleid: nova", "codigo"])
        self.assertNotIn("teste-existente-alterado", self.avaliar(t))

    def test_todoruleid_do_semgrep_nao_conta_como_desativar(self):
        t = diff("audit-rules/packs/core-security/tests/x.java", [], ["// todoruleid: melhoria futura"])
        self.assertNotIn("teste-existente-alterado", self.avaliar(t))

    def test_mudar_codigo_de_producao_nao_veta(self):
        t = diff("audit-rules/packs/core-security/rules/x.yml", ["a: 1"], ["a: 2"])
        self.assertNotIn("teste-existente-alterado", self.avaliar(t))

    def test_excecao_justificada_libera(self):
        t = diff("audit-rules/packs/core-security/tests/x.java", ["// ruleid: regra"], ["// ok: regra"])
        self.assertNotIn("teste-existente-alterado", self.avaliar(t, excecoes={"teste-existente-alterado": "500 vira 400 (L-034)"}))

    def test_excecao_sem_texto_nao_libera(self):
        t = diff("audit-rules/packs/core-security/tests/x.java", ["// ruleid: regra"], [])
        self.assertIn("teste-existente-alterado", self.avaliar(t, excecoes={"teste-existente-alterado": "  "}))

    def test_sem_patch_nao_ha_veto_novo(self):
        self.assertEqual(self.avaliar(None) & {"teste-existente-alterado", "proposta-grande"}, set())


class TestTamanhoDoPatch(unittest.TestCase):
    def avaliar(self, texto, **extra):
        return codigos(portoes.avaliar(resultado(texto, **extra), MAPA, LIMITES))

    def test_patch_de_codigo_grande_veta(self):
        t = diff("audit-rules/packs/core-security/rules/x.yml", [], [f"l{i}" for i in range(401)])
        self.assertIn("proposta-grande", self.avaliar(t))

    def test_teste_nao_conta_para_o_teto(self):
        t = diff("audit-rules/packs/core-security/rules/x.yml", [], ["a"]) + \
            diff("audit-rules/packs/core-security/tests/x.java", [], [f"l{i}" for i in range(900)], novo=True)
        self.assertNotIn("proposta-grande", self.avaliar(t))

    def test_no_limite_exato_passa(self):
        t = diff("audit-rules/packs/core-security/rules/x.yml", [], [f"l{i}" for i in range(400)])
        self.assertNotIn("proposta-grande", self.avaliar(t))

    def test_excecao_para_mudanca_mecanica(self):
        t = diff("audit-rules/packs/core-security/rules/x.yml", [], [f"l{i}" for i in range(500)])
        self.assertNotIn("proposta-grande", self.avaliar(t, excecoes={"proposta-grande": "renomeação mecânica"}))

    def test_sem_limite_configurado_nao_veta(self):
        t = diff("audit-rules/packs/core-security/rules/x.yml", [], [f"l{i}" for i in range(900)])
        limites = {k: v for k, v in LIMITES.items() if k != "linhas_max_patch_codigo"}
        self.assertNotIn("proposta-grande", codigos(portoes.avaliar(resultado(t), MAPA, limites)))


class TestProvaVermelha(unittest.TestCase):
    def test_codigo_sem_prova_vira_pendencia_e_com_prova_nao(self):
        r = resultado(None, arquivos_alterados=["audit-api/src/main/java/Foo.java"])
        self.assertIn("prova_vermelha", portoes.pendencias(r))
        r.prova_vermelha = True
        self.assertNotIn("prova_vermelha", portoes.pendencias(r))

    def test_so_teste_nao_pede_prova(self):
        r = resultado(None, arquivos_alterados=["audit-api/src/test/java/FooTest.java"])
        self.assertNotIn("prova_vermelha", portoes.pendencias(r))


if __name__ == "__main__":
    unittest.main()
