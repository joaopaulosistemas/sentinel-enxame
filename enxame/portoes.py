"""Portões que a Cabeça confere em cada proposta antes de ela ir para a aprovação do João.

Veto devolve a proposta ao trabalhador. Métrica que não pôde ser medida na sessão não é veto: vira pendência escrita no
parecer, porque quem decide é o João e ele precisa ver o que ficou sem número.
"""
from __future__ import annotations

from dataclasses import dataclass, field

from . import patch as lerpatch
from .areas import MapaDeAreas
from .reivindicacoes import Veto


@dataclass
class ResultadoDaProposta:
    lacuna: str
    agente: str
    area: str
    testes_ok: bool
    arquivos_alterados: list[str]
    recall_validacao_antes: float | None
    recall_validacao_depois: float | None
    falso_positivo_antes: float | None
    falso_positivo_depois: float | None
    regras_sem_teste: list[str] | None
    duplicacao_pct: float | None
    patch: str | None = None  # texto do mudanca.patch; só a Cabeça passa (o Verificador cego não vê o patch)
    excecoes: dict = field(default_factory=dict)  # código do veto -> justificativa escrita pelo trabalhador
    prova_vermelha: bool | None = None  # o teste novo falhou sem a mudança (declarado no propor)

    @classmethod
    def de_dict(cls, d: dict) -> "ResultadoDaProposta":
        return cls(
            lacuna=str(d["lacuna"]),
            agente=d["agente"],
            area=d["area"],
            testes_ok=bool(d["testes_ok"]),
            arquivos_alterados=list(d["arquivos_alterados"]),
            recall_validacao_antes=_numero(d.get("recall_validacao_antes")),
            recall_validacao_depois=_numero(d.get("recall_validacao_depois")),
            falso_positivo_antes=_numero(d.get("falso_positivo_antes")),
            falso_positivo_depois=_numero(d.get("falso_positivo_depois")),
            regras_sem_teste=list(d["regras_sem_teste"]) if d.get("regras_sem_teste") is not None else None,
            duplicacao_pct=_numero(d.get("duplicacao_pct")),
            patch=d.get("patch"),
            excecoes=dict(d.get("excecoes") or {}),
            prova_vermelha=d.get("prova_vermelha"),
        )

    def para_dict(self) -> dict:
        return dict(self.__dict__)


def _numero(valor) -> float | None:
    return None if valor is None else float(valor)


# Caminhos em que um patch pode plantar execução (configuração de agente, hooks, manifestos): o clone é código não
# confiável (relatório de dez/2026, item 4). Patch que toca um deles só passa com exceção escrita e o João avalia.
# Workflows de CI ficam de fora de propósito: já pedem a segunda leitura do Verificador (`mapa.sinais`).
CAMINHOS_SENSIVEIS = (".claude/", ".mcp.json", ".vscode/", ".cursor/", ".husky/", ".githooks/", ".gitmodules", ".npmrc")
ARQUIVOS_SENSIVEIS = ("package.json", "package-lock.json", "pnpm-lock.yaml", "yarn.lock", "pom.xml", "build.gradle",
                      "requirements.txt")

METRICAS = ("recall_validacao_antes", "recall_validacao_depois", "falso_positivo_antes",
            "falso_positivo_depois", "regras_sem_teste", "duplicacao_pct")


def pendencias(pr: ResultadoDaProposta) -> list[str]:
    """Métricas sem número e provas que faltam: não vetam, mas o João vê no parecer."""
    faltas = [nome for nome in METRICAS if getattr(pr, nome) is None]
    muda_codigo = any(not lerpatch.eh_teste(a) for a in pr.arquivos_alterados)
    if muda_codigo and not pr.prova_vermelha:
        faltas.append("prova_vermelha")  # ninguém mostrou o teste novo falhando sem a mudança
    return faltas


def caminhos_sensiveis(arquivos: list[str], limites: dict | None = None) -> list[str]:
    """Arquivos do patch em caminho sensível. `limites['caminhos_sensiveis']` (lista) substitui o padrão."""
    pastas = tuple((limites or {}).get("caminhos_sensiveis") or CAMINHOS_SENSIVEIS)
    achados = []
    for a in arquivos:
        c = "/" + a.replace("\\", "/")
        if any(("/" + p.lstrip("/")) in c if p.endswith("/") else c.endswith("/" + p.lstrip("/")) for p in pastas) \
                or c.rsplit("/", 1)[-1] in ARQUIVOS_SENSIVEIS:
            achados.append(a)
    return achados


def avaliar(pr: ResultadoDaProposta, mapa: MapaDeAreas, limites: dict) -> list[Veto]:
    vetos: list[Veto] = []
    if not pr.testes_ok:
        vetos.append(Veto("testes-falharam", f"{pr.lacuna}: os testes da proposta falharam ou não foram rodados."))
    if not pr.arquivos_alterados:
        vetos.append(Veto("proposta-vazia", f"{pr.lacuna}: a proposta não altera nenhum arquivo."))

    for arquivo in pr.arquivos_alterados:
        if mapa.eh_proibido(arquivo):
            vetos.append(Veto("caminho-proibido", f"{pr.lacuna} alterou {arquivo}, que nenhum agente pode tocar."))
        elif mapa.eh_quente(arquivo):
            vetos.append(Veto("arquivo-quente", f"{pr.lacuna} alterou {arquivo}, que só a Cabeça mexe (e só com aprovação do João)."))
        elif pr.area not in mapa.donos(arquivo):
            vetos.append(Veto("fora-da-area", f"{pr.lacuna} alterou {arquivo}, fora da área '{pr.area}'."))

    if pr.recall_validacao_antes is not None and pr.recall_validacao_depois is not None:
        queda = pr.recall_validacao_antes - pr.recall_validacao_depois
        if queda > limites["queda_max_recall_validacao_pontos"]:
            vetos.append(Veto("recall-caiu", f"{pr.lacuna}: recall de validação caiu {queda:.1f} pontos."))

    if pr.falso_positivo_antes is not None and pr.falso_positivo_depois is not None:
        aumento = pr.falso_positivo_depois - pr.falso_positivo_antes
        # Tolerância curta: até `falso_positivo_tolerado_com_recall_pontos` de FP passa se o recall subiu pelo menos o mesmo.
        ganho_recall = (pr.recall_validacao_depois - pr.recall_validacao_antes
                        if pr.recall_validacao_antes is not None and pr.recall_validacao_depois is not None else 0.0)
        tolerado = aumento <= limites.get("falso_positivo_tolerado_com_recall_pontos", 0.0) and ganho_recall >= aumento
        if aumento > limites["aumento_max_falso_positivo_pontos"] and not tolerado:
            vetos.append(Veto("falso-positivo-subiu", f"{pr.lacuna}: falso positivo subiu {aumento:.1f} pontos."))

    sensiveis = caminhos_sensiveis(pr.arquivos_alterados, limites)
    if sensiveis:
        vetos.append(Veto("caminho-sensivel-no-patch", f"{pr.lacuna} toca caminho sensível ({', '.join(sensiveis)}): configuração "
                          "de agente, hook ou manifesto. Se for legítimo, declare `--excecao caminho-sensivel-no-patch=...`."))

    if pr.regras_sem_teste:
        vetos.append(Veto("regra-sem-teste", f"{pr.lacuna}: regras sem caso positivo e negativo: {', '.join(pr.regras_sem_teste)}."))

    if pr.duplicacao_pct is not None and pr.duplicacao_pct > limites["duplicacao_max_pct"]:
        vetos.append(Veto("codigo-duplicado", f"{pr.lacuna}: duplicação de {pr.duplicacao_pct:.1f}% (limite {limites['duplicacao_max_pct']}%)."))

    if pr.patch is not None:
        vetos += _vetos_do_patch(pr, limites)

    return [v for v in vetos if not (pr.excecoes.get(v.codigo) or "").strip()]


def _vetos_do_patch(pr: ResultadoDaProposta, limites: dict) -> list[Veto]:
    vetos = []
    fracos = lerpatch.testes_enfraquecidos(pr.patch)
    if fracos:
        vetos.append(Veto("teste-existente-alterado", f"{pr.lacuna} enfraquece testes ({'; '.join(fracos)}). "
                          "Se for legítimo, declare a exceção com justificativa em `propor --excecao teste-existente-alterado=...`."))
    teto = limites.get("linhas_max_patch_codigo")
    linhas = lerpatch.linhas_de_codigo(pr.patch)
    if teto is not None and linhas > teto:
        vetos.append(Veto("proposta-grande", f"{pr.lacuna} mexe em {linhas} linhas de código fora de testes (limite {teto}). "
                          "Divida a lacuna ou declare a exceção (`--excecao proposta-grande=...`) para mudança mecânica."))
    return vetos
