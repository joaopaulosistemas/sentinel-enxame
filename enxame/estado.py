"""Foto do enxame a cada rodada da Cabeça. É o que alimenta o escritório."""
from __future__ import annotations

import json
from datetime import datetime, timezone
from pathlib import Path

STATUS_VALIDOS = {"aguardando-vaga", "planejando", "codando", "aguardando-aprovacao", "aprovada", "vetado"}
_STATUS_DA_LACUNA = {"planejada": "planejando", "em-andamento": "codando", "aguardando-aprovacao": "aguardando-aprovacao",
                     "devolvida": "vetado", "feito": "aprovada"}
MAX_EVENTOS = 50


def montar(onda, agentes: list[dict], propostas: list[dict], metricas: dict, eventos: list[dict],
           agora: datetime | None = None) -> dict:
    for a in agentes:
        if a["status"] not in STATUS_VALIDOS:
            raise ValueError(f"Status inválido para {a['id']}: {a['status']}")
    return {
        "versao": 1,
        "atualizado_em": (agora or datetime.now(timezone.utc)).isoformat(),
        "onda": onda,
        "agentes": agentes,
        "propostas": propostas,
        "metricas": metricas,
        "eventos": eventos[-MAX_EVENTOS:],
    }


def eventos_anteriores(caminho: Path) -> list[dict]:
    caminho = Path(caminho)
    if not caminho.exists():
        return []
    try:
        return json.loads(caminho.read_text(encoding="utf-8")).get("eventos", [])
    except json.JSONDecodeError:
        return []


def montar_do_quadro(quadro, mapa, eventos_novos: list[dict], anteriores: list[dict], agora: datetime | None = None) -> dict:
    """Um agente por área do mapa; o status vem da lacuna da área na onda atual. `propostas` são as que esperam o João."""
    onda = quadro.onda_atual()
    agentes = []
    for chave, area in mapa.areas.items():
        lacunas = [l for l in quadro.lacunas if l.area == chave and onda and l.onda == onda.numero]
        ativa = next((l for l in reversed(lacunas) if l.status != "feito"), None) or (lacunas[-1] if lacunas else None)
        status = _STATUS_DA_LACUNA.get(ativa.status, "aguardando-vaga") if ativa else "aguardando-vaga"
        agentes.append({"id": f"trabalhador-{chave}", "nome": area.nome, "area": chave, "status": status,
                        "lacuna": ativa.titulo if ativa else None, "lacuna_id": ativa.id if ativa else None,
                        "proposta": f"propostas/{ativa.id}" if ativa and ativa.versao else None})
    esperando = [l for l in quadro.lacunas if l.status == "aguardando-aprovacao"]
    propostas = [{"posicao": n + 1, "lacuna": l.id, "area": l.area, "titulo": l.titulo, "versao": l.versao}
                 for n, l in enumerate(esperando)]
    metricas = {
        "aprovadas": sum(1 for l in quadro.lacunas if onda and l.onda == onda.numero and l.status == "feito"),
        "aguardando_aprovacao": len(esperando),
        "backlog": len(quadro.por_status("backlog")),
        "em_andamento": sum(1 for l in quadro.lacunas if l.status in ("planejada", "em-andamento", "devolvida")),
    }
    eventos = [{"em": e["em"], "tipo": e["tipo"], "mensagem": e["mensagem"]} for e in eventos_novos]
    return montar(onda.numero if onda else None, agentes, propostas, metricas, anteriores + eventos, agora)


def gravar(foto: dict, caminho: Path) -> None:
    caminho = Path(caminho)
    caminho.parent.mkdir(parents=True, exist_ok=True)
    temporario = caminho.with_suffix(".tmp")
    temporario.write_text(json.dumps(foto, ensure_ascii=False, indent=2) + "\n", encoding="utf-8")
    temporario.replace(caminho)
