"""Cópia local do Sentinel para um trabalhador. O Sentinel é intocável: a cópia não consegue empurrar nada.

    trabalho/L-001/   clone raso de joaopaulosistemas/sentinel (fora do git do enxame)

Três travas contra escrita no Sentinel: a URL de push do `origin` aponta para um endereço inválido, o hook `pre-push`
recusa qualquer push e o clone é raso (nem histórico para reescrever). O patch sai daqui com `git diff` contra o commit
de base, que fica gravado em `.git/enxame-base`.
"""
from __future__ import annotations

import re
import subprocess
from pathlib import Path
from typing import Callable

ExecutorGit = Callable[[list[str], Path], str]
PUSH_BLOQUEADO = "sentinel-intocavel://push-bloqueado-pelo-enxame"
HOOK_PRE_PUSH = "#!/bin/sh\necho 'O Sentinel é intocável: o enxame só gera propostas em propostas/L-NNN/.' >&2\nexit 1\n"


class ErroDeCopia(RuntimeError):
    pass


def git_real(args: list[str], pasta: Path) -> str:
    r = subprocess.run(["git", *args], cwd=pasta, capture_output=True, text=True)
    if r.returncode != 0:
        raise ErroDeCopia(f"git {' '.join(args[:2])} falhou: {r.stderr.strip()[:400]}")
    return r.stdout


def pasta_da_copia(raiz: Path, lacuna: str) -> Path:
    return Path(raiz) / "trabalho" / lacuna


def preparar(raiz: Path, repositorio: str, lacuna: str, branch_base: str = "main", git: ExecutorGit = git_real) -> dict:
    pasta = pasta_da_copia(raiz, lacuna)
    if pasta.exists():
        raise ErroDeCopia(f"{pasta} já existe: continue nela ou apague-a para recomeçar.")
    pasta.parent.mkdir(parents=True, exist_ok=True)
    git(["clone", "-q", "--depth", "1", "--branch", branch_base, f"https://github.com/{repositorio}.git", str(pasta)], pasta.parent)
    git(["remote", "set-url", "--push", "origin", PUSH_BLOQUEADO], pasta)
    hooks = pasta / ".git" / "hooks"
    hooks.mkdir(parents=True, exist_ok=True)
    (hooks / "pre-push").write_text(HOOK_PRE_PUSH, encoding="utf-8")
    (hooks / "pre-push").chmod(0o755)
    base = git(["rev-parse", "HEAD"], pasta).strip()
    if not re.fullmatch(r"[0-9a-f]{40}", base):
        raise ErroDeCopia(f"Não consegui ler o commit de base da cópia ({base!r}).")
    (pasta / ".git" / "enxame-base").write_text(base + "\n", encoding="utf-8")
    return {"lacuna": lacuna, "copia": str(pasta), "base": base}


def base_da_copia(pasta: Path) -> str:
    arquivo = Path(pasta) / ".git" / "enxame-base"
    if not arquivo.exists():
        raise ErroDeCopia(f"{pasta} não foi preparada pelo enxame (falta .git/enxame-base).")
    return arquivo.read_text(encoding="utf-8").strip()


def mudanca(pasta: Path, git: ExecutorGit = git_real) -> tuple[str, list[str]]:
    """(patch, arquivos alterados) da cópia contra o commit de base, incluindo arquivos novos."""
    base = base_da_copia(pasta)
    git(["add", "-A"], pasta)  # só o índice da cópia local
    patch = git(["diff", "--cached", "--binary", base], pasta)
    arquivos = [a for a in git(["diff", "--cached", "--name-only", base], pasta).splitlines() if a.strip()]
    return patch, arquivos
