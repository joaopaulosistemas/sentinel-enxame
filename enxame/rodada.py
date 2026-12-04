"""Uma rodada da Cabeça: recolher, onda, avaliar propostas, fechar onda, planejar e gravar.

O Sentinel é intocável: a rodada não escreve no GitHub. A onda existe só no quadro; o trabalho de cada lacuna chega
como proposta em `propostas/L-NNN/`, a Cabeça passa os portões e a proposta aprovada nos portões espera o João.

Seca por padrão: sem `executar=True`, nada é gravado nos arquivos de estado; o relatório mostra o que seria feito.
"""
from __future__ import annotations

import json
from datetime import datetime, timedelta, timezone
from pathlib import Path

from . import escritorio, estado, log, portoes, proposta, reivindicacoes
from .areas import MapaDeAreas
from .quadro import Quadro
from .reivindicacoes import Reivindicacao


def nome_do_agente(area: str) -> str:
    return f"trabalhador-{area}"


class Rodada:
    def __init__(self, raiz: Path, executar: bool = False, agora: datetime | None = None):
        self.raiz = Path(raiz)
        self.executar = executar
        self.agora = agora or datetime.now(timezone.utc)
        self.config = json.loads((self.raiz / "config/enxame.json").read_text(encoding="utf-8"))
        self.mapa = MapaDeAreas.carregar(self.raiz / "config/areas.json")
        self.quadro = Quadro.carregar(self.raiz / "estado/quadro.json")
        caminho = self.raiz / "estado/reivindicacoes.json"
        brutas = json.loads(caminho.read_text(encoding="utf-8"))["ativas"] if caminho.exists() else []
        self.reivs = [Reivindicacao.de_dict(r) for r in brutas]
        self.eventos: list[dict] = []
        self.despachar: list[dict] = []
        self.pareceres: list[tuple[dict, list, list[str]]] = []

    @property
    def quando(self) -> str:
        return self.agora.isoformat()

    def _evento(self, tipo: str, mensagem: str, evidencia: str = "") -> None:
        onda = self.quadro.onda_atual()
        self.eventos.append({"em": self.quando, "onda": onda.numero if onda else None, "tipo": tipo,
                             "mensagem": mensagem, "evidencia": evidencia})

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
        if onda is None and self.quadro.por_status("backlog"):
            onda = self.quadro.abrir_onda(self.quando)
            self._evento("onda-aberta", f"Onda {onda.numero} aberta (só no quadro: o Sentinel não é tocado).")
        return onda

    def avaliar_propostas(self, onda) -> None:
        for l in self.quadro.lacunas_da_onda(onda.numero):
            if l.status not in ("em-andamento", "devolvida"):
                continue
            dados = proposta.carregar(self.raiz, l.id)
            if dados is None or dados.get("versao") in (l.versao_vetada, None):
                continue
            if l.status == "devolvida" and dados["versao"] == l.versao:
                continue
            resultado = proposta.resultado(dados)
            vetos = portoes.avaliar(resultado, self.mapa, self.config["portoes"])
            pendentes = portoes.pendencias(resultado)
            self.pareceres.append((dados, vetos, pendentes))
            if vetos:
                if l.status == "em-andamento":
                    self.quadro.mover(l.id, "devolvida", "; ".join(v.codigo for v in vetos), self.quando)
                l.versao, l.versao_vetada = dados["versao"], dados["versao"]
                self._evento("vetado", f"Proposta {l.id} (versão {dados['versao']}) devolvida a {l.agente}.",
                             ", ".join(v.codigo for v in vetos))
            else:
                self.quadro.mover(l.id, "aguardando-aprovacao", f"proposta {dados['versao']} passou nos portões",
                                  self.quando, versao=dados["versao"])
                sem = f"; sem número: {', '.join(pendentes)}" if pendentes else ""
                self._evento("aguardando-aprovacao", f"Proposta {l.id} pronta para o João aprovar.",
                             f"propostas/{l.id}/ (versão {dados['versao']}){sem}")

    def fechar_onda_se_pronta(self, onda) -> bool:
        if not self.quadro.onda_pronta_para_fechar(onda):
            return False
        onda.status, onda.fechada_em = "fechada", self.quando
        aprovadas = ", ".join(l.id for l in self.quadro.lacunas_da_onda(onda.numero))
        self._evento("onda-fechada", f"Onda {onda.numero} fechada: todas as propostas aprovadas pelo João ({aprovadas}).")
        return True

    def planejar(self, onda) -> None:
        for escolha in self.quadro.planejar(self.config["trabalhadores_ativos"], onda):
            agente = nome_do_agente(escolha["area"])
            self.quadro.mover(escolha["lacuna"], "planejada", f"onda {onda.numero}", self.quando, onda=onda.numero, agente=agente)
            escolha["agente"] = agente
            self.despachar.append(escolha)
            self._evento("planejada", f"{escolha['lacuna']} ({escolha['area']}) despachada para {agente}.")

    # ---------- execução ----------
    def rodar(self) -> dict:
        self.recolher()
        onda = self.garantir_onda()
        if onda is not None:
            self.avaliar_propostas(onda)
            if self.fechar_onda_se_pronta(onda):
                onda = self.garantir_onda()  # backlog sobrando abre a próxima na mesma rodada
            if onda is not None and onda.status == "aberta":
                self.planejar(onda)
        foto = estado.montar_do_quadro(self.quadro, self.mapa, self.eventos,
                                       estado.eventos_anteriores(self.raiz / "estado/estado.json"), self.agora)
        if self.executar:
            self.gravar(foto)
        atual = self.quadro.onda_atual()
        return {"executado": self.executar, "onda": atual.numero if atual else None, "despachar": self.despachar,
                "aguardando_aprovacao": [l.id for l in self.quadro.por_status("aguardando-aprovacao")],
                "eventos": self.eventos, "estado": foto}

    def gravar(self, foto: dict) -> None:
        for dados, vetos, pendentes in self.pareceres:
            proposta.escrever_parecer(self.raiz, dados, vetos, pendentes, self.quando)
        self.quadro.salvar(self.raiz / "estado/quadro.json")
        (self.raiz / "estado/reivindicacoes.json").write_text(
            json.dumps({"ativas": [r.para_dict() for r in self.reivs]}, ensure_ascii=False, indent=2) + "\n", encoding="utf-8")
        estado.gravar(foto, self.raiz / "estado/estado.json")
        escritorio.gerar(foto, self.raiz / "escritorio/modelo.html", self.raiz / "escritorio/index.html")
        for e in self.eventos:
            log.registrar(self.raiz / "estado/LOG.md", e["em"], e["onda"], e["mensagem"], e["evidencia"])
