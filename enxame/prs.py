"""PRs do enxame no Sentinel (só leitura): o escritório mostra que a proposta já tem PR.

Em 12/12 seis PRs foram abertos a partir de outra sessão e o registro não chegou a este repositório: o painel seguiu
mostrando as seis como "esperando o João". Ler os branches `enxame/L-NNN` direto do GitHub não depende desse registro.
Isto nunca aprova nada: o status da lacuna só muda com o `aprovar` do João.
"""
from __future__ import annotations

import json
import re
from pathlib import Path

from .gh import GitHub

BRANCH = re.compile(r"^enxame/(L-\d{3,})$")
ARQUIVO = "estado/prs.json"


def _situacao(pr: dict) -> str:
    if pr.get("merged_at"):
        return "mesclado"
    if pr.get("state") == "closed":
        return "fechado"
    return "rascunho" if pr.get("draft") else "aberto"


def ler_do_github(gh: GitHub, paginas: int = 3) -> dict[str, dict]:
    """Lacuna -> PR mais novo do branch dela. PR de fork não conta."""
    achados: dict[str, dict] = {}
    for pagina in range(1, paginas + 1):
        lista = gh._api(f"pulls?state=all&per_page=100&page={pagina}") or []
        for pr in lista:
            head = pr.get("head") or {}
            m = BRANCH.match(head.get("ref") or "")
            if not m or (head.get("repo") or {}).get("full_name") != gh.repo:
                continue
            lacuna = m.group(1)
            if lacuna not in achados or pr["number"] > achados[lacuna]["numero"]:
                achados[lacuna] = {"numero": pr["number"], "estado": _situacao(pr), "url": pr.get("html_url")}
        if len(lista) < 100:
            break
    return achados


def carregar(raiz: Path) -> dict[str, dict]:
    caminho = Path(raiz) / ARQUIVO
    if not caminho.exists():
        return {}
    try:
        return json.loads(caminho.read_text(encoding="utf-8"))
    except json.JSONDecodeError:
        return {}


def gravar(raiz: Path, lidos: dict[str, dict]) -> None:
    (Path(raiz) / ARQUIVO).write_text(json.dumps(lidos, ensure_ascii=False, indent=2, sort_keys=True) + "\n",
                                      encoding="utf-8")
