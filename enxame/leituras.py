"""Relatório da economia de leitura: chama o resumo do hook `.claude/hooks/leitura_grande.py`.

O hook é a fonte única da conta (ele também roda sozinho no Sentinel); aqui só se carrega o módulo pela raiz.
"""
from __future__ import annotations

import importlib.util
from pathlib import Path

CAMINHO_DO_HOOK = Path(".claude/hooks/leitura_grande.py")


def carregar_hook(raiz: Path):
    arquivo = raiz / CAMINHO_DO_HOOK
    if not arquivo.is_file():
        raise FileNotFoundError(f"{CAMINHO_DO_HOOK} não existe em {raiz}")
    spec = importlib.util.spec_from_file_location("leitura_grande", arquivo)
    modulo = importlib.util.module_from_spec(spec)
    spec.loader.exec_module(modulo)
    return modulo


def relatorio(raiz: Path, de: str | None, ate: str | None, como_json: bool) -> int:
    argv = ["resumo", "--raiz", str(raiz)]
    if de:
        argv += ["--de", de]
    if ate:
        argv += ["--ate", ate]
    if como_json:
        argv.append("--json")
    return carregar_hook(raiz).main(argv)
