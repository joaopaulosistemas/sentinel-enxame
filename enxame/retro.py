"""Retrospectiva: o enxame mede o próprio trabalho e propõe como trabalhar melhor.

Fecha o ciclo de melhoria do time, da Cabeça e das regras da coordenação:

1. **Mede** o que o quadro, o LOG e as subidas já registram (tempo de ciclo, quanto o João demora a decidir, vetos
   por causa, retrabalho, reivindicações recolhidas, vereditos da CI, métricas que faltam nas propostas).
2. **Diagnostica** com limiar e amostra mínima (sem dado suficiente, não propõe nada) e escreve **melhorias** com a
   evidência que as sustenta: ajuste de configuração (só chaves da lista segura) ou lição para os trabalhadores.
3. **Espera o João.** Nenhuma melhoria se aplica sozinha; `melhoria aprovar M-NNN` aplica, e só dentro da lista segura.
   Portões, áreas, permissões e o CLAUDE.md nunca mudam por aqui: isso é decisão do João, à mão.
4. **Confere o efeito.** Cada melhoria de configuração guarda a métrica que ela quer mexer. Nas retrospectivas
   seguintes o efeito é medido; se a métrica piorou, a retro propõe reverter.

Nada aqui escreve no Sentinel.
"""
from __future__ import annotations

import json
import re
from collections import Counter
from dataclasses import asdict, dataclass, field
from datetime import datetime
from pathlib import Path

# O que a retrospectiva pode mudar sozinha (depois do "aprovar" do João). Nada fora desta lista.
CHAVES_SEGURAS = {
    "trabalhadores_ativos": (1, 20),
    "stage_max_para_despachar": (1, 30),
    "prazo_reivindicacao_horas": (2, 48),
    "peneira.merito_minimo": (0, 90),
    "peneira.vagas_por_rodada": (1, 10),
    "peneira.espera_max_horas": (1, 240),
    "peneira.validade_horas": (12, 720),
}
LIMIARES = {
    "amostra_minima": 5,
    "veto_recorrente": 3,           # vezes que o mesmo veto aparece
    "ceo_lento_horas": 24.0,        # latência média do João que pede menos propostas por rodada
    "ceo_rapido_horas": 4.0,
    "recolhidas_pct": 20.0,         # reivindicações recolhidas / despachadas
    "retrabalho_pct": 30.0,
    "neutro_pct": 60.0,
    "nao_vale_pct": 20.0,
    "metrica_ausente_pct": 70.0,
    "piora_pct": 20.0,              # piora relativa que faz a retro propor reverter
    "ondas_para_medir_efeito": 2,
    "evidencia_forte": 30,          # abaixo disto a melhoria sai rotulada "evidência fraca" (relatório de dez/2026)
}
_CODIGO = re.compile(r"^[a-z]+(?:-[a-z]+)*$")
# métrica -> True se menor é melhor
MENOR_MELHOR = {"latencia_ceo_h": True, "ciclo_h": True, "recolhidas_pct": True, "retrabalho_pct": True,
                "nao_vale_pct": True, "neutro_pct": True, "pilha_no_stage": True}


@dataclass
class Melhoria:
    id: str
    tipo: str                    # "config" ou "licao"
    chave: str                   # identifica o problema (não repete proposta nem insiste em rejeitada)
    titulo: str
    evidencia: str
    alvo: str = ""               # config: caminho pontilhado em config/enxame.json; licao: arquivo
    atual: object = None
    proposto: object = None
    texto: str = ""              # licao: o que vai para docs/licoes-aprendidas.md
    metrica: str | None = None   # a métrica que a mudança quer melhorar
    status: str = "proposta"     # proposta, aplicada, rejeitada
    criada_em: str = ""
    decidida_em: str | None = None
    motivo: str = ""
    onda_aplicada: int | None = None
    valor_antes: float | None = None
    efeito: str = ""


# ---------- medir ----------
def _horas(a: str, b: str) -> float:
    return (datetime.fromisoformat(b) - datetime.fromisoformat(a)).total_seconds() / 3600


def _linhas_do_log(caminho: Path) -> list[tuple[str, str, str, str]]:
    caminho = Path(caminho)
    if not caminho.exists():
        return []
    linhas = []
    for linha in caminho.read_text(encoding="utf-8").splitlines():
        partes = [p.strip() for p in linha.strip().strip("|").split(" | ")]
        if len(partes) == 4 and partes[0][:2] == "20":
            linhas.append(tuple(partes))
    return linhas


def _media(valores: list[float]) -> float | None:
    return round(sum(valores) / len(valores), 1) if valores else None


def medir(quadro, raiz: Path) -> dict:
    """Números do trabalho até aqui, só do que já está registrado. `None` = sem amostra."""
    raiz = Path(raiz)
    ciclos, latencias, vetos, causas = [], [], Counter(), Counter()
    comecaram = com_retrabalho = aprovadas_joao = 0
    for l in quadro.lacunas:
        h = [e for e in l.historico if "para" in e]  # há anotações soltas ({'em','nota'}) no histórico
        if any(e["para"] in ("planejada", "em-andamento") for e in h):
            comecaram += 1
        if any(e["para"] == "devolvida" for e in h):
            com_retrabalho += 1
        ini = next((e["em"] for e in h if e["para"] == "planejada"), None)
        fim = next((e["em"] for e in h if e["para"] in ("aguardando-aprovacao", "na-peneira")), None)
        if ini and fim:
            ciclos.append(_horas(ini, fim))
        for n, e in enumerate(h):
            if e["de"] == "aguardando-aprovacao" and e["para"] == "feito":
                aprovadas_joao += 1
            if e["de"] == "aguardando-aprovacao" and e["para"] in ("feito", "devolvida"):
                entrada = next((x["em"] for x in reversed(h[:n]) if x["para"] == "aguardando-aprovacao"), None)
                if entrada:
                    latencias.append(_horas(entrada, e["em"]))
            if e["para"] == "devolvida":
                motivo = e.get("motivo", "")
                tokens = [t.strip() for t in motivo.split(";") if t.strip()]
                if e["de"] == "feito" or motivo.startswith("CI do PR"):
                    causas["ci-do-pr"] += 1
                elif motivo.startswith("segunda leitura"):
                    causas["segunda-leitura"] += 1
                elif tokens and all(_CODIGO.match(t) for t in tokens):
                    causas["portao"] += 1
                    vetos.update(tokens)
                else:
                    causas["rejeicao-do-joao"] += 1
    linhas = _linhas_do_log(raiz / "estado/LOG.md")
    despachadas = sum(1 for _, _, ev, _ in linhas if "despachada para" in ev)
    recolhidas = sum(1 for _, _, ev, _ in linhas if "recolhida" in ev or "voltou ao backlog" in ev)
    entregas = [(ev, evid) for _, _, ev, evid in linhas
                if ev.startswith("Proposta ") and ("entrou no stage" in ev or "entrou na peneira" in ev or "pronta para" in ev)]
    ausentes = Counter(m.strip() for _, evid in entregas if "sem número:" in evid
                       for m in evid.split("sem número:")[1].split(","))
    vereditos = Counter()
    contadas = set()
    for arq in sorted((raiz / "subida").glob("L-*.json")) if (raiz / "subida").exists() else []:
        try:
            v = json.loads(arq.read_text(encoding="utf-8")).get("veredito")
        except (json.JSONDecodeError, OSError):
            continue
        if v in ("vale", "neutro", "nao-vale", "aguardando", "infra"):
            vereditos[v] += 1
            contadas.add(arq.stem)
    try:  # ganho medido na CI da main depois do merge (`python -m enxame ganho --gravar`); a subida tem precedência
        medidas = json.loads((raiz / "estado/ganho.json").read_text(encoding="utf-8")).get("lotes", [])
    except (OSError, json.JSONDecodeError):
        medidas = []
    for x in medidas:  # um lote conta uma vez; a subida de alguma lacuna dele já contou, o lote não conta de novo
        if not contadas & set(x.get("lacunas", [])) and x.get("veredito") in ("vale", "neutro", "nao-vale"):
            vereditos[x["veredito"]] += 1
    medidos = sum(vereditos[k] for k in ("vale", "neutro", "nao-vale"))
    pct = lambda n, d: round(100 * n / d, 1) if d else None
    rejeitadas_joao = causas["rejeicao-do-joao"]
    decididas_joao = aprovadas_joao + rejeitadas_joao
    return {
        # O portão "testes passaram" faz o papel do corretor automático e o João o do mantenedor: a METR mediu cerca de 24
        # pontos entre os dois. Aqui o enxame mede a própria distância: passou nos portões x o João aprovou.
        "aprovadas_joao": aprovadas_joao, "rejeitadas_joao": rejeitadas_joao,
        "aprovacao_joao_pct": pct(aprovadas_joao, decididas_joao), "amostra_decisoes_joao": decididas_joao,
        "lacunas": len(quadro.lacunas),
        "comecaram": comecaram,
        "ciclo_h": _media(ciclos), "amostra_ciclo": len(ciclos),
        "latencia_ceo_h": _media(latencias), "latencia_ceo_max_h": round(max(latencias), 1) if latencias else None,
        "amostra_latencia": len(latencias),
        "pilha_no_stage": len(quadro.por_status("aguardando-aprovacao")),
        "na_peneira": len(quadro.por_status("na-peneira")), "descartadas": len(quadro.por_status("descartada")),
        "retrabalho_pct": pct(com_retrabalho, comecaram),
        "causas_de_devolucao": dict(causas), "vetos_por_codigo": dict(vetos),
        "despachadas": despachadas, "recolhidas": recolhidas, "recolhidas_pct": pct(recolhidas, despachadas),
        "entregas": len(entregas), "metricas_ausentes": dict(ausentes),
        "vereditos": dict(vereditos), "amostra_vereditos": medidos,
        "neutro_pct": pct(vereditos["neutro"], medidos), "nao_vale_pct": pct(vereditos["nao-vale"], medidos),
    }


# ---------- diagnosticar ----------
def _config_get(config: dict, caminho: str):
    atual = config
    for parte in caminho.split("."):
        if not isinstance(atual, dict) or parte not in atual:
            return None
        atual = atual[parte]
    return atual


def diagnosticar(m: dict, config: dict, limiares: dict | None = None) -> list[Melhoria]:
    """Melhorias candidatas (sem id). Sem amostra mínima, a retro não palpita."""
    lim = {**LIMIARES, **(limiares or {})}
    n = lim["amostra_minima"]
    out: list[Melhoria] = []

    def licao(chave, titulo, evidencia, texto, metrica=None):
        out.append(Melhoria("", "licao", chave, titulo, evidencia, alvo="docs/licoes-aprendidas.md", texto=texto, metrica=metrica))

    def ajuste(chave, titulo, evidencia, alvo, proposto, metrica):
        atual = _config_get(config, alvo)
        if atual is not None and proposto != atual and alvo in CHAVES_SEGURAS:
            minimo, maximo = CHAVES_SEGURAS[alvo]
            out.append(Melhoria("", "config", chave, titulo, evidencia, alvo=alvo, atual=atual,
                                proposto=max(minimo, min(maximo, proposto)), metrica=metrica))

    for codigo, vezes in sorted(m["vetos_por_codigo"].items(), key=lambda kv: -kv[1]):
        if vezes >= lim["veto_recorrente"]:
            licao(f"veto:{codigo}", f"Veto '{codigo}' se repete",
                  f"{vezes} devoluções por '{codigo}' até aqui.",
                  f"O veto `{codigo}` já devolveu {vezes} propostas. Antes de `propor`, confira o portão `{codigo}` "
                  "(`python -m enxame portoes <resultado.json>`) e corrija na cópia em vez de entregar para a Cabeça vetar.",
                  "retrabalho_pct")
    if m["comecaram"] >= n and (m["retrabalho_pct"] or 0) >= lim["retrabalho_pct"]:
        licao("retrabalho", "Retrabalho alto",
              f"{m['retrabalho_pct']}% das lacunas começadas voltaram ao trabalhador (limiar {lim['retrabalho_pct']}%).",
              "Retrabalho alto: rode os portões (`portoes`) e o `conferir-main` na cópia antes do `propor`; "
              "uma devolução custa uma rodada inteira.", "retrabalho_pct")
    causas = m["causas_de_devolucao"]
    if causas.get("ci-do-pr", 0) >= 2:
        licao("ci-reprova", "A CI do PR reprova o que passou nos portões",
              f"{causas['ci-do-pr']} aprovadas voltaram porque a CI do PR reprovou.",
              "A CI real reprova o que o harness local aprova. Declare em `--nao-verificado` o que só a CI do Sentinel "
              "prova (Maven, Playwright, build) e prefira reproduzir o comando exato do workflow na cópia.", "nao_vale_pct")
    if m["despachadas"] >= n and (m["recolhidas_pct"] or 0) >= lim["recolhidas_pct"]:
        ajuste("recolhidas", "Muitas reivindicações recolhidas: menos trabalhadores ao mesmo tempo",
               f"{m['recolhidas']} de {m['despachadas']} despachos ({m['recolhidas_pct']}%) voltaram ao backlog sem entrega "
               "(cota esgotada ou trabalhador sumiu).", "trabalhadores_ativos",
               int(_config_get(config, "trabalhadores_ativos") or 0) - 2, "recolhidas_pct")
    if m["amostra_latencia"] >= n and m["latencia_ceo_h"] is not None:
        vagas = _config_get(config, "peneira.vagas_por_rodada")
        if m["latencia_ceo_h"] >= lim["ceo_lento_horas"] and m["pilha_no_stage"] >= 3 and vagas:
            ajuste("ceo-lento", "O João leva muito a decidir: menos propostas por rodada",
                   f"Latência média de decisão {m['latencia_ceo_h']}h (máx {m['latencia_ceo_max_h']}h), "
                   f"{m['pilha_no_stage']} na pilha.", "peneira.vagas_por_rodada", vagas - 1, "latencia_ceo_h")
        elif m["latencia_ceo_h"] <= lim["ceo_rapido_horas"] and m["pilha_no_stage"] <= 1 and m["na_peneira"] >= 2 and vagas:
            ajuste("ceo-rapido", "O João decide rápido e há boas ideias esperando: mais vagas por rodada",
                   f"Latência média {m['latencia_ceo_h']}h, pilha {m['pilha_no_stage']}, {m['na_peneira']} esperando na peneira.",
                   "peneira.vagas_por_rodada", vagas + 1, "pilha_no_stage")
    if m["amostra_vereditos"] >= n:
        if (m["nao_vale_pct"] or 0) >= lim["nao_vale_pct"]:
            ajuste("nao-vale", "A CI reprova muitas subidas: peneira mais exigente",
                   f"{m['nao_vale_pct']}% das subidas medidas ficaram 'não vale' (limiar {lim['nao_vale_pct']}%).",
                   "peneira.merito_minimo", int(_config_get(config, "peneira.merito_minimo") or 0) + 5, "nao_vale_pct")
        if (m["neutro_pct"] or 0) >= lim["neutro_pct"]:
            licao("neutro", "A maioria das subidas é neutra",
                  f"{m['neutro_pct']}% das subidas medidas não mostraram ganho (limiar {lim['neutro_pct']}%).",
                  "A maioria das propostas não mexe em número medido. Prefira lacunas com ganho mensurável "
                  "(recall, falso positivo, duplicação) e declare a métrica esperada na lacuna.", "neutro_pct")
    if m["entregas"] >= n:
        faltando = {nome: vezes for nome, vezes in m["metricas_ausentes"].items()
                    if nome and 100 * vezes / m["entregas"] >= lim["metrica_ausente_pct"]}
        if faltando:  # uma melhoria só: o motivo de fundo é o mesmo (a sessão do trabalhador não consegue medir)
            lista = ", ".join(f"{k} ({v} de {m['entregas']})" for k, v in sorted(faltando.items(), key=lambda kv: -kv[1]))
            licao("metricas-ausentes", "Métricas que quase nunca são medidas",
                  f"Sem número na maioria das {m['entregas']} propostas: {lista}.",
                  f"Estas métricas ficam sem número na maioria das propostas: {', '.join(sorted(faltando))}. "
                  "Ou o trabalhador passa a medi-las (`--metricas-antes/--metricas-depois`), ou a Cabeça deixa de contar com "
                  "elas como critério e a CI do PR (job `metricas-enxame`) vira a medida de verdade.")
    fraca = lim["evidencia_forte"]
    if m["comecaram"] < fraca:  # poucos casos: a retro propõe, o João decide, mas precisa saber que o dado é fraco
        for i in out:
            i.evidencia += f" Evidência fraca: {m['comecaram']} lacuna(s) medida(s), abaixo de {fraca}."
    return out


# ---------- guardar, aplicar, conferir efeito ----------
class Melhorias:
    def __init__(self, itens: list[Melhoria] | None = None):
        self.itens = itens or []

    @classmethod
    def carregar(cls, caminho: Path) -> "Melhorias":
        caminho = Path(caminho)
        if not caminho.exists():
            return cls()
        return cls([Melhoria(**i) for i in json.loads(caminho.read_text(encoding="utf-8")).get("melhorias", [])])

    def salvar(self, caminho: Path) -> None:
        caminho = Path(caminho)
        caminho.parent.mkdir(parents=True, exist_ok=True)
        caminho.write_text(json.dumps({"melhorias": [asdict(i) for i in self.itens]}, ensure_ascii=False, indent=2) + "\n",
                           encoding="utf-8")

    def get(self, id_melhoria: str) -> Melhoria:
        for i in self.itens:
            if i.id == id_melhoria:
                return i
        raise KeyError(f"Melhoria {id_melhoria} não existe.")

    def proximo_id(self) -> str:
        numeros = [int(i.id[2:]) for i in self.itens if i.id.startswith("M-") and i.id[2:].isdigit()]
        return f"M-{(max(numeros, default=0)) + 1:03d}"

    def adicionar_novas(self, candidatas: list[Melhoria], quando: str) -> list[Melhoria]:
        """Só entra o que o João ainda não viu: a mesma chave não volta (nem a rejeitada, nem a aplicada)."""
        vistas = {i.chave for i in self.itens}
        novas = []
        for c in candidatas:
            if c.chave in vistas:
                continue
            c.id, c.criada_em = self.proximo_id(), quando
            self.itens.append(c)
            vistas.add(c.chave)
            novas.append(c)
        return novas

    def propostas(self) -> list[Melhoria]:
        return [i for i in self.itens if i.status == "proposta"]


class ErroDeMelhoria(ValueError):
    pass


def aplicar(raiz: Path, melhoria: Melhoria, metricas: dict, onda: int | None, quando: str, motivo: str = "") -> str:
    """Aplica uma melhoria aprovada pelo João. Config: só a lista segura, e dentro do intervalo permitido."""
    raiz = Path(raiz)
    if melhoria.status != "proposta":
        raise ErroDeMelhoria(f"{melhoria.id} está '{melhoria.status}': só se aprova melhoria proposta.")
    if melhoria.tipo == "config":
        if melhoria.alvo not in CHAVES_SEGURAS:
            raise ErroDeMelhoria(f"{melhoria.id}: '{melhoria.alvo}' não está na lista segura; mude à mão.")
        minimo, maximo = CHAVES_SEGURAS[melhoria.alvo]
        if not (isinstance(melhoria.proposto, (int, float)) and minimo <= melhoria.proposto <= maximo):
            raise ErroDeMelhoria(f"{melhoria.id}: valor {melhoria.proposto!r} fora do intervalo {minimo}..{maximo}.")
        caminho = raiz / "config/enxame.json"
        config = json.loads(caminho.read_text(encoding="utf-8"))
        alvo = config
        *pais, folha = melhoria.alvo.split(".")
        for p in pais:
            alvo = alvo.setdefault(p, {})
        melhoria.atual = alvo.get(folha, melhoria.atual)
        alvo[folha] = melhoria.proposto
        caminho.write_text(json.dumps(config, ensure_ascii=False, indent=2) + "\n", encoding="utf-8")
        resumo = f"{melhoria.alvo}: {melhoria.atual} → {melhoria.proposto}"
    elif melhoria.tipo == "licao":
        destino = raiz / "docs/licoes-aprendidas.md"
        destino.parent.mkdir(parents=True, exist_ok=True)
        if not destino.exists():
            destino.write_text("# Lições aprendidas do enxame\n\nA Cabeça e os trabalhadores leem este arquivo antes de agir. "
                               "Cada lição entrou por uma retrospectiva e foi aprovada pelo João.\n\n", encoding="utf-8")
        with destino.open("a", encoding="utf-8") as f:
            f.write(f"- ({melhoria.id}, {quando[:10]}) {melhoria.texto}\n")
        resumo = f"lição gravada em docs/licoes-aprendidas.md"
    else:
        raise ErroDeMelhoria(f"{melhoria.id}: tipo '{melhoria.tipo}' desconhecido.")
    melhoria.status, melhoria.decidida_em, melhoria.motivo = "aplicada", quando, motivo
    melhoria.onda_aplicada = onda
    melhoria.valor_antes = metricas.get(melhoria.metrica) if melhoria.metrica else None
    return resumo


def conferir_efeitos(melhorias: Melhorias, m: dict, onda: int | None, config: dict, limiares: dict | None = None) -> list[Melhoria]:
    """Mede o efeito das melhorias já aplicadas; a que piorou a métrica gera uma proposta de reverter (config)."""
    lim = {**LIMIARES, **(limiares or {})}
    reversoes = []
    for i in melhorias.itens:
        if i.status != "aplicada" or not i.metrica or i.onda_aplicada is None or onda is None or i.efeito.startswith("revertida"):
            continue
        if onda - i.onda_aplicada < lim["ondas_para_medir_efeito"]:
            continue
        agora, antes = m.get(i.metrica), i.valor_antes
        if agora is None or antes is None:
            i.efeito = "sem dados para medir"
            continue
        menor_melhor = MENOR_MELHOR.get(i.metrica, True)
        piorou_pct = ((agora - antes) if menor_melhor else (antes - agora)) / (abs(antes) or 1) * 100
        if piorou_pct >= lim["piora_pct"]:
            i.efeito = f"piorou: {i.metrica} {antes} → {agora}"
            if i.tipo == "config":
                reversoes.append(Melhoria("", "config", f"reverter:{i.id}", f"Reverter {i.id}: {i.metrica} piorou",
                                          f"{i.metrica} era {antes} e agora é {agora} (onda {i.onda_aplicada} → {onda}).",
                                          alvo=i.alvo, atual=_config_get(config, i.alvo), proposto=i.atual, metrica=i.metrica))
        elif piorou_pct <= -lim["piora_pct"]:
            i.efeito = f"melhorou: {i.metrica} {antes} → {agora}"
        else:
            i.efeito = f"sem mudança relevante: {i.metrica} {antes} → {agora}"
    return reversoes


def escrever(m: dict, melhorias: Melhorias, novas: list[Melhoria], destino: Path, onda: int | None, quando: str) -> None:
    ver = lambda v: "sem amostra" if v is None else v
    pc = lambda v: "sem amostra" if v is None else f"{v}%"
    linhas = [f"# Retrospectiva do enxame (onda {onda if onda is not None else '—'})", "", f"Em {quando}.", "",
              "## O que medimos", "",
              f"- Lacunas: {m['lacunas']} ({m['comecaram']} começadas) · tempo de ciclo médio {ver(m['ciclo_h'])} h "
              f"(amostra {m['amostra_ciclo']})",
              f"- O João decide em média em {ver(m['latencia_ceo_h'])} h (máx {ver(m['latencia_ceo_max_h'])} h); "
              f"{m['pilha_no_stage']} no stage, {m['na_peneira']} na peneira, {m['descartadas']} descartadas",
              f"- Retrabalho: {pc(m['retrabalho_pct'])} das lacunas começadas voltaram; causas: "
              f"{m['causas_de_devolucao'] or 'nenhuma'}",
              f"- Vetos por código: {m['vetos_por_codigo'] or 'nenhum'}",
              f"- O João aprovou {ver(m['aprovacao_joao_pct'])}{'' if m['aprovacao_joao_pct'] is None else '%'} das propostas que decidiu "
              f"({m['aprovadas_joao']} aprovada(s), {m['rejeitadas_joao']} rejeitada(s)): a distância entre passar nos portões "
              "e ser aceita (a METR mediu cerca de 24 pontos entre corretor automático e mantenedor)",
              f"- Reivindicações recolhidas: {m['recolhidas']} de {m['despachadas']} despachos",
              f"- Vereditos da CI: {m['vereditos'] or 'nenhum'} (neutro {pc(m['neutro_pct'])}, não vale {pc(m['nao_vale_pct'])})",
              f"- Métricas sem número nas propostas ({m['entregas']} entregas): {m['metricas_ausentes'] or 'nenhuma'}", ""]
    linhas += ["## Melhorias novas (esperam o João)", ""]
    linhas += [f"- **{i.id}** [{i.tipo}] {i.titulo}. {i.evidencia}"
               + (f" Mudança: `{i.alvo}` {i.atual} → {i.proposto}." if i.tipo == "config" else f" Lição: {i.texto}")
               + f" Decidir: `python -m enxame melhoria aprovar {i.id}` ou `melhoria rejeitar {i.id} --motivo \"...\"`."
               for i in novas] or ["- nenhuma nesta retrospectiva"]
    pendentes = [i for i in melhorias.propostas() if i not in novas]
    if pendentes:
        linhas += ["", "## Ainda esperando o João", ""] + [f"- {i.id}: {i.titulo}" for i in pendentes]
    medidas = [i for i in melhorias.itens if i.status == "aplicada" and i.efeito]
    if medidas:
        linhas += ["", "## Efeito das melhorias aplicadas", ""] + [f"- {i.id} ({i.titulo}): {i.efeito}" for i in medidas]
    destino = Path(destino)
    destino.parent.mkdir(parents=True, exist_ok=True)
    destino.write_text("\n".join(linhas) + "\n", encoding="utf-8")


def retrospectiva(raiz: Path, quadro, config: dict, onda: int | None, quando: str, gravar: bool = True) -> dict:
    """Mede, confere o efeito do que já foi aplicado, diagnostica e (se `gravar`) guarda as melhorias novas."""
    raiz = Path(raiz)
    cfg = config.get("retro") or {}
    limiares = {k: v for k, v in cfg.items() if k in LIMIARES}
    m = medir(quadro, raiz)
    melhorias = Melhorias.carregar(raiz / "estado/melhorias.json")
    candidatas = conferir_efeitos(melhorias, m, onda, config, limiares) + diagnosticar(m, config, limiares)
    novas = melhorias.adicionar_novas(candidatas, quando)
    if gravar:
        melhorias.salvar(raiz / "estado/melhorias.json")
        escrever(m, melhorias, novas, raiz / "melhorias/RETRO.md", onda, quando)
    return {"metricas": m, "novas": novas, "melhorias": melhorias}


def resumo_para_o_escritorio(quadro, raiz: Path) -> dict:
    """O que o escritório mostra da peneira e das melhorias (só leitura, sem dados sensíveis)."""
    espera = sorted(quadro.por_status("na-peneira"), key=lambda l: (-(l.merito or 0), l.id))
    descartadas = quadro.por_status("descartada")
    itens = Melhorias.carregar(Path(raiz) / "estado/melhorias.json").itens
    motivo = lambda l: next((h.get("motivo", "") for h in reversed(l.historico) if h.get("para") == "descartada"), "")
    return {
        "peneira": {
            "esperando": [{"lacuna": l.id, "titulo": l.titulo, "area": l.area, "nota": l.merito, "disputa": l.disputa} for l in espera],
            "descartadas": [{"lacuna": l.id, "titulo": l.titulo, "motivo": motivo(l)} for l in descartadas][-5:],
            "total_descartadas": len(descartadas),
        },
        "melhorias": {
            "propostas": [{"id": i.id, "tipo": i.tipo, "titulo": i.titulo, "evidencia": i.evidencia} for i in itens if i.status == "proposta"],
            "aplicadas": [{"id": i.id, "titulo": i.titulo, "efeito": i.efeito or "ainda sem medição"} for i in itens if i.status == "aplicada"][-5:],
        },
    }
