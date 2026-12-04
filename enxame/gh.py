"""Acesso ao GitHub pela CLI `gh`, só pela API REST, atrás de um executor injetável (testável sem rede).

Por que só REST: nas sessões do Claude (onde a Cabeça roda) a API GraphQL é bloqueada, e com ela `gh pr list`,
`gh pr view`, `gh pr checks`, `gh pr create` e `gh pr merge`. `gh run list` usa REST e continua valendo.
Por que anotação: o download de artefato redireciona para o armazenamento da Azure, que o proxy dessas sessões
também barra. Por isso o job `metricas-enxame` do Sentinel publica os números numa anotação do próprio check
(título `metricas-enxame`), lida aqui por REST. O artefato fica só como reserva.
"""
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
JOB_METRICAS = "Métricas para o enxame"
TITULO_ANOTACAO = "metricas-enxame"
CONCLUSOES_RUINS = {"failure", "cancelled", "timed_out", "action_required", "startup_failure", "stale"}


class GitHub:
    def __init__(self, repositorio: str, executor: Executor = executor_real, workflow: str = "CI"):
        self.repo = repositorio
        self.executar = executor
        self.workflow = workflow

    def _api(self, caminho: str, *extra: str):
        saida = self.executar(["api", f"repos/{self.repo}/{caminho}", *extra]).strip()
        return json.loads(saida) if saida else None

    # ---------- leitura ----------
    def _sha_do_pr(self, pr: int) -> str:
        return (self._api(f"pulls/{pr}") or {}).get("head", {}).get("sha", "")

    def ci(self, pr: int) -> str:
        """'verde', 'vermelha' ou 'pendente' a partir dos check runs do commit do PR."""
        sha = self._sha_do_pr(pr)
        if not sha:
            return "pendente"
        checks = (self._api(f"commits/{sha}/check-runs?per_page=100") or {}).get("check_runs", [])
        if not checks or any(c.get("status") != "completed" for c in checks):
            return "pendente"
        if any(c.get("conclusion") in CONCLUSOES_RUINS for c in checks):
            return "vermelha"
        return "verde"

    def arquivos(self, pr: int) -> list[str]:
        saida = self.executar(["api", "--paginate", f"repos/{self.repo}/pulls/{pr}/files?per_page=100", "-q", ".[].filename"])
        return [l for l in saida.splitlines() if l.strip()]

    def prs_abertos(self, base: str) -> list[dict]:
        """PRs abertos contra a branch da onda: número, branch de origem e commit."""
        dados = self._api(f"pulls?state=open&base={base}&per_page=100") or []
        return [{"pr": d["number"], "branch": d["head"]["ref"], "sha": d["head"]["sha"]} for d in dados]

    def estado_pr(self, pr: int) -> str:
        """'OPEN', 'CLOSED' ou 'MERGED', como o `gh pr view` devolvia."""
        d = self._api(f"pulls/{pr}") or {}
        if d.get("merged") or d.get("merged_at"):
            return "MERGED"
        return str(d.get("state", "")).upper()

    def _ultima_execucao(self, filtro: list[str]) -> int | None:
        dados = json.loads(self.executar(["run", "list", "-R", self.repo, "--workflow", self.workflow, *filtro,
                                          "--limit", "1", "--json", "databaseId"]).strip() or "[]")
        return dados[0]["databaseId"] if dados else None

    def _metricas_da_anotacao(self, execucao: int) -> dict | None:
        jobs = (self._api(f"actions/runs/{execucao}/jobs?per_page=100") or {}).get("jobs", [])
        for job in jobs:
            if job.get("name") != JOB_METRICAS:
                continue
            for a in self._api(f"check-runs/{job['id']}/annotations?per_page=100") or []:
                if a.get("title") == TITULO_ANOTACAO:
                    try:
                        return json.loads(a.get("message") or "")
                    except json.JSONDecodeError:
                        return None
        return None

    def _metricas_do_artefato(self, execucao: int) -> dict | None:
        with tempfile.TemporaryDirectory() as pasta:
            try:
                self.executar(["run", "download", str(execucao), "-R", self.repo, "-n", ARTEFATO_METRICAS, "-D", pasta])
            except ErroGh:
                return None
            arquivo = Path(pasta) / ARQUIVO_METRICAS
            return json.loads(arquivo.read_text(encoding="utf-8")) if arquivo.exists() else None

    def _metricas(self, execucao: int | None) -> dict | None:
        if execucao is None:
            return None
        try:
            achado = self._metricas_da_anotacao(execucao)
        except ErroGh:
            achado = None
        return achado if achado is not None else self._metricas_do_artefato(execucao)

    def metricas_do_commit(self, sha: str) -> dict | None:
        return self._metricas(self._ultima_execucao(["--commit", sha]))

    def metricas_da_branch(self, branch: str) -> dict | None:
        return self._metricas(self._ultima_execucao(["--branch", branch, "--status", "success"]))

    # ---------- escrita (só com --executar) ----------
    def comentar(self, pr: int, texto: str) -> None:
        self.executar(["api", "-X", "POST", f"repos/{self.repo}/issues/{pr}/comments", "-f", f"body={texto}"])

    def _mesclar(self, pr: int, metodo: str) -> None:
        r = self._api(f"pulls/{pr}/merge", "-X", "PUT", "-f", f"merge_method={metodo}") or {}
        if not r.get("merged"):
            raise ErroGh(f"merge do PR #{pr} não aconteceu: {r.get('message', 'sem resposta')}")

    def merge(self, pr: int) -> None:
        """Squash. A branch do trabalhador é apagada quando o proxy deixa; se não deixar, fica (não bloqueia a fila)."""
        branch = (self._api(f"pulls/{pr}") or {}).get("head", {}).get("ref")
        self._mesclar(pr, "squash")
        if branch:
            try:
                self.executar(["api", "-X", "DELETE", f"repos/{self.repo}/git/refs/heads/{branch}"])
            except ErroGh:
                pass

    def merge_onda(self, pr: int) -> None:
        """A branch da onda vai para a main com merge comum, preservando os commits de cada lacuna."""
        self._mesclar(pr, "merge")

    def criar_branch(self, nome: str, base: str) -> None:
        sha = self.executar(["api", f"repos/{self.repo}/git/ref/heads/{base}", "-q", ".object.sha"]).strip()
        if not re.fullmatch(r"[0-9a-f]{40}", sha):
            raise ErroGh(f"Não achei o commit da branch {base}.")
        self.executar(["api", "-X", "POST", f"repos/{self.repo}/git/refs", "-f", f"ref=refs/heads/{nome}", "-f", f"sha={sha}"])

    def abrir_pr(self, head: str, base: str, titulo: str, corpo: str) -> int:
        r = self._api("pulls", "-X", "POST", "-f", f"title={titulo}", "-f", f"head={head}", "-f", f"base={base}",
                      "-f", f"body={corpo}") or {}
        if not isinstance(r.get("number"), int):
            raise ErroGh(f"Resposta inesperada ao abrir PR: {str(r)[:200]}")
        return r["number"]
