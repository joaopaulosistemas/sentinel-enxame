"""Verificador às cegas: monta o resultado do PR só com números (CI, arquivos e métricas)."""
from __future__ import annotations

from dataclasses import dataclass

from .gh import GitHub
from .portoes import ResultadoDoPR


@dataclass
class Verificacao:
    situacao: str  # "pronto" ou "pendente"
    resultado: ResultadoDoPR | None = None


def verificar(gh: GitHub, pr: int, sha: str, agente: str, area: str, branch_onda: str) -> Verificacao:
    ci = gh.ci(pr)
    if ci == "pendente":
        return Verificacao("pendente")
    depois = gh.metricas_do_commit(sha) or {}
    antes = gh.metricas_da_branch(branch_onda) or {}
    resultado = ResultadoDoPR.de_dict({
        "numero": pr,
        "agente": agente,
        "area": area,
        "ci_verde": ci == "verde",
        "arquivos_alterados": gh.arquivos(pr),
        "recall_validacao_antes": antes.get("recall_validacao"),
        "recall_validacao_depois": depois.get("recall_validacao"),
        "falso_positivo_antes": antes.get("falso_positivo"),
        "falso_positivo_depois": depois.get("falso_positivo"),
        "regras_sem_teste": depois.get("regras_sem_teste"),
        "duplicacao_pct": depois.get("duplicacao_pct"),
    })
    return Verificacao("pronto", resultado)
