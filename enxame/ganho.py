"""Ganho medido: o que cada proposta aprovada fez com os números do Sentinel, lido da CI da `main` (só leitura).

Até 11/12 nenhuma proposta tinha veredito e ~90% chegavam sem recall/falso positivo: o enxame provava correção por teste
verde, mas não ganho. Aqui o "antes" é a CI do commit pai da mesclagem e o "depois" a CI do commit da mesclagem
(`enxame: L-NNN ... (#PR)`), que o job `Métricas para o enxame` do Sentinel publica numa anotação. Cada lacuna ganha o
mesmo veredito da subida (`vale`, `neutro`, `nao-vale`) ou `sem-numero` quando a CI não rodou naquele commit.

Também aponta proposta do stage que já está na main (o João mesclou direto). Isso é só aviso: aprovar continua sendo
`python -m enxame aprovar`, digitado pelo João.
"""
from __future__ import annotations

import json
import re
from collections import Counter
from pathlib import Path

from . import proposta, subida
from .gh import ErroGh, GitHub

TITULO = re.compile(r"^enxame: (L-\d{3,})\b")
PR = re.compile(r"\(#(\d+)\)\s*$")
CAMPOS = ("recall_validacao", "falso_positivo", "duplicacao_pct")


def commits_da_main(gh: GitHub, branch: str = "main", paginas: int = 5) -> list[dict]:
    """Commits da main, do mais novo para o mais velho: {sha, pai, titulo, lacuna, pr, em}."""
    lista: list[dict] = []
    for pagina in range(1, paginas + 1):
        commits = gh._api(f"commits?sha={branch}&per_page=100&page={pagina}") or []
        for c in commits:
            primeira = ((c.get("commit") or {}).get("message") or "").splitlines()[:1]
            titulo = primeira[0] if primeira else ""
            m, pr = TITULO.match(titulo), PR.search(titulo)
            pais = c.get("parents") or [{}]
            lista.append({"sha": c["sha"], "pai": pais[0].get("sha"), "titulo": titulo, "lacuna": m.group(1) if m else None,
                          "pr": int(pr.group(1)) if pr else None, "em": ((c.get("commit") or {}).get("committer") or {}).get("date")})
        if len(commits) < 100:
            break
    return lista


def mesclagens(gh: GitHub, branch: str = "main", paginas: int = 5) -> dict[str, dict]:
    """Lacuna -> commit da main que a trouxe (o mais recente, se houver dois)."""
    achadas: dict[str, dict] = {}
    for c in commits_da_main(gh, branch, paginas):
        if c["lacuna"] and c["lacuna"] not in achadas:
            achadas[c["lacuna"]] = {"sha": c["sha"], "pai": c["pai"], "pr": c["pr"], "em": c["em"]}
    return achadas


def _delta(antes: dict | None, depois: dict | None) -> dict:
    d = {}
    for campo in CAMPOS:
        a, b = (antes or {}).get(campo), (depois or {}).get(campo)
        if isinstance(a, (int, float)) and isinstance(b, (int, float)):
            d[campo] = round(b - a, 2)
    return d


def medir(gh: GitHub, quadro, limites: dict, branch: str = "main", paginas: int = 5, janela: int = 40) -> dict:
    """Mede por lote: mesclagens seguidas cancelam a CI dos commits do meio, então o antes é a última CI verde com
    métricas abaixo da mesclagem e o depois a primeira acima. Commits de fora do enxame no intervalo são listados."""
    commits = commits_da_main(gh, branch, paginas)  # índice 0 = mais novo
    cache: dict[int, tuple] = {}

    def medido(i: int):
        if i not in cache:
            try:
                m, ci = gh.metricas_do_sha(commits[i]["sha"])
            except ErroGh:
                m, ci = None, None
            cache[i] = (m, ci) if m is not None and ci and ci.get("conclusao") == "success" else None
        return cache[i]

    status = {l.id: l.status for l in quadro.lacunas}
    vistas: set[str] = set()
    lotes: dict[tuple, dict] = {}
    por_lacuna: list[dict] = []
    for i in range(len(commits) - 1, -1, -1):  # do mais velho para o mais novo
        c = commits[i]
        if not c["lacuna"] or c["lacuna"] in vistas or status.get(c["lacuna"]) != "feito":
            continue
        vistas.add(c["lacuna"])
        depois_i = next((j for j in range(i, max(-1, i - janela), -1) if medido(j)), None)
        antes_i = next((j for j in range(i + 1, min(len(commits), i + 1 + janela)) if medido(j)), None)
        chave = (antes_i, depois_i)
        if chave not in lotes:
            lote = {"id": f"lote-{len(lotes) + 1}", "lacunas": [], "outros": []}
            if antes_i is None or depois_i is None:
                lote.update(veredito="sem-numero", ganhos=[], motivos=["a CI da main não publicou métricas verdes perto dessa mesclagem"],
                            antes=None, depois=None, delta={})
            else:
                antes, _ = medido(antes_i)
                depois, ci = medido(depois_i)
                v = subida.veredito(antes, depois, ci, limites)
                lote.update(veredito=v["veredito"], ganhos=v.get("ganhos", []), motivos=v.get("motivos", []), antes=antes,
                            depois=depois, delta=_delta(antes, depois), antes_sha=commits[antes_i]["sha"],
                            depois_sha=commits[depois_i]["sha"])
                lote["outros"] = [f"{x['sha'][:10]} {x['titulo'][:70]}" for x in commits[depois_i:antes_i] if not x["lacuna"]]
            lotes[chave] = lote
        lote = lotes[chave]
        lote["lacunas"].append(c["lacuna"])
        por_lacuna.append({"lacuna": c["lacuna"], "sha": c["sha"], "pr": c["pr"], "em": c["em"], "lote": lote["id"],
                           "veredito": lote["veredito"]})
    lista_lotes = list(lotes.values())
    for lote in lista_lotes:
        lote["isolado"] = len(lote["lacunas"]) == 1 and not lote["outros"]
    ja_na_main = [{"lacuna": c["lacuna"], "sha": c["sha"], "pr": c["pr"]} for c in commits
                  if c["lacuna"] and status.get(c["lacuna"]) == "aguardando-aprovacao"]
    ja_na_main = sorted({x["lacuna"]: x for x in ja_na_main}.values(), key=lambda x: x["lacuna"])
    medidos = [l for l in lista_lotes if l["antes"] and l["depois"]]
    acumulado = {}
    if medidos:
        primeiro, ultimo = medidos[0]["antes"], medidos[-1]["depois"]
        for campo in CAMPOS:
            a, b = primeiro.get(campo), ultimo.get(campo)
            if isinstance(a, (int, float)) and isinstance(b, (int, float)):
                acumulado[campo] = {"antes": a, "depois": b, "delta": round(b - a, 2)}
    return {"lacunas": por_lacuna, "lotes": lista_lotes, "contagem": dict(Counter(l["veredito"] for l in lista_lotes)),
            "no_stage_ja_na_main": ja_na_main, "acumulado": acumulado}


NOMES = {"recall_validacao": "recall (validação)", "falso_positivo": "falso positivo", "duplicacao_pct": "duplicação"}


def provas(raiz: Path, lacunas: list[str]) -> dict:
    """Ganho que o benchmark não enxerga: quantas mescladas têm teste que falhava antes da mudança (`prova_vermelha`)."""
    sem = [i for i in lacunas if not (proposta.carregar(raiz, i) or {}).get("prova_vermelha")]
    return {"total": len(lacunas), "com_prova": len(lacunas) - len(sem), "sem_prova": sem}


def resumo_para_o_escritorio(raiz: Path) -> dict | None:
    caminho = Path(raiz) / "estado/ganho.json"
    if not caminho.exists():
        return None
    r = json.loads(caminho.read_text(encoding="utf-8"))
    if not r.get("prova"):
        return None
    return {"total": r["prova"]["total"], "com_prova": r["prova"]["com_prova"], "lotes": r.get("contagem", {})}


def relatorio(r: dict, quando: str) -> str:
    linhas = [f"# Ganho medido pela CI da main do Sentinel ({quando[:16].replace('T', ' ')} UTC)", "",
              "Por lote: mesclagens seguidas cancelam a CI dos commits do meio, então o antes é a última CI verde com",
              "métricas antes da leva e o depois a primeira depois dela. Só leitura no GitHub.", ""]
    c = r["contagem"]
    linhas.append(f"**Vereditos por lote:** {c.get('vale', 0)} vale, {c.get('neutro', 0)} neutro, {c.get('nao-vale', 0)} não vale, "
                  f"{c.get('sem-numero', 0)} sem número ({len(r['lotes'])} lote(s), {len(r['lacunas'])} lacuna(s) aprovadas achadas na main).")
    if r.get("prova"):
        p = r["prova"]
        linhas += ["", f"**Defeitos com prova:** {p['com_prova']} de {p['total']} mescladas tinham teste que falhava antes "
                   "e passa com a mudança (registro da proposta, não da CI da main)."]
        if p["sem_prova"]:
            linhas.append("Sem prova registrada: " + ", ".join(p["sem_prova"]) + ".")
    if r["acumulado"]:
        linhas += ["", "**Acumulado** (antes do primeiro lote medido até depois do último):"]
        for campo, v in r["acumulado"].items():
            linhas.append(f"- {NOMES[campo]}: {v['antes']:.1f} → {v['depois']:.1f} ({v['delta']:+.1f} ponto(s))")
    if r["no_stage_ja_na_main"]:
        linhas += ["", "**No stage, mas já na main** (aguardando o João confirmar com `aprovar`):"]
        linhas += [f"- {x['lacuna']}: PR #{x['pr']} ({x['sha'][:10]})" for x in r["no_stage_ja_na_main"]]
    linhas += ["", "| Lote | Lacunas | Veredito | Δ recall | Δ falso positivo | Nota |", "|---|---|---|---|---|---|"]
    for l in r["lotes"]:
        d = l["delta"]
        fmt = lambda k: f"{d[k]:+.1f}" if k in d else "—"
        nota = "; ".join(l["ganhos"] or l["motivos"])
        if l["outros"]:
            nota += f" (inclui {len(l['outros'])} commit(s) de fora do enxame)"
        linhas.append(f"| {l['id']} | {', '.join(l['lacunas'])} | {l['veredito']} | {fmt('recall_validacao')} | "
                      f"{fmt('falso_positivo')} | {nota} |")
    outros = [(l["id"], o) for l in r["lotes"] for o in l["outros"]]
    if outros:
        linhas += ["", "Commits de fora do enxame dentro dos lotes (o ganho do lote também é deles):"]
        linhas += [f"- {lid}: {o}" for lid, o in outros]
    return "\n".join(linhas) + "\n"


def gravar(raiz: Path, r: dict, quando: str) -> None:
    raiz = Path(raiz)
    (raiz / "estado").mkdir(parents=True, exist_ok=True)
    (raiz / "melhorias").mkdir(parents=True, exist_ok=True)
    (raiz / "estado/ganho.json").write_text(json.dumps({"medido_em": quando, **r}, ensure_ascii=False, indent=2) + "\n",
                                            encoding="utf-8")
    (raiz / "melhorias/GANHO.md").write_text(relatorio(r, quando), encoding="utf-8")


def lotes_neutros_seguidos(raiz: Path) -> int:
    """Quantos lotes medidos, do mais novo para trás, deram 'neutro' em sequência (para na primeira vitória)."""
    caminho = raiz / "estado/ganho.json"
    if not caminho.exists():
        return 0
    try:
        lotes = json.loads(caminho.read_text(encoding="utf-8")).get("lotes", [])
    except ValueError:
        return 0
    n = 0
    for lote in reversed([l for l in lotes if l.get("veredito") != "sem-numero"]):
        if lote.get("veredito") != "neutro":
            break
        n += 1
    return n
