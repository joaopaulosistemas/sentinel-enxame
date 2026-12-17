"""Linha de comando usada pela Cabeça e pela CI.

    python -m enxame reivindicar exemplos/reivindicacao-ok.json
    python -m enxame liberar R-0001
    python -m enxame recolher
    python -m enxame portoes exemplos/pr-ok.json
    python -m enxame extrair-regras ../sentinel
    python -m enxame conferir-areas ../sentinel
    python -m enxame quadro adicionar --titulo "..." --area regras-precisao [--eixo precisao] [--prioridade 2] [--depende-de L-001]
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
    python -m enxame leituras [--de AAAA-MM-DD] [--ate AAAA-MM-DD] [--json]   economia do hook de leitura direcionada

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

from . import aplicacao, copia, escritorio, estado, extrair_regras, ganho, leituras, log, peneira, portoes, proposta, prs, reivindicacoes, retro, stage, subida, verificacao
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


def _vetos_da_lacuna(nova: Reivindicacao, quadro: Quadro, ativas: list[Reivindicacao] | None = None) -> list[Veto]:
    if not nova.lacuna_id:
        return []
    try:
        lacuna = quadro.lacuna(nova.lacuna_id)
    except ErroDeQuadro:
        return [Veto("lacuna-desconhecida", f"A lacuna {nova.lacuna_id} não está no quadro.")]
    if lacuna.area != nova.area:
        return [Veto("lacuna-de-outra-area", f"{lacuna.id} é da área '{lacuna.area}', não de '{nova.area}'.")]
    ampliacao = lacuna.status == "em-andamento" and any(
        a.id == nova.id and a.lacuna_id == nova.lacuna_id for a in (ativas or []))  # mesma reivindicação, mais caminhos
    if lacuna.status not in ("planejada", "devolvida") and not ampliacao:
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
                                   _ler(raiz / "config/enxame.json", {}).get("trabalhadores_por_area", 1),
                                   _ler(raiz / "config/enxame.json", {}).get("intervalo_rodada_minutos"),
                                   retro.resumo_para_o_escritorio(quadro, raiz),
                                   _ler(raiz / "config/enxame.json", {}).get("agenda_rodadas"))
    estado.gravar(foto, raiz / "estado/estado.json")
    stage.escrever(pilha, raiz / "stage/PILHA.md", agora.isoformat())
    if (raiz / "escritorio/modelo.html").exists():
        escritorio.gerar(foto, raiz / "escritorio/modelo.html", raiz / "escritorio/index.html")


# Sem trava: só leem o estado, ou só escrevem na pasta da própria lacuna (preparar e propor demoram: rodam clone e
# testes, e não podem segurar os outros trabalhadores).
SEM_TRAVA = {"leituras", "peneira", "melhorias", "conferir-main", "conferir-areas", "planejar", "stage", "propostas", "portoes", "preparar", "propor", "verificar", "subir", "veredito"}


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
    sb = sub.add_parser("subir", help="sobe uma proposta aprovada ao Sentinel como PR em rascunho (só quando o João mandar)")
    sb.add_argument("lacuna"); sb.add_argument("--executar", action="store_true", help="sem isto, só mostra o plano")
    vd = sub.add_parser("veredito", help="lê a CI do PR da subida e diz se vale a pena")
    vd.add_argument("lacuna"); vd.add_argument("--comentar", action="store_true", help="comenta o veredito no PR")
    v = sub.add_parser("verificar", help="segunda leitura às cegas de uma proposta do stage")
    v.add_argument("lacuna"); v.add_argument("--parecer", choices=verificacao.PARECERES)
    v.add_argument("--motivo", default="")
    v.add_argument("--reexecutar", action="store_true",
                   help="roda de novo os testes da proposta na cópia e veta se o relato do trabalhador não bate")
    c = sub.add_parser("conferir-areas"); c.add_argument("sentinel", type=Path, help="pasta do clone do Sentinel")
    x = sub.add_parser("extrair-regras"); x.add_argument("sentinel", type=Path, help="pasta do clone do Sentinel")
    q = sub.add_parser("quadro"); qs = q.add_subparsers(dest="acao", required=True)
    qa = qs.add_parser("adicionar"); qa.add_argument("--titulo", required=True); qa.add_argument("--area", required=True)
    qa.add_argument("--eixo", default=""); qa.add_argument("--prioridade", type=int, default=3)
    qa.add_argument("--depende-de", action="append", default=[], help="lacuna que precisa estar aprovada antes")
    qa.add_argument("--arquivos", action="append", default=[], help="arquivo ou pasta que a lacuna deve tocar (evita conflito na onda)")
    qa.add_argument("--disputa", default=None, help="nome da disputa: variantes da mesma ideia; só a de maior mérito vai ao CEO")
    qd = qs.add_parser("disputar", help="põe lacunas em disputa: só a de maior mérito chega ao stage"); qd.add_argument("nome")
    qd.add_argument("ids", nargs="+")
    qp = qs.add_parser("prever"); qp.add_argument("id"); qp.add_argument("--arquivos", action="append", required=True)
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
    pr.add_argument("--medido-com", default=None,
                    help="ferramenta que mediu recall/falso positivo; 'ci-opengrep' = a da CI (ganho vale inteiro na peneira)")
    pr.add_argument("--excecao", action="append", default=[], metavar="CODIGO=JUSTIFICATIVA",
                    help="libera um veto (ex.: teste-existente-alterado) com justificativa; o João vê no parecer")
    pr.add_argument("--prova-vermelha", action="append", default=[], metavar="COMANDO",
                    help="comando que tem de FALHAR na cópia (o teste novo sem a mudança)")
    cm = sub.add_parser("conferir-main", help="só leitura: a proposta ainda aplica na main atual do Sentinel (com as dependências antes)?")
    cm.add_argument("lacuna", nargs="*", help="sem argumento: todas as do stage")
    sub.add_parser("stage", aliases=["propostas"])
    gn = sub.add_parser("ganho", help="só leitura no GitHub: o ganho de cada aprovada, medido na CI da main (pai × mesclagem)")
    gn.add_argument("--gravar", action="store_true", help="grava estado/ganho.json e melhorias/GANHO.md")
    gn.add_argument("--paginas", type=int, default=5, help="páginas de 100 commits da main a ler")
    rt = sub.add_parser("retro", help="retrospectiva: mede o ciclo e propõe melhorias ao João (sem --gravar, só mostra)")
    rt.add_argument("--gravar", action="store_true")
    sub.add_parser("melhorias", help="lista as melhorias propostas pela retrospectiva e o efeito das aplicadas")
    mh = sub.add_parser("melhoria", help="o João aplica ou rejeita uma melhoria proposta"); mh.add_argument("acao", choices=["aprovar", "rejeitar"])
    mh.add_argument("id"); mh.add_argument("--motivo", default="")
    sub.add_parser("peneira", help="só leitura: ranking de mérito das propostas que esperam na peneira e quem subiria agora")
    rb = sub.add_parser("reabrir", help="devolve ao trabalhador uma aprovada que a CI do PR reprovou")
    rb.add_argument("lacuna"); rb.add_argument("--motivo", required=True)
    ra = sub.add_parser("reavaliar", help="solta a versão vetada de uma devolvida cujos portões hoje passam (ex.: veto por corrida)")
    ra.add_argument("lacuna")
    ap = sub.add_parser("aprovar"); ap.add_argument("lacuna", nargs="+", help="uma ou mais lacunas do stage"); ap.add_argument("--motivo", default="aprovada pelo João")
    rj = sub.add_parser("rejeitar"); rj.add_argument("lacuna"); rj.add_argument("--motivo", required=True)
    rd = sub.add_parser("rodada"); rd.add_argument("--executar", action="store_true", help="grava o estado (nunca escreve no Sentinel)")
    sub.add_parser("escritorio")
    lt = sub.add_parser("leituras", help="só leitura: tokens e leituras registrados pelo hook de leitura direcionada")
    lt.add_argument("--de"); lt.add_argument("--ate"); lt.add_argument("--json", action="store_true")
    args = p.parse_args(argv)
    if args.comando in SEM_TRAVA:
        return _executar(args)
    with trava_do_estado(args.raiz):
        return _executar(args)


def _executar(args) -> int:

    raiz: Path = args.raiz
    if args.comando == "leituras":
        return leituras.relatorio(raiz, args.de, args.ate, args.json)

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
        vetos = reivindicacoes.avaliar(nova, ativas, mapa, existentes, agora, prazo) + _vetos_da_lacuna(nova, quadro, ativas)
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
                l.depende_de = [d.strip() for d in args.depende_de if d.strip()]
                l.arquivos_previstos = list(args.arquivos)
                l.disputa = args.disputa
                quadro.salvar(caminho_quadro)
                print(f"{l.id} criada no backlog de '{l.area}'." + (f" Disputa {l.disputa}." if l.disputa else ""))
            elif args.acao == "disputar":
                for id_lacuna in args.ids:
                    quadro.lacuna(id_lacuna).disputa = args.nome
                quadro.salvar(caminho_quadro)
                print(f"Disputa {args.nome}: {', '.join(args.ids)}. Só a de maior mérito chega ao stage.")
            elif args.acao == "prever":
                l = quadro.lacuna(args.id)
                l.arquivos_previstos = list(args.arquivos)
                quadro.salvar(caminho_quadro)
                print(f"{l.id}: arquivos previstos = {', '.join(l.arquivos_previstos)}.")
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

    if args.comando == "ganho":
        repo = config["alvo"]["repositorio"]
        resultado = ganho.medir(GitHub(repo), quadro, config["portoes"], config["alvo"].get("branch_base", "main"), args.paginas)
        resultado["prova"] = ganho.provas(raiz, [x["lacuna"] for x in resultado["lacunas"]])
        if args.gravar:
            ganho.gravar(raiz, resultado, agora.isoformat())
        print(ganho.relatorio(resultado, agora.isoformat()))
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
            excecoes = {}
            for item in args.excecao:
                codigo, _, motivo = item.partition("=")
                if not motivo.strip():
                    raise proposta.ErroDeProposta(f"--excecao {codigo}: falta a justificativa (CODIGO=JUSTIFICATIVA).")
                excecoes[codigo.strip()] = motivo.strip()
            dados = proposta.propor(raiz, l, args.teste, antes, depois, args.nao_verificado, agora.isoformat(),
                                    excecoes=excecoes, prova_vermelha=args.prova_vermelha, medido_com=args.medido_com)
        except (ErroDeQuadro, proposta.ErroDeProposta, copia.ErroDeCopia) as erro:
            print(f"ERRO {erro}")
            return 2
        falhas = [t["comando"] for t in dados["testes"] if not t["passou"]]
        print(f"Proposta {dados['lacuna']} versão {dados['versao']}: {len(dados['arquivos'])} arquivo(s), "
              f"{len(dados['testes']) - len(falhas)}/{len(dados['testes'])} teste(s) passaram. A próxima rodada da Cabeça avalia.")
        return 1 if falhas else 0

    if args.comando == "conferir-main":
        alvos = args.lacuna or [l.id for l in quadro.por_status("aguardando-aprovacao")]
        pior = 0
        for id_lacuna in alvos:
            try:
                quadro.lacuna(id_lacuna)
            except ErroDeQuadro as erro:
                print(f"ERRO {erro}")
                return 2
            cadeia = aplicacao.cadeia(quadro, id_lacuna)
            anteriores = [proposta.pasta(raiz, d) / "mudanca.patch" for d in cadeia]
            no_stage = [proposta.pasta(raiz, o.id) / "mudanca.patch" for o in quadro.por_status("aguardando-aprovacao")
                        if o.id != id_lacuna and o.id not in cadeia]
            ok, mensagem = aplicacao.conferir(copia.pasta_da_copia(raiz, id_lacuna), [a for a in anteriores if a.exists()],
                                              proposta.pasta(raiz, id_lacuna) / "mudanca.patch",
                                              config["alvo"].get("branch_base", "main"),
                                              junto=[a for a in no_stage if a.exists()])
            print(f"{id_lacuna}: {'OK' if ok else ('NÃO APLICA' if ok is False else 'não conferida')}: {mensagem}")
            pior = max(pior, 1 if ok is False else 0)
        return pior

    if args.comando == "retro":
        onda = quadro.onda_atual() or (quadro.ondas[-1] if quadro.ondas else None)
        r = retro.retrospectiva(raiz, quadro, config, onda.numero if onda else None, agora.isoformat(), gravar=args.gravar)
        m = r["metricas"]
        print(json.dumps(m, ensure_ascii=False, indent=2))
        for i in r["novas"]:
            print(f"{i.id} [{i.tipo}] {i.titulo}\n    {i.evidencia}" + (f"\n    {i.alvo}: {i.atual} → {i.proposto}" if i.tipo == "config" else f"\n    lição: {i.texto}"))
        print(f"{len(r['novas'])} melhoria(s) nova(s)." + (" Gravado em melhorias/RETRO.md e estado/melhorias.json." if args.gravar else " (use --gravar para guardar)"))
        return 0

    if args.comando == "melhorias":
        itens = retro.Melhorias.carregar(raiz / "estado/melhorias.json").itens
        if not itens:
            print("Nenhuma melhoria ainda: a retrospectiva roda quando uma onda fecha (ou `retro --gravar`).")
        for i in itens:
            mudanca = f"{i.alvo}: {i.atual} → {i.proposto}" if i.tipo == "config" else "lição"
            print(f"{i.id}  {i.status:<9} [{i.tipo}] {i.titulo} ({mudanca})" + (f"  efeito: {i.efeito}" if i.efeito else ""))
        return 0

    if args.comando == "melhoria":
        caminho = raiz / "estado/melhorias.json"
        melhorias = retro.Melhorias.carregar(caminho)
        try:
            item = melhorias.get(args.id)
            if args.acao == "aprovar":
                onda = quadro.onda_atual() or (quadro.ondas[-1] if quadro.ondas else None)
                resumo = retro.aplicar(raiz, item, retro.medir(quadro, raiz), onda.numero if onda else None, agora.isoformat(), args.motivo)
                mensagem = f"João aprovou a melhoria {item.id}: {resumo}."
            else:
                if item.status != "proposta":
                    raise retro.ErroDeMelhoria(f"{item.id} está '{item.status}': só se rejeita melhoria proposta.")
                item.status, item.decidida_em, item.motivo = "rejeitada", agora.isoformat(), args.motivo
                mensagem = f"João rejeitou a melhoria {item.id}: a retrospectiva não a propõe de novo."
        except (KeyError, retro.ErroDeMelhoria) as erro:
            print(f"ERRO {erro.args[0]}")
            return 2
        melhorias.salvar(caminho)
        log.registrar(raiz / "estado/LOG.md", agora.isoformat(), None, mensagem, args.motivo)
        print(mensagem)
        return 0

    if args.comando == "peneira":
        r = Rodada(raiz, False, agora)
        meritos = r.pontuar_peneira()
        if not meritos:
            print("Peneira vazia: nenhuma proposta esperando.")
            return 0
        limite = config.get("stage_max_para_despachar")
        vagas = None if limite is None else max(0, limite - len(quadro.por_status("aguardando-aprovacao")))
        decisao = peneira.decidir(r.quadro, meritos, r.cfg_peneira, agora, vagas)
        for id_lacuna, m in sorted(meritos.items(), key=lambda kv: (-kv[1].nota, kv[0])):
            destino = ("SOBE" if id_lacuna in decisao.sobe else
                       next((f"descartada: {mot}" for i, mot in decisao.descarta if i == id_lacuna), None)
                       or f"espera: {decisao.espera.get(id_lacuna, '')}")
            print(f"{id_lacuna}  nota {m.nota:>5g}  {destino}")
            for razao in m.razoes:
                print(f"    {razao}")
        return 0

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

    if args.comando == "reabrir":
        reg = subida.ler(raiz, args.lacuna)
        try:
            l = quadro.lacuna(args.lacuna)
            if l.status != "feito" or not reg or reg.get("veredito") != "nao-vale":
                raise ErroDeQuadro(f"{args.lacuna}: só se reabre aprovada cuja subida a CI reprovou (rode o veredito antes).")
            quadro.mover(l.id, "devolvida", "CI do PR: " + args.motivo, agora.isoformat(), versao_vetada=l.versao)
        except ErroDeQuadro as erro:
            print(f"ERRO {erro}")
            return 2
        mensagem = f"{l.id} voltou para {l.agente}: a CI do PR #{reg['pr']['numero']} reprovou (versão {l.versao})."
        _registrar_decisao(raiz, quadro, mapa, agora, "vetado", mensagem, args.motivo)
        print(mensagem)
        return 0

    if args.comando == "reavaliar":
        try:
            l = quadro.lacuna(args.lacuna)
            dados = proposta.carregar(raiz, args.lacuna)
            if l.status != "devolvida" or dados is None or l.versao_vetada != dados.get("versao"):
                raise ErroDeQuadro(f"{args.lacuna}: só se reavalia devolvida cuja proposta atual é a versão vetada.")
            vetos = portoes.avaliar(proposta.resultado(dados), mapa, config["portoes"])
            if vetos:
                raise ErroDeQuadro(f"{args.lacuna} ainda tem veto: " + "; ".join(f"[{v.codigo}] {v.mensagem}" for v in vetos))
            l.versao_vetada, l.versao = None, None
        except ErroDeQuadro as erro:
            print(f"ERRO {erro}")
            return 2
        mensagem = f"{l.id}: os portões passam hoje na versão {dados['versao']}; a próxima rodada a leva ao stage."
        _registrar_decisao(raiz, quadro, mapa, agora, "reavaliada", mensagem, "veto anterior era de estado transitório da proposta")
        print(mensagem)
        return 0

    if args.comando in ("aprovar", "rejeitar"):
        for id_lacuna in (args.lacuna if isinstance(args.lacuna, list) else [args.lacuna]):
            try:
                l = quadro.lacuna(id_lacuna)
                if l.status != "aguardando-aprovacao":
                    raise ErroDeQuadro(f"{l.id} está em '{l.status}': só se decide proposta que está no stage.")
                if args.comando == "aprovar":
                    quadro.mover(l.id, "feito", args.motivo, agora.isoformat())
                    mensagem = f"CEO aprovou a proposta {l.id} (versão {l.versao}). Sobe ao Sentinel só quando ele mandar."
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
        leitor = None
        if config.get("ler_prs"):
            leitor = lambda: prs.ler_do_github(GitHub(config["alvo"]["repositorio"]))
        relatorio = Rodada(raiz, args.executar, agora, leitor).rodar()
        relatorio.pop("estado")
        print(json.dumps(relatorio, ensure_ascii=False, indent=2))
        return 0

    if args.comando == "escritorio":
        foto = _ler(raiz / "estado/estado.json")
        if foto is None:
            # Antes da primeira rodada executada: o escritório mostra o quadro como está (sem onda, sem eventos).
            foto = estado.montar_do_quadro(quadro, mapa, [], [], agora, stage.itens(quadro, raiz, mapa),
                                           config.get("trabalhadores_por_area", 1), config.get("intervalo_rodada_minutos"),
                                           agenda=config.get("agenda_rodadas"))
            print("Sem estado/estado.json: escritório montado direto do quadro.")
        foto.update(retro.resumo_para_o_escritorio(quadro, raiz))  # peneira e melhorias sempre frescas
        foto["ganho"] = ganho.resumo_para_o_escritorio(raiz)
        escritorio.gerar(foto, raiz / "escritorio/modelo.html", raiz / "escritorio/index.html")
        print("escritorio/index.html gerado.")
        return 0

    if args.comando == "subir":
        repo = config["alvo"]["repositorio"]
        try:
            ordem = subida.cadeia(quadro, args.lacuna)
        except (ErroDeQuadro, subida.ErroDeSubida) as erro:
            print(f"ERRO {erro}")
            return 2
        print(f"Plano: branch {subida.branch_de(args.lacuna)} a partir da main de {repo}, com {', '.join(ordem)}; "
              "PR em rascunho para a main. O enxame nunca faz merge.")
        abertos = sorted(k for k, v in prs.carregar(raiz).items()
                         if v.get("estado") == "rascunho" and k not in ordem)
        if abertos:
            print(f"AVISO: já há PR do enxame sem mesclar ({', '.join(abertos)}). Mesclar um por vez deixa a CI da main atribuir o "
                  "ganho a cada lacuna; vários juntos viram um lote misturado.")
        if not args.executar:
            print("Seco: nada foi escrito. Rode com --executar quando o João mandar subir.")
            return 0
        try:
            info = subida.montar_branch(raiz, quadro, args.lacuna, repo, config.get("assinatura_commit", []))
            subida.empurrar(info)
            gh = subida.escrita_da_subida(subida.gh_real, repo)
            l = quadro.lacuna(args.lacuna)
            pr = subida.pr_existente(gh, repo, info["branch"]) or subida.abrir_pr(
                gh, repo, info, f"enxame: {l.id} {l.titulo}"[:100],
                f"Proposta {l.id} do sentinel-enxame, aprovada pelo João.\n\nCommits: {', '.join(info['aplicadas'])}"
                + (f" (já na main: {', '.join(info['ja_na_main'])})" if info["ja_na_main"] else "")
                + ".\n\nO enxame comenta aqui o veredito da CI. **O merge é do João; o enxame nunca faz merge.**\n\n"
                "🤖 Generated with [Claude Code](https://claude.com/claude-code)")
        except (subida.ErroDeSubida, copia.ErroDeCopia) as erro:
            print(f"ERRO {erro}")
            return 2
        registro = {k: info[k] for k in ("lacuna", "branch", "base", "head", "aplicadas", "ja_na_main")}
        registro.update(pr=pr, em=agora.isoformat(), veredito="aguardando")
        subida.gravar(raiz, registro)
        log.registrar(raiz / "estado/LOG.md", agora.isoformat(), None, f"{args.lacuna} subiu ao Sentinel: PR #{pr['numero']} em rascunho.", pr["url"])
        print(f"{args.lacuna} subiu: {pr['url']} (rascunho). Depois da CI: python -m enxame veredito {args.lacuna} --comentar")
        return 0

    if args.comando == "veredito":
        repo = config["alvo"]["repositorio"]
        reg = subida.ler(raiz, args.lacuna)
        if reg is None:
            print(f"ERRO {args.lacuna} ainda não subiu.")
            return 2
        gh = subida.escrita_da_subida(subida.gh_real, repo)
        try:
            ci = subida.ci_do_commit(gh, repo, reg["head"])
            leitor = GitHub(repo)
            depois = leitor.metricas_do_commit(reg["head"])
            antes, origem = leitor.metricas_da_branch(config["alvo"]["branch_base"]), "última CI verde da main"
        except (subida.ErroDeSubida, ErroGh, ValueError) as erro:
            print(f"ERRO {erro}")
            return 2
        if not antes:
            antes, origem = (proposta.carregar(raiz, args.lacuna) or {}).get("metricas_antes"), "medido pelo trabalhador na cópia"
        res = subida.veredito(antes, depois, ci, config["portoes"])
        reg.update(veredito=res["veredito"], detalhe=res, ci=ci, verificado_em=agora.isoformat())
        texto = subida.comentario(args.lacuna, res, reg["head"], origem)
        print(texto)
        if args.comentar and res["veredito"] != "aguardando" and reg.get("comentado_em_head") != reg["head"]:
            try:
                gh(["api", "-X", "POST", f"repos/{repo}/issues/{reg['pr']['numero']}/comments", "-f", f"body={texto}"])
                reg["comentado_em_head"] = reg["head"]
            except subida.ErroDeSubida as erro:
                print(f"ERRO ao comentar: {erro}")
        subida.gravar(raiz, reg)
        return {"vale": 0, "neutro": 0, "aguardando": 3, "infra": 3}.get(res["veredito"], 1)

    if args.comando == "verificar":
        dados = proposta.carregar(raiz, args.lacuna)
        if dados is None:
            print(f"ERRO {args.lacuna} não tem proposta.")
            return 2
        vetos = portoes.avaliar(proposta.resultado(dados), mapa, config["portoes"])
        print(f"{dados['lacuna']} versão {dados['versao']}: {len(dados['arquivos'])} arquivo(s), "
              f"{sum(t['passou'] for t in dados['testes'])}/{len(dados['testes'])} teste(s) passaram.")
        for a in dados["arquivos"]:
            print(f"- {a}" + "".join(f" [atenção: {s}]" for s in mapa.sinais(a)))
        print("Métricas depois: " + json.dumps(dados.get("metricas_depois") or {}, ensure_ascii=False))
        for o in verificacao.checagens(dados):
            print(f"! {o}")
        if args.reexecutar:
            novos, notas = verificacao.reexecutar(raiz, dados)
            vetos += novos
            for n in notas:
                print(f"! {n}")
            if not novos and not notas:
                print("Reexecutei os testes na cópia: o relato do trabalhador bate.")
        for v in vetos:
            print(f"VETO [{v.codigo}] {v.mensagem}")
        if args.parecer is None:
            print("Só leitura. Para registrar: --parecer ok, --parecer vetou --motivo \"...\" ou --parecer incerto --motivo \"...\".")
            return 0
        try:
            reg = verificacao.registrar(raiz, dados, args.parecer, args.motivo, vetos, agora.isoformat())
        except ValueError as erro:
            print(f"ERRO {erro}")
            return 2
        print(f"Segunda leitura de {reg['lacuna']} registrada: {reg['parecer']}.")
        return 0 if reg["parecer"] == "ok" else 1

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
