"""LOG da coordenação: uma linha por decisão da Cabeça em estado/LOG.md."""
from __future__ import annotations

from pathlib import Path

CABECALHO = "# LOG do enxame\n\n| Data | Onda | Evento | Evidência |\n|---|---|---|---|\n"


def _celula(texto) -> str:
    return str(texto if texto not in (None, "") else "—").replace("|", "\\|").replace("\n", " ")


def registrar(caminho: Path, quando: str, onda, evento: str, evidencia: str = "") -> str:
    caminho = Path(caminho)
    if not caminho.exists() or not caminho.read_text(encoding="utf-8").strip():
        caminho.parent.mkdir(parents=True, exist_ok=True)
        caminho.write_text(CABECALHO, encoding="utf-8")
    linha = f"| {_celula(quando[:16].replace('T', ' '))} | {_celula(onda)} | {_celula(evento)} | {_celula(evidencia)} |\n"
    with caminho.open("a", encoding="utf-8") as f:
        f.write(linha)
    return linha
