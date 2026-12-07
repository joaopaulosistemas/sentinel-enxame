"""Confere, sem escrever em nada, se uma proposta ainda aplica na `main` de hoje (com as dependências antes).

O Sentinel anda sozinho (o João funde PRs, consolidações como a #424): uma proposta feita sobre a main de ontem pode já
não aplicar hoje. Isto pega o problema antes de a proposta chegar ao João, e não só na CI do PR.

Só leitura: faz `fetch` da main na cópia do trabalhador e testa os patches num worktree temporário que some no fim.
"""
from __future__ import annotations

import shutil
import tempfile
from pathlib import Path

from .copia import ErroDeCopia, ExecutorGit, git_real


def cadeia(quadro, lacuna: str) -> list[str]:
    """Dependências da lacuna, em ordem de aplicação (primeiro as que não dependem de ninguém), sem repetir."""
    vistas: list[str] = []

    def visitar(id_lacuna: str) -> None:
        for dep in quadro.lacuna(id_lacuna).depende_de:
            if dep not in vistas:
                visitar(dep)
                vistas.append(dep)

    visitar(lacuna)
    return vistas


def _aplica(git: ExecutorGit, args: list[str], pasta: Path) -> bool:
    try:
        git(["apply", *args], pasta)
        return True
    except ErroDeCopia:
        return False


def conferir(pasta_copia: Path, anteriores: list[Path], patch: Path, branch: str = "main",
             git: ExecutorGit = git_real, junto: list[Path] | None = None) -> tuple[bool | None, str]:
    """(True, ...) aplica; (False, motivo) não aplica; (None, motivo) não deu para conferir (sem rede ou sem cópia).

    `junto` são as outras propostas que já esperam no stage: o patch tem de aplicar também em cima delas, porque cada
    uma pode passar sozinha e a combinação falhar (conflito semântico só aparece na integração). Uma proposta do stage
    que nem sozinha aplica na main é ignorada aqui (o problema é dela, não do patch conferido).
    """
    pasta_copia = Path(pasta_copia)
    if not (pasta_copia / ".git").exists():
        return None, f"não consegui conferir: falta a cópia {pasta_copia}."
    try:
        git(["fetch", "-q", "--depth", "1", "origin", branch], pasta_copia)
    except ErroDeCopia as erro:
        return None, f"não consegui buscar a main atual ({str(erro)[:120]})."
    alvo = Path(tempfile.mkdtemp(prefix="main-atual-"))
    try:
        git(["worktree", "add", "-q", "--detach", str(alvo), "FETCH_HEAD"], pasta_copia)
        for dep in anteriores:
            if _aplica(git, ["--reverse", "--check", str(dep)], alvo):
                continue  # já está na main
            if not _aplica(git, [str(dep)], alvo):
                return False, f"a dependência {Path(dep).parent.name or Path(dep).name} não aplica na main atual."
        if _aplica(git, ["--reverse", "--check", str(patch)], alvo):
            return True, "já está na main atual."
        sozinho = _aplica(git, ["--check", str(patch)], alvo)
        aplicadas = []
        for outra in junto or []:
            if _aplica(git, ["--reverse", "--check", str(outra)], alvo):
                continue  # já está na main
            if _aplica(git, [str(outra)], alvo):
                aplicadas.append(Path(outra).parent.name or Path(outra).name)
        if not _aplica(git, ["--check", str(patch)], alvo):
            if sozinho and aplicadas:
                return False, ("o patch aplica sozinho, mas não junto com as propostas que já esperam o João "
                               f"({', '.join(aplicadas)}): refaça em cima delas ou declare a dependência.")
            return False, "o patch não aplica na main atual (com as dependências antes): refaça sobre a main de hoje."
        return True, "aplica na main atual" + (f" e junto com {', '.join(aplicadas)}." if aplicadas else ".")
    except ErroDeCopia as erro:
        return None, f"não consegui conferir: {str(erro)[:160]}"
    finally:
        try:
            git(["worktree", "remove", "--force", str(alvo)], pasta_copia)
        except ErroDeCopia:
            pass
        shutil.rmtree(alvo, ignore_errors=True)
        try:
            git(["worktree", "prune"], pasta_copia)
        except ErroDeCopia:
            pass
