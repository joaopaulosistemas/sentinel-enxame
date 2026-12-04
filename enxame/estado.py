"""Foto do enxame a cada rodada da Cabeça. É o que alimenta o escritório."""
from __future__ import annotations

import json
from datetime import datetime, timezone
from pathlib import Path

STATUS_VALIDOS = {
    "aguardando-vaga", "planejando", "reivindicando", "codando", "aguardando-ci",
    "na-fila", "mergeado", "pausado-cota", "vetado",
}


def montar(onda: int, agentes: list[dict], fila: list[dict], metricas: dict, eventos: list[dict],
           agora: datetime | None = None) -> dict:
    for a in agentes:
        if a["status"] not in STATUS_VALIDOS:
            raise ValueError(f"Status inválido para {a['id']}: {a['status']}")
    return {
        "versao": 1,
        "atualizado_em": (agora or datetime.now(timezone.utc)).isoformat(),
        "onda": onda,
        "agentes": agentes,
        "fila": fila,
        "metricas": metricas,
        "eventos": eventos[-50:],
    }


def gravar(estado: dict, caminho: Path) -> None:
    caminho = Path(caminho)
    caminho.parent.mkdir(parents=True, exist_ok=True)
    temporario = caminho.with_suffix(".tmp")
    temporario.write_text(json.dumps(estado, ensure_ascii=False, indent=2) + "\n", encoding="utf-8")
    temporario.replace(caminho)
