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
    recall_validacao_antes: float | None
    recall_validacao_depois: float | None
    falso_positivo_antes: float | None
    falso_positivo_depois: float | None
    regras_sem_teste: list[str] | None
    duplicacao_pct: float | None

    @classmethod
    def de_dict(cls, d: dict) -> "ResultadoDoPR":
        return cls(
            numero=int(d["numero"]),
            agente=d["agente"],
            area=d["area"],
            ci_verde=bool(d["ci_verde"]),
            arquivos_alterados=list(d["arquivos_alterados"]),
            recall_validacao_antes=_numero(d.get("recall_validacao_antes")),
            recall_validacao_depois=_numero(d.get("recall_validacao_depois")),
            falso_positivo_antes=_numero(d.get("falso_positivo_antes")),
            falso_positivo_depois=_numero(d.get("falso_positivo_depois")),
            regras_sem_teste=list(d["regras_sem_teste"]) if d.get("regras_sem_teste") is not None else None,
            duplicacao_pct=_numero(d.get("duplicacao_pct")),
        )

    def para_dict(self) -> dict:
        return dict(self.__dict__)


def _numero(valor) -> float | None:
    return None if valor is None else float(valor)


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

    ausentes = [nome for nome in ("recall_validacao_antes", "recall_validacao_depois", "falso_positivo_antes",
                                  "falso_positivo_depois", "regras_sem_teste", "duplicacao_pct")
                if getattr(pr, nome) is None]
    if ausentes:
        vetos.append(Veto("metrica-ausente", f"PR #{pr.numero}: sem número para {', '.join(ausentes)} (portão sem número é veto)."))

    if pr.recall_validacao_antes is not None and pr.recall_validacao_depois is not None:
        queda = pr.recall_validacao_antes - pr.recall_validacao_depois
        if queda > limites["queda_max_recall_validacao_pontos"]:
            vetos.append(Veto("recall-caiu", f"PR #{pr.numero}: recall de validação caiu {queda:.1f} pontos."))

    if pr.falso_positivo_antes is not None and pr.falso_positivo_depois is not None:
        aumento = pr.falso_positivo_depois - pr.falso_positivo_antes
        if aumento > limites["aumento_max_falso_positivo_pontos"]:
            vetos.append(Veto("falso-positivo-subiu", f"PR #{pr.numero}: falso positivo subiu {aumento:.1f} pontos."))

    if pr.regras_sem_teste:
        vetos.append(Veto("regra-sem-teste", f"PR #{pr.numero}: regras sem caso positivo e negativo: {', '.join(pr.regras_sem_teste)}."))

    if pr.duplicacao_pct is not None and pr.duplicacao_pct > limites["duplicacao_max_pct"]:
        vetos.append(Veto("codigo-duplicado", f"PR #{pr.numero}: duplicação de {pr.duplicacao_pct:.1f}% (limite {limites['duplicacao_max_pct']}%)."))

    return vetos
