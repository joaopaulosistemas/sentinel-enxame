"""Gera escritorio/index.html: a página pixel art com o estado embutido (abre sem servidor)."""
from __future__ import annotations

import json
from pathlib import Path

MARCADOR = "__ESTADO_DO_ENXAME__"


def embutir(estado: dict) -> str:
    """JSON seguro para ficar dentro de <script>: nada de '</', '<!--' nem separadores de linha do JS."""
    texto = json.dumps(estado, ensure_ascii=False)
    return (texto.replace("<", "\\u003c").replace(">", "\\u003e").replace("&", "\\u0026")
            .replace("\u2028", "\\u2028").replace("\u2029", "\\u2029"))


def gerar(estado: dict, modelo: Path, destino: Path) -> None:
    html = Path(modelo).read_text(encoding="utf-8")
    if html.count(MARCADOR) != 1:
        raise ValueError(f"O modelo precisa ter o marcador {MARCADOR} exatamente uma vez.")
    destino = Path(destino)
    destino.parent.mkdir(parents=True, exist_ok=True)
    destino.write_text(html.replace(MARCADOR, embutir(estado)), encoding="utf-8")
