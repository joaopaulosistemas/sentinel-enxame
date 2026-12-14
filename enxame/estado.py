"""Foto do enxame a cada rodada da Cabeça. É o que alimenta o escritório."""
from __future__ import annotations

import json
from datetime import datetime, timedelta, timezone
from pathlib import Path

from . import verificacao

STATUS_VALIDOS = {"aguardando-vaga", "planejando", "codando", "aguardando-aprovacao", "aprovada", "vetado"}
_STATUS_DA_LACUNA = {"planejada": "planejando", "em-andamento": "codando", "aguardando-aprovacao": "aguardando-aprovacao",
                     "devolvida": "vetado", "feito": "aprovada"}
MAX_EVENTOS = 50


def montar(onda, agentes: list[dict], stage: list[dict], metricas: dict, eventos: list[dict],
           agora: datetime | None = None, proxima: dict | None = None, cacador: dict | None = None) -> dict:
    for a in agentes:
        if a["status"] not in STATUS_VALIDOS:
            raise ValueError(f"Status inválido para {a['id']}: {a['status']}")
    return {
        "versao": 1,
        "atualizado_em": (agora or datetime.now(timezone.utc)).isoformat(),
        "onda": onda,
        "agentes": agentes,
        "stage": stage,
        "metricas": metricas,
        "eventos": eventos[-MAX_EVENTOS:],
        "proxima_rodada": proxima or {"em": None, "motivo": "sem agendamento"},
        "verificador": verificacao.resumo(stage),
        "cacador": cacador or {"lacunas": [], "abertas": []},
    }


def resumo_cacador(quadro) -> dict:
    """O que a sala do Caçador mostra: lacunas que vieram da pesquisa dele (a fonte vai escrita no título) e as ainda abertas."""
    achadas = [l for l in quadro.lacunas if "fonte: caçador" in l.titulo.lower()]
    return {"lacunas": [l.id for l in achadas],
            "abertas": [l.id for l in achadas if l.status not in ("feito", "descartada", "rejeitada")]}


def proxima_rodada(metricas: dict, agora: datetime, intervalo_minutos: int | None = None,
                   agenda: str | None = None) -> dict:
    """Quando a Cabeça roda de novo: a agenda configurada, o horário calculado ou o próximo gatilho do enxame."""
    if agenda:
        return {"em": None, "motivo": agenda}
    if intervalo_minutos:
        return {"em": (agora + timedelta(minutes=intervalo_minutos)).isoformat(), "motivo": "agendada"}
    if metricas.get("em_andamento"):
        motivo = "quando um trabalhador entregar a proposta"
    elif metricas.get("no_stage"):
        motivo = "quando o CEO aprovar ou rejeitar uma proposta do stage"
    elif metricas.get("backlog"):
        motivo = "quando a Cabeça for acionada para planejar o backlog"
    else:
        motivo = "quando entrar lacuna nova no quadro"
    return {"em": None, "motivo": motivo}


def eventos_anteriores(caminho: Path) -> list[dict]:
    caminho = Path(caminho)
    if not caminho.exists():
        return []
    try:
        return json.loads(caminho.read_text(encoding="utf-8")).get("eventos", [])
    except json.JSONDecodeError:
        return []


def montar_do_quadro(quadro, mapa, eventos_novos: list[dict], anteriores: list[dict], agora: datetime | None = None,
                     stage: list[dict] | None = None, por_area: int = 1, intervalo_minutos: int | None = None,
                     extras: dict | None = None, agenda: str | None = None) -> dict:
    """Uma mesa por vaga (`por_area` por área); o status vem da lacuna mais recente daquela vaga.

    As mesas saem vaga por vaga (todas as vagas 1, depois as 2...), para o escritório pôr cada área numa coluna.
    `stage` é a pilha do CEO (stage.itens).
    """
    from .quadro import nome_da_vaga

    onda = quadro.onda_atual()
    agentes = []
    for vaga in range(1, por_area + 1):
        for chave, area in mapa.areas.items():
            agente = nome_da_vaga(chave, vaga)
            # lacuna antiga sem vaga numerada (antes das vagas por área) conta como a vaga 1
            da_vaga = [l for l in quadro.lacunas if l.area == chave and l.onda is not None
                       and (l.agente == agente or (vaga == 1 and l.agente in (None, f"trabalhador-{chave}")))]
            ativa = next((l for l in reversed(da_vaga) if l.status in ("planejada", "em-andamento", "devolvida")), None)
            if ativa is None and onda:
                ativa = next((l for l in reversed(da_vaga) if l.onda == onda.numero), None)
            status = _STATUS_DA_LACUNA.get(ativa.status, "aguardando-vaga") if ativa else "aguardando-vaga"
            nome = area.nome if por_area == 1 else f"{area.nome} #{vaga}"
            agentes.append({"id": agente, "nome": nome, "area": chave, "vaga": vaga, "status": status,
                            "lacuna": ativa.titulo if ativa else None, "lacuna_id": ativa.id if ativa else None,
                            "proposta": f"propostas/{ativa.id}" if ativa and ativa.versao else None})
    if stage is None:
        stage = [{"posicao": n + 1, "lacuna": l.id, "area": l.area, "titulo": l.titulo, "versao": l.versao}
                 for n, l in enumerate(quadro.por_status("aguardando-aprovacao"))]
    metricas = {
        "aprovadas": len(quadro.por_status("feito")),
        "no_stage": len(stage),
        "backlog": len(quadro.por_status("backlog")),
        "na_peneira": len(quadro.por_status("na-peneira")),
        "descartadas": len(quadro.por_status("descartada")),
        "bloqueadas": len(quadro.por_status("bloqueada")),
        "em_andamento": sum(1 for l in quadro.lacunas if l.status in ("planejada", "em-andamento", "devolvida")),
    }
    eventos = [{"em": e["em"], "tipo": e["tipo"], "mensagem": e["mensagem"]} for e in eventos_novos]
    agora = agora or datetime.now(timezone.utc)
    foto = montar(onda.numero if onda else None, agentes, stage, metricas, anteriores + eventos, agora,
                  proxima_rodada(metricas, agora, intervalo_minutos, agenda), resumo_cacador(quadro))
    foto.update(extras or {})  # peneira e melhorias (retro.resumo_para_o_escritorio)
    return foto


_SEMPRE_MUDA = ("atualizado_em", "eventos", "proxima_rodada")


def mesma_foto(nova: dict, caminho: Path) -> bool:
    """A foto nova só difere da gravada no relógio e no mural?"""
    caminho = Path(caminho)
    if not caminho.exists():
        return False
    try:
        anterior = json.loads(caminho.read_text(encoding="utf-8"))
    except json.JSONDecodeError:
        return False
    limpa = lambda f: {k: v for k, v in f.items() if k not in _SEMPRE_MUDA}
    return limpa(json.loads(json.dumps(nova))) == limpa(anterior)


def gravar(foto: dict, caminho: Path) -> None:
    caminho = Path(caminho)
    caminho.parent.mkdir(parents=True, exist_ok=True)
    temporario = caminho.with_suffix(".tmp")
    temporario.write_text(json.dumps(foto, ensure_ascii=False, indent=2) + "\n", encoding="utf-8")
    temporario.replace(caminho)
