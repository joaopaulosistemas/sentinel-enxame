"""Portões que a Cabeça confere em cada proposta antes de ela ir para a aprovação do João.

Veto devolve a proposta ao trabalhador. Métrica que não pôde ser medida na sessão não é veto: vira pendência escrita no
parecer, porque quem decide é o João e ele precisa ver o que ficou sem número.
"""
from __future__ import annotations

from dataclasses import dataclass

from .areas import MapaDeAreas
from .reivindicacoes import Veto


@dataclass
class ResultadoDaProposta:
    lacuna: str
    agente: str
    area: str
    testes_ok: bool
    arquivos_alterados: list[str]
    recall_validacao_antes: float | None
    recall_validacao_depois: float | None
    falso_positivo_antes: float | None
    falso_positivo_depois: float | None
    regras_sem_teste: list[str] | None
    duplicacao_pct: float | None

    @classmethod
    def de_dict(cls, d: dict) -> "ResultadoDaProposta":
        return cls(
            lacuna=str(d["lacuna"]),
            agente=d["agente"],
            area=d["area"],
            testes_ok=bool(d["testes_ok"]),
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


METRICAS = ("recall_validacao_antes", "recall_validacao_depois", "falso_positivo_antes",
            "falso_positivo_depois", "regras_sem_teste", "duplicacao_pct")


def pendencias(pr: ResultadoDaProposta) -> list[str]:
    """Métricas sem número: não vetam, mas o João vê no parecer."""
    return [nome for nome in METRICAS if getattr(pr, nome) is None]


def avaliar(pr: ResultadoDaProposta, mapa: MapaDeAreas, limites: dict) -> list[Veto]:
    vetos: list[Veto] = []
    if not pr.testes_ok:
        vetos.append(Veto("testes-falharam", f"{pr.lacuna}: os testes da proposta falharam ou não foram rodados."))
    if not pr.arquivos_alterados:
        vetos.append(Veto("proposta-vazia", f"{pr.lacuna}: a proposta não altera nenhum arquivo."))

    for arquivo in pr.arquivos_alterados:
        if mapa.eh_proibido(arquivo):
            vetos.append(Veto("caminho-proibido", f"{pr.lacuna} alterou {arquivo}, que nenhum agente pode tocar."))
        elif mapa.eh_quente(arquivo):
            vetos.append(Veto("arquivo-quente", f"{pr.lacuna} alterou {arquivo}, que só a Cabeça mexe (e só com aprovação do João)."))
        elif pr.area not in mapa.donos(arquivo):
            vetos.append(Veto("fora-da-area", f"{pr.lacuna} alterou {arquivo}, fora da área '{pr.area}'."))

    if pr.recall_validacao_antes is not None and pr.recall_validacao_depois is not None:
        queda = pr.recall_validacao_antes - pr.recall_validacao_depois
        if queda > limites["queda_max_recall_validacao_pontos"]:
            vetos.append(Veto("recall-caiu", f"{pr.lacuna}: recall de validação caiu {queda:.1f} pontos."))

    if pr.falso_positivo_antes is not None and pr.falso_positivo_depois is not None:
        aumento = pr.falso_positivo_depois - pr.falso_positivo_antes
        if aumento > limites["aumento_max_falso_positivo_pontos"]:
            vetos.append(Veto("falso-positivo-subiu", f"{pr.lacuna}: falso positivo subiu {aumento:.1f} pontos."))

    if pr.regras_sem_teste:
        vetos.append(Veto("regra-sem-teste", f"{pr.lacuna}: regras sem caso positivo e negativo: {', '.join(pr.regras_sem_teste)}."))

    if pr.duplicacao_pct is not None and pr.duplicacao_pct > limites["duplicacao_max_pct"]:
        vetos.append(Veto("codigo-duplicado", f"{pr.lacuna}: duplicação de {pr.duplicacao_pct:.1f}% (limite {limites['duplicacao_max_pct']}%)."))

    return vetos
