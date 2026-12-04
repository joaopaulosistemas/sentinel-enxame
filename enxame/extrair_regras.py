"""Gera a lista de assinaturas das regras que o Sentinel já tem, para barrar duplicatas.

Lê os arquivos `audit-rules/packs/*/rules/*.yml` (formato Semgrep/Opengrep) sem depender de biblioteca
YAML: cada regra começa em `- id:` e a assinatura sai de `languages`, `cwe` e do ponto de risco
(o sink, quando a regra é de taint, ou o primeiro `pattern`).
"""
from __future__ import annotations

import re
from pathlib import Path

_INICIO_REGRA = re.compile(r"^\s*-\s+id:\s*(\S+)\s*$", re.M)
_LINGUAGENS = re.compile(r"^\s*languages:\s*\[([^\]]*)\]", re.M)
_CWE = re.compile(r"cwe:\s*[\"']?\s*(CWE-\d+)", re.I)
_SINKS = re.compile(r"^\s*pattern-sinks:\s*$", re.M)
_PATTERN = re.compile(r"^\s*-?\s*pattern:\s*(.+)$", re.M)
_CHAMADA = re.compile(r"(?<![\w$])([A-Za-z_]\w*)\s*\(")
_IDENTIFICADOR = re.compile(r"(?<![\w$])([A-Za-z_]\w*)")


def ponto_canonico(texto: str) -> str:
    """Reduz um ponto de risco ao nome que importa: a chamada principal ou, sem chamada, o último identificador.

    "$W.loadUrl($X, ...)" -> "loadurl"; "EntityManager.createQuery" -> "createquery"; "$EL.innerHTML = $X" -> "innerhtml".
    """
    texto = texto.strip().strip("\"'")
    chamadas = _CHAMADA.findall(texto)
    if chamadas:
        return chamadas[0].lower()
    ids = [i for i in _IDENTIFICADOR.findall(texto) if i not in {"new", "return"}]
    return (ids[-1] if ids else " ".join(texto.split())).lower()


def _blocos(conteudo: str) -> list[tuple[str, str]]:
    inicios = list(_INICIO_REGRA.finditer(conteudo))
    blocos = []
    for i, m in enumerate(inicios):
        fim = inicios[i + 1].start() if i + 1 < len(inicios) else len(conteudo)
        blocos.append((m.group(1), conteudo[m.end():fim]))
    return blocos


def extrair_de_texto(conteudo: str, origem: str = "") -> list[dict]:
    regras = []
    for id_regra, bloco in _blocos(conteudo):
        cwe = _CWE.search(bloco)
        linguagens = _LINGUAGENS.search(bloco)
        if not cwe or not linguagens:
            continue
        trecho = bloco
        sinks = _SINKS.search(bloco)
        if sinks:
            trecho = bloco[sinks.end():]
        padrao = _PATTERN.search(trecho)
        if not padrao:
            continue
        ponto = ponto_canonico(padrao.group(1))
        for linguagem in linguagens.group(1).split(","):
            linguagem = linguagem.strip().strip("\"'").lower()
            if linguagem:
                regras.append({"id": id_regra, "cwe": cwe.group(1).upper(), "linguagem": linguagem,
                               "ponto_de_risco": ponto, "origem": origem})
    return regras


def extrair_do_sentinel(raiz_sentinel: Path) -> list[dict]:
    raiz_sentinel = Path(raiz_sentinel)
    regras = []
    for arquivo in sorted(raiz_sentinel.glob("audit-rules/packs/*/rules/*.yml")):
        origem = arquivo.relative_to(raiz_sentinel).as_posix()
        regras.extend(extrair_de_texto(arquivo.read_text(encoding="utf-8"), origem))
    return regras
