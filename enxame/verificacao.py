"""Segunda leitura às cegas: o Verificador confere de novo as propostas de risco que estão no stage.

A rodada da Cabeça já passa os portões em toda proposta. As que mexem em algo sensível (CI, autenticação, banco: os
`avisos` do stage) pedem uma segunda leitura do Verificador, que lê só `proposta.json` (arquivos, testes e números),
nunca o patch nem o raciocínio do trabalhador. O resultado fica em `propostas/L-NNN/verificacao.json`, preso à versão
do patch: versão nova pede leitura nova. Segunda leitura que veta devolve a lacuna ao trabalhador na rodada seguinte.

Ler números do `proposta.json` não basta: quem os produziu foi o trabalhador, e a pesquisa de dez/2026 mostra que só um
sinal executável que o autor não controla muda a falsa aprovação. Por isso `reexecutar` roda de novo os comandos de teste
da proposta na cópia dela e compara com o relato. Parecer `incerto` mantém a proposta no stage com aviso ao João.
"""
from __future__ import annotations

import hashlib
import json
from pathlib import Path

from . import copia, portoes, proposta
from .reivindicacoes import Veto

PARECERES = ("ok", "vetou", "incerto")
_TESTE = ("/test/", "/tests/", "test_", "Test.java", "Tests.java", ".test.", ".spec.")


def checagens(dados: dict) -> list[str]:
    """O que salta aos olhos só pelos números e nomes de arquivo (o Verificador lê isto antes de dar o parecer)."""
    obs = []
    arquivos = dados.get("arquivos", [])
    codigo = [a for a in arquivos if a.endswith((".java", ".ts", ".tsx", ".py", ".js")) and not any(t in a for t in _TESTE)]
    if codigo and not any(any(t in a for t in _TESTE) for a in arquivos):
        obs.append(f"{len(codigo)} arquivo(s) de código mudaram e nenhum arquivo de teste veio junto")
    testes = dados.get("testes", [])
    if any(not t["passou"] for t in testes):
        obs.append("há teste que falhou na cópia")
    pend = portoes.pendencias(proposta.resultado(dados))
    if pend:
        obs.append("métricas sem número: " + ", ".join(pend))
    if dados.get("nao_verificado"):
        obs.append(f"o trabalhador declarou {len(dados['nao_verificado'])} ponto(s) não verificado(s)")
    return obs


def reexecutar(raiz: Path, dados: dict, git: copia.ExecutorGit = copia.git_real,
               rodar: proposta.Rodar = proposta.rodar_real) -> tuple[list[Veto], list[str]]:
    """Roda de novo os comandos de teste do `proposta.json` na cópia do trabalhador e compara com o que ele relatou.

    (vetos, notas). Divergência entre o relato e a execução veta (`relato-nao-reproduz`); sem a cópia não dá para conferir,
    e isso vira nota (o que não foi verificado fica visível, não vira veto). Limite declarado: os comandos rodam na cópia
    do próprio trabalhador, então o que se prova é que o relato bate com o estado atual dela, não um ambiente limpo.
    """
    lacuna = dados["lacuna"]
    pasta_copia = copia.pasta_da_copia(raiz, lacuna)
    if not (pasta_copia / ".git").exists():
        return [], [f"não reexecutei: falta a cópia {pasta_copia}"]
    try:
        patch, _ = copia.mudanca(pasta_copia, git)
    except copia.ErroDeCopia as erro:
        return [], [f"não reexecutei: {str(erro)[:120]}"]
    vetos: list[Veto] = []
    if hashlib.sha256(patch.encode("utf-8")).hexdigest()[:12] != dados.get("versao"):
        vetos.append(Veto("relato-nao-reproduz", f"{lacuna}: a cópia mudou depois da proposta (o patch atual não é a versão "
                          f"{dados.get('versao')}). Rode `propor` de novo."))
    for t in dados.get("testes") or []:
        codigo, _ = rodar(t["comando"], pasta_copia)
        if (codigo == 0) != bool(t["passou"]):
            relato = "passou" if t["passou"] else "falhou"
            achado = "passou" if codigo == 0 else "falhou"
            vetos.append(Veto("relato-nao-reproduz", f"{lacuna}: o trabalhador relatou que `{t['comando']}` {relato}, "
                              f"mas ao reexecutar {achado}."))
    return vetos, []


def precisa(item: dict) -> bool:
    """Proposta do stage que pede segunda leitura: a que mexe em algo sensível."""
    return bool(item.get("avisos"))


def _arquivo(raiz: Path, lacuna: str) -> Path:
    return proposta.pasta(raiz, lacuna) / "verificacao.json"


def ler(raiz: Path, lacuna: str) -> dict | None:
    arq = _arquivo(raiz, lacuna)
    return json.loads(arq.read_text(encoding="utf-8")) if arq.exists() else None


def registrar(raiz: Path, dados: dict, parecer: str, motivo: str, vetos, quando: str) -> dict:
    """Grava a segunda leitura. Portão que veta obriga o parecer 'vetou', seja qual for a opinião do Verificador."""
    if parecer not in PARECERES:
        raise ValueError(f"Parecer inválido: {parecer} (use {' ou '.join(PARECERES)}).")
    if vetos:
        parecer = "vetou"
    if parecer == "vetou" and not (motivo or vetos):
        raise ValueError("Segunda leitura que veta precisa de motivo.")
    if parecer == "incerto" and not motivo:
        raise ValueError("Parecer 'incerto' precisa de motivo: diga ao João o que não deu para conferir.")
    registro = {"lacuna": dados["lacuna"], "versao": dados["versao"], "parecer": parecer, "motivo": motivo,
                "vetos": [v.codigo for v in vetos], "checagens": checagens(dados), "em": quando}
    _arquivo(raiz, dados["lacuna"]).write_text(json.dumps(registro, ensure_ascii=False, indent=2) + "\n", encoding="utf-8")
    return registro


def situacao(raiz: Path, item: dict) -> str:
    """'nao-precisa', 'pendente', 'ok', 'incerto' ou 'vetou' para uma proposta do stage."""
    if not precisa(item):
        return "nao-precisa"
    reg = ler(raiz, item["lacuna"])
    if reg is None or reg.get("versao") != item.get("versao"):
        return "pendente"
    return reg["parecer"]


def resumo(pilha: list[dict]) -> dict:
    """O que o lab do Verificador mostra no escritório."""
    por = lambda s: [i["lacuna"] for i in pilha if i.get("segunda_leitura") == s]
    return {"conferidas": len(pilha), "sem_numero": sum(1 for i in pilha if i.get("pendencias")),
            "pendentes": por("pendente"), "ok": por("ok"), "incertas": por("incerto"), "vetadas": por("vetou")}
