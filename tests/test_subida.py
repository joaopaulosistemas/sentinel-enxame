import json
import subprocess
import tempfile
import unittest
from pathlib import Path

from enxame import subida
from enxame.copia import git_real
from enxame.quadro import Quadro

REPO = "joaopaulosistemas/sentinel"
LIM = {"queda_max_recall_validacao_pontos": 1.0, "aumento_max_falso_positivo_pontos": 0.0, "duplicacao_max_pct": 3.0}
VERDE = {"status": "completed", "conclusao": "success"}


class TestEscritaDaSubida(unittest.TestCase):
    def setUp(self):
        self.chamadas = []
        self.gh = subida.escrita_da_subida(lambda a: self.chamadas.append(a) or "{}", REPO)

    def test_deixa_ler_abrir_pr_rascunho_e_comentar(self):
        self.gh(["api", f"repos/{REPO}/pulls?state=open"])
        self.gh(["run", "list", "-R", REPO])
        self.gh(["api", "-X", "POST", f"repos/{REPO}/pulls", "-f", "title=t", "-f", "head=enxame/L-004",
                 "-f", "base=main", "-F", "draft=true", "-f", "body=b"])
        self.gh(["api", "-X", "POST", f"repos/{REPO}/issues/7/comments", "-f", "body=ok"])
        self.assertEqual(len(self.chamadas), 4)

    def test_recusa_merge_e_tudo_que_altera(self):
        proibidas = [
            ["api", "-X", "PUT", f"repos/{REPO}/pulls/7/merge"],
            ["api", "-X", "POST", f"repos/{REPO}/merges", "-f", "base=main"],
            ["api", "-X", "PATCH", f"repos/{REPO}/pulls/7", "-f", "state=closed"],
            ["api", "-X", "DELETE", f"repos/{REPO}/git/refs/heads/main"],
            ["api", "-X", "POST", f"repos/{REPO}/git/refs", "-f", "ref=refs/heads/main"],
            ["api", "-X", "POST", f"repos/{REPO}/pulls", "-f", "head=feature/x", "-f", "base=main", "-F", "draft=true"],
            ["api", "-X", "POST", f"repos/{REPO}/pulls", "-f", "head=enxame/L-1", "-f", "base=main", "-F", "draft=false"],
            ["api", "-X", "POST", f"repos/{REPO}/pulls/7/reviews", "-f", "event=APPROVE"],
            ["api", "-X", "POST", "repos/outro/repo/issues/1/comments", "-f", "body=x"],
            ["api", "--method=POST", f"repos/{REPO}/pulls/7/merge"],
            ["api", f"repos/{REPO}/pulls", "--input", "x.json"],
            ["pr", "merge", "7"],
            ["run", "rerun", "1"],
        ]
        for args in proibidas:
            with self.subTest(args=args), self.assertRaises(subida.ErroDeSubida):
                self.gh(args)
        self.assertEqual(self.chamadas, [])

    def test_branch_so_de_lacuna(self):
        self.assertEqual(subida.branch_de("L-004"), "enxame/L-004")
        with self.assertRaises(subida.ErroDeSubida):
            subida.branch_de("main")


class TestVeredito(unittest.TestCase):
    ANTES = {"recall_validacao": 85.7, "falso_positivo": 41.4, "regras_sem_teste": [], "duplicacao_pct": None}

    def test_aguardando_e_ci_vermelha(self):
        self.assertEqual(subida.veredito(self.ANTES, {}, None, LIM)["veredito"], "aguardando")
        self.assertEqual(subida.veredito(self.ANTES, {}, {"status": "in_progress"}, LIM)["veredito"], "aguardando")
        r = subida.veredito(self.ANTES, {}, {"status": "completed", "conclusao": "failure"}, LIM)
        self.assertEqual(r["veredito"], "nao-vale")

    def test_vale_quando_falso_positivo_cai(self):
        r = subida.veredito(self.ANTES, {"recall_validacao": 89.0, "falso_positivo": 25.5, "regras_sem_teste": []}, VERDE, LIM)
        self.assertEqual(r["veredito"], "vale")
        self.assertIn("falso positivo caiu 41.4 → 25.5", r["ganhos"])

    def test_nao_vale_quando_piora(self):
        r = subida.veredito(self.ANTES, {"recall_validacao": 80.0, "falso_positivo": 20.0, "regras_sem_teste": []}, VERDE, LIM)
        self.assertEqual(r["veredito"], "nao-vale")
        self.assertIn("recall caiu", r["motivos"][0])
        r = subida.veredito(self.ANTES, {"recall_validacao": 85.7, "falso_positivo": 41.4, "regras_sem_teste": ["x"]}, VERDE, LIM)
        self.assertEqual(r["veredito"], "nao-vale")

    def test_neutro_sem_ganho_e_sem_numero_nao_pesa(self):
        r = subida.veredito(self.ANTES, {"recall_validacao": 85.9, "falso_positivo": 41.4, "regras_sem_teste": []}, VERDE, LIM)
        self.assertEqual(r["veredito"], "neutro")
        self.assertIn("duplicacao_pct", subida.comentario("L-1", r, "a" * 40, "main") + str(r.get("sem_numero")))


def git(pasta, *args):
    return subprocess.run(["git", "-c", "user.name=t", "-c", "user.email=t@t", *args], cwd=pasta,
                          capture_output=True, text=True, check=True).stdout


class TestMontarBranch(unittest.TestCase):
    def setUp(self):
        self._d = tempfile.TemporaryDirectory()
        base = Path(self._d.name)
        self.origem = base / "origem"
        self.origem.mkdir()
        git(self.origem, "init", "-q", "-b", "main")
        (self.origem / "A.txt").write_text("a\n")
        git(self.origem, "add", "-A"); git(self.origem, "commit", "-q", "-m", "base")
        self.raiz = base / "enxame"
        (self.raiz / "estado").mkdir(parents=True)
        q = Quadro()
        q.adicionar("Primeira", "x", ["x"], quando="t"); q.adicionar("Segunda", "x", ["x"], quando="t")
        q.lacuna("L-002").depende_de = ["L-001"]
        for l in q.lacunas:
            l.status = "feito"
        self.q = q
        self._patch("L-001", "A.txt", "a\n", "a\nb\n")
        self._patch("L-002", "B.txt", None, "novo\n")
        # o clone "https://github.com/<repo>.git" aponta para a origem local
        self.git = lambda args, pasta: git_real([str(self.origem) if a.startswith("https://github.com/") else a for a in args], pasta)

    def _patch(self, lacuna, nome, antes, depois):
        tmp = Path(self._d.name) / f"p-{lacuna}"
        subprocess.run(["git", "clone", "-q", str(self.origem), str(tmp)], check=True)
        (tmp / nome).write_text(depois)
        git(tmp, "add", "-A")
        pasta = self.raiz / "propostas" / lacuna
        pasta.mkdir(parents=True)
        (pasta / "mudanca.patch").write_text(git(tmp, "diff", "--cached"))

    def tearDown(self):
        self._d.cleanup()

    def test_aplica_a_cadeia_com_um_commit_por_proposta(self):
        info = subida.montar_branch(self.raiz, self.q, "L-002", REPO, ["Co-Authored-By: x"], self.git)
        self.assertEqual((info["branch"], info["aplicadas"], info["ja_na_main"]), ("enxame/L-002", ["L-001", "L-002"], []))
        log = git(Path(info["pasta"]), "log", "--format=%s", "-3")
        self.assertIn("enxame: L-002 Segunda", log)
        self.assertIn("enxame: L-001 Primeira", log)

    def test_pula_o_que_a_main_ja_tem(self):
        (self.origem / "A.txt").write_text("a\nb\n")
        git(self.origem, "commit", "-q", "-am", "L-001 já integrada")
        info = subida.montar_branch(self.raiz, self.q, "L-002", REPO, [], self.git)
        self.assertEqual((info["aplicadas"], info["ja_na_main"]), (["L-002"], ["L-001"]))

    def test_so_sobe_aprovada(self):
        self.q.lacuna("L-001").status = "aguardando-aprovacao"
        with self.assertRaises(subida.ErroDeSubida):
            subida.montar_branch(self.raiz, self.q, "L-002", REPO, [], self.git)

    def test_empurrar_so_branch_do_enxame(self):
        with self.assertRaises(subida.ErroDeSubida):
            subida.empurrar({"branch": "main", "pasta": "."}, lambda a, p: "")
        chamadas = []
        subida.empurrar({"branch": "enxame/L-002", "pasta": "."}, lambda a, p: chamadas.append(a) or "")
        self.assertEqual(chamadas[0][-1], "HEAD:refs/heads/enxame/L-002"); self.assertNotIn("main", " ".join(chamadas[0]))

    def test_resubir_substitui_o_branch_que_ja_subiu(self):
        # a 2ª subida do mesmo branch era recusada com "stale info": o clone de um branch só não tinha a trava
        primeira = subida.montar_branch(self.raiz, self.q, "L-002", REPO, [], self.git)
        self.assertEqual(primeira["ponta_remota"], "")
        subida.empurrar(primeira, self.git)
        self._patch_novo("L-002", "B.txt", "versao 2\n")
        segunda = subida.montar_branch(self.raiz, self.q, "L-002", REPO, [], self.git)
        self.assertEqual(segunda["ponta_remota"], primeira["head"])
        subida.empurrar(segunda, self.git)
        self.assertEqual(git(self.origem, "rev-parse", "refs/heads/enxame/L-002").strip(), segunda["head"])

    def test_resubir_nao_atropela_mudanca_alheia_no_branch(self):
        primeira = subida.montar_branch(self.raiz, self.q, "L-002", REPO, [], self.git)
        subida.empurrar(primeira, self.git)
        segunda = subida.montar_branch(self.raiz, self.q, "L-002", REPO, [], self.git)
        git(self.origem, "checkout", "-q", "enxame/L-002")  # alguém mexeu no branch depois da busca
        (self.origem / "C.txt").write_text("alheio\n")
        git(self.origem, "add", "-A"); git(self.origem, "commit", "-q", "-m", "alheio")
        alheio = git(self.origem, "rev-parse", "HEAD").strip()
        git(self.origem, "checkout", "-q", "main")
        with self.assertRaises(Exception):
            subida.empurrar(segunda, self.git)
        self.assertEqual(git(self.origem, "rev-parse", "refs/heads/enxame/L-002").strip(), alheio)

    def _patch_novo(self, lacuna, nome, depois):
        import shutil
        shutil.rmtree(self.raiz / "propostas" / lacuna)
        shutil.rmtree(Path(self._d.name) / f"p-{lacuna}")
        self._patch(lacuna, nome, None, depois)


class TestSubirSeco(unittest.TestCase):
    def test_seco_nao_escreve(self):
        from tests.test_rodada import cli, projeto_temporario
        with tempfile.TemporaryDirectory() as d:
            raiz = projeto_temporario(Path(d))
            q = Quadro.carregar(raiz / "estado/quadro.json"); q.lacuna("L-001").status = "feito"; q.salvar(raiz / "estado/quadro.json")
            codigo, saida = cli(raiz, "subir", "L-001")
            self.assertEqual(codigo, 0)
            self.assertIn("Seco", saida)
            self.assertEqual(cli(raiz, "subir", "L-002")[0], 2)
            self.assertFalse((raiz / "subida").exists())


class TestReabrir(unittest.TestCase):
    def test_so_reabre_com_veredito_nao_vale(self):
        from tests.test_rodada import cli, projeto_temporario
        with tempfile.TemporaryDirectory() as d:
            raiz = projeto_temporario(Path(d))
            q = Quadro.carregar(raiz / "estado/quadro.json")
            l = q.lacuna("L-001"); l.status = "feito"; l.versao = "v1"; l.agente = "trabalhador-regras-precisao"
            q.salvar(raiz / "estado/quadro.json")
            (raiz / "propostas/L-001").mkdir(parents=True)
            self.assertEqual(cli(raiz, "reabrir", "L-001", "--motivo", "x")[0], 2)  # nunca subiu
            reg = {"lacuna": "L-001", "pr": {"numero": 9, "url": "u"}, "veredito": "neutro"}
            subida.gravar(raiz, reg)
            self.assertEqual(cli(raiz, "reabrir", "L-001", "--motivo", "x")[0], 2)  # CI não reprovou
            reg["veredito"] = "nao-vale"; subida.gravar(raiz, reg)
            codigo, saida = cli(raiz, "reabrir", "L-001", "--motivo", "beans ambíguos")
            self.assertEqual(codigo, 0, saida)
            l = Quadro.carregar(raiz / "estado/quadro.json").lacuna("L-001")
            self.assertEqual((l.status, l.versao_vetada), ("devolvida", "v1"))


class TestFalhaDeInfraestrutura(unittest.TestCase):
    LOG_429 = "[ERROR] Could not transfer artifact x from/to central: status code: 429, reason phrase: Too Many Requests (429)"

    def test_log_de_limite_de_download_e_infra(self):
        self.assertIsNotNone(subida.classificar_log(self.LOG_429))

    def test_erro_de_compilacao_nao_e_infra_mesmo_com_429_no_mesmo_log(self):
        self.assertIsNone(subida.classificar_log(self.LOG_429 + "\n[ERROR] COMPILATION ERROR : cannot find symbol"))
        self.assertIsNone(subida.classificar_log("Tests run: 3, Failures: 1 <<< FAILURE!"))

    def test_veredito_infra_nao_condena_o_codigo(self):
        r = subida.veredito({}, {}, {"status": "completed", "conclusao": "failure", "infra": "429 + Too Many Requests"}, LIM)
        self.assertEqual(r["veredito"], "infra")
        self.assertIn("rode os jobs de novo", r["motivos"][0])
        self.assertIn("Falha de infraestrutura", subida.comentario("L-016", r, "abc123", "x"))

    def _gh(self, jobs, logs):
        def gh(args):
            if args[0] == "run":
                return json.dumps([{"databaseId": 7, "status": "completed", "conclusion": "failure"}])
            if args[1].endswith("/jobs?per_page=100"):
                return json.dumps(jobs)
            return logs[int(args[1].rsplit("/jobs/", 1)[1].split("/")[0])]
        return gh

    def test_so_e_infra_quando_todos_os_jobs_que_falharam_foram_por_isso(self):
        ci = subida.ci_do_commit(self._gh([1, 2], {1: self.LOG_429, 2: self.LOG_429}), REPO, "sha")
        self.assertTrue(ci["infra"])
        ci = subida.ci_do_commit(self._gh([1, 2], {1: self.LOG_429, 2: "COMPILATION ERROR"}), REPO, "sha")
        self.assertIsNone(ci["infra"])
        ci = subida.ci_do_commit(self._gh([], {}), REPO, "sha")
        self.assertIsNone(ci["infra"])
