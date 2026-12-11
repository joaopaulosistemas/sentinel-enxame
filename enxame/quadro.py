"""Quadro kanban de lacunas, com ondas funcionando como sprints.

O Sentinel é intocável: a onda existe só aqui. Uma lacuna termina como proposta (patch + testes + métricas) em
`propostas/L-NNN/`, que o João aprova (`feito`) ou rejeita (`devolvida`).
"""
from __future__ import annotations

import json
from dataclasses import asdict, dataclass, field
from datetime import datetime, timezone
from pathlib import Path

TRANSICOES = {
    "backlog": {"planejada", "bloqueada"},
    "planejada": {"em-andamento", "backlog", "bloqueada"},
    "em-andamento": {"aguardando-aprovacao", "na-peneira", "devolvida", "backlog", "bloqueada"},
    "na-peneira": {"aguardando-aprovacao", "descartada", "devolvida"},  # a peneira escolhe quem vai ao CEO
    "aguardando-aprovacao": {"feito", "devolvida"},
    "devolvida": {"aguardando-aprovacao", "na-peneira", "backlog", "bloqueada"},
    "bloqueada": {"backlog"},  # não dá para rodar (ex.: Maven fora do proxy): não segura área nem onda; volta pelo backlog
    "descartada": {"backlog"},  # a ideia perdeu a peneira; o João pode trazê-la de volta
    "feito": {"devolvida"},  # só pela CI real: `reabrir` exige subida com veredito "não vale"
}
SEGURAM_ARQUIVOS = {"planejada", "em-andamento", "devolvida", "na-peneira", "aguardando-aprovacao"}  # até o merge do João
OCUPADAS = {"planejada", "em-andamento", "devolvida"}  # no stage, a área fica livre: o enxame segue
NO_STAGE_OU_FEITA = {"aguardando-aprovacao", "feito", "na-peneira", "descartada"}  # nenhuma depende mais do trabalhador


class ErroDeQuadro(ValueError):
    pass


def _agora() -> str:
    return datetime.now(timezone.utc).isoformat()


@dataclass
class Lacuna:
    id: str
    titulo: str
    area: str
    eixo: str = ""
    prioridade: int = 3
    status: str = "backlog"
    onda: int | None = None
    agente: str | None = None
    versao: str | None = None  # versão (hash do patch) da proposta que está com o João
    versao_vetada: str | None = None  # versão devolvida; só uma versão nova volta a ser avaliada
    historico: list[dict] = field(default_factory=list)
    depende_de: list[str] = field(default_factory=list)  # propostas que precisam estar aprovadas (feito) antes
    arquivos_previstos: list[str] = field(default_factory=list)  # arquivos/pastas que a lacuna deve tocar (a Cabeça declara)
    disputa: str | None = None  # variantes da mesma ideia levam o mesmo nome: só a de maior mérito vai ao CEO
    merito: float | None = None  # nota da peneira (0 a 100) da versão atual
    devolucoes: int = 0  # versões devolvidas pelos portões (uma lacuna já devolvida não gera nova entrada no histórico)


@dataclass
class Onda:
    numero: int
    status: str = "aberta"  # aberta ou fechada; não existe branch no Sentinel
    aberta_em: str = ""
    fechada_em: str | None = None


def _limpar_dependencias(deps) -> list[str]:
    """Dependência em branco (`--depende-de ""`) nunca fica `feito` e travava a lacuna para sempre (L-051, 10/12)."""
    return [d.strip() for d in deps or [] if d and d.strip()]


def _migrar_lacuna(l: dict) -> dict:
    """Quadro do tempo dos PRs: `pr` some, `sha_vetado` não vale como versão de patch e `revisao` vira aprovação."""
    l = {k: v for k, v in l.items() if k not in ("pr", "sha_vetado")}
    l["depende_de"] = _limpar_dependencias(l.get("depende_de"))
    if l.get("status") == "revisao":
        l["status"] = "aguardando-aprovacao"
    return l


def _migrar_onda(o: dict) -> dict:
    o = {k: v for k, v in o.items() if k not in ("branch", "pr_main")}
    if o.get("status") == "fechando":
        o["status"] = "aberta"
    return o


class Quadro:
    def __init__(self, lacunas: list[Lacuna] | None = None, ondas: list[Onda] | None = None):
        self.lacunas = lacunas or []
        self.ondas = ondas or []

    # ---------- persistência ----------
    @classmethod
    def carregar(cls, caminho: Path) -> "Quadro":
        caminho = Path(caminho)
        if not caminho.exists():
            return cls()
        dados = json.loads(caminho.read_text(encoding="utf-8"))
        return cls([Lacuna(**_migrar_lacuna(l)) for l in dados.get("lacunas", [])],
                   [Onda(**_migrar_onda(o)) for o in dados.get("ondas", [])])

    def para_dict(self) -> dict:
        return {"ondas": [asdict(o) for o in self.ondas], "lacunas": [asdict(l) for l in self.lacunas]}

    def salvar(self, caminho: Path) -> None:
        caminho = Path(caminho)
        caminho.parent.mkdir(parents=True, exist_ok=True)
        caminho.write_text(json.dumps(self.para_dict(), ensure_ascii=False, indent=2) + "\n", encoding="utf-8")

    # ---------- lacunas ----------
    def lacuna(self, id_lacuna: str) -> Lacuna:
        for l in self.lacunas:
            if l.id == id_lacuna:
                return l
        raise ErroDeQuadro(f"Lacuna {id_lacuna} não existe.")

    def proximo_id(self) -> str:
        numeros = [int(l.id.split("-")[1]) for l in self.lacunas if l.id.startswith("L-") and l.id[2:].isdigit()]
        return f"L-{(max(numeros) + 1) if numeros else 1:03d}"

    def adicionar(self, titulo: str, area: str, areas_validas, eixo: str = "", prioridade: int = 3,
                  quando: str | None = None) -> Lacuna:
        if area not in areas_validas:
            raise ErroDeQuadro(f"A área '{area}' não existe no mapa de áreas.")
        if not 1 <= int(prioridade) <= 5:
            raise ErroDeQuadro("Prioridade vai de 1 (maior) a 5.")
        if not titulo.strip():
            raise ErroDeQuadro("A lacuna precisa de um título.")
        nova = Lacuna(self.proximo_id(), titulo.strip(), area, eixo, int(prioridade))
        nova.historico.append({"em": quando or _agora(), "de": None, "para": "backlog", "motivo": "criada"})
        self.lacunas.append(nova)
        return nova

    def mover(self, id_lacuna: str, para: str, motivo: str = "", quando: str | None = None, **campos) -> Lacuna:
        l = self.lacuna(id_lacuna)
        if para not in TRANSICOES:
            raise ErroDeQuadro(f"Status '{para}' não existe.")
        if para not in TRANSICOES[l.status]:
            raise ErroDeQuadro(f"{l.id}: não pode ir de '{l.status}' para '{para}'.")
        if para == "bloqueada" and not motivo.strip():
            raise ErroDeQuadro(f"{l.id}: bloquear exige o motivo (o que falta para a lacuna rodar).")
        l.historico.append({"em": quando or _agora(), "de": l.status, "para": para, "motivo": motivo})
        l.status = para
        if para == "backlog":
            l.onda, l.agente, l.versao, l.versao_vetada, l.merito = None, None, None, None, None
        elif para == "bloqueada":
            l.onda, l.agente = None, None  # solta a vaga da área e sai da onda
        for chave, valor in campos.items():
            setattr(l, chave, valor)
        return l

    def por_status(self, status: str) -> list[Lacuna]:
        return [l for l in self.lacunas if l.status == status]

    # ---------- ondas ----------
    def onda_atual(self) -> Onda | None:
        abertas = [o for o in self.ondas if o.status == "aberta"]
        return abertas[-1] if abertas else None

    def abrir_onda(self, quando: str | None = None) -> Onda:
        if self.onda_atual():
            raise ErroDeQuadro(f"A onda {self.onda_atual().numero} ainda não foi fechada.")
        numero = (max((o.numero for o in self.ondas), default=0)) + 1
        onda = Onda(numero, "aberta", quando or _agora())
        self.ondas.append(onda)
        return onda

    def lacunas_da_onda(self, numero: int) -> list[Lacuna]:
        return [l for l in self.lacunas if l.onda == numero]

    def onda_pronta_para_fechar(self, onda: Onda) -> bool:
        lacunas = self.lacunas_da_onda(onda.numero)
        return onda.status == "aberta" and bool(lacunas) and all(l.status in NO_STAGE_OU_FEITA for l in lacunas)

    # ---------- planejamento ----------
    def areas_ocupadas(self) -> set[str]:
        return {l.area for l in self.lacunas if l.status in OCUPADAS}

    def vagas_ocupadas(self) -> dict[str, list[str]]:
        """Por área, os agentes (vagas) com lacuna em curso."""
        ocupadas: dict[str, list[str]] = {}
        for l in self.lacunas:
            if l.status in OCUPADAS:
                ocupadas.setdefault(l.area, []).append(l.agente or "")
        return ocupadas

    def planejar(self, vagas: int, onda: Onda, por_area: int = 1) -> list[dict]:
        """Escolhe lacunas do backlog por prioridade, até `por_area` trabalhadores por área e `vagas` no total.

        Cada escolha leva a vaga livre de menor número da área: `trabalhador-<área>-<n>`. Duas pessoas da mesma área
        nunca mexem nos mesmos arquivos ao mesmo tempo: quem barra é a reivindicação (veto de sobreposição).
        """
        ocupadas = self.vagas_ocupadas()
        livres = max(0, vagas - sum(len(v) for v in ocupadas.values()))
        feitas = {l.id for l in self.lacunas if l.status == "feito"}
        candidatas = sorted((l for l in self.por_status("backlog") if set(_limpar_dependencias(l.depende_de)) <= feitas),
                            key=lambda l: (l.prioridade, l.id))  # quem depende de proposta ainda no stage espera o CEO
        escolhidas: list[dict] = []
        seguros = [a for l in self.lacunas if l.status in SEGURAM_ARQUIVOS for a in l.arquivos_previstos]
        for l in candidatas:
            if len(escolhidas) >= livres:
                break
            if any(_se_tocam(a, b) for a in l.arquivos_previstos for b in seguros):
                continue  # mexe no que outra lacuna ainda segura: espera, em vez de vetar na reivindicação ou quebrar na CI
            da_area = ocupadas.setdefault(l.area, [])
            if len(da_area) >= por_area:
                continue
            vaga = next(n for n in range(1, por_area + 1) if nome_da_vaga(l.area, n) not in da_area)
            agente = nome_da_vaga(l.area, vaga)
            da_area.append(agente)
            seguros.extend(l.arquivos_previstos)
            escolhidas.append({"lacuna": l.id, "titulo": l.titulo, "area": l.area, "onda": onda.numero, "agente": agente,
                               "copia": f"trabalho/{l.id}", "proposta": f"propostas/{l.id}"})
        return escolhidas


def _se_tocam(a: str, b: str) -> bool:
    """Dois caminhos conflitam se são o mesmo ou se um é pasta do outro ('pac' não é pasta de 'pacotes/x')."""
    a, b = a.strip("/"), b.strip("/")
    return a == b or a.startswith(b + "/") or b.startswith(a + "/")


def nome_da_vaga(area: str, numero: int) -> str:
    return f"trabalhador-{area}-{numero}"
