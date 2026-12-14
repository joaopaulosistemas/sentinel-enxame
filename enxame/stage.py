"""Stage: a pilha de propostas que passaram nos portões e esperam o CEO (o João) aprovar.

O enxame não para por causa da pilha: proposta no stage libera a área do trabalhador e a onda fecha com as lacunas
no stage. Cada rodada regrava `stage/PILHA.md` (para ler) e a lista `stage` do estado (para o escritório).

Como todas as propostas partem da `main` do Sentinel e nenhuma é aplicada sozinha, duas propostas que mexem no mesmo
arquivo vão conflitar na hora de aplicar. O stage não veta isso; ele avisa em `conflitos`, para o CEO decidir a ordem.
"""
from __future__ import annotations

from pathlib import Path

from . import portoes, proposta, verificacao
from .prs import carregar as carregar_prs

MAX_RESUMO = 110


def resumo(titulo: str) -> str:
    """A frase do cartão: o que muda, sem a evidência que vem depois de ': '."""
    frase = titulo.split(": ", 1)[0].strip()
    return frase if len(frase) <= MAX_RESUMO else frase[:MAX_RESUMO - 1].rstrip() + "…"


def _entrou_em(lacuna) -> str:
    return next((h["em"] for h in reversed(lacuna.historico) if h.get("para") == "aguardando-aprovacao"), "")


def itens(quadro, raiz: Path, mapa=None, prs: dict | None = None) -> list[dict]:
    """Propostas no stage, da mais antiga para a mais nova."""
    pilha = []
    prs = carregar_prs(raiz) if prs is None else prs
    for l in sorted(quadro.por_status("aguardando-aprovacao"), key=lambda x: (_entrou_em(x), x.id)):
        dados = proposta.carregar(raiz, l.id) or {}
        resultado = proposta.resultado(dados) if dados else None
        testes = dados.get("testes", [])
        pilha.append({
            "lacuna": l.id,
            "titulo": l.titulo,
            "resumo": resumo(l.titulo),
            "pr": prs.get(l.id),
            "area": l.area,
            "agente": l.agente,
            "onda": l.onda,
            "versao": l.versao,
            "entrou_em": _entrou_em(l),
            "arquivos": dados.get("arquivos", []),
            "testes": f"{sum(1 for t in testes if t['passou'])}/{len(testes)}",
            "metricas_depois": dados.get("metricas_depois", {}),
            "pendencias": portoes.pendencias(resultado) if resultado else [],
            "nao_verificado": dados.get("nao_verificado", []),
            "conflitos": [],
            "avisos": sorted({f"{a}: {m}" for a in dados.get("arquivos", []) for m in (mapa.sinais(a) if mapa else [])}),
        })
    for item in pilha:
        meus = set(item["arquivos"])
        item["conflitos"] = [o["lacuna"] for o in pilha if o is not item and meus & set(o["arquivos"])]
    for n, item in enumerate(pilha, 1):
        item["posicao"] = n
        item["segunda_leitura"] = verificacao.situacao(raiz, item)
    return pilha


_LEITURA = {"nao-precisa": "não precisa (nada sensível)", "pendente": "pendente: espere antes de aprovar",
            "ok": "ok", "incerto": "incerta: o Verificador não conseguiu conferir tudo (veja verificacao.json)", "vetou": "vetou (volta ao trabalhador na próxima rodada)"}


def escrever(pilha: list[dict], destino: Path, quando: str) -> None:
    linhas = ["# Stage: propostas esperando o CEO", "",
              f"Atualizado em {quando}. {len(pilha)} proposta(s) na pilha, da mais antiga para a mais nova.", "",
              "Aprovar não muda o Sentinel: o patch só é aplicado quando o CEO pedir.", ""]
    if not pilha:
        linhas.append("Pilha vazia.")
    for item in pilha:
        m = item["metricas_depois"] or {}
        linhas += [
            f"## {item['posicao']}. {item['lacuna']} · {item['titulo']}", "",
            f"- Área: {item['area']} · agente: {item['agente']} · onda {item['onda']} · versão {item['versao']}",
            f"- Entrou no stage: {item['entrou_em']}",
            "- No Sentinel: " + (f"PR #{item['pr']['numero']} ({item['pr']['estado']})" if item.get("pr") else "sem PR"),
            f"- Arquivos ({len(item['arquivos'])}): " + ", ".join(f"`{a}`" for a in item["arquivos"]),
            f"- Testes que passaram: {item['testes']}",
            f"- Depois: recall de validação {m.get('recall_validacao')}, falso positivo {m.get('falso_positivo')}, "
            f"duplicação {m.get('duplicacao_pct')}",
            "- Sem número: " + (", ".join(item["pendencias"]) or "nenhuma"),
            "- Conflita com: " + (", ".join(item["conflitos"]) or "nenhuma outra proposta do stage"),
            "- Atenção: " + ("; ".join(item.get("avisos", [])) or "nada sensível"),
            "- Segunda leitura do Verificador: " + _LEITURA.get(item.get("segunda_leitura"), "não pedida"),
            f"- Detalhes: `propostas/{item['lacuna']}/parecer.md` e `mudanca.patch`",
            f"- Decidir: `python -m enxame aprovar {item['lacuna']}` ou "
            f"`python -m enxame rejeitar {item['lacuna']} --motivo \"...\"`", "",
        ]
    destino = Path(destino)
    destino.parent.mkdir(parents=True, exist_ok=True)
    destino.write_text("\n".join(linhas).rstrip() + "\n", encoding="utf-8")
