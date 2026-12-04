"""Reivindicações: antes de codar, cada trabalhador declara o que vai tocar.

A Cabeça só libera a reivindicação se ela não chocar com nada:
área certa, nenhum arquivo quente, nenhuma sobreposição com reivindicação ativa
e nenhuma regra duplicada (mesma CWE + linguagem + ponto de risco).
"""
from __future__ import annotations

from dataclasses import dataclass, field
from datetime import datetime, timedelta, timezone

from .areas import MapaDeAreas, normalizar, se_sobrepoem
from .extrair_regras import ponto_canonico


@dataclass(frozen=True)
class AssinaturaDeRegra:
    cwe: str
    linguagem: str
    ponto_de_risco: str

    @classmethod
    def de_dict(cls, d: dict) -> "AssinaturaDeRegra":
        return cls(
            d["cwe"].strip().upper(),
            d["linguagem"].strip().lower(),
            ponto_canonico(d["ponto_de_risco"]),
        )


@dataclass
class Reivindicacao:
    id: str
    agente: str
    area: str
    lacuna: str
    caminhos: list[str]
    criada_em: datetime
    regras: list[AssinaturaDeRegra] = field(default_factory=list)
    lacuna_id: str | None = None
    renovada_em: datetime | None = None

    @classmethod
    def de_dict(cls, d: dict) -> "Reivindicacao":
        return cls(
            id=d["id"],
            agente=d["agente"],
            area=d["area"],
            lacuna=d["lacuna"],
            caminhos=[normalizar(c) for c in d["caminhos"]],
            criada_em=datetime.fromisoformat(d["criada_em"]),
            regras=[AssinaturaDeRegra.de_dict(r) for r in d.get("regras", [])],
            lacuna_id=d.get("lacuna_id"),
            renovada_em=datetime.fromisoformat(d["renovada_em"]) if d.get("renovada_em") else None,
        )

    def para_dict(self) -> dict:
        return {
            "id": self.id,
            "agente": self.agente,
            "area": self.area,
            "lacuna": self.lacuna,
            "caminhos": self.caminhos,
            "criada_em": self.criada_em.isoformat(),
            "regras": [r.__dict__ for r in self.regras],
            "lacuna_id": self.lacuna_id,
            "renovada_em": self.renovada_em.isoformat() if self.renovada_em else None,
        }

    def expirada(self, agora: datetime, prazo_horas: float) -> bool:
        ultimo_sinal = self.renovada_em or self.criada_em
        return agora - ultimo_sinal > timedelta(hours=prazo_horas)


@dataclass(frozen=True)
class Veto:
    codigo: str
    mensagem: str


def avaliar(
    nova: Reivindicacao,
    ativas: list[Reivindicacao],
    mapa: MapaDeAreas,
    regras_existentes: list[AssinaturaDeRegra],
    agora: datetime | None = None,
    prazo_horas: float = 8,
) -> list[Veto]:
    """Devolve a lista de vetos. Lista vazia = reivindicação liberada."""
    agora = agora or datetime.now(timezone.utc)
    vetos: list[Veto] = []

    if nova.area not in mapa.areas:
        return [Veto("area-desconhecida", f"A área '{nova.area}' não existe no mapa de áreas.")]
    if not nova.caminhos:
        vetos.append(Veto("sem-caminhos", "A reivindicação precisa declarar ao menos um caminho."))

    for caminho in nova.caminhos:
        if mapa.eh_proibido(caminho):
            vetos.append(Veto("caminho-proibido", f"{caminho} é proibido para agentes (conjunto de validação)."))
            continue
        if mapa.eh_quente(caminho):
            vetos.append(Veto("arquivo-quente", f"{caminho} é arquivo quente: só a Cabeça mexe."))
            continue
        donos = mapa.donos(caminho)
        if nova.area not in donos:
            dono = mapa.areas[donos[0]].nome if donos else "nenhuma área"
            vetos.append(Veto("fora-da-area", f"{caminho} não pertence a '{nova.area}' (dono: {dono})."))

    vigentes = [a for a in ativas if a.id != nova.id and not a.expirada(agora, prazo_horas)]
    for outra in vigentes:
        for c in nova.caminhos:
            for o in outra.caminhos:
                if se_sobrepoem(c, o):
                    vetos.append(Veto("sobreposicao", f"{c} choca com {o}, reivindicado por {outra.agente} ({outra.id})."))

    existentes = set(regras_existentes)
    em_andamento = {r: outra for outra in vigentes for r in outra.regras}
    for regra in nova.regras:
        if regra in existentes:
            vetos.append(Veto("regra-duplicada", f"Já existe regra para {regra.cwe} em {regra.linguagem} no ponto '{regra.ponto_de_risco}'."))
        elif regra in em_andamento:
            vetos.append(Veto("regra-em-andamento", f"{em_andamento[regra].agente} já está criando regra para {regra.cwe} em {regra.linguagem} no ponto '{regra.ponto_de_risco}'."))

    return vetos


def expiradas(ativas: list[Reivindicacao], agora: datetime, prazo_horas: float) -> list[Reivindicacao]:
    """Reivindicações sem sinal de vida dentro do prazo: a Cabeça recolhe e devolve ao quadro."""
    return [a for a in ativas if a.expirada(agora, prazo_horas)]
