"""Leitura no GitHub pela CLI `gh`, só pela API REST, atrás de um executor injetável (testável sem rede).

SÓ LEITURA. Toda escrita no Sentinel fica em `subida.py` (PR em rascunho de enxame/*, só quando o João manda). O executor é
embrulhado por `somente_leitura`, que recusa qualquer chamada com método diferente de GET ou com campos de corpo.
O único uso hoje é ler as métricas da última CI verde da `main` do Sentinel (o "antes" das propostas).

Por que só REST: nas sessões do Claude (onde a Cabeça roda) a API GraphQL é bloqueada, e com ela `gh pr list`,
`gh pr view`, `gh pr checks`, `gh pr create` e `gh pr merge`. `gh run list` usa REST e continua valendo.
Por que anotação: o download de artefato redireciona para o armazenamento da Azure, que o proxy dessas sessões
também barra. Por isso o job `metricas-enxame` do Sentinel publica os números numa anotação do próprio check
(título `metricas-enxame`), lida aqui por REST. O artefato fica só como reserva.
"""
from __future__ import annotations

import json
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
OPCOES_DE_ESCRITA = {"-f", "-F", "--field", "--raw-field", "--input"}


def somente_leitura(executor: Executor) -> Executor:
    def executar(args: list[str]) -> str:
        if args and args[0] not in ("api", "run"):
            raise ErroGh(f"gh {args[0]}: comando fora da lista de leitura do enxame.")
        if args and args[0] == "run" and (len(args) < 2 or args[1] not in ("list", "view", "download")):
            raise ErroGh(f"gh run {args[1] if len(args) > 1 else ''}: só list, view e download.")
        for i, a in enumerate(args):
            metodo = args[i + 1].upper() if a in ("-X", "--method") and i + 1 < len(args) else None
            if (metodo and metodo != "GET") or a in OPCOES_DE_ESCRITA or a.startswith("--method="):
                raise ErroGh("O Sentinel é intocável: o enxame não escreve no GitHub.")
        return executor(args)
    return executar


class GitHub:
    def __init__(self, repositorio: str, executor: Executor = executor_real, workflow: str = "CI"):
        self.repo = repositorio
        self.executar = somente_leitura(executor)
        self.workflow = workflow

    def _api(self, caminho: str, *extra: str):
        saida = self.executar(["api", f"repos/{self.repo}/{caminho}", *extra]).strip()
        return json.loads(saida) if saida else None

    # ---------- leitura ----------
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

    def execucao_do_sha(self, sha: str) -> dict | None:
        """Execução da CI no commit, só pela REST (`gh run list --commit` devolve vazio nas sessões do Claude)."""
        dados = self._api(f"actions/runs?head_sha={sha}&per_page=20") or {}
        da_ci = [r for r in dados.get("workflow_runs", []) if r.get("name") == self.workflow]
        da_ci.sort(key=lambda r: r.get("event") != "push")  # o push na main mede o commit como ele ficou
        return da_ci[0] if da_ci else None

    def metricas_do_sha(self, sha: str) -> tuple[dict | None, dict | None]:
        """(métricas, {"status", "conclusao"}) da CI do commit; (None, None) se a CI não rodou nele."""
        execucao = self.execucao_do_sha(sha)
        if execucao is None:
            return None, None
        ci = {"status": execucao.get("status"), "conclusao": execucao.get("conclusion")}
        try:
            return self._metricas_da_anotacao(execucao["id"]), ci
        except ErroGh:
            return None, ci

    def metricas_da_branch(self, branch: str) -> dict | None:
        return self._metricas(self._ultima_execucao(["--branch", branch, "--status", "success"]))
