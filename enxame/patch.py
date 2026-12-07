"""Leitura do `mudanca.patch` (diff unificado): o que a Cabeça precisa ver sem depender do relato do trabalhador."""
from __future__ import annotations

import re
from dataclasses import dataclass, field

_TESTE = ("/test/", "/tests/", "/test_", "Test.java", "Tests.java", ".test.", ".spec.")
DESATIVA_TESTE = re.compile(r"@Disabled|@Ignore\b|\.skip\(|\bxit\(|\bxdescribe\(|\bxtest\(|pytest\.mark\.skip|@unittest\.skip|\bxfail\b")
DEFINE_TESTE = re.compile(r"@Test\b|@ParameterizedTest|\bassert\w*\s*\(|\bassert\s|\bexpect\s*\(|\b(?:it|test)\s*\(|"
                          r"ruleid:|\bok:\s|def test_|\bfail\s*\(")


@dataclass
class ArquivoDoPatch:
    caminho: str
    novo: bool = False
    apagado: bool = False
    adicionadas: list[str] = field(default_factory=list)
    removidas: list[str] = field(default_factory=list)


def eh_teste(caminho: str) -> bool:
    c = "/" + caminho
    return any(t in c for t in _TESTE)


def analisar(texto: str) -> list[ArquivoDoPatch]:
    arquivos: list[ArquivoDoPatch] = []
    atual: ArquivoDoPatch | None = None
    em_hunk = False
    for linha in texto.splitlines():
        if linha.startswith("diff --git "):
            m = re.match(r"diff --git a/(.+?) b/(.+)$", linha)
            atual = ArquivoDoPatch(m.group(2) if m else linha[11:])
            arquivos.append(atual)
            em_hunk = False
        elif atual is None:
            continue
        elif linha.startswith("new file mode"):
            atual.novo = True
        elif linha.startswith("deleted file mode"):
            atual.apagado = True
        elif linha.startswith("@@"):
            em_hunk = True
        elif em_hunk and linha.startswith("+"):
            atual.adicionadas.append(linha[1:])
        elif em_hunk and linha.startswith("-"):
            atual.removidas.append(linha[1:])
        elif not em_hunk:
            continue  # cabeçalhos '--- a/x' e '+++ b/x' vêm antes do primeiro hunk
    return arquivos


def testes_enfraquecidos(texto: str) -> list[str]:
    """Descrições do que o patch faz com testes: apaga arquivo, remove asserção/caso ou desativa teste."""
    achados = []
    for a in analisar(texto):
        if not eh_teste(a.caminho):
            continue
        if a.apagado:
            achados.append(f"{a.caminho}: arquivo de teste apagado")
        removidas = [l for l in a.removidas if DEFINE_TESTE.search(l)]
        if removidas and not a.apagado:
            achados.append(f"{a.caminho}: {len(removidas)} linha(s) de teste/asserção removida(s) ou trocada(s)")
        desativadas = [l for l in a.adicionadas if DESATIVA_TESTE.search(l)]
        if desativadas:
            achados.append(f"{a.caminho}: {len(desativadas)} teste(s) desativado(s)")
    return achados


def linhas_de_codigo(texto: str) -> int:
    """Linhas acrescentadas e removidas fora de testes (o que o João precisa ler com atenção)."""
    return sum(len(a.adicionadas) + len(a.removidas) for a in analisar(texto) if not eh_teste(a.caminho))
