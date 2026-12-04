"""Linha de comando usada pela Cabeça e pela CI.

    python -m enxame reivindicar exemplos/reivindicacao-ok.json
    python -m enxame liberar R-0001
    python -m enxame recolher
    python -m enxame portoes exemplos/pr-ok.json
    python -m enxame extrair-regras ../sentinel
    python -m enxame conferir-areas ../sentinel

Código de saída 0 = liberado, 1 = vetado, 2 = erro de uso.
"""
from __future__ import annotations

import argparse
import json
import sys
from datetime import datetime, timezone
from pathlib import Path

from . import extrair_regras, portoes, reivindicacoes
from .areas import MapaDeAreas
from .reivindicacoes import AssinaturaDeRegra, Reivindicacao


def _ler(caminho: Path, padrao=None):
    if not caminho.exists():
        return padrao
    return json.loads(caminho.read_text(encoding="utf-8"))


def _gravar(caminho: Path, dados) -> None:
    caminho.parent.mkdir(parents=True, exist_ok=True)
    caminho.write_text(json.dumps(dados, ensure_ascii=False, indent=2) + "\n", encoding="utf-8")


def _imprimir_vetos(vetos) -> None:
    for v in vetos:
        print(f"VETO [{v.codigo}] {v.mensagem}")


def main(argv: list[str] | None = None) -> int:
    p = argparse.ArgumentParser(prog="enxame")
    p.add_argument("--raiz", type=Path, default=Path.cwd(), help="pasta do projeto sentinel-enxame")
    sub = p.add_subparsers(dest="comando", required=True)
    r = sub.add_parser("reivindicar"); r.add_argument("arquivo", type=Path)
    l = sub.add_parser("liberar"); l.add_argument("id")
    sub.add_parser("recolher")
    g = sub.add_parser("portoes"); g.add_argument("arquivo", type=Path)
    c = sub.add_parser("conferir-areas"); c.add_argument("sentinel", type=Path, help="pasta do clone do Sentinel")
    x = sub.add_parser("extrair-regras"); x.add_argument("sentinel", type=Path, help="pasta do clone do Sentinel")
    args = p.parse_args(argv)

    raiz: Path = args.raiz
    if args.comando == "conferir-areas":
        mapa = MapaDeAreas.carregar(raiz / "config/areas.json")
        arquivos = [a.relative_to(args.sentinel).as_posix() for a in Path(args.sentinel).rglob("*")
                    if a.is_file() and ".git" not in a.relative_to(args.sentinel).parts]
        conflitos = [(a, mapa.donos(a)) for a in arquivos if len(mapa.donos(a)) > 1]
        for arquivo, donos in conflitos:
            print(f"CONFLITO {arquivo}: {', '.join(donos)}")
        contagem = {chave: sum(1 for a in arquivos if mapa.donos(a) == [chave]) for chave in mapa.areas}
        vazias = [chave for chave, n in contagem.items() if n == 0]
        for chave in vazias:
            print(f"ÁREA VAZIA {chave}: nenhum arquivo do Sentinel casa com os globs.")
        print("Arquivos por área: " + ", ".join(f"{k}={n}" for k, n in contagem.items()))
        return 1 if conflitos or vazias else 0

    if args.comando == "extrair-regras":
        regras = extrair_regras.extrair_do_sentinel(args.sentinel)
        if not regras:
            print(f"Nenhuma regra encontrada em {args.sentinel}/audit-rules/packs.")
            return 2
        _gravar(raiz / "config/regras_existentes.json", {"_nota": "Gerado por: python -m enxame extrair-regras <sentinel>", "regras": regras})
        print(f"{len(regras)} assinatura(s) de regra gravadas em config/regras_existentes.json.")
        return 0
    config = _ler(raiz / "config/enxame.json")
    mapa = MapaDeAreas.carregar(raiz / "config/areas.json")
    caminho_ativas = raiz / "estado/reivindicacoes.json"
    ativas_brutas = _ler(caminho_ativas, {"ativas": []})["ativas"]
    ativas = [Reivindicacao.de_dict(a) for a in ativas_brutas]
    agora = datetime.now(timezone.utc)
    prazo = config["prazo_reivindicacao_horas"]

    if args.comando == "reivindicar":
        nova = Reivindicacao.de_dict(_ler(args.arquivo))
        existentes = [AssinaturaDeRegra.de_dict(x) for x in _ler(raiz / "config/regras_existentes.json", {"regras": []})["regras"]]
        vetos = reivindicacoes.avaliar(nova, ativas, mapa, existentes, agora, prazo)
        if vetos:
            _imprimir_vetos(vetos)
            return 1
        ativas = [a for a in ativas if a.id != nova.id] + [nova]
        _gravar(caminho_ativas, {"ativas": [a.para_dict() for a in ativas]})
        print(f"LIBERADA {nova.id}: {nova.agente} em '{nova.area}' ({len(nova.caminhos)} caminho(s)).")
        return 0

    if args.comando == "liberar":
        restantes = [a for a in ativas if a.id != args.id]
        if len(restantes) == len(ativas):
            print(f"Reivindicação {args.id} não encontrada.")
            return 2
        _gravar(caminho_ativas, {"ativas": [a.para_dict() for a in restantes]})
        print(f"Reivindicação {args.id} encerrada.")
        return 0

    if args.comando == "recolher":
        velhas = reivindicacoes.expiradas(ativas, agora, prazo)
        restantes = [a for a in ativas if a not in velhas]
        _gravar(caminho_ativas, {"ativas": [a.para_dict() for a in restantes]})
        for a in velhas:
            print(f"RECOLHIDA {a.id}: {a.agente} sem sinal de vida há mais de {prazo}h.")
        print(f"{len(velhas)} recolhida(s), {len(restantes)} ativa(s).")
        return 0

    if args.comando == "portoes":
        pr = portoes.ResultadoDoPR.de_dict(_ler(args.arquivo))
        vetos = portoes.avaliar(pr, mapa, config["portoes"])
        if vetos:
            _imprimir_vetos(vetos)
            return 1
        print(f"PORTÕES OK: PR #{pr.numero} pode entrar na fila de merge.")
        return 0

    return 2


if __name__ == "__main__":
    sys.exit(main())
