"""Fila de merge em série, persistida em estado/fila.json: um merge por vez, na ordem de chegada."""
from __future__ import annotations

import json
from dataclasses import asdict, dataclass
from pathlib import Path


@dataclass
class ItemDaFila:
    pr: int
    lacuna: str
    area: str
    agente: str
    sha: str
    entrou_em: str


class FilaDeMerge:
    def __init__(self, itens: list[ItemDaFila] | None = None) -> None:
        self.itens: list[ItemDaFila] = list(itens or [])

    @classmethod
    def carregar(cls, caminho: Path) -> "FilaDeMerge":
        caminho = Path(caminho)
        if not caminho.exists():
            return cls()
        dados = json.loads(caminho.read_text(encoding="utf-8"))
        return cls([ItemDaFila(**i) for i in dados.get("itens", [])])

    def salvar(self, caminho: Path) -> None:
        caminho = Path(caminho)
        caminho.parent.mkdir(parents=True, exist_ok=True)
        caminho.write_text(json.dumps({"itens": [asdict(i) for i in self.itens]}, ensure_ascii=False, indent=2) + "\n",
                           encoding="utf-8")

    def contem(self, pr: int) -> bool:
        return any(i.pr == pr for i in self.itens)

    def entrar(self, item: ItemDaFila) -> int:
        if self.contem(item.pr):
            raise ValueError(f"PR #{item.pr} já está na fila.")
        self.itens.append(item)
        return len(self.itens)

    def cabeca(self) -> ItemDaFila | None:
        return self.itens[0] if self.itens else None

    def sair(self, pr: int) -> None:
        self.itens = [i for i in self.itens if i.pr != pr]

    def posicoes(self) -> list[tuple[int, int, str]]:
        return [(n + 1, i.pr, i.area) for n, i in enumerate(self.itens)]
