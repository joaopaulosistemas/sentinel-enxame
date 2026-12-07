import subprocess
import tempfile
import unittest
from pathlib import Path

from enxame import aplicacao, copia
from enxame.quadro import Quadro

AREAS = {"profundidade", "regras-precisao"}
BASE = "".join(f"{i}\n" for i in range(1, 13))


def com(linha: int, valor: str, base: str = BASE) -> str:
    linhas = base.splitlines(True)
    linhas[linha - 1] = valor + "\n"
    return "".join(linhas)


def git(pasta, *args):
    return subprocess.run(["git", "-c", "user.name=t", "-c", "user.email=t@t", *args], cwd=pasta,
                          capture_output=True, text=True, check=True).stdout


def mudar(pasta: Path, texto: str) -> str:
    (pasta / "a.txt").write_text(texto, encoding="utf-8")
    git(pasta, "add", "-A")
    patch = git(pasta, "diff", "--cached")
    git(pasta, "reset", "-q", "--hard")
    return patch


class Base(unittest.TestCase):
    def setUp(self):
        self._t = tempfile.TemporaryDirectory()
        self.raiz = Path(self._t.name)
        self.origem = self.raiz / "origem"
        self.origem.mkdir()
        git(self.origem, "init", "-q", "-b", "main")
        (self.origem / "a.txt").write_text(BASE, encoding="utf-8")
        git(self.origem, "add", "-A"); git(self.origem, "commit", "-q", "-m", "base")
        self.copia = self.raiz / "trabalho" / "L-001"
        self.copia.parent.mkdir()
        subprocess.run(["git", "clone", "-q", f"file://{self.origem}", str(self.copia)], check=True)
        self.p = self.raiz / "patches"
        self.p.mkdir()

    def tearDown(self):
        self._t.cleanup()

    def patch(self, nome, texto):
        arq = self.p / nome
        arq.write_text(mudar(self.copia, texto), encoding="utf-8")
        return arq

    def incremental(self, nome, dep: Path, texto):
        """Patch que parte do resultado do `dep` (como uma proposta que depende de outra)."""
        git(self.copia, "apply", str(dep))
        git(self.copia, "add", "-A")
        (self.copia / "a.txt").write_text(texto, encoding="utf-8")
        arq = self.p / nome
        arq.write_text(git(self.copia, "diff"), encoding="utf-8")
        git(self.copia, "reset", "-q", "--hard")
        return arq


class TestConferir(Base):
    def test_aplica_na_main_atual(self):
        ok, msg = aplicacao.conferir(self.copia, [], self.patch("m.patch", com(3, "TRES")))
        self.assertTrue(ok, msg)

    def test_main_que_andou_e_o_patch_nao_aplica(self):
        patch = self.patch("m.patch", com(3, "TRES"))
        (self.origem / "a.txt").write_text(com(3, "OUTRO"), encoding="utf-8")
        git(self.origem, "commit", "-qam", "outro")
        ok, msg = aplicacao.conferir(self.copia, [], patch)
        self.assertFalse(ok)
        self.assertIn("não aplica", msg)

    def test_patch_incremental_so_aplica_com_a_dependencia_antes(self):
        dep = self.patch("dep.patch", com(3, "TRES"))
        seg = self.incremental("seg.patch", dep, com(3, "TRES-2", com(3, "TRES")))
        self.assertFalse(aplicacao.conferir(self.copia, [], seg)[0])
        ok, msg = aplicacao.conferir(self.copia, [dep], seg)
        self.assertTrue(ok, msg)

    def test_dependencia_que_ja_esta_na_main_e_pulada(self):
        dep = self.patch("dep.patch", com(3, "TRES"))
        seg = self.incremental("seg.patch", dep, com(3, "TRES-2", com(3, "TRES")))
        (self.origem / "a.txt").write_text(com(3, "TRES"), encoding="utf-8")
        git(self.origem, "commit", "-qam", "dep entrou")
        ok, msg = aplicacao.conferir(self.copia, [dep], seg)
        self.assertTrue(ok, msg)

    def test_dependencia_que_nao_aplica_e_apontada(self):
        dep = self.patch("dep.patch", com(3, "TRES"))
        (self.origem / "a.txt").write_text(com(3, "OUTRO"), encoding="utf-8")
        git(self.origem, "commit", "-qam", "outro")
        ok, msg = aplicacao.conferir(self.copia, [dep], self.patch("m.patch", com(9, "NOVE")))
        self.assertFalse(ok)
        self.assertIn("dependência", msg)

    def test_proposta_ja_na_main_conta_como_aplicada(self):
        patch = self.patch("m.patch", com(3, "TRES"))
        (self.origem / "a.txt").write_text(com(3, "TRES"), encoding="utf-8")
        git(self.origem, "commit", "-qam", "entrou")
        ok, msg = aplicacao.conferir(self.copia, [], patch)
        self.assertTrue(ok)
        self.assertIn("já está", msg)

    def test_sem_rede_nao_veta_e_diz_que_nao_conferiu(self):
        git(self.copia, "remote", "set-url", "origin", "file:///nao/existe")
        ok, msg = aplicacao.conferir(self.copia, [], self.patch("m.patch", com(3, "TRES")))
        self.assertIsNone(ok)
        self.assertIn("não consegui", msg)

    def test_nao_deixa_worktree_para_tras(self):
        aplicacao.conferir(self.copia, [], self.patch("m.patch", com(3, "TRES")))
        self.assertEqual(git(self.copia, "worktree", "list").strip().count("\n"), 0)

    def test_nao_mexe_na_copia_do_trabalhador(self):
        aplicacao.conferir(self.copia, [], self.patch("m.patch", com(3, "TRES")))
        self.assertEqual(git(self.copia, "status", "--porcelain").strip(), "")


class TestCadeia(unittest.TestCase):
    def test_dependencias_vem_antes_e_sem_repetir(self):
        q = Quadro()
        for t in "abc":
            q.adicionar(t, "profundidade", AREAS, quando="2026-12-06T10:00:00+00:00")
        q.lacuna("L-003").depende_de = ["L-002", "L-001"]
        q.lacuna("L-002").depende_de = ["L-001"]
        self.assertEqual(aplicacao.cadeia(q, "L-003"), ["L-001", "L-002"])

    def test_sem_dependencia_cadeia_vazia(self):
        q = Quadro(); q.adicionar("a", "profundidade", AREAS)
        self.assertEqual(aplicacao.cadeia(q, "L-001"), [])


if __name__ == "__main__":
    unittest.main()


class TestJuntoComOStage(Base):
    """Cada proposta passa sozinha e a combinação falha: só a conferência junto com o stage pega."""

    def test_conflito_com_proposta_do_stage_veta_a_nova(self):
        no_stage = self.patch("stage.patch", com(3, "A"))
        nova = self.patch("nova.patch", com(3, "B"))
        self.assertTrue(aplicacao.conferir(self.copia, [], nova)[0])  # sozinha, aplica
        ok, msg = aplicacao.conferir(self.copia, [], nova, junto=[no_stage])
        self.assertFalse(ok)
        self.assertIn("não junto com as propostas que já esperam o João", msg)

    def test_linhas_diferentes_aplicam_juntas(self):
        no_stage = self.patch("stage.patch", com(3, "A"))
        nova = self.patch("nova.patch", com(9, "B"))
        ok, msg = aplicacao.conferir(self.copia, [], nova, junto=[no_stage])
        self.assertTrue(ok, msg)
        self.assertIn("junto com", msg)

    def test_proposta_do_stage_velha_nao_condena_a_nova(self):
        velha = self.patch("velha.patch", com(3, "A"))
        (self.origem / "a.txt").write_text(com(3, "OUTRO"), encoding="utf-8")
        git(self.origem, "commit", "-qam", "main andou")
        nova = self.patch("nova.patch", com(9, "B"))
        ok, msg = aplicacao.conferir(self.copia, [], nova, junto=[velha])
        self.assertTrue(ok, msg)
