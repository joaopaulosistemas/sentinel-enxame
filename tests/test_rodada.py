import io
import json
import shutil
import subprocess
import tempfile
import unittest
from contextlib import redirect_stdout
from datetime import datetime, timedelta, timezone
from pathlib import Path

from enxame import proposta
from enxame.__main__ import main
from enxame.quadro import Quadro
from enxame.rodada import Rodada

RAIZ = Path(__file__).resolve().parent.parent
T0 = datetime(2026, 12, 4, 12, 0, tzinfo=timezone.utc)
BOM = {"recall_validacao": 60.0, "falso_positivo": 5.0, "regras_sem_teste": [], "duplicacao_pct": 1.0}
ARQ_REGRAS = "audit-rules/packs/java-cert-sonar/rules/nova.yml"
ARQ_PROF = "audit-api/joern/consulta.sc"


def projeto_temporario(pasta: Path, ativos: int = 2, por_area: int = 1) -> Path:
    for sub in ("config", "escritorio"):
        shutil.copytree(RAIZ / sub, pasta / sub)
    config = json.loads((pasta / "config/enxame.json").read_text(encoding="utf-8"))
    config.update(trabalhadores_ativos=ativos, trabalhadores_por_area=por_area)
    (pasta / "config/enxame.json").write_text(json.dumps(config), encoding="utf-8")
    (pasta / "estado").mkdir()
    q = Quadro()
    areas = json.loads((RAIZ / "config/areas.json").read_text(encoding="utf-8"))["areas"].keys()
    q.adicionar("Precisão de SQLi em JPA", "regras-precisao", areas, prioridade=1, quando=T0.isoformat())
    q.adicionar("Taint entre classes", "profundidade", areas, prioridade=2, quando=T0.isoformat())
    q.adicionar("Camadas hexagonais", "arquitetura-dashboard", areas, prioridade=3, quando=T0.isoformat())
    q.salvar(pasta / "estado/quadro.json")
    return pasta


def git(pasta: Path, *args) -> str:
    return subprocess.run(["git", "-c", "user.name=t", "-c", "user.email=t@t", *args], cwd=pasta,
                          capture_output=True, text=True, check=True).stdout


def copia_local(raiz: Path, lacuna: str) -> Path:
    """Faz o papel de `enxame preparar` sem rede: um repositório com um commit de base gravado em .git/enxame-base."""
    pasta = raiz / "trabalho" / lacuna
    pasta.mkdir(parents=True)
    git(pasta, "init", "-q")
    (pasta / "LEIAME.md").write_text("sentinel\n", encoding="utf-8")
    git(pasta, "add", "-A"); git(pasta, "commit", "-q", "-m", "base")
    (pasta / ".git/enxame-base").write_text(git(pasta, "rev-parse", "HEAD"))
    return pasta


def escrever(pasta: Path, caminho: str, texto: str) -> None:
    alvo = pasta / caminho
    alvo.parent.mkdir(parents=True, exist_ok=True)
    alvo.write_text(texto, encoding="utf-8")


def cli(raiz, *args):
    with redirect_stdout(io.StringIO()) as saida:
        codigo = main(["--raiz", str(raiz), *args])
    return codigo, saida.getvalue()


def reivindicar(raiz, id, lacuna, area, caminho):
    arquivo = raiz / f"{id}.json"
    arquivo.write_text(json.dumps({"id": id, "agente": f"trabalhador-{area}", "area": area, "lacuna": "x",
                                   "lacuna_id": lacuna, "caminhos": [caminho], "criada_em": T0.isoformat()}))
    return cli(raiz, "reivindicar", str(arquivo))


def propor(raiz, lacuna, *testes, depois=BOM):
    m = raiz / f"metricas-{lacuna}.json"
    m.write_text(json.dumps(depois))
    a = raiz / "antes.json"
    a.write_text(json.dumps(BOM))
    args = ["propor", lacuna, "--metricas-antes", str(a), "--metricas-depois", str(m)]
    for t in testes or ("true",):
        args += ["--teste", t]
    return cli(raiz, *args)


class TestRodada(unittest.TestCase):
    def setUp(self):
        self._pasta = tempfile.TemporaryDirectory()
        self.raiz = projeto_temporario(Path(self._pasta.name))

    def tearDown(self):
        self._pasta.cleanup()

    def rodar(self, horas=0, executar=True):
        return Rodada(self.raiz, executar, T0 + timedelta(hours=horas)).rodar()

    def quadro(self):
        return Quadro.carregar(self.raiz / "estado/quadro.json")

    def test_rodada_nao_conhece_o_github(self):
        self.assertFalse(hasattr(Rodada(self.raiz), "gh"))

    def test_seca_nao_escreve_nada(self):
        rel = self.rodar(executar=False)
        self.assertEqual(len(rel["despachar"]), 2)
        self.assertIsNone(self.quadro().onda_atual())
        self.assertFalse((self.raiz / "estado/estado.json").exists())

    def test_ciclo_ate_a_aprovacao_do_joao(self):
        rel = self.rodar()
        self.assertEqual(rel["onda"], 1)
        self.assertEqual([d["lacuna"] for d in rel["despachar"]], ["L-001", "L-002"])
        self.assertEqual(rel["despachar"][0]["proposta"], "propostas/L-001")
        self.assertTrue((self.raiz / "escritorio/index.html").exists())

        self.assertEqual(reivindicar(self.raiz, "R-1", "L-001", "regras-precisao", ARQ_REGRAS)[0], 0)
        escrever(copia_local(self.raiz, "L-001"), ARQ_REGRAS, "rules: []\n")
        codigo, saida = propor(self.raiz, "L-001", depois={"regras_sem_teste": []})
        self.assertEqual(codigo, 0, saida)
        dados = proposta.carregar(self.raiz, "L-001")
        self.assertEqual(dados["arquivos"], [ARQ_REGRAS])
        self.assertIn("+rules: []", (self.raiz / "propostas/L-001/mudanca.patch").read_text())

        rel = self.rodar(1)
        self.assertEqual(rel["stage"], ["L-001"])
        self.assertEqual([d["lacuna"] for d in rel["despachar"]], ["L-003"])  # a área livre recebe trabalho novo
        pilha = (self.raiz / "stage/PILHA.md").read_text()
        self.assertIn("1. L-001 · Precisão de SQLi em JPA", pilha)
        self.assertIn("Testes que passaram: 1/1", pilha)
        foto = json.loads((self.raiz / "estado/estado.json").read_text())
        self.assertEqual((foto["metricas"]["no_stage"], foto["stage"][0]["lacuna"]), (1, "L-001"))
        reivs = json.loads((self.raiz / "estado/reivindicacoes.json").read_text())["ativas"]
        self.assertFalse(any(r["lacuna_id"] == "L-001" for r in reivs))  # no stage, os caminhos ficam livres
        l = self.quadro().lacuna("L-001")
        self.assertEqual((l.status, l.versao), ("aguardando-aprovacao", dados["versao"]))
        parecer = (self.raiz / "propostas/L-001/parecer.md").read_text()
        self.assertIn("Pronta para o João", parecer)
        self.assertIn("recall_validacao_depois", parecer)  # sem número: o João vê
        self.assertEqual(self.rodar(2)["eventos"], [])  # nada a fazer até o João decidir

        codigo, saida = cli(self.raiz, "stage")
        self.assertIn("1. L-001", saida)
        self.assertEqual(cli(self.raiz, "aprovar", "L-002")[0], 2)  # não está esperando aprovação
        self.assertEqual(cli(self.raiz, "aprovar", "L-001")[0], 0)
        self.assertEqual(self.quadro().lacuna("L-001").status, "feito")
        foto = json.loads((self.raiz / "estado/estado.json").read_text())
        self.assertEqual(foto["metricas"]["aprovadas"], 1)
        self.assertIn("CEO aprovou", foto["eventos"][-1]["mensagem"])
        self.assertEqual(foto["stage"], [])
        self.assertIn("Pilha vazia", (self.raiz / "stage/PILHA.md").read_text())

    def test_proposta_fora_da_area_e_devolvida_e_so_versao_nova_volta(self):
        self.rodar()
        reivindicar(self.raiz, "R-2", "L-002", "profundidade", ARQ_PROF)
        pasta = copia_local(self.raiz, "L-002")
        escrever(pasta, ARQ_PROF, "x\n")
        escrever(pasta, "audit-dashboard/src/App.tsx", "y\n")
        propor(self.raiz, "L-002")
        rel = self.rodar(1)
        self.assertEqual([e["tipo"] for e in rel["eventos"]], ["vetado"])
        self.assertIn("fora-da-area", rel["eventos"][0]["evidencia"])
        self.assertEqual(self.quadro().lacuna("L-002").status, "devolvida")
        self.assertIn("Devolvida", (self.raiz / "propostas/L-002/parecer.md").read_text())

        self.assertEqual(self.rodar(2)["eventos"], [])  # mesma versão não é reavaliada
        (pasta / "audit-dashboard/src/App.tsx").unlink()
        propor(self.raiz, "L-002")
        self.rodar(3)
        self.assertEqual(self.quadro().lacuna("L-002").status, "aguardando-aprovacao")

    def test_onda_fecha_com_propostas_no_stage_e_o_enxame_segue(self):
        self.rodar()
        for id, area, arq in (("L-001", "regras-precisao", ARQ_REGRAS), ("L-002", "profundidade", ARQ_PROF)):
            reivindicar(self.raiz, f"R-{id}", id, area, arq)
            escrever(copia_local(self.raiz, id), arq, "x\n")
            propor(self.raiz, id)
        rel = self.rodar(1)
        tipos = [e["tipo"] for e in rel["eventos"]]
        self.assertEqual(tipos[:3], ["aguardando-aprovacao", "aguardando-aprovacao", "onda-fechada"])
        self.assertIn("2 no stage", rel["eventos"][2]["mensagem"])
        self.assertEqual((rel["onda"], [d["lacuna"] for d in rel["despachar"]], rel["stage"]), (2, ["L-003"], ["L-001", "L-002"]))

    def test_stage_avisa_propostas_que_mexem_no_mesmo_arquivo(self):
        q = self.quadro()
        q.adicionar("Outra de regras", "regras-precisao", ["regras-precisao"], prioridade=1, quando=T0.isoformat())
        q.salvar(self.raiz / "estado/quadro.json")
        self.rodar()
        reivindicar(self.raiz, "R-1", "L-001", "regras-precisao", ARQ_REGRAS)
        escrever(copia_local(self.raiz, "L-001"), ARQ_REGRAS, "a\n")
        propor(self.raiz, "L-001")
        rel = self.rodar(1)
        self.assertEqual([d["lacuna"] for d in rel["despachar"]], ["L-004"])
        reivindicar(self.raiz, "R-4", "L-004", "regras-precisao", ARQ_REGRAS)
        escrever(copia_local(self.raiz, "L-004"), ARQ_REGRAS, "b\n")
        propor(self.raiz, "L-004")
        self.rodar(2)
        codigo, saida = cli(self.raiz, "stage")
        self.assertIn("L-001", saida.splitlines()[0]); self.assertIn("conflita com L-004", saida.splitlines()[0])
        self.assertIn("Conflita com: L-001", (self.raiz / "stage/PILHA.md").read_text())

    def test_reivindicacao_antiga_de_lacuna_no_stage_e_solta(self):
        self.rodar()
        reivindicar(self.raiz, "R-1", "L-001", "regras-precisao", ARQ_REGRAS)
        q = self.quadro()
        q.mover("L-001", "aguardando-aprovacao", "t", T0.isoformat())
        q.salvar(self.raiz / "estado/quadro.json")  # entrou no stage por um caminho que não soltou a reivindicação
        self.rodar(1)
        ativas = json.loads((self.raiz / "estado/reivindicacoes.json").read_text())["ativas"]
        self.assertNotIn("L-001", [r["lacuna_id"] for r in ativas])

    def test_devolvida_de_onda_fechada_ainda_e_avaliada(self):
        self.test_onda_fecha_com_propostas_no_stage_e_o_enxame_segue()
        self.assertEqual(cli(self.raiz, "rejeitar", "L-001", "--motivo", "refazer")[0], 0)
        escrever(self.raiz / "trabalho/L-001", ARQ_REGRAS, "y\n")
        propor(self.raiz, "L-001")
        self.assertEqual(self.rodar(2)["stage"], ["L-002", "L-001"])

    def test_teste_que_falha_veta(self):
        self.rodar()
        reivindicar(self.raiz, "R-1", "L-001", "regras-precisao", ARQ_REGRAS)
        escrever(copia_local(self.raiz, "L-001"), ARQ_REGRAS, "rules: []\n")
        codigo, _ = propor(self.raiz, "L-001", "true", "exit 3")
        self.assertEqual(codigo, 1)
        self.assertFalse(proposta.carregar(self.raiz, "L-001")["testes"][1]["passou"])
        self.assertIn("testes-falharam", self.rodar(1)["eventos"][0]["evidencia"])

    def test_proposta_sem_teste_ou_sem_mudanca_e_recusada(self):
        self.rodar()
        reivindicar(self.raiz, "R-1", "L-001", "regras-precisao", ARQ_REGRAS)
        copia_local(self.raiz, "L-001")
        self.assertEqual(cli(self.raiz, "propor", "L-001")[0], 2)  # sem --teste
        self.assertEqual(propor(self.raiz, "L-001")[0], 2)  # cópia sem mudança
        self.assertEqual(propor(self.raiz, "L-003")[0], 2)  # lacuna não reivindicada

    def test_rejeicao_do_joao_devolve_e_versao_nova_volta(self):
        self.rodar()
        reivindicar(self.raiz, "R-1", "L-001", "regras-precisao", ARQ_REGRAS)
        pasta = copia_local(self.raiz, "L-001")
        escrever(pasta, ARQ_REGRAS, "rules: []\n")
        propor(self.raiz, "L-001")
        self.rodar(1)
        with self.assertRaises(SystemExit), redirect_stdout(io.StringIO()):
            main(["--raiz", str(self.raiz), "rejeitar", "L-001"])  # motivo obrigatório
        self.assertEqual(cli(self.raiz, "rejeitar", "L-001", "--motivo", "falta caso negativo")[0], 0)
        self.assertEqual(self.quadro().lacuna("L-001").status, "devolvida")
        self.assertEqual(self.rodar(2)["eventos"], [])
        escrever(pasta, ARQ_REGRAS, "rules: [x]\n")
        propor(self.raiz, "L-001")
        self.rodar(3)
        self.assertEqual(self.quadro().lacuna("L-001").status, "aguardando-aprovacao")

    def test_onda_fecha_com_tudo_aprovado_e_a_proxima_abre(self):
        q = self.quadro()
        onda = q.abrir_onda(T0.isoformat())
        for l in q.lacunas[:2]:
            for status in ("planejada", "em-andamento", "aguardando-aprovacao", "feito"):
                q.mover(l.id, status, quando=T0.isoformat(), onda=onda.numero)
        q.salvar(self.raiz / "estado/quadro.json")
        rel = self.rodar()
        self.assertEqual([e["tipo"] for e in rel["eventos"]][:2], ["onda-fechada", "onda-aberta"])
        self.assertEqual((rel["onda"], [d["lacuna"] for d in rel["despachar"]]), (2, ["L-003"]))

    def test_recolhe_reivindicacao_velha_e_devolve_a_lacuna(self):
        self.rodar()
        reivindicar(self.raiz, "R-1", "L-001", "regras-precisao", ARQ_REGRAS)
        rel = self.rodar(9)
        l = self.quadro().lacuna("L-001")
        self.assertIn("sem sinal de vida", " ".join(h["motivo"] for h in l.historico))
        self.assertEqual(l.status, "planejada")  # volta ao backlog e é despachada de novo na mesma rodada
        self.assertIn("recolhida", [e["tipo"] for e in rel["eventos"]])
        self.assertEqual(json.loads((self.raiz / "estado/reivindicacoes.json").read_text())["ativas"], [])

    def test_planejada_sem_reivindicacao_volta_ao_backlog(self):
        self.rodar()
        rel = self.rodar(9, executar=False)
        self.assertIn("recolhida", [e["tipo"] for e in rel["eventos"]])


class TestAvisosDoStage(unittest.TestCase):
    def test_stage_avisa_mudanca_na_ci(self):
        with tempfile.TemporaryDirectory() as d:
            raiz = projeto_temporario(Path(d), ativos=6)
            q = Quadro.carregar(raiz / "estado/quadro.json")
            q.adicionar("Workflow de PR", "integracao-operacao", ["integracao-operacao"], prioridade=1, quando=T0.isoformat())
            q.salvar(raiz / "estado/quadro.json")
            rel = Rodada(raiz, True, T0).rodar()
            self.assertIn("L-004", [x["lacuna"] for x in rel["despachar"]])
            self.assertEqual(reivindicar(raiz, "R-4", "L-004", "integracao-operacao", ".github/workflows/pr.yml")[0], 0)
            escrever(copia_local(raiz, "L-004"), ".github/workflows/pr.yml", "on: pull_request\n")
            self.assertEqual(propor(raiz, "L-004")[0], 0)
            Rodada(raiz, True, T0 + timedelta(hours=1)).rodar()
            pilha = (raiz / "stage/PILHA.md").read_text()
            self.assertIn("Atenção: .github/workflows/pr.yml: muda a CI do Sentinel", pilha)
            foto = json.loads((raiz / "estado/estado.json").read_text())
            self.assertTrue(foto["stage"][0]["avisos"])


class TestDuasVagasPorArea(unittest.TestCase):
    def setUp(self):
        self._pasta = tempfile.TemporaryDirectory()
        self.raiz = projeto_temporario(Path(self._pasta.name), ativos=6, por_area=2)
        q = Quadro.carregar(self.raiz / "estado/quadro.json")
        areas = ["regras-precisao", "profundidade", "arquitetura-dashboard"]
        for n in range(3):
            q.adicionar(f"Regras extra {n}", "regras-precisao", areas, prioridade=2, quando=T0.isoformat())
        q.salvar(self.raiz / "estado/quadro.json")

    def tearDown(self):
        self._pasta.cleanup()

    def test_duas_pessoas_por_area_e_uma_mesa_por_vaga(self):
        rel = Rodada(self.raiz, True, T0).rodar()
        por_agente = {d["lacuna"]: d["agente"] for d in rel["despachar"]}
        self.assertEqual(por_agente, {"L-001": "trabalhador-regras-precisao-1", "L-004": "trabalhador-regras-precisao-2",
                                      "L-002": "trabalhador-profundidade-1", "L-003": "trabalhador-arquitetura-dashboard-1"})
        foto = json.loads((self.raiz / "estado/estado.json").read_text())
        self.assertEqual([a["id"] for a in foto["agentes"]][:6], ["trabalhador-regras-precisao-1", "trabalhador-profundidade-1",
                                                                  "trabalhador-arquitetura-dashboard-1", "trabalhador-backend-qualidade-1",
                                                                  "trabalhador-integracao-operacao-1", "trabalhador-regras-precisao-2"])
        self.assertEqual(len(foto["agentes"]), 10)  # 5 áreas × 2 mesas; só 6 trabalham ao mesmo tempo
        status = {a["id"]: a["status"] for a in foto["agentes"]}
        self.assertEqual((status["trabalhador-regras-precisao-2"], status["trabalhador-profundidade-2"]), ("planejando", "aguardando-vaga"))

    def test_reivindicacao_mantem_a_vaga_e_choque_de_arquivo_e_vetado(self):
        Rodada(self.raiz, True, T0).rodar()
        self.assertEqual(reivindicar(self.raiz, "R-1", "L-001", "regras-precisao", ARQ_REGRAS)[0], 0)
        self.assertEqual(Quadro.carregar(self.raiz / "estado/quadro.json").lacuna("L-001").agente, "trabalhador-regras-precisao-1")
        codigo, saida = reivindicar(self.raiz, "R-4", "L-004", "regras-precisao", ARQ_REGRAS)
        self.assertEqual(codigo, 1)
        self.assertIn("sobreposicao", saida)

    def test_vaga_liberada_no_stage_recebe_a_proxima(self):
        Rodada(self.raiz, True, T0).rodar()
        reivindicar(self.raiz, "R-1", "L-001", "regras-precisao", ARQ_REGRAS)
        escrever(copia_local(self.raiz, "L-001"), ARQ_REGRAS, "x\n")
        propor(self.raiz, "L-001")
        rel = Rodada(self.raiz, True, T0 + timedelta(hours=1)).rodar()
        self.assertEqual([(d["lacuna"], d["agente"]) for d in rel["despachar"]], [("L-005", "trabalhador-regras-precisao-1")])


class TestTrava(unittest.TestCase):
    def test_seis_trabalhadores_reivindicando_ao_mesmo_tempo_nao_perdem_reserva(self):
        import threading
        from enxame.__main__ import main as cli_main
        with tempfile.TemporaryDirectory() as d:
            raiz = projeto_temporario(Path(d), ativos=6, por_area=2)
            arquivos = []
            for n in range(6):
                a = raiz / f"r{n}.json"
                a.write_text(json.dumps({"id": f"R-{n}", "agente": f"trabalhador-regras-precisao-{n}", "area": "regras-precisao",
                                         "lacuna": "x", "caminhos": [f"audit-rules/packs/java-cert-sonar/rules/r{n}.yml"],
                                         "criada_em": datetime.now(timezone.utc).isoformat()}))
                arquivos.append(a)
            barreira = threading.Barrier(6)

            def reivindica(a):
                barreira.wait()
                with redirect_stdout(io.StringIO()):
                    cli_main(["--raiz", str(raiz), "reivindicar", str(a)])

            fios = [threading.Thread(target=reivindica, args=(a,)) for a in arquivos]
            for f in fios: f.start()
            for f in fios: f.join()
            ativas = json.loads((raiz / "estado/reivindicacoes.json").read_text())["ativas"]
            self.assertEqual(sorted(a["id"] for a in ativas), [f"R-{n}" for n in range(6)])


class TestCLINova(unittest.TestCase):
    def setUp(self):
        self._pasta = tempfile.TemporaryDirectory()
        self.raiz = projeto_temporario(Path(self._pasta.name))

    def tearDown(self):
        self._pasta.cleanup()

    def test_quadro_adicionar_mover_listar(self):
        self.assertEqual(cli(self.raiz, "quadro", "adicionar", "--titulo", "Nova", "--area", "profundidade")[0], 0)
        self.assertEqual(cli(self.raiz, "quadro", "adicionar", "--titulo", "X", "--area", "nada")[0], 2)
        self.assertEqual(cli(self.raiz, "quadro", "mover", "L-004", "feito")[0], 2)
        codigo, saida = cli(self.raiz, "quadro", "listar", "--status", "backlog")
        self.assertEqual((codigo, saida.count("\n")), (0, 4))

    def test_onda_e_planejar(self):
        self.assertIn("Nenhuma onda", cli(self.raiz, "planejar")[1])
        self.assertIn("só no quadro", cli(self.raiz, "onda", "abrir")[1])
        self.assertEqual(Quadro.carregar(self.raiz / "estado/quadro.json").onda_atual().numero, 1)
        self.assertIn("L-001", cli(self.raiz, "planejar")[1])

    def test_reivindicar_lacuna_fora_do_lugar_e_vetado(self):
        codigo, saida = reivindicar(self.raiz, "R-1", "L-001", "regras-precisao", ARQ_REGRAS)
        self.assertEqual(codigo, 1)
        self.assertIn("lacuna-indisponivel", saida)
        codigo, saida = reivindicar(self.raiz, "R-1", "L-002", "regras-precisao", ARQ_REGRAS)
        self.assertIn("lacuna-de-outra-area", saida)

    def test_renovar(self):
        q = Quadro.carregar(self.raiz / "estado/quadro.json")
        q.abrir_onda(); q.mover("L-001", "planejada", onda=1); q.salvar(self.raiz / "estado/quadro.json")
        reivindicar(self.raiz, "R-1", "L-001", "regras-precisao", ARQ_REGRAS)
        self.assertEqual(cli(self.raiz, "renovar", "R-1")[0], 0)
        ativa = json.loads((self.raiz / "estado/reivindicacoes.json").read_text())["ativas"][0]
        self.assertIsNotNone(ativa["renovada_em"])
        self.assertEqual(cli(self.raiz, "renovar", "R-9")[0], 2)

    def test_escritorio_sem_estado_usa_o_quadro(self):
        codigo, saida = cli(self.raiz, "escritorio")[:2]
        self.assertEqual(codigo, 0)
        self.assertIn("montado direto do quadro", saida)


if __name__ == "__main__":
    unittest.main()
