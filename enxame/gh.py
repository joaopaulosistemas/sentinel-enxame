"""Acesso ao GitHub pela CLI `gh`, atrás de um executor injetável (testável sem rede)."""
from __future__ import annotations

import json
import re
import subprocess
import tempfile
from pathlib import Path
from typing import Callable

Executor = Callable[[list[str]], str]


class ErroGh(RuntimeError):
    pass


def executor_real(args: list[str]) -> str:
    r = subprocess.run(["gh", *args], capture_output=True, text=True)
    if r.returncode != 0:
        raise ErroGh(f"gh {' '.join(args[:3])}… falhou: {r.stderr.strip()[:400]}")
    return r.stdout


ARTEFATO_METRICAS = "metricas-enxame"
ARQUIVO_METRICAS = "metricas-enxame.json"


class GitHub:
    def __init__(self, repositorio: str, executor: Executor = executor_real, workflow: str = "CI"):
        self.repo = repositorio
        self.executar = executor
        self.workflow = workflow

    def _json(self, args: list[str]):
        saida = self.executar(args).strip()
        return json.loads(saida) if saida else None

    # ---------- leitura ----------
    def ci(self, pr: int) -> str:
        """'verde', 'vermelha' ou 'pendente' a partir dos checks do PR."""
        checks = self._json(["pr", "checks", str(pr), "-R", self.repo, "--json", "name,bucket"]) or []
        baldes = {c.get("bucket") for c in checks}
        if not checks or baldes & {"pending"}:
            return "pendente"
        if baldes & {"fail", "cancel"}:
            return "vermelha"
        return "verde"

    def arquivos(self, pr: int) -> list[str]:
        dados = self._json(["pr", "view", str(pr), "-R", self.repo, "--json", "files"]) or {}
        return [f["path"] for f in dados.get("files", [])]

    def prs_abertos(self, base: str) -> list[dict]:
        """PRs abertos contra a branch da onda: número, branch de origem e commit."""
        dados = self._json(["pr", "list", "-R", self.repo, "--base", base, "--state", "open",
                            "--json", "number,headRefName,headRefOid"]) or []
        return [{"pr": d["number"], "branch": d["headRefName"], "sha": d["headRefOid"]} for d in dados]

    def estado_pr(self, pr: int) -> str:
        dados = self._json(["pr", "view", str(pr), "-R", self.repo, "--json", "state"]) or {}
        return dados.get("state", "")

    def _ultima_execucao(self, filtro: list[str]) -> int | None:
        dados = self._json(["run", "list", "-R", self.repo, "--workflow", self.workflow, *filtro,
                            "--limit", "1", "--json", "databaseId"]) or []
        return dados[0]["databaseId"] if dados else None

    def _baixar_metricas(self, execucao: int | None) -> dict | None:
        if execucao is None:
            return None
        with tempfile.TemporaryDirectory() as pasta:
            try:
                self.executar(["run", "download", str(execucao), "-R", self.repo, "-n", ARTEFATO_METRICAS, "-D", pasta])
            except ErroGh:
                return None
            arquivo = Path(pasta) / ARQUIVO_METRICAS
            if not arquivo.exists():
                return None
            return json.loads(arquivo.read_text(encoding="utf-8"))

    def metricas_do_commit(self, sha: str) -> dict | None:
        return self._baixar_metricas(self._ultima_execucao(["--commit", sha]))

    def metricas_da_branch(self, branch: str) -> dict | None:
        return self._baixar_metricas(self._ultima_execucao(["--branch", branch, "--status", "success"]))

    # ---------- escrita (só com --executar) ----------
    def comentar(self, pr: int, texto: str) -> None:
        self.executar(["pr", "comment", str(pr), "-R", self.repo, "--body", texto])

    def merge(self, pr: int) -> None:
        self.executar(["pr", "merge", str(pr), "-R", self.repo, "--squash", "--delete-branch"])

    def merge_onda(self, pr: int) -> None:
        """A branch da onda vai para a main com merge comum, preservando os commits de cada lacuna."""
        self.executar(["pr", "merge", str(pr), "-R", self.repo, "--merge"])

    def criar_branch(self, nome: str, base: str) -> None:
        sha = self.executar(["api", f"repos/{self.repo}/git/ref/heads/{base}", "-q", ".object.sha"]).strip()
        if not re.fullmatch(r"[0-9a-f]{40}", sha):
            raise ErroGh(f"Não achei o commit da branch {base}.")
        self.executar(["api", "-X", "POST", f"repos/{self.repo}/git/refs", "-f", f"ref=refs/heads/{nome}", "-f", f"sha={sha}"])

    def abrir_pr(self, head: str, base: str, titulo: str, corpo: str) -> int:
        url = self.executar(["pr", "create", "-R", self.repo, "--head", head, "--base", base,
                             "--title", titulo, "--body", corpo]).strip()
        m = re.search(r"/pull/(\d+)", url)
        if not m:
            raise ErroGh(f"Resposta inesperada ao abrir PR: {url[:200]}")
        return int(m.group(1))
