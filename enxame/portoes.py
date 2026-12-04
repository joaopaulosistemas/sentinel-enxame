"""Portões que a Cabeça confere antes de cada merge na branch da onda."""
from __future__ import annotations

from dataclasses import dataclass

from .areas import MapaDeAreas
from .reivindicacoes import Veto


@dataclass
class ResultadoDoPR:
    numero: int
    agente: str
    area: str
    ci_verde: bool
    arquivos_alterados: list[str]
    recall_validacao_antes: float
    recall_validacao_depois: float
    falso_positivo_antes: float
    falso_positivo_depois: float
    regras_sem_teste: list[str]
    duplicacao_pct: float

    @classmethod
    def de_dict(cls, d: dict) -> "ResultadoDoPR":
        return cls(
            numero=int(d["numero"]),
            agente=d["agente"],
            area=d["area"],
            ci_verde=bool(d["ci_verde"]),
            arquivos_alterados=list(d["arquivos_alterados"]),
            recall_validacao_antes=float(d["recall_validacao_antes"]),
            recall_validacao_depois=float(d["recall_validacao_depois"]),
            falso_positivo_antes=float(d["falso_positivo_antes"]),
            falso_positivo_depois=float(d["falso_positivo_depois"]),
            regras_sem_teste=list(d.get("regras_sem_teste", [])),
            duplicacao_pct=float(d.get("duplicacao_pct", 0.0)),
        )


def avaliar(pr: ResultadoDoPR, mapa: MapaDeAreas, limites: dict) -> list[Veto]:
    vetos: list[Veto] = []
    if not pr.ci_verde:
        vetos.append(Veto("ci-vermelha", f"PR #{pr.numero}: CI vermelha."))

    for arquivo in pr.arquivos_alterados:
        if mapa.eh_proibido(arquivo):
            vetos.append(Veto("caminho-proibido", f"PR #{pr.numero} alterou {arquivo}, que nenhum agente pode tocar."))
        elif mapa.eh_quente(arquivo):
            vetos.append(Veto("arquivo-quente", f"PR #{pr.numero} alterou {arquivo}, que só a Cabeça mexe."))
        elif pr.area not in mapa.donos(arquivo):
            vetos.append(Veto("fora-da-area", f"PR #{pr.numero} alterou {arquivo}, fora da área '{pr.area}'."))

    queda = pr.recall_validacao_antes - pr.recall_validacao_depois
    if queda > limites["queda_max_recall_validacao_pontos"]:
        vetos.append(Veto("recall-caiu", f"PR #{pr.numero}: recall de validação caiu {queda:.1f} pontos."))

    aumento = pr.falso_positivo_depois - pr.falso_positivo_antes
    if aumento > limites["aumento_max_falso_positivo_pontos"]:
        vetos.append(Veto("falso-positivo-subiu", f"PR #{pr.numero}: falso positivo subiu {aumento:.1f} pontos."))

    if pr.regras_sem_teste:
        vetos.append(Veto("regra-sem-teste", f"PR #{pr.numero}: regras sem caso positivo e negativo: {', '.join(pr.regras_sem_teste)}."))

    if pr.duplicacao_pct > limites["duplicacao_max_pct"]:
        vetos.append(Veto("codigo-duplicado", f"PR #{pr.numero}: duplicação de {pr.duplicacao_pct:.1f}% (limite {limites['duplicacao_max_pct']}%)."))

    return vetos
