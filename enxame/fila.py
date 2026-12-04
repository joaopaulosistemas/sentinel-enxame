"""Fila de merge em série: um merge por vez, na ordem de chegada."""
from __future__ import annotations

from dataclasses import dataclass, field

from .areas import MapaDeAreas
from .portoes import ResultadoDoPR, avaliar
from .reivindicacoes import Veto


@dataclass
class Decisao:
    acao: str  # "merge", "devolver", "aguardar" ou "vazia"
    pr: ResultadoDoPR | None = None
    vetos: list[Veto] = field(default_factory=list)


class FilaDeMerge:
    def __init__(self) -> None:
        self._itens: list[ResultadoDoPR] = []

    def entrar(self, pr: ResultadoDoPR) -> int:
        if any(p.numero == pr.numero for p in self._itens):
            raise ValueError(f"PR #{pr.numero} já está na fila.")
        self._itens.append(pr)
        return len(self._itens)

    def posicoes(self) -> list[tuple[int, int, str]]:
        return [(i + 1, p.numero, p.agente) for i, p in enumerate(self._itens)]

    def proxima(self, mapa: MapaDeAreas, limites: dict, ci_pendente: set[int] | None = None) -> Decisao:
        """Decide só sobre a cabeça da fila: nunca pula ninguém, para manter a ordem determinística."""
        if not self._itens:
            return Decisao("vazia")
        primeiro = self._itens[0]
        if ci_pendente and primeiro.numero in ci_pendente:
            return Decisao("aguardar", primeiro)
        vetos = avaliar(primeiro, mapa, limites)
        self._itens.pop(0)
        if vetos:
            return Decisao("devolver", primeiro, vetos)
        return Decisao("merge", primeiro)
