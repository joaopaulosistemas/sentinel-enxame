"""Mapa de áreas: qual agente é dono de qual parte do código do Sentinel."""
from __future__ import annotations

import json
import re
from dataclasses import dataclass
from pathlib import Path

_CURINGA_DIRETORIO = "__qualquer__"


def _glob_para_regex(glob: str) -> re.Pattern[str]:
    partes = []
    i = 0
    while i < len(glob):
        c = glob[i]
        if glob.startswith("**", i):
            partes.append(".*")
            i += 2
        elif c == "*":
            partes.append("[^/]*")
            i += 1
        elif c == "?":
            partes.append("[^/]")
            i += 1
        else:
            partes.append(re.escape(c))
            i += 1
    return re.compile("^" + "".join(partes) + "$")


def normalizar(caminho: str) -> str:
    caminho = caminho.strip().replace("\\", "/")
    while caminho.startswith("./"):
        caminho = caminho[2:]
    return caminho.lstrip("/")


def se_sobrepoem(a: str, b: str) -> bool:
    """Dois caminhos se sobrepõem se são iguais ou se um é pasta (termina em /) que contém o outro."""
    a, b = normalizar(a), normalizar(b)
    if a == b:
        return True
    if b.endswith("/") and a.startswith(b):
        return True
    if a.endswith("/") and b.startswith(a):
        return True
    return False


@dataclass(frozen=True)
class Area:
    chave: str
    nome: str
    globs: tuple[str, ...]
    specs: tuple[str, ...] = ()

    def contem(self, caminho: str) -> bool:
        caminho = normalizar(caminho)
        teste = caminho + _CURINGA_DIRETORIO if caminho.endswith("/") else caminho
        return any(_glob_para_regex(g).match(teste) for g in self.globs)


class MapaDeAreas:
    def __init__(self, areas: dict[str, Area], arquivos_quentes: list[str], proibidos: list[str] | None = None,
                 sinalizar: dict[str, str] | None = None):
        self.areas = areas
        self.sinalizar = dict(sinalizar or {})  # glob → motivo: não veta, mas o stage avisa o CEO
        self.arquivos_quentes = [normalizar(a) for a in arquivos_quentes]
        self.proibidos = [normalizar(a) for a in (proibidos or [])]

    @classmethod
    def carregar(cls, caminho: Path) -> "MapaDeAreas":
        dados = json.loads(Path(caminho).read_text(encoding="utf-8"))
        return cls.de_dict(dados)

    @classmethod
    def de_dict(cls, dados: dict) -> "MapaDeAreas":
        areas = {
            chave: Area(chave, a["nome"], tuple(a["globs"]), tuple(a.get("specs", [])))
            for chave, a in dados["areas"].items()
        }
        return cls(areas, dados.get("arquivos_quentes", []), dados.get("proibidos", []), dados.get("sinalizar_no_stage", {}))

    def donos(self, caminho: str) -> list[str]:
        return [chave for chave, area in self.areas.items() if area.contem(caminho)]

    def sinais(self, caminho: str) -> list[str]:
        """Motivos para o CEO olhar com mais cuidado (CI, autenticação, migração de banco)."""
        caminho = normalizar(caminho)
        return [motivo for glob, motivo in self.sinalizar.items() if _glob_para_regex(glob).match(caminho)]

    def eh_quente(self, caminho: str) -> bool:
        caminho = normalizar(caminho)
        return any(se_sobrepoem(caminho, q) for q in self.arquivos_quentes)

    def eh_proibido(self, caminho: str) -> bool:
        """Caminhos que nenhum agente toca, como o conjunto de validação da calibração."""
        caminho = normalizar(caminho)
        return any(se_sobrepoem(caminho, p) for p in self.proibidos)
