"""Proposta de mudança no Sentinel: é o que o enxame entrega no lugar de PR.

    propostas/L-001/
        proposta.json   lacuna, área, agente, commit de base, versão, arquivos, testes, métricas, o que não foi verificado
        mudanca.patch   `git diff` da cópia local contra a base (aplica com `git apply` num clone do Sentinel)
        parecer.md      escrito pela Cabeça: vetos ou "pronta para o João", e as métricas sem número

Nada aqui escreve no Sentinel. A versão é o hash do patch: proposta devolvida só volta a ser avaliada com patch novo.
"""
from __future__ import annotations

import hashlib
import json
import subprocess
from pathlib import Path
from typing import Callable

from . import copia
from .portoes import ResultadoDaProposta

Rodar = Callable[[str, Path], tuple[int, str]]
LINHAS_DE_SAIDA = 40
CHAVES_METRICAS = ("recall_validacao", "falso_positivo", "regras_sem_teste", "duplicacao_pct")


class ErroDeProposta(ValueError):
    pass


def rodar_real(comando: str, pasta: Path) -> tuple[int, str]:
    r = subprocess.run(comando, shell=True, cwd=pasta, capture_output=True, text=True, timeout=3600)
    return r.returncode, (r.stdout + r.stderr)


def pasta(raiz: Path, lacuna: str) -> Path:
    return Path(raiz) / "propostas" / lacuna


def _metricas(dados: dict | None) -> dict:
    """Só os quatro números do contrato metricas-enxame; o que faltar fica null (não medido)."""
    dados = dados or {}
    return {chave: dados.get(chave) for chave in CHAVES_METRICAS}


def executar_testes(pasta_copia: Path, comandos: list[str], rodar: Rodar = rodar_real) -> list[dict]:
    resultados = []
    for comando in comandos:
        codigo, saida = rodar(comando, pasta_copia)
        resultados.append({"comando": comando, "passou": codigo == 0, "codigo_saida": codigo,
                           "saida_final": "\n".join(saida.rstrip().splitlines()[-LINHAS_DE_SAIDA:])})
    return resultados


def propor(raiz: Path, lacuna, testes: list[str], metricas_antes: dict | None, metricas_depois: dict | None,
           nao_verificado: list[str], quando: str, git: copia.ExecutorGit = copia.git_real, rodar: Rodar = rodar_real,
           excecoes: dict | None = None, prova_vermelha: list[str] | None = None,
           medido_com: str | None = None) -> dict:
    """Gera propostas/<lacuna>/ a partir da cópia local trabalho/<lacuna>/."""
    if lacuna.status not in ("em-andamento", "devolvida"):
        raise ErroDeProposta(f"{lacuna.id} está em '{lacuna.status}': só se propõe lacuna reivindicada (em-andamento ou devolvida).")
    if not testes:
        raise ErroDeProposta("Informe ao menos um --teste: proposta sem teste rodado não vai para o João.")
    pasta_copia = copia.pasta_da_copia(raiz, lacuna.id)
    if not pasta_copia.exists():
        raise ErroDeProposta(f"Falta a cópia {pasta_copia}: rode `python -m enxame preparar {lacuna.id}`.")
    patch, arquivos = copia.mudanca(pasta_copia, git)
    if not arquivos:
        raise ErroDeProposta(f"A cópia de {lacuna.id} não tem nenhuma mudança contra a base.")
    resultados = executar_testes(pasta_copia, testes, rodar)
    # Prova vermelha: o comando tem de FALHAR na cópia (ex.: o mesmo teste com a mudança desfeita). Passar não prova nada.
    prova = None
    if prova_vermelha:
        prova = all(not r["passou"] for r in executar_testes(pasta_copia, prova_vermelha, rodar))
    dados = {
        "lacuna": lacuna.id,
        "titulo": lacuna.titulo,
        "area": lacuna.area,
        "agente": lacuna.agente or f"trabalhador-{lacuna.area}",
        "onda": lacuna.onda,
        "base": copia.base_da_copia(pasta_copia),
        "versao": hashlib.sha256(patch.encode("utf-8")).hexdigest()[:12],
        "arquivos": arquivos,
        "testes": resultados,
        "metricas_antes": _metricas(metricas_antes),
        "metricas_depois": _metricas(metricas_depois),
        "nao_verificado": list(nao_verificado),
        "excecoes": {k: v for k, v in (excecoes or {}).items() if str(v).strip()},
        "medido_com": (medido_com or "").strip() or None,  # ferramenta da medição; "ci-opengrep" = a mesma que a CI usa
        "prova_vermelha": prova,
        "prova_vermelha_comandos": list(prova_vermelha or []),
        "criada_em": quando,
    }
    destino = pasta(raiz, lacuna.id)
    destino.mkdir(parents=True, exist_ok=True)
    (destino / "mudanca.patch").write_text(patch, encoding="utf-8")
    (destino / "proposta.json").write_text(json.dumps(dados, ensure_ascii=False, indent=2) + "\n", encoding="utf-8")
    return dados


def carregar(raiz: Path, lacuna: str) -> dict | None:
    arquivo = pasta(raiz, lacuna) / "proposta.json"
    if not arquivo.exists():
        return None
    return json.loads(arquivo.read_text(encoding="utf-8"))


def resultado(dados: dict, patch: str | None = None) -> ResultadoDaProposta:
    """O que o Verificador às cegas enxerga: só números, a lista de arquivos e se os testes passaram.

    O texto do patch só entra quando a Cabeça o passa (`patch=`): o Verificador nunca lê o patch.
    """
    antes, depois = dados.get("metricas_antes") or {}, dados.get("metricas_depois") or {}
    testes = dados.get("testes") or []
    return ResultadoDaProposta.de_dict({
        "lacuna": dados["lacuna"],
        "agente": dados["agente"],
        "area": dados["area"],
        "testes_ok": bool(testes) and all(t["passou"] for t in testes),
        "arquivos_alterados": dados["arquivos"],
        "recall_validacao_antes": antes.get("recall_validacao"),
        "recall_validacao_depois": depois.get("recall_validacao"),
        "falso_positivo_antes": antes.get("falso_positivo"),
        "falso_positivo_depois": depois.get("falso_positivo"),
        "regras_sem_teste": depois.get("regras_sem_teste"),
        "duplicacao_pct": depois.get("duplicacao_pct"),
        "patch": patch,
        "excecoes": dados.get("excecoes"),
        "prova_vermelha": dados.get("prova_vermelha"),
    })


def ler_patch(raiz: Path, lacuna: str) -> str | None:
    arquivo = pasta(raiz, lacuna) / "mudanca.patch"
    return arquivo.read_text(encoding="utf-8") if arquivo.exists() else None


def escrever_parecer(raiz: Path, dados: dict, vetos, pendencias: list[str], quando: str, peneira: bool = False) -> Path:
    linhas = [f"# Parecer da Cabeça: {dados['lacuna']} (versão {dados['versao']})", "", f"Em {quando}.", ""]
    if vetos:
        linhas += ["**Devolvida ao trabalhador.** Vetos:", ""] + [f"- [{v.codigo}] {v.mensagem}" for v in vetos]
    elif peneira:
        linhas += ["**Passou nos portões e entrou na peneira.** Só sobe ao stage se estiver entre as melhores: a nota e as "
                   f"razões ficam em `propostas/{dados['lacuna']}/merito.md` e o ranking em `stage/PENEIRA.md`."]
    else:
        linhas += ["**Pronta para o João.** Portões ok. Para aprovar: `python -m enxame aprovar "
                   f"{dados['lacuna']}`; para rejeitar: `python -m enxame rejeitar {dados['lacuna']} --motivo \"...\"`.",
                   "", "Aprovar não muda o Sentinel: o patch só é aplicado quando o João pedir."]
    if dados.get("excecoes"):
        linhas += ["", "## Exceções justificadas pelo trabalhador (o João avalia)", ""]
        linhas += [f"- `{k}`: {v}" for k, v in dados["excecoes"].items()]
    linhas += ["", "## Testes rodados na cópia", ""]
    linhas += [f"- {'passou' if t['passou'] else 'FALHOU'}: `{t['comando']}`" for t in dados.get("testes", [])]
    linhas += ["", "## Métricas sem número (não medidas nesta sessão)", ""]
    linhas += [f"- {p}" for p in pendencias] or ["- nenhuma"]
    linhas += ["", "## O que o trabalhador declarou não ter verificado", ""]
    linhas += [f"- {n}" for n in dados.get("nao_verificado", [])] or ["- nada declarado"]
    destino = pasta(raiz, dados["lacuna"]) / "parecer.md"
    destino.write_text("\n".join(linhas) + "\n", encoding="utf-8")
    return destino
