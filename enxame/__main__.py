"""Linha de comando usada pela Cabeça e pela CI.

    python -m enxame reivindicar exemplos/reivindicacao-ok.json
    python -m enxame liberar R-0001
    python -m enxame recolher
    python -m enxame portoes exemplos/pr-ok.json
    python -m enxame extrair-regras ../sentinel
    python -m enxame conferir-areas ../sentinel
    python -m enxame quadro adicionar --titulo "..." --area regras-precisao [--eixo precisao] [--prioridade 2]
    python -m enxame quadro mover L-001 backlog --motivo "..."
    python -m enxame quadro listar [--status backlog]
    python -m enxame planejar
    python -m enxame onda status | onda abrir
    python -m enxame renovar R-0001
    python -m enxame preparar L-001                       cópia local do Sentinel em trabalho/L-001 (push bloqueado)
    python -m enxame propor L-001 --teste "cmd" [--teste ...] [--metricas-antes a.json] [--metricas-depois d.json]
                                  [--nao-verificado "..."]
    python -m enxame stage                                a pilha do CEO (o João): propostas esperando aprovação
    python -m enxame aprovar L-001 [--motivo "..."]       só o CEO
    python -m enxame rejeitar L-001 --motivo "..."        só o CEO
    python -m enxame rodada [--executar]
    python -m enxame escritorio

O Sentinel é intocável: nenhum comando escreve nele. O resultado de cada lacuna é uma proposta em propostas/L-NNN/
(patch, testes e métricas) que o João aprova ou rejeita. Aplicar uma proposta aprovada só quando o João pedir.

Código de saída 0 = liberado, 1 = vetado, 2 = erro de uso.
"""
from __future__ import annotations

import argparse
import fcntl
import json
import sys
from contextlib import contextmanager
from datetime import datetime, timezone
from pathlib import Path

from . import copia, escritorio, estado, extrair_regras, log, portoes, proposta, reivindicacoes, stage
from .areas import MapaDeAreas
from .gh import ErroGh, GitHub
from .quadro import ErroDeQuadro, Quadro
from .reivindicacoes import AssinaturaDeRegra, Reivindicacao, Veto
from .rodada import Rodada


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


def _vetos_da_lacuna(nova: Reivindicacao, quadro: Quadro) -> list[Veto]:
    if not nova.lacuna_id:
        return []
    try:
        lacuna = quadro.lacuna(nova.lacuna_id)
    except ErroDeQuadro:
        return [Veto("lacuna-desconhecida", f"A lacuna {nova.lacuna_id} não está no quadro.")]
    if lacuna.area != nova.area:
        return [Veto("lacuna-de-outra-area", f"{lacuna.id} é da área '{lacuna.area}', não de '{nova.area}'.")]
    if lacuna.status not in ("planejada", "devolvida"):
        return [Veto("lacuna-indisponivel", f"{lacuna.id} está em '{lacuna.status}'; só se reivindica lacuna planejada ou devolvida.")]
    return []


def _metricas_da_main(config) -> dict | None:
    """Métricas da última CI verde da main do Sentinel (só leitura), usadas como "antes" quando o trabalhador não mediu."""
    try:
        return GitHub(config["alvo"]["repositorio"]).metricas_da_branch(config["alvo"]["branch_base"])
    except (ErroGh, OSError, ValueError):
        return None


def _registrar_decisao(raiz: Path, quadro: Quadro, mapa: MapaDeAreas, agora: datetime, tipo: str, mensagem: str,
                       evidencia: str) -> None:
    """Decisão do João: quadro, LOG, foto e escritório ficam em dia sem esperar a próxima rodada."""
    onda = quadro.onda_atual()
    evento = {"em": agora.isoformat(), "onda": onda.numero if onda else None, "tipo": tipo, "mensagem": mensagem,
              "evidencia": evidencia}
    quadro.salvar(raiz / "estado/quadro.json")
    log.registrar(raiz / "estado/LOG.md", evento["em"], evento["onda"], mensagem, evidencia)
    pilha = stage.itens(quadro, raiz, mapa)
    foto = estado.montar_do_quadro(quadro, mapa, [evento], estado.eventos_anteriores(raiz / "estado/estado.json"), agora, pilha,
                                   _ler(raiz / "config/enxame.json", {}).get("trabalhadores_por_area", 1))
    estado.gravar(foto, raiz / "estado/estado.json")
    stage.escrever(pilha, raiz / "stage/PILHA.md", agora.isoformat())
    if (raiz / "escritorio/modelo.html").exists():
        escritorio.gerar(foto, raiz / "escritorio/modelo.html", raiz / "escritorio/index.html")


# Sem trava: só leem o estado, ou só escrevem na pasta da própria lacuna (preparar e propor demoram: rodam clone e
# testes, e não podem segurar os outros trabalhadores).
SEM_TRAVA = {"conferir-areas", "planejar", "stage", "propostas", "portoes", "preparar", "propor"}


@contextmanager
def trava_do_estado(raiz: Path):
    """Vários trabalhadores rodam o enxame ao mesmo tempo: quem lê e regrava o estado espera a vez (flock)."""
    (raiz / "estado").mkdir(parents=True, exist_ok=True)
    with open(raiz / "estado/.trava", "a", encoding="utf-8") as arquivo:
        fcntl.flock(arquivo, fcntl.LOCK_EX)
        try:
            yield
        finally:
            fcntl.flock(arquivo, fcntl.LOCK_UN)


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
    q = sub.add_parser("quadro"); qs = q.add_subparsers(dest="acao", required=True)
    qa = qs.add_parser("adicionar"); qa.add_argument("--titulo", required=True); qa.add_argument("--area", required=True)
    qa.add_argument("--eixo", default=""); qa.add_argument("--prioridade", type=int, default=3)
    qm = qs.add_parser("mover"); qm.add_argument("id"); qm.add_argument("para"); qm.add_argument("--motivo", default="")
    ql = qs.add_parser("listar"); ql.add_argument("--status")
    sub.add_parser("planejar")
    o = sub.add_parser("onda"); o.add_argument("acao", choices=["status", "abrir"])
    rn = sub.add_parser("renovar"); rn.add_argument("id")
    pp = sub.add_parser("preparar"); pp.add_argument("lacuna")
    pr = sub.add_parser("propor"); pr.add_argument("lacuna")
    pr.add_argument("--teste", action="append", default=[], help="comando rodado na cópia; repita para vários")
    pr.add_argument("--metricas-antes", type=Path); pr.add_argument("--metricas-depois", type=Path)
    pr.add_argument("--nao-verificado", action="append", default=[])
    sub.add_parser("stage", aliases=["propostas"])
    ap = sub.add_parser("aprovar"); ap.add_argument("lacuna"); ap.add_argument("--motivo", default="aprovada pelo João")
    rj = sub.add_parser("rejeitar"); rj.add_argument("lacuna"); rj.add_argument("--motivo", required=True)
    rd = sub.add_parser("rodada"); rd.add_argument("--executar", action="store_true", help="grava o estado (nunca escreve no Sentinel)")
    sub.add_parser("escritorio")
    args = p.parse_args(argv)
    if args.comando in SEM_TRAVA:
        return _executar(args)
    with trava_do_estado(args.raiz):
        return _executar(args)


def _executar(args) -> int:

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

    caminho_quadro = raiz / "estado/quadro.json"
    quadro = Quadro.carregar(caminho_quadro)

    if args.comando == "reivindicar":
        nova = Reivindicacao.de_dict(_ler(args.arquivo))
        existentes = [AssinaturaDeRegra.de_dict(x) for x in _ler(raiz / "config/regras_existentes.json", {"regras": []})["regras"]]
        vetos = reivindicacoes.avaliar(nova, ativas, mapa, existentes, agora, prazo) + _vetos_da_lacuna(nova, quadro)
        if vetos:
            _imprimir_vetos(vetos)
            return 1
        if nova.lacuna_id and quadro.lacuna(nova.lacuna_id).status == "planejada":
            planejada = quadro.lacuna(nova.lacuna_id)
            # a vaga que a Cabeça escolheu no planejamento continua dona da lacuna
            quadro.mover(nova.lacuna_id, "em-andamento", f"reivindicação {nova.id}", agora.isoformat(),
                         agente=planejada.agente or nova.agente)
            quadro.salvar(caminho_quadro)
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
        rodada = Rodada(raiz, executar=True, agora=agora)
        rodada.recolher()
        rodada.quadro.salvar(caminho_quadro)
        _gravar(caminho_ativas, {"ativas": [a.para_dict() for a in rodada.reivs]})
        for e in rodada.eventos:
            print(f"RECOLHIDA {e['mensagem']}")
        print(f"{len(rodada.eventos)} recolhida(s), {len(rodada.reivs)} ativa(s).")
        return 0

    if args.comando == "renovar":
        alvo = next((a for a in ativas if a.id == args.id), None)
        if alvo is None:
            print(f"Reivindicação {args.id} não encontrada.")
            return 2
        alvo.renovada_em = agora
        _gravar(caminho_ativas, {"ativas": [a.para_dict() for a in ativas]})
        print(f"Reivindicação {args.id} renovada; vale por mais {prazo}h.")
        return 0

    if args.comando == "quadro":
        try:
            if args.acao == "adicionar":
                l = quadro.adicionar(args.titulo, args.area, mapa.areas, args.eixo, args.prioridade, agora.isoformat())
                quadro.salvar(caminho_quadro)
                print(f"{l.id} criada no backlog de '{l.area}'.")
            elif args.acao == "mover":
                l = quadro.mover(args.id, args.para, args.motivo, agora.isoformat())
                quadro.salvar(caminho_quadro)
                print(f"{l.id} agora está em '{l.status}'.")
            else:
                for l in quadro.lacunas:
                    if args.status is None or l.status == args.status:
                        print(f"{l.id}  P{l.prioridade}  {l.status:<13} {l.area:<22} {l.titulo}")
        except ErroDeQuadro as erro:
            print(f"ERRO {erro}")
            return 2
        return 0

    if args.comando == "planejar":
        onda = quadro.onda_atual()
        if onda is None:
            print("Nenhuma onda aberta: a rodada abre a próxima quando houver backlog.")
            return 0
        print(json.dumps(quadro.planejar(config["trabalhadores_ativos"], onda, config.get("trabalhadores_por_area", 1)),
                         ensure_ascii=False, indent=2))
        return 0

    if args.comando == "onda":
        onda = quadro.onda_atual()
        if args.acao == "status":
            if onda is None:
                print("Nenhuma onda aberta.")
            else:
                lacunas = quadro.lacunas_da_onda(onda.numero)
                feitas = sum(1 for l in lacunas if l.status == "feito")
                print(f"Onda {onda.numero} ({onda.status}): {feitas}/{len(lacunas)} lacuna(s) aprovadas pelo João.")
            return 0
        try:
            nova_onda = quadro.abrir_onda(agora.isoformat())
        except ErroDeQuadro as erro:
            print(f"ERRO {erro}")
            return 2
        quadro.salvar(caminho_quadro)
        print(f"Onda {nova_onda.numero} aberta (só no quadro).")
        return 0

    if args.comando == "preparar":
        try:
            l = quadro.lacuna(args.lacuna)
            if l.status not in ("planejada", "em-andamento", "devolvida"):
                raise ErroDeQuadro(f"{l.id} está em '{l.status}': só se prepara cópia para lacuna da onda.")
            info = copia.preparar(raiz, config["alvo"]["repositorio"], l.id, config["alvo"]["branch_base"])
        except (ErroDeQuadro, copia.ErroDeCopia) as erro:
            print(f"ERRO {erro}")
            return 2
        print(f"Cópia de {info['lacuna']} em {info['copia']} (base {info['base'][:12]}, push bloqueado).")
        return 0

    if args.comando == "propor":
        if not args.teste:
            print("ERRO Informe ao menos um --teste: proposta sem teste rodado não vai para o João.")
            return 2
        try:
            l = quadro.lacuna(args.lacuna)
            if l.status not in ("em-andamento", "devolvida"):
                raise ErroDeQuadro(f"{l.id} está em '{l.status}': só se propõe lacuna reivindicada.")
            antes = _ler(args.metricas_antes) if args.metricas_antes else _metricas_da_main(config)
            depois = _ler(args.metricas_depois) if args.metricas_depois else None
            dados = proposta.propor(raiz, l, args.teste, antes, depois, args.nao_verificado, agora.isoformat())
        except (ErroDeQuadro, proposta.ErroDeProposta, copia.ErroDeCopia) as erro:
            print(f"ERRO {erro}")
            return 2
        falhas = [t["comando"] for t in dados["testes"] if not t["passou"]]
        print(f"Proposta {dados['lacuna']} versão {dados['versao']}: {len(dados['arquivos'])} arquivo(s), "
              f"{len(dados['testes']) - len(falhas)}/{len(dados['testes'])} teste(s) passaram. A próxima rodada da Cabeça avalia.")
        return 1 if falhas else 0

    if args.comando in ("stage", "propostas"):
        pilha = stage.itens(quadro, raiz, mapa)
        if not pilha:
            print("Stage vazio: nenhuma proposta esperando o CEO.")
        for i in pilha:
            aviso = f"  conflita com {', '.join(i['conflitos'])}" if i["conflitos"] else ""
            print(f"{i['posicao']}. {i['lacuna']}  versão {i['versao']}  testes {i['testes']}  {i['area']:<22} {i['titulo']}{aviso}")
        if pilha:
            print("Detalhes em stage/PILHA.md e propostas/<lacuna>/parecer.md.")
        return 0

    if args.comando in ("aprovar", "rejeitar"):
        try:
            l = quadro.lacuna(args.lacuna)
            if l.status != "aguardando-aprovacao":
                raise ErroDeQuadro(f"{l.id} está em '{l.status}': só se decide proposta que está no stage.")
            if args.comando == "aprovar":
                quadro.mover(l.id, "feito", args.motivo, agora.isoformat())
                mensagem = f"CEO aprovou a proposta {l.id} (versão {l.versao}). O Sentinel continua intocado até ele pedir a aplicação."
            else:
                quadro.mover(l.id, "devolvida", args.motivo, agora.isoformat(), versao_vetada=l.versao)
                mensagem = f"CEO rejeitou a proposta {l.id} (versão {l.versao}): volta para {l.agente}."
        except ErroDeQuadro as erro:
            print(f"ERRO {erro}")
            return 2
        _registrar_decisao(raiz, quadro, mapa, agora, "aprovada" if args.comando == "aprovar" else "vetado", mensagem, args.motivo)
        print(mensagem)
        return 0

    if args.comando == "rodada":
        relatorio = Rodada(raiz, args.executar, agora).rodar()
        relatorio.pop("estado")
        print(json.dumps(relatorio, ensure_ascii=False, indent=2))
        return 0

    if args.comando == "escritorio":
        foto = _ler(raiz / "estado/estado.json")
        if foto is None:
            # Antes da primeira rodada executada: o escritório mostra o quadro como está (sem onda, sem eventos).
            foto = estado.montar_do_quadro(quadro, mapa, [], [], agora, stage.itens(quadro, raiz, mapa),
                                           config.get("trabalhadores_por_area", 1))
            print("Sem estado/estado.json: escritório montado direto do quadro.")
        escritorio.gerar(foto, raiz / "escritorio/modelo.html", raiz / "escritorio/index.html")
        print("escritorio/index.html gerado.")
        return 0

    if args.comando == "portoes":
        res = portoes.ResultadoDaProposta.de_dict(_ler(args.arquivo))
        vetos = portoes.avaliar(res, mapa, config["portoes"])
        if vetos:
            _imprimir_vetos(vetos)
            return 1
        pend = portoes.pendencias(res)
        print(f"PORTÕES OK: {res.lacuna} pode ir para a aprovação do João." + (f" Sem número: {', '.join(pend)}." if pend else ""))
        return 0

    return 2


if __name__ == "__main__":
    sys.exit(main())
