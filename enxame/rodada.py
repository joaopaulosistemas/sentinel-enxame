"""Uma rodada da Cabeça: recolher, onda, avaliar propostas, fechar onda, planejar e gravar.

O Sentinel é intocável: a rodada não escreve no GitHub. A onda existe só no quadro; o trabalho de cada lacuna chega
como proposta em `propostas/L-NNN/`, a Cabeça passa os portões e a proposta aprovada nos portões vai para o stage, a
pilha do CEO (o João). O enxame não espera o CEO: a área fica livre e a onda fecha com as lacunas no stage.

Seca por padrão: sem `executar=True`, nada é gravado nos arquivos de estado; o relatório mostra o que seria feito.
"""
from __future__ import annotations

import json
from datetime import datetime, timedelta, timezone
from pathlib import Path

from . import escritorio, estado, log, portoes, proposta, reivindicacoes, stage
from .areas import MapaDeAreas
from .quadro import Quadro
from .reivindicacoes import Reivindicacao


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

    def avaliar_propostas(self) -> None:
        """Toda proposta nova, de qualquer onda (uma devolvida pode voltar depois que a onda dela fechou)."""
        for l in self.quadro.lacunas:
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
                # A proposta está congelada no stage: a reivindicação acaba e os caminhos ficam livres para o próximo.
                # Se o CEO rejeitar, o trabalhador reivindica de novo (lacuna devolvida aceita reivindicação).
                self.reivs = [r for r in self.reivs if r.lacuna_id != l.id]
                sem = f"; sem número: {', '.join(pendentes)}" if pendentes else ""
                self._evento("aguardando-aprovacao", f"Proposta {l.id} entrou no stage: espera o CEO.",
                             f"propostas/{l.id}/ (versão {dados['versao']}){sem}")

    def soltar_reivindicacoes_do_stage(self) -> None:
        """Proposta no stage ou já aprovada não segura caminho (vale também para reivindicações antigas)."""
        fora = {l.id for l in self.quadro.lacunas if l.status in ("aguardando-aprovacao", "feito")}
        for r in [r for r in self.reivs if r.lacuna_id in fora]:
            self._evento("liberada", f"Reivindicação {r.id} liberada: a {r.lacuna_id} já está com o CEO.", ", ".join(r.caminhos))
        self.reivs = [r for r in self.reivs if r.lacuna_id not in fora]

    def fechar_onda_se_pronta(self, onda) -> bool:
        if not self.quadro.onda_pronta_para_fechar(onda):
            return False
        onda.status, onda.fechada_em = "fechada", self.quando
        lacunas = self.quadro.lacunas_da_onda(onda.numero)
        no_stage = [l.id for l in lacunas if l.status == "aguardando-aprovacao"]
        aprovadas = [l.id for l in lacunas if l.status == "feito"]
        self._evento("onda-fechada", f"Onda {onda.numero} fechada: {len(aprovadas)} aprovada(s), {len(no_stage)} no stage do CEO.",
                     ", ".join(no_stage + aprovadas))
        return True

    def planejar(self, onda) -> None:
        por_area = self.config.get("trabalhadores_por_area", 1)
        for escolha in self.quadro.planejar(self.config["trabalhadores_ativos"], onda, por_area):
            agente = escolha["agente"]
            self.quadro.mover(escolha["lacuna"], "planejada", f"onda {onda.numero}", self.quando, onda=onda.numero, agente=agente)
            self.despachar.append(escolha)
            self._evento("planejada", f"{escolha['lacuna']} ({escolha['area']}) despachada para {agente}.")

    # ---------- execução ----------
    def rodar(self) -> dict:
        self.recolher()
        self.avaliar_propostas()
        self.soltar_reivindicacoes_do_stage()
        onda = self.garantir_onda()
        if onda is not None:
            if self.fechar_onda_se_pronta(onda):
                onda = self.garantir_onda()  # backlog sobrando abre a próxima na mesma rodada
            if onda is not None and onda.status == "aberta":
                self.planejar(onda)
        self.pilha = stage.itens(self.quadro, self.raiz, self.mapa)
        foto = estado.montar_do_quadro(self.quadro, self.mapa, self.eventos,
                                       estado.eventos_anteriores(self.raiz / "estado/estado.json"), self.agora, self.pilha,
                                       self.config.get("trabalhadores_por_area", 1))
        if self.executar:
            self.gravar(foto)
        atual = self.quadro.onda_atual()
        return {"executado": self.executar, "onda": atual.numero if atual else None, "despachar": self.despachar,
                "stage": [i["lacuna"] for i in self.pilha],
                "devolvidas": [l.id for l in self.quadro.por_status("devolvida")],
                "eventos": self.eventos, "estado": foto}

    def gravar(self, foto: dict) -> None:
        for dados, vetos, pendentes in self.pareceres:
            proposta.escrever_parecer(self.raiz, dados, vetos, pendentes, self.quando)
        self.quadro.salvar(self.raiz / "estado/quadro.json")
        (self.raiz / "estado/reivindicacoes.json").write_text(
            json.dumps({"ativas": [r.para_dict() for r in self.reivs]}, ensure_ascii=False, indent=2) + "\n", encoding="utf-8")
        estado.gravar(foto, self.raiz / "estado/estado.json")
        stage.escrever(self.pilha, self.raiz / "stage/PILHA.md", self.quando)
        escritorio.gerar(foto, self.raiz / "escritorio/modelo.html", self.raiz / "escritorio/index.html")
        for e in self.eventos:
            log.registrar(self.raiz / "estado/LOG.md", e["em"], e["onda"], e["mensagem"], e["evidencia"])
