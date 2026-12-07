"""Subida: leva uma proposta aprovada ao Sentinel como PR em rascunho, para a CI real dizer se vale a pena.

Regra (decisão do João, 2026-12-04): o enxame só escreve no Sentinel por aqui, e só quando o João manda subir:
  - empurra um único branch, `enxame/L-NNN`, nunca a `main` nem outro branch;
  - abre um PR em RASCUNHO desse branch para a `main` e comenta o veredito nele;
  - nunca faz merge, nunca fecha PR, nunca aprova review, nunca mexe em ref fora de `enxame/`. Quem faz o merge é o João.

A CI do Sentinel roda no PR (job `metricas-enxame` para branches `enxame/*`). O veredito compara os números do PR com
o "antes" (a última CI verde da main, ou o que o trabalhador mediu) usando os mesmos portões do enxame:
  vale      CI verde, nada piorou além da tolerância e há ganho medido;
  neutro    CI verde e nada piorou, mas sem ganho nos números (teste, doc, refatoração): o João decide;
  nao-vale  CI vermelha ou alguma métrica piorou além da tolerância;
  aguardando a CI ainda não terminou.
"""
from __future__ import annotations

import json
import re
import shutil
import subprocess
from datetime import datetime
from pathlib import Path
from typing import Callable

from . import proposta
from .copia import ErroDeCopia, ExecutorGit, git_real

PREFIXO = "enxame/"
Executor = Callable[[list[str]], str]


class ErroDeSubida(RuntimeError):
    pass


def branch_de(lacuna: str) -> str:
    if not re.fullmatch(r"L-\d{3,}", lacuna):
        raise ErroDeSubida(f"Lacuna inválida para subir: {lacuna!r}.")
    return PREFIXO + lacuna


# ---------- escrita no GitHub: só o que a subida precisa ----------
def escrita_da_subida(executor: Executor, repositorio: str) -> Executor:
    """Embrulha o `gh`: deixa passar leitura (GET), abrir PR em rascunho de `enxame/*` e comentar. Nada mais."""
    def executar(args: list[str]) -> str:
        if not args or args[0] not in ("api", "run"):
            raise ErroDeSubida(f"gh {args[0] if args else ''}: fora do que a subida pode fazer.")
        if args[0] == "run":
            if len(args) < 2 or args[1] not in ("list", "view"):
                raise ErroDeSubida("gh run: só list e view.")
            return executor(args)
        metodo = "GET"
        for i, a in enumerate(args):
            if a in ("-X", "--method") and i + 1 < len(args):
                metodo = args[i + 1].upper()
            elif a.startswith("--method="):
                metodo = a.split("=", 1)[1].upper()
        com_valor = {"-X", "--method", "-f", "-F", "--field", "--raw-field", "-H", "--header", "--input", "-q", "--jq"}
        livres, i = [], 1
        while i < len(args):
            if args[i] in com_valor:
                i += 2
                continue
            if not args[i].startswith("-"):
                livres.append(args[i])
            i += 1
        if len(livres) != 1:
            raise ErroDeSubida("gh api: informe exatamente um caminho.")
        caminho = livres[0]
        campos = {args[i + 1].split("=", 1)[0]: args[i + 1].split("=", 1)[-1]
                  for i, a in enumerate(args) if a in ("-f", "-F", "--field", "--raw-field") and i + 1 < len(args)}
        if any(a in ("--input",) for a in args):
            raise ErroDeSubida("gh api --input: corpo livre não é permitido na subida.")
        if metodo == "GET":
            if campos:
                raise ErroDeSubida("GET com campos de corpo não é permitido.")
            return executor(args)
        if metodo != "POST":
            raise ErroDeSubida(f"{metodo}: a subida só lê e cria (nunca altera, fecha ou faz merge).")
        if caminho == f"repos/{repositorio}/pulls":
            if not campos.get("head", "").startswith(PREFIXO) or campos.get("base") != "main" or campos.get("draft") != "true":
                raise ErroDeSubida("PR só em rascunho, do branch enxame/* para a main.")
            return executor(args)
        if re.fullmatch(rf"repos/{re.escape(repositorio)}/issues/\d+/comments", caminho) and set(campos) == {"body"}:
            return executor(args)
        raise ErroDeSubida(f"POST {caminho}: fora do que a subida pode fazer (merge e refs são do João).")
    return executar


def gh_real(args: list[str]) -> str:
    r = subprocess.run(["gh", *args], capture_output=True, text=True)
    if r.returncode != 0:
        raise ErroDeSubida(f"gh {' '.join(args[:3])}… falhou: {r.stderr.strip()[:400]}")
    return r.stdout


# ---------- montar o branch ----------
def cadeia(quadro, lacuna: str) -> list[str]:
    """A lacuna e as dependências dela, das mais antigas para a própria (todas precisam estar aprovadas)."""
    ordem, vistos = [], set()

    def visitar(i: str):
        if i in vistos:
            return
        vistos.add(i)
        l = quadro.lacuna(i)
        for d in l.depende_de:
            visitar(d)
        ordem.append(i)
    visitar(lacuna)
    for i in ordem:
        if quadro.lacuna(i).status != "feito":
            raise ErroDeSubida(f"{i} não está aprovada: só sobe proposta aprovada pelo João (e as dependências dela).")
    return ordem


def montar_branch(raiz: Path, quadro, lacuna: str, repositorio: str, assinatura: list[str],
                  git: ExecutorGit = git_real) -> dict:
    """Clona a main, aplica as propostas da cadeia (pulando as que a main já tem) e faz um commit por proposta."""
    ordem = cadeia(quadro, lacuna)
    pasta = Path(raiz) / "subida" / lacuna
    if pasta.exists():
        shutil.rmtree(pasta)
    pasta.parent.mkdir(parents=True, exist_ok=True)
    git(["clone", "-q", "--depth", "1", "--branch", "main", f"https://github.com/{repositorio}.git", str(pasta)], pasta.parent)
    base = git(["rev-parse", "HEAD"], pasta).strip()
    ponta_remota = ""  # vazio: o branch ainda não existe no Sentinel, e o push só pode criá-lo
    try:  # se o branch já subiu antes, traz a ponta dele para o --force-with-lease saber o que está substituindo
        git(["fetch", "-q", "--depth", "1", "origin", f"+refs/heads/{branch_de(lacuna)}:refs/remotes/origin/{branch_de(lacuna)}"], pasta)
        ponta_remota = git(["rev-parse", f"refs/remotes/origin/{branch_de(lacuna)}"], pasta).strip()
    except ErroDeCopia:
        pass
    git(["checkout", "-q", "-b", branch_de(lacuna)], pasta)
    aplicadas, ja_na_main = [], []
    for i in ordem:
        patch = proposta.pasta(raiz, i) / "mudanca.patch"
        if not patch.exists():
            raise ErroDeSubida(f"{i} não tem mudanca.patch.")
        try:
            git(["apply", "--reverse", "--check", str(patch.resolve())], pasta)
            ja_na_main.append(i)
            continue
        except ErroDeCopia:
            pass
        try:
            git(["apply", "--index", str(patch.resolve())], pasta)
        except ErroDeCopia as erro:
            raise ErroDeSubida(f"O patch de {i} não aplica na main atual: peça ao trabalhador uma versão nova. ({erro})")
        titulo = quadro.lacuna(i).titulo
        git(["-c", "user.name=sentinel-enxame", "-c", "user.email=enxame@users.noreply.github.com", "commit", "-q",
             "-m", f"enxame: {i} {titulo}"[:72], "-m", f"Proposta {i} do sentinel-enxame, aprovada pelo João.\n\n"
             + "\n".join(assinatura)], pasta)
        aplicadas.append(i)
    if lacuna not in aplicadas:
        raise ErroDeSubida(f"A main já tem a mudança de {lacuna}: nada para subir.")
    head = git(["rev-parse", "HEAD"], pasta).strip()
    return {"lacuna": lacuna, "pasta": str(pasta), "branch": branch_de(lacuna), "base": base, "head": head,
            "aplicadas": aplicadas, "ja_na_main": ja_na_main, "ponta_remota": ponta_remota}


def empurrar(info: dict, git: ExecutorGit = git_real) -> None:
    branch = info["branch"]
    if not branch.startswith(PREFIXO):
        raise ErroDeSubida("Só se empurra branch enxame/*.")
    # refspec explícito: só este branch, nunca a main. A trava leva a ponta esperada por extenso, porque o clone
    # de um branch só não liga o branch do enxame a um ref de acompanhamento: sem isso o git recusa ("stale info").
    trava = f"--force-with-lease=refs/heads/{branch}:{info.get('ponta_remota', '')}"
    git(["-c", "push.negotiate=true", "push", trava, "origin", f"HEAD:refs/heads/{branch}"], Path(info["pasta"]))


def abrir_pr(gh: Executor, repositorio: str, info: dict, titulo: str, corpo: str) -> dict:
    saida = gh(["api", "-X", "POST", f"repos/{repositorio}/pulls", "-f", f"title={titulo}", "-f", f"head={info['branch']}",
                "-f", "base=main", "-F", "draft=true", "-f", f"body={corpo}"])
    pr = json.loads(saida)
    return {"numero": pr["number"], "url": pr["html_url"]}


def pr_existente(gh: Executor, repositorio: str, branch: str) -> dict | None:
    dono = repositorio.split("/")[0]
    prs = json.loads(gh(["api", f"repos/{repositorio}/pulls?state=open&head={dono}:{branch}"]) or "[]")
    return {"numero": prs[0]["number"], "url": prs[0]["html_url"]} if prs else None


# ---------- veredito ----------
def veredito(antes: dict | None, depois: dict | None, ci: dict | None, limites: dict) -> dict:
    """Compara os números do PR com o antes. `ci`: {"status": ..., "conclusao": ...} da execução no head do PR."""
    if not ci or ci.get("status") != "completed":
        return {"veredito": "aguardando", "motivos": ["a CI do PR ainda não terminou"], "ganhos": []}
    if ci.get("conclusao") != "success":
        if ci.get("infra"):  # só falha de rede/limite de download: não diz nada sobre o código
            return {"veredito": "infra", "ganhos": [], "motivos": [
                "a CI falhou só por infraestrutura (" + ci["infra"] + "): rode os jobs de novo (Re-run failed jobs); o código não foi julgado"]}
        return {"veredito": "nao-vale", "motivos": [f"CI do PR terminou como {ci.get('conclusao')}"], "ganhos": []}
    antes, depois = antes or {}, depois or {}
    piorou, ganhos, sem_numero = [], [], []

    def par(campo):
        a, d = antes.get(campo), depois.get(campo)
        if a is None or d is None:
            sem_numero.append(campo)
        return a, d

    a, d = par("recall_validacao")
    if a is not None and d is not None:
        if a - d > limites.get("queda_max_recall_validacao_pontos", 1.0):
            piorou.append(f"recall caiu {a:.1f} → {d:.1f}")
        elif d - a >= 1.0:
            ganhos.append(f"recall subiu {a:.1f} → {d:.1f}")
    a, d = par("falso_positivo")
    if a is not None and d is not None:
        if d - a > limites.get("aumento_max_falso_positivo_pontos", 0.0):
            piorou.append(f"falso positivo subiu {a:.1f} → {d:.1f}")
        elif a - d >= 1.0:
            ganhos.append(f"falso positivo caiu {a:.1f} → {d:.1f}")
    d = depois.get("duplicacao_pct")
    if d is None:
        sem_numero.append("duplicacao_pct")
    if d is not None and d > limites.get("duplicacao_max_pct", 3.0):
        piorou.append(f"duplicação no código novo {d:.1f}% (máximo {limites.get('duplicacao_max_pct', 3.0)}%)")
    a, d = antes.get("regras_sem_teste"), depois.get("regras_sem_teste")
    if d:
        piorou.append(f"{len(d)} regra(s) sem teste")
    elif a and d is not None and len(d) < len(a):
        ganhos.append(f"regras sem teste {len(a)} → {len(d)}")
    if piorou:
        return {"veredito": "nao-vale", "motivos": piorou, "ganhos": ganhos, "sem_numero": sem_numero}
    if ganhos:
        return {"veredito": "vale", "motivos": [], "ganhos": ganhos, "sem_numero": sem_numero}
    return {"veredito": "neutro", "motivos": ["CI verde e nada piorou, mas os números não mostram ganho"],
            "ganhos": [], "sem_numero": sem_numero}


TEXTO = {"vale": "✅ Vale a subida", "neutro": "➖ Neutro: CI verde, nada piorou, sem ganho medido",
         "nao-vale": "❌ Não vale a subida", "aguardando": "⏳ Aguardando a CI",
         "infra": "🔁 Falha de infraestrutura: rode a CI de novo"}


def comentario(lacuna: str, resultado: dict, head: str, origem_antes: str) -> str:
    linhas = [f"**Veredito do sentinel-enxame para {lacuna}** (commit `{head[:12]}`): {TEXTO[resultado['veredito']]}", ""]
    linhas += [f"- ganho: {g}" for g in resultado.get("ganhos", [])]
    rotulo = "nota" if resultado["veredito"] in ("neutro", "aguardando", "infra") else "problema"
    linhas += [f"- {rotulo}: {m}" for m in resultado.get("motivos", [])]
    if resultado.get("sem_numero"):
        linhas.append("- sem número (não pesa no veredito): " + ", ".join(resultado["sem_numero"]))
    linhas += ["", f"Antes: {origem_antes}. O merge é do João; o enxame nunca faz merge."]
    return "\n".join(linhas)


def ci_do_commit(gh: Executor, repositorio: str, sha: str, workflow: str = "CI") -> dict | None:
    dados = json.loads(gh(["run", "list", "-R", repositorio, "--workflow", workflow, "--commit", sha, "--limit", "1",
                           "--json", "databaseId,status,conclusion"]).strip() or "[]")
    if not dados:
        return None
    ci = {"execucao": dados[0]["databaseId"], "status": dados[0]["status"], "conclusao": dados[0]["conclusion"]}
    if ci["status"] == "completed" and ci["conclusao"] not in ("success", "skipped", "neutral"):
        ci["infra"] = falha_de_infra(gh, repositorio, ci["execucao"])
    return ci


# o que os logs de um job mostram quando a falha é da rede ou do limite de downloads, não do código
ASSINATURAS_DE_INFRA = (("429", "Too Many Requests"), ("Could not transfer artifact", "status code: 5"),
                        ("Connection reset",), ("Read timed out",), ("TLS handshake timeout",), ("503 Service Unavailable",))
# marcas de falha de código: se aparecem, a falha não é só de infraestrutura
MARCAS_DE_CODIGO = ("COMPILATION ERROR", "<<< FAILURE", "<<< ERROR", "cannot find symbol", "AssertionError", "BUILD FAILURE]")


def classificar_log(log: str) -> str | None:
    """Descrição da falha de infraestrutura que o log mostra, ou None se não for (só) infraestrutura."""
    if any(m in log for m in MARCAS_DE_CODIGO):
        return None
    for assinatura in ASSINATURAS_DE_INFRA:
        if all(t in log for t in assinatura):
            return " + ".join(assinatura)
    return None


def falha_de_infra(gh: Executor, repositorio: str, execucao: int) -> str | None:
    """Descrição da infraestrutura que derrubou a execução, só quando TODOS os jobs que falharam foram por isso."""
    try:
        jobs = json.loads(gh(["api", f"repos/{repositorio}/actions/runs/{execucao}/jobs?per_page=100", "--jq",
                              "[.jobs[] | select(.conclusion==\"failure\") | .id]"]).strip() or "[]")
        if not jobs:
            return None
        motivos = []
        for job in jobs:
            motivo = classificar_log(gh(["api", f"repos/{repositorio}/actions/jobs/{job}/logs"]))
            if motivo is None:
                return None
            motivos.append(motivo)
    except (ErroDeSubida, ValueError):
        return None  # sem conseguir ler, não arrisca dizer que é infraestrutura
    return motivos[0]


# ---------- registro ----------
def arquivo(raiz: Path, lacuna: str) -> Path:
    return proposta.pasta(raiz, lacuna) / "subida.json"


def ler(raiz: Path, lacuna: str) -> dict | None:
    a = arquivo(raiz, lacuna)
    return json.loads(a.read_text(encoding="utf-8")) if a.exists() else None


def gravar(raiz: Path, registro: dict) -> None:
    arquivo(raiz, registro["lacuna"]).write_text(json.dumps(registro, ensure_ascii=False, indent=2) + "\n", encoding="utf-8")


def agora_iso() -> str:
    return datetime.now().astimezone().isoformat()
