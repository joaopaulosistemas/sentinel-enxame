"""Peneira: o enxame testa várias ideias, mas só as melhores chegam ao stage do CEO.

Proposta que passa nos portões não vai direto para o João: entra na peneira (`na-peneira`). A cada rodada a Cabeça
dá uma nota de mérito (0 a 100, só com dados objetivos da proposta) e decide:

1. **Disputa.** Lacunas com o mesmo `disputa` são variantes da mesma ideia: só a de maior nota passa; as outras são
   descartadas. A disputa só se decide quando todas as variantes entregaram (ou passou `espera_max_horas`).
2. **Nota mínima.** Abaixo de `merito_minimo` a proposta não sobe ao stage.
3. **Vagas.** Das que sobram, sobem as melhores, até `vagas_por_rodada` (e até caber no limite do stage).
4. **Validade.** Quem fica `validade_horas` na peneira sem subir é descartada; o João pode trazê-la de volta ao backlog.

Descartar não apaga nada: a proposta continua em `propostas/L-NNN/` e `descartada → backlog` reabre a ideia.
Nada aqui escreve no Sentinel.
"""
from __future__ import annotations

from dataclasses import dataclass, field
from datetime import datetime, timedelta

from . import patch as lerpatch
from . import portoes

FERRAMENTA_DA_CI = "ci-opengrep"  # Opengrep com --taint-intrafile, como a CI do Sentinel mede

PADRAO = {
    "ativa": True,
    "merito_minimo": 40,
    "vagas_por_rodada": 3,
    "espera_max_horas": 48,
    "validade_horas": 96,
    "pesos": {
        "base": 30,                # testes passaram e portões ok (condição para entrar na peneira)
        "prova_vermelha": 20,      # o teste novo falhou sem a mudança
        "ganho_recall": 4,         # por ponto de recall de validação ganho (teto 20)
        "queda_falso_positivo": 8, # por ponto de falso positivo a menos (teto 20)
        "prioridade": 4,           # (5 - prioridade) * peso; prioridade 1 vale mais
        "patch_pequeno": 10,       # até 100 linhas de código fora de testes (5 até 250)
        "ganho_so_local": 0.5,     # fator do ganho de recall/falso positivo medido fora da ferramenta da CI
        "por_excecao": -10,
        "por_nao_verificado": -2,  # teto de -10
        "por_pendencia": -3,
        "por_aviso_sensivel": -5,
    },
}


@dataclass
class Merito:
    lacuna: str
    nota: float
    razoes: list[str] = field(default_factory=list)

    def para_dict(self) -> dict:
        return {"lacuna": self.lacuna, "nota": self.nota, "razoes": self.razoes}


def configurar(config: dict | None) -> dict:
    cfg = {**PADRAO, **(config or {})}
    cfg["pesos"] = {**PADRAO["pesos"], **((config or {}).get("pesos") or {})}
    return cfg


def pontuar(lacuna, dados: dict, patch: str | None, mapa=None, pesos: dict | None = None) -> Merito:
    """Nota de 0 a 100 com as razões escritas, para o João ver por que a proposta ficou onde ficou."""
    p = {**PADRAO["pesos"], **(pesos or {})}
    resultado = _resultado(dados, patch)
    razoes, nota = [], float(p["base"])
    razoes.append(f"+{p['base']} testes e portões ok")

    def soma(pontos: float, texto: str) -> None:
        nonlocal nota
        if pontos:
            nota += pontos
            razoes.append(f"{pontos:+g} {texto}")

    if resultado.prova_vermelha:
        soma(p["prova_vermelha"], "prova vermelha (o teste novo falha sem a mudança)")
    # Só o que a ferramenta da CI mede conta inteiro: a medição local já deu número que a CI não confirmou (L-076).
    fator = 1.0 if dados.get("medido_com") == FERRAMENTA_DA_CI else p["ganho_so_local"]
    aviso = "" if fator == 1.0 else f" (medido local, vale {fator:g} até medir com {FERRAMENTA_DA_CI})"
    r_antes, r_depois = resultado.recall_validacao_antes, resultado.recall_validacao_depois
    if r_antes is not None and r_depois is not None and r_depois > r_antes:
        soma(min(20, round((r_depois - r_antes) * p["ganho_recall"] * fator, 1)),
             f"recall de validação subiu {r_depois - r_antes:.1f} ponto(s){aviso}")
    f_antes, f_depois = resultado.falso_positivo_antes, resultado.falso_positivo_depois
    if f_antes is not None and f_depois is not None and f_depois < f_antes:
        soma(min(20, round((f_antes - f_depois) * p["queda_falso_positivo"] * fator, 1)),
             f"falso positivo caiu {f_antes - f_depois:.1f} ponto(s){aviso}")
    soma((5 - min(5, max(1, lacuna.prioridade))) * p["prioridade"], f"prioridade {lacuna.prioridade}")
    if patch is not None:
        linhas = lerpatch.linhas_de_codigo(patch)
        if linhas <= 100:
            soma(p["patch_pequeno"], f"patch pequeno ({linhas} linhas de código)")
        elif linhas <= 250:
            soma(p["patch_pequeno"] / 2, f"patch médio ({linhas} linhas de código)")
    soma(len(resultado.excecoes) * p["por_excecao"], f"{len(resultado.excecoes)} exceção(ões) de portão justificada(s)")
    soma(max(-10, len(dados.get("nao_verificado") or []) * p["por_nao_verificado"]),
         f"{len(dados.get('nao_verificado') or [])} item(ns) declarado(s) sem verificar")
    pendencias = portoes.pendencias(resultado)
    soma(len(pendencias) * p["por_pendencia"], f"{len(pendencias)} métrica(s)/prova(s) sem número")
    if mapa is not None:
        avisos = {m for a in dados.get("arquivos", []) for m in mapa.sinais(a)}
        soma(len(avisos) * p["por_aviso_sensivel"], f"{len(avisos)} aviso(s) de arquivo sensível")
    return Merito(lacuna.id, max(0.0, min(100.0, round(nota, 1))), razoes)


def _resultado(dados: dict, patch: str | None):
    from . import proposta  # evita ciclo de importação
    return proposta.resultado(dados, patch)


@dataclass
class Decisao:
    sobe: list[str] = field(default_factory=list)
    descarta: list[tuple[str, str]] = field(default_factory=list)  # (lacuna, motivo)
    espera: dict[str, str] = field(default_factory=dict)  # lacuna -> motivo


def _desde(lacuna, status: str, agora: datetime) -> datetime:
    """Quando a lacuna entrou no status (sem registro, conta como agora: nunca expira por falta de data)."""
    em = next((h["em"] for h in reversed(lacuna.historico) if h.get("para") == status), None)
    return _naive(datetime.fromisoformat(em), agora) if em else agora


def decidir(quadro, meritos: dict[str, Merito], cfg: dict, agora: datetime, vagas_do_stage: int | None = None) -> Decisao:
    """Quem sobe, quem é descartada e quem espera. `meritos` tem a nota de cada lacuna `na-peneira`."""
    d = Decisao()
    candidatas = [l for l in quadro.por_status("na-peneira") if l.id in meritos]
    espera_max = timedelta(hours=cfg["espera_max_horas"])
    validade = timedelta(hours=cfg["validade_horas"])
    ativas = {"backlog", "planejada", "em-andamento", "devolvida"}
    elegiveis = []
    descartadas = set()

    grupos: dict[str, list] = {}
    for l in candidatas:
        if l.disputa:
            grupos.setdefault(l.disputa, []).append(l)
    for nome, membros in grupos.items():
        irmas = [o for o in quadro.lacunas if o.disputa == nome]
        ja_decidida = next((o for o in irmas if o.status in ("aguardando-aprovacao", "feito")), None)
        if ja_decidida:  # a disputa já tem vencedora com o João: chegar depois não adianta
            for l in membros:
                d.descarta.append((l.id, f"disputa {nome} já decidida: {ja_decidida.id} está com o CEO"))
                descartadas.add(l.id)
            continue
        faltam = [o.id for o in irmas if o.status in ativas]
        mais_antiga = min(_desde(l, "na-peneira", agora) for l in membros)
        if faltam and agora - mais_antiga < espera_max:
            for l in membros:
                d.espera[l.id] = f"disputa {nome}: esperando {', '.join(faltam)}"
            descartadas.update(l.id for l in membros)  # fora da fila geral até a disputa decidir
            continue
        vencedora = sorted(membros, key=lambda l: (-meritos[l.id].nota, l.prioridade, l.id))[0]
        for l in membros:
            if l is vencedora:
                continue
            d.descarta.append((l.id, f"perdeu a disputa {nome} para {vencedora.id} "
                                     f"(nota {meritos[l.id].nota:g} contra {meritos[vencedora.id].nota:g})"))
            descartadas.add(l.id)
        descartadas.discard(vencedora.id)
        elegiveis.append(vencedora)

    for l in candidatas:
        if l.id in descartadas or l.disputa:
            continue
        elegiveis.append(l)

    elegiveis.sort(key=lambda l: (-meritos[l.id].nota, l.prioridade, l.id))
    vagas = cfg["vagas_por_rodada"] if vagas_do_stage is None else min(cfg["vagas_por_rodada"], vagas_do_stage)
    for l in elegiveis:
        nota = meritos[l.id].nota
        if nota < cfg["merito_minimo"]:
            motivo = f"nota {nota:g} abaixo do mínimo {cfg['merito_minimo']}"
        elif vagas <= 0:
            motivo = "sem vaga no stage nesta rodada"
        else:
            vagas -= 1
            d.sobe.append(l.id)
            continue
        if agora - _desde(l, "na-peneira", agora) >= validade:
            d.descarta.append((l.id, f"{motivo}; passou da validade de {cfg['validade_horas']}h na peneira"))
        else:
            d.espera[l.id] = motivo
    return d


def _naive(momento: datetime, referencia: datetime) -> datetime:
    """Compara datas com e sem fuso sem quebrar: o histórico do quadro sempre grava com fuso."""
    if momento.tzinfo is None and referencia.tzinfo is not None:
        return momento.replace(tzinfo=referencia.tzinfo)
    return momento


def escrever(quadro, meritos: dict[str, Merito], decisao: Decisao, cfg: dict, raiz, quando: str) -> None:
    """`stage/PENEIRA.md` (o ranking, para o João ler) e `propostas/L-NNN/merito.md` (as razões de cada nota)."""
    from pathlib import Path
    raiz = Path(raiz)
    na_peneira = [l for l in quadro.lacunas if l.id in meritos and (l.status == "na-peneira" or l.id in decisao.sobe)]
    na_peneira.sort(key=lambda l: (-meritos[l.id].nota, l.id))
    linhas = ["# Peneira: ideias testadas pelo enxame", "",
              f"Atualizado em {quando}. Só as melhores sobem ao stage: nota mínima {cfg['merito_minimo']}, "
              f"até {cfg['vagas_por_rodada']} por rodada. Variantes com o mesmo nome de disputa competem entre si.", ""]
    if not na_peneira:
        linhas.append("Nenhuma proposta esperando na peneira.")
    for n, l in enumerate(na_peneira, 1):
        m = meritos[l.id]
        destino = ("sobe ao stage agora" if l.id in decisao.sobe else decisao.espera.get(l.id, "espera a próxima rodada"))
        linhas.append(f"{n}. **{l.id}** · nota {m.nota:g} · {l.titulo} ({l.area})"
                      + (f" · disputa {l.disputa}" if l.disputa else "") + f" → {destino}")
    descartadas = quadro.por_status("descartada")
    if descartadas:
        linhas += ["", "## Descartadas (a proposta fica em `propostas/`; `quadro mover L-NNN backlog` reabre a ideia)", ""]
        for l in descartadas:
            motivo = next((h["motivo"] for h in reversed(l.historico) if h.get("para") == "descartada"), "")
            linhas.append(f"- {l.id} · {l.titulo}: {motivo}")
    (raiz / "stage").mkdir(parents=True, exist_ok=True)
    (raiz / "stage/PENEIRA.md").write_text("\n".join(linhas) + "\n", encoding="utf-8")
    for id_lacuna, m in meritos.items():
        pasta = raiz / "propostas" / id_lacuna
        if pasta.exists():
            (pasta / "merito.md").write_text(
                f"# Mérito de {id_lacuna} (versão {quadro.lacuna(id_lacuna).versao}): {m.nota:g} de 100\n\n"
                + "\n".join(f"- {r}" for r in m.razoes) + "\n", encoding="utf-8")
