"""Uma rodada da Cabeça: recolher, onda, descobrir PRs, fila, fechar onda, planejar e gravar.

Seca por padrão: sem `executar=True`, nada é escrito no GitHub nem nos arquivos de estado; o
relatório mostra o que seria feito.
"""
from __future__ import annotations

import json
from datetime import datetime, timedelta, timezone
from pathlib import Path

from . import escritorio, estado, log, portoes, reivindicacoes
from .areas import MapaDeAreas
from .fila import FilaDeMerge, ItemDaFila
from .gh import ErroGh, GitHub
from .quadro import Quadro
from .reivindicacoes import Reivindicacao
from .verificador import verificar


def nome_do_agente(area: str) -> str:
    return f"trabalhador-{area}"


class Rodada:
    def __init__(self, raiz: Path, gh: GitHub, executar: bool = False, agora: datetime | None = None):
        self.raiz = Path(raiz)
        self.gh = gh
        self.executar = executar
        self.agora = agora or datetime.now(timezone.utc)
        self.config = json.loads((self.raiz / "config/enxame.json").read_text(encoding="utf-8"))
        self.mapa = MapaDeAreas.carregar(self.raiz / "config/areas.json")
        self.quadro = Quadro.carregar(self.raiz / "estado/quadro.json")
        self.fila = FilaDeMerge.carregar(self.raiz / "estado/fila.json")
        caminho = self.raiz / "estado/reivindicacoes.json"
        brutas = json.loads(caminho.read_text(encoding="utf-8"))["ativas"] if caminho.exists() else []
        self.reivs = [Reivindicacao.de_dict(r) for r in brutas]
        self.eventos: list[dict] = []
        self.acoes_github: list[str] = []
        self.despachar: list[dict] = []

    # ---------- utilidades ----------
    @property
    def quando(self) -> str:
        return self.agora.isoformat()

    def _evento(self, tipo: str, mensagem: str, evidencia: str = "") -> None:
        onda = self.quadro.onda_atual()
        self.eventos.append({"em": self.quando, "onda": onda.numero if onda else None, "tipo": tipo,
                             "mensagem": mensagem, "evidencia": evidencia})

    def _github(self, descricao: str, acao) -> bool:
        """Executa a escrita no GitHub só com --executar; sempre registra a intenção."""
        self.acoes_github.append(descricao)
        if not self.executar:
            return True
        try:
            acao()
            return True
        except ErroGh as erro:
            self._evento("erro", f"Falhou: {descricao}", str(erro))
            return False

    # ---------- passos ----------
    def recolher(self) -> None:
        prazo = self.config["prazo_reivindicacao_horas"]
        for r in reivindicacoes.expiradas(self.reivs, self.agora, prazo):
            self.reivs.remove(r)
            if r.lacuna_id:
                l = self.quadro.lacuna(r.lacuna_id)
                if l.status in ("em-andamento", "planejada", "devolvida"):
                    self.quadro.mover(l.id, "backlog", f"reivindicação {r.id} sem sinal de vida", self.quando)
            self._evento("recolhida", f"Reivindicação {r.id} de {r.agente} recolhida: sem sinal de vida há mais de {prazo}h.")
        for l in self.quadro.por_status("planejada"):
            desde = datetime.fromisoformat(l.historico[-1]["em"])
            sem_reiv = not any(r.lacuna_id == l.id for r in self.reivs)
            if sem_reiv and self.agora - desde > timedelta(hours=prazo):
                self.quadro.mover(l.id, "backlog", "planejada sem reivindicação no prazo", self.quando)
                self._evento("recolhida", f"{l.id} voltou ao backlog: ninguém reivindicou em {prazo}h.")

    def garantir_onda(self):
        onda = self.quadro.onda_atual()
        if onda and onda.status == "fechando":
            self._acompanhar_fechamento(onda)
            return None
        if onda is None and self.quadro.por_status("backlog"):
            onda = self.quadro.abrir_onda(self.config["alvo"]["prefixo_onda"], self.quando)
            base = self.config["alvo"]["branch_base"]
            self._github(f"criar branch {onda.branch} a partir de {base}", lambda: self.gh.criar_branch(onda.branch, base))
            self._evento("onda-aberta", f"Onda {onda.numero} aberta em {onda.branch}.")
        return onda

    def _acompanhar_fechamento(self, onda) -> None:
        if onda.pr_main is None:
            return
        if self.gh.estado_pr(onda.pr_main) == "MERGED":
            onda.status, onda.fechada_em = "fechada", self.quando
            self._evento("onda-fechada", f"Onda {onda.numero} está na main.", f"PR #{onda.pr_main}")
            return
        ci = self.gh.ci(onda.pr_main)
        if ci == "verde":
            if self._github(f"merge do PR #{onda.pr_main} (onda {onda.numero} → main)", lambda: self.gh.merge_onda(onda.pr_main)):
                onda.status, onda.fechada_em = "fechada", self.quando
                self._evento("onda-fechada", f"Onda {onda.numero} mesclada na main com CI verde.", f"PR #{onda.pr_main}")
        elif ci == "vermelha":
            self._evento("alerta", f"PR #{onda.pr_main} da onda {onda.numero} com CI vermelha: precisa de correção.")

    def descobrir_prs(self, onda) -> None:
        prefixo = self.config["alvo"]["prefixo_trabalho"]
        for pr in self.gh.prs_abertos(onda.branch):
            if not pr["branch"].startswith(prefixo):
                continue
            id_lacuna = pr["branch"].rstrip("/").split("/")[-1].upper()
            try:
                l = self.quadro.lacuna(id_lacuna)
            except ValueError:
                self._evento("alerta", f"PR #{pr['pr']} ({pr['branch']}) não corresponde a nenhuma lacuna.")
                continue
            if l.onda != onda.numero or self.fila.contem(pr["pr"]):
                continue
            pronta = l.status == "em-andamento" or (l.status == "devolvida" and pr["sha"] != l.sha_vetado)
            if l.status == "revisao" or pronta:
                if pronta:
                    self.quadro.mover(l.id, "revisao", f"PR #{pr['pr']}", self.quando, pr=pr["pr"])
                self.fila.entrar(ItemDaFila(pr["pr"], l.id, l.area, l.agente or nome_do_agente(l.area), pr["sha"], self.quando))
                self._evento("fila", f"PR #{pr['pr']} de {l.area} entrou na fila (posição {len(self.fila.itens)}).")

    def processar_fila(self, onda) -> None:
        item = self.fila.cabeca()
        if item is None:
            return
        v = verificar(self.gh, item.pr, item.sha, item.agente, item.area, onda.branch)
        if v.situacao == "pendente":
            self._evento("aguardando-ci", f"PR #{item.pr} aguardando a CI; a fila espera.")
            return
        vetos = portoes.avaliar(v.resultado, self.mapa, self.config["portoes"])
        self.fila.sair(item.pr)
        if vetos:
            texto = "Vetado pela Cabeça do enxame:\n\n" + "\n".join(f"- [{x.codigo}] {x.mensagem}" for x in vetos)
            self._github(f"comentar vetos no PR #{item.pr}", lambda: self.gh.comentar(item.pr, texto))
            self.quadro.mover(item.lacuna, "devolvida", "; ".join(x.codigo for x in vetos), self.quando, sha_vetado=item.sha)
            self._evento("vetado", f"PR #{item.pr} devolvido a {item.agente}.", ", ".join(x.codigo for x in vetos))
            return
        if self._github(f"merge do PR #{item.pr} em {onda.branch}", lambda: self.gh.merge(item.pr)):
            self.quadro.mover(item.lacuna, "feito", f"PR #{item.pr} mesclado", self.quando)
            self.reivs = [r for r in self.reivs if r.lacuna_id != item.lacuna]
            self._evento("mergeado", f"PR #{item.pr} ({item.area}) mesclado em {onda.branch}.", "CI verde, portões ok")

    def fechar_onda_se_pronta(self, onda) -> bool:
        if not self.quadro.onda_pronta_para_fechar(onda):
            return False
        base = self.config["alvo"]["branch_base"]
        titulo = f"Onda {onda.numero} do enxame"
        corpo = "Lacunas:\n" + "\n".join(f"- {l.id} {l.titulo} (PR #{l.pr})" for l in self.quadro.lacunas_da_onda(onda.numero))
        resultado = {}

        def abrir():
            resultado["pr"] = self.gh.abrir_pr(onda.branch, base, titulo, corpo)

        if self._github(f"abrir PR {onda.branch} → {base}", abrir):
            onda.status, onda.pr_main = "fechando", resultado.get("pr")
            self._evento("onda-fechando", f"Onda {onda.numero} completa: PR para a {base} aberto.",
                         f"PR #{onda.pr_main}" if onda.pr_main else "")
        return True

    def planejar(self, onda) -> None:
        for escolha in self.quadro.planejar(self.config["trabalhadores_ativos"], onda, self.config["alvo"]["prefixo_trabalho"]):
            self.quadro.mover(escolha["lacuna"], "planejada", f"onda {onda.numero}", self.quando,
                              onda=onda.numero, agente=nome_do_agente(escolha["area"]))
            escolha["agente"] = nome_do_agente(escolha["area"])
            self.despachar.append(escolha)
            self._evento("planejada", f"{escolha['lacuna']} ({escolha['area']}) despachada para {escolha['agente']}.")

    # ---------- execução ----------
    def rodar(self) -> dict:
        self.recolher()
        onda = self.garantir_onda()
        if onda is not None and onda.status == "aberta":
            self.descobrir_prs(onda)
            self.processar_fila(onda)
            if not self.fechar_onda_se_pronta(onda):
                self.planejar(onda)
        foto = estado.montar_do_quadro(self.quadro, self.fila, self.mapa, self.eventos,
                                       estado.eventos_anteriores(self.raiz / "estado/estado.json"), self.agora)
        if self.executar:
            self.gravar(foto)
        atual = self.quadro.onda_atual()
        return {"executado": self.executar, "onda": atual.numero if atual else None, "despachar": self.despachar,
                "acoes_github": self.acoes_github, "eventos": self.eventos, "estado": foto}

    def gravar(self, foto: dict) -> None:
        self.quadro.salvar(self.raiz / "estado/quadro.json")
        self.fila.salvar(self.raiz / "estado/fila.json")
        (self.raiz / "estado/reivindicacoes.json").write_text(
            json.dumps({"ativas": [r.para_dict() for r in self.reivs]}, ensure_ascii=False, indent=2) + "\n", encoding="utf-8")
        estado.gravar(foto, self.raiz / "estado/estado.json")
        escritorio.gerar(foto, self.raiz / "escritorio/modelo.html", self.raiz / "escritorio/index.html")
        for e in self.eventos:
            log.registrar(self.raiz / "estado/LOG.md", e["em"], e["onda"], e["mensagem"], e["evidencia"])
