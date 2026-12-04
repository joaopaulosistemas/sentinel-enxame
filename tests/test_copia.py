import subprocess
import tempfile
import unittest
from pathlib import Path

from enxame import copia


def git(pasta, *args, check=True):
    return subprocess.run(["git", "-c", "user.name=t", "-c", "user.email=t@t", *args], cwd=pasta,
                          capture_output=True, text=True, check=check)


class TestCopia(unittest.TestCase):
    """A cópia é feita com o git de verdade, clonando um repositório local que faz o papel do Sentinel."""

    def setUp(self):
        self._pasta = tempfile.TemporaryDirectory()
        base = Path(self._pasta.name)
        origem = base / "origem"
        origem.mkdir()
        git(origem, "init", "-q", "-b", "main")
        (origem / "LEIAME.md").write_text("sentinel\n", encoding="utf-8")
        git(origem, "add", "-A"); git(origem, "commit", "-q", "-m", "base")
        self.sentinel = base / "sentinel.git"
        git(base, "clone", "-q", "--bare", str(origem), str(self.sentinel))
        self.raiz = base / "enxame"
        self.raiz.mkdir()

    def tearDown(self):
        self._pasta.cleanup()

    def git_local(self, args, pasta):
        """O executor real, só trocando a URL do GitHub pelo repositório local."""
        args = [str(self.sentinel) if a == "https://github.com/o/sentinel.git" else a for a in args]
        return copia.git_real(["-c", "protocol.file.allow=always", *args] if args[0] == "clone" else args, pasta)

    def refs_do_sentinel(self):
        return git(self.sentinel, "for-each-ref").stdout

    def test_prepara_com_base_e_push_bloqueado_de_verdade(self):
        antes = self.refs_do_sentinel()
        info = copia.preparar(self.raiz, "o/sentinel", "L-001", git=self.git_local)
        pasta = Path(info["copia"])
        self.assertEqual(copia.base_da_copia(pasta), info["base"])
        self.assertEqual(git(pasta, "remote", "get-url", "--push", "origin").stdout.strip(), copia.PUSH_BLOQUEADO)

        (pasta / "nova.yml").write_text("rules: []\n", encoding="utf-8")
        git(pasta, "add", "-A"); git(pasta, "commit", "-q", "-m", "mudança")
        tentativas = [git(pasta, "push", "origin", "HEAD:refs/heads/ataque", check=False),
                      git(pasta, "push", str(self.sentinel), "HEAD:refs/heads/ataque", check=False)]  # URL direta: barra o hook
        for r in tentativas:
            self.assertNotEqual(r.returncode, 0, r.stdout + r.stderr)
        self.assertIn("intocável", tentativas[1].stderr)
        self.assertEqual(self.refs_do_sentinel(), antes)  # o "Sentinel" não mudou

    def test_mudanca_inclui_arquivo_novo_e_alterado(self):
        pasta = Path(copia.preparar(self.raiz, "o/sentinel", "L-001", git=self.git_local)["copia"])
        (pasta / "LEIAME.md").write_text("sentinel 2\n", encoding="utf-8")
        (pasta / "a" / "b").mkdir(parents=True)
        (pasta / "a" / "b" / "nova.yml").write_text("rules: []\n", encoding="utf-8")
        patch, arquivos = copia.mudanca(pasta)
        self.assertEqual(sorted(arquivos), ["LEIAME.md", "a/b/nova.yml"])
        self.assertIn("+sentinel 2", patch)

    def test_nao_sobrescreve_copia_existente_nem_aceita_pasta_estranha(self):
        copia.preparar(self.raiz, "o/sentinel", "L-001", git=self.git_local)
        with self.assertRaises(copia.ErroDeCopia):
            copia.preparar(self.raiz, "o/sentinel", "L-001", git=self.git_local)
        estranha = self.raiz / "outra"
        estranha.mkdir()
        with self.assertRaises(copia.ErroDeCopia):
            copia.base_da_copia(estranha)


if __name__ == "__main__":
    unittest.main()
