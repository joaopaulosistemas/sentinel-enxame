"""Uma rodada da Cabeça: recolher, onda, avaliar propostas, fechar onda, planejar e gravar.

O Sentinel é intocável: a rodada não escreve no GitHub. A onda existe só no quadro; o trabalho de cada lacuna chega
como proposta em `propostas/L-NNN/`, a Cabeça passa os portões e a proposta aprovada nos portões vai para o stage, a
pilha do CEO (o João). O enxame não espera o CEO: a área fica livre e a onda fecha com as lacunas no stage.

Seca por padrão: sem `executar=True`, nada é gravado nos arquivos de estado; o relatório mostra o que seria feito.
"""
from __future__ import annotations

import json
from datetime import datetime, timedelta, timezone
from pathlib import Path

from . import aplicacao, copia, escritorio, estado, ganho, log, peneira, portoes, proposta, prs, reivindicacoes, retro, stage, verificacao
from .areas import MapaDeAreas
from .gh import ErroGh
from .quadro import Quadro
from .reivindicacoes import Reivindicacao, Veto


class Rodada:
    def __init__(self, raiz: Path, executar: bool = False, agora: datetime | None = None, leitor_prs=None):
        self.raiz = Path(raiz)
        self.leitor_prs = leitor_prs  # função que lê os PRs no GitHub; None = vale o que já está em estado/prs.json
        self.prs: dict[str, dict] = prs.carregar(self.raiz)
        self.prs_nao_lidos = ""
        self.executar = executar
        self.agora = agora or datetime.now(timezone.utc)
        self.config = json.loads((self.raiz / "config/enxame.json").read_text(encoding="utf-8"))
        self.mapa = MapaDeAreas.carregar(self.raiz / "config/areas.json")
        self.quadro = Quadro.carregar(self.raiz / "estado/quadro.json")
        caminho = self.raiz / "estado/reivindicacoes.json"
        brutas = json.loads(caminho.read_text(encoding="utf-8"))["ativas"] if caminho.exists() else []
        self.reivs = [Reivindicacao.de_dict(r) for r in brutas]
        self.eventos: list[dict] = []
        self.despachar: list[dict] = []
        self.cacar: list[str] = []  # áreas livres sem lacuna planejável: a Cabeça manda caçadores (só leitura)
        self.caca_pedida: dict[str, str] = {}
        self.pareceres: list[tuple[dict, list, list[str]]] = []
        self.cfg_peneira = peneira.configurar(self.config.get("peneira"))
        self.meritos: dict[str, peneira.Merito] = {}
        self.decisao_peneira = peneira.Decisao()

    @property
    def quando(self) -> str:
        return self.agora.isoformat()

    def _evento(self, tipo: str, mensagem: str, evidencia: str = "") -> None:
        onda = self.quadro.onda_atual()
        self.eventos.append({"em": self.quando, "onda": onda.numero if onda else None, "tipo": tipo,
                             "mensagem": mensagem, "evidencia": evidencia})

    # ---------- passos ----------
    def recolher(self) -> None:
        prazo = self.config["prazo_reivindicacao_horas"]
        for r in reivindicacoes.expiradas(self.reivs, self.agora, prazo):
            self.reivs.remove(r)
            if r.lacuna_id:
                l = self.quadro.lacuna(r.lacuna_id)
                if l.status in ("em-andamento", "planejada", "devolvida"):
                    self.quadro.mover(l.id, "backlog", f"reivindicação {r.id} sem sinal de vida", self.quando)
            self._evento("recolhida", f"Reivindicação {r.id} de {r.agente} recolhida: sem sinal de vida há mais de {prazo}h.")
        for l in self.quadro.por_status("planejada"):
            desde = datetime.fromisoformat(l.historico[-1]["em"])
            sem_reiv = not any(r.lacuna_id == l.id for r in self.reivs)
            if sem_reiv and self.agora - desde > timedelta(hours=prazo):
                self.quadro.mover(l.id, "backlog", "planejada sem reivindicação no prazo", self.quando)
                self._evento("recolhida", f"{l.id} voltou ao backlog: ninguém reivindicou em {prazo}h.")

    def garantir_onda(self):
        onda = self.quadro.onda_atual()
        if onda is None and self.quadro.por_status("backlog"):
            onda = self.quadro.abrir_onda(self.quando)
            self._evento("onda-aberta", f"Onda {onda.numero} aberta (só no quadro: o Sentinel não é tocado).")
        return onda

    def avaliar_propostas(self) -> None:
        """Toda proposta nova, de qualquer onda (uma devolvida pode voltar depois que a onda dela fechou)."""
        for l in self.quadro.lacunas:
            if l.status not in ("em-andamento", "devolvida"):
                continue
            dados = proposta.carregar(self.raiz, l.id)
            if dados is None or dados.get("versao") in (l.versao_vetada, None):
                continue
            if l.status == "devolvida" and dados["versao"] == l.versao:
                continue
            resultado = proposta.resultado(dados, proposta.ler_patch(self.raiz, l.id))
            vetos = portoes.avaliar(resultado, self.mapa, self.config["portoes"])
            veto_main, nota_main = self.conferir_main_atual(l)
            vetos += veto_main
            pendentes = portoes.pendencias(resultado) + nota_main
            self.pareceres.append((dados, vetos, pendentes))
            if vetos:
                if l.status == "em-andamento":
                    self.quadro.mover(l.id, "devolvida", "; ".join(v.codigo for v in vetos), self.quando)
                l.versao, l.versao_vetada = dados["versao"], dados["versao"]
                self._evento("vetado", f"Proposta {l.id} (versão {dados['versao']}) devolvida a {l.agente}.",
                             ", ".join(v.codigo for v in vetos))
                l.devolucoes += 1
                devolucoes = l.devolucoes
                limite = self.config.get("max_devolucoes_por_lacuna")
                if limite and devolucoes >= limite:
                    self._evento("vetado", f"ESCALADA ao João: {l.id} já voltou {devolucoes} vez(es) ao trabalhador. Mais uma "
                                 "rodada com o mesmo caminho não adianta: refine a lacuna ou mande-a ao backlog "
                                 f"(`python -m enxame quadro mover {l.id} backlog --motivo \"...\"`).",
                                 ", ".join(v.codigo for v in vetos))
            else:
                sem = f"; sem número: {', '.join(pendentes)}" if pendentes else ""
                # A proposta está congelada (peneira ou stage): a reivindicação acaba e os caminhos ficam livres para o
                # próximo. Se o CEO rejeitar, o trabalhador reivindica de novo (lacuna devolvida aceita reivindicação).
                self.reivs = [r for r in self.reivs if r.lacuna_id != l.id]
                if self.cfg_peneira["ativa"]:
                    self.quadro.mover(l.id, "na-peneira", f"proposta {dados['versao']} passou nos portões",
                                      self.quando, versao=dados["versao"], merito=None)
                    self._evento("na-peneira", f"Proposta {l.id} passou nos portões e entrou na peneira.",
                                 f"propostas/{l.id}/ (versão {dados['versao']}){sem}")
                    continue
                self.quadro.mover(l.id, "aguardando-aprovacao", f"proposta {dados['versao']} passou nos portões",
                                  self.quando, versao=dados["versao"])
                self._evento("aguardando-aprovacao", f"Proposta {l.id} entrou no stage: espera o CEO.",
                             f"propostas/{l.id}/ (versão {dados['versao']}){sem}")

    def pontuar_peneira(self) -> dict[str, "peneira.Merito"]:
        """Nota de mérito de cada proposta que espera na peneira (só dados objetivos; o Verificador cego não participa)."""
        meritos = {}
        for l in self.quadro.por_status("na-peneira"):
            dados = proposta.carregar(self.raiz, l.id)
            if dados is None:
                continue
            m = peneira.pontuar(l, dados, proposta.ler_patch(self.raiz, l.id), self.mapa, self.cfg_peneira["pesos"])
            l.merito = m.nota
            meritos[l.id] = m
        return meritos

    def peneirar(self) -> None:
        """Só as melhores da peneira sobem ao stage do CEO; variantes da mesma ideia disputam entre si."""
        if not self.cfg_peneira["ativa"]:
            return
        self.meritos = self.pontuar_peneira()
        limite = self.config.get("stage_max_para_despachar")
        vagas = None if limite is None else max(0, limite - len(self.quadro.por_status("aguardando-aprovacao")))
        self.decisao_peneira = peneira.decidir(self.quadro, self.meritos, self.cfg_peneira, self.agora, vagas)
        for id_lacuna in self.decisao_peneira.sobe:
            l = self.quadro.lacuna(id_lacuna)
            nota = self.meritos[id_lacuna].nota
            self.quadro.mover(id_lacuna, "aguardando-aprovacao", f"melhor da peneira (nota {nota:g})", self.quando)
            self._evento("aguardando-aprovacao", f"Proposta {id_lacuna} passou na peneira (nota {nota:g}) e entrou no stage: espera o CEO.",
                         f"propostas/{id_lacuna}/ (versão {l.versao})")
        for id_lacuna, motivo in self.decisao_peneira.descarta:
            self.quadro.mover(id_lacuna, "descartada", motivo, self.quando)
            self.reivs = [r for r in self.reivs if r.lacuna_id != id_lacuna]
            self._evento("descartada", f"Proposta {id_lacuna} não passou na peneira.", motivo)

    def conferir_main_atual(self, l) -> tuple[list, list[str]]:
        """Veta a proposta que não aplica na main de hoje (com as dependências antes). Sem rede ou sem cópia, só avisa."""
        if not self.config["portoes"].get("conferir_main_atual"):
            return [], []
        patch = proposta.pasta(self.raiz, l.id) / "mudanca.patch"
        anteriores = [proposta.pasta(self.raiz, d) / "mudanca.patch" for d in aplicacao.cadeia(self.quadro, l.id)]
        cadeia = set(aplicacao.cadeia(self.quadro, l.id))
        no_stage = [proposta.pasta(self.raiz, o.id) / "mudanca.patch" for o in self.quadro.por_status("aguardando-aprovacao")
                    if o.id != l.id and o.id not in cadeia]
        ok, mensagem = aplicacao.conferir(copia.pasta_da_copia(self.raiz, l.id), [a for a in anteriores if a.exists()], patch,
                                          self.config["alvo"].get("branch_base", "main"),
                                          junto=[a for a in no_stage if a.exists()])
        if ok is None:
            return [], [f"aplica_na_main (não conferida: {mensagem.rstrip('.')})"]
        return ([], []) if ok else ([Veto("nao-aplica-na-main", f"{l.id}: {mensagem}")], [])

    def aplicar_segunda_leitura(self) -> None:
        """Segunda leitura do Verificador que vetou a versão do stage devolve a lacuna ao trabalhador."""
        for l in self.quadro.por_status("aguardando-aprovacao"):
            reg = verificacao.ler(self.raiz, l.id)
            if reg and reg.get("parecer") == "vetou" and reg.get("versao") == l.versao:
                self.quadro.mover(l.id, "devolvida", "segunda leitura do Verificador: " + (reg.get("motivo") or ", ".join(reg["vetos"])),
                                  self.quando)
                l.versao_vetada = l.versao
                self._evento("vetado", f"Segunda leitura vetou {l.id} (versão {l.versao}): volta a {l.agente}.",
                             reg.get("motivo") or ", ".join(reg["vetos"]))

    def soltar_reivindicacoes_do_stage(self) -> None:
        """Proposta no stage ou já aprovada não segura caminho (vale também para reivindicações antigas)."""
        fora = {l.id for l in self.quadro.lacunas if l.status in ("aguardando-aprovacao", "feito", "na-peneira", "descartada")}
        for r in [r for r in self.reivs if r.lacuna_id in fora]:
            self._evento("liberada", f"Reivindicação {r.id} liberada: a {r.lacuna_id} já está com o CEO.", ", ".join(r.caminhos))
        self.reivs = [r for r in self.reivs if r.lacuna_id not in fora]

    def fechar_onda_se_pronta(self, onda) -> bool:
        if not self.quadro.onda_pronta_para_fechar(onda):
            return False
        onda.status, onda.fechada_em = "fechada", self.quando
        lacunas = self.quadro.lacunas_da_onda(onda.numero)
        no_stage = [l.id for l in lacunas if l.status == "aguardando-aprovacao"]
        aprovadas = [l.id for l in lacunas if l.status == "feito"]
        self._evento("onda-fechada", f"Onda {onda.numero} fechada: {len(aprovadas)} aprovada(s), {len(no_stage)} no stage do CEO.",
                     ", ".join(no_stage + aprovadas))
        return True

    def retrospectiva(self, numero_da_onda: int) -> None:
        """Auto-aperfeiçoamento: mede o ciclo, confere o efeito do que já foi aplicado e propõe melhorias. Nada se aplica
        sem o `melhoria aprovar` do João."""
        if not (self.config.get("retro") or {}).get("ativa", True):
            return
        resultado = retro.retrospectiva(self.raiz, self.quadro, self.config, numero_da_onda, self.quando, gravar=self.executar)
        if resultado["novas"]:
            self._evento("retro", f"Retrospectiva da onda {numero_da_onda}: {len(resultado['novas'])} melhoria(s) nova(s) esperam o João.",
                         ", ".join(f"{i.id} {i.titulo}" for i in resultado["novas"]))

    def planejar(self, onda) -> None:
        limite = self.config.get("stage_max_para_despachar")
        esperando = len(self.quadro.por_status("aguardando-aprovacao"))
        if limite is not None and esperando >= limite:
            self._evento("fila-cheia", f"Nenhuma lacuna nova despachada: {esperando} proposta(s) esperam o João (limite {limite}).")
            return
        por_area = self.config.get("trabalhadores_por_area", 1)
        for escolha in self.quadro.planejar(self.config["trabalhadores_ativos"], onda, por_area):
            agente = escolha["agente"]
            self.quadro.mover(escolha["lacuna"], "planejada", f"onda {onda.numero}", self.quando, onda=onda.numero, agente=agente)
            self.despachar.append(escolha)
            self._evento("planejada", f"{escolha['lacuna']} ({escolha['area']}) despachada para {agente}.")

    def pedir_caca(self) -> None:
        """Backlog fino não deixa a rodada vazia: as áreas livres sem lacuna planejável recebem um caçador.

        Rodadas de 10 e 11/12 terminaram vazias por 22h. O caçador só lê o Sentinel e devolve achados à Cabeça, que cria
        as lacunas; o pedido para cada área se repete no máximo a cada `caca_intervalo_horas`.
        """
        limite = self.config.get("stage_max_para_despachar")
        if limite is not None and len(self.quadro.por_status("aguardando-aprovacao")) >= limite:
            return
        feitas = {l.id for l in self.quadro.lacunas if l.status == "feito"}
        planejaveis = [l for l in self.quadro.por_status("backlog") if set(d for d in l.depende_de if d.strip()) <= feitas]
        if len(planejaveis) >= self.config.get("backlog_minimo", 2):
            return
        caminho = self.raiz / "estado/caca.json"
        anteriores = json.loads(caminho.read_text(encoding="utf-8")) if caminho.exists() else {}
        intervalo = timedelta(hours=self.config.get("caca_intervalo_horas", 24))
        ocupadas = self.quadro.areas_ocupadas()
        com_backlog = {l.area for l in planejaveis}
        pausa = self.config.get("pausa_caca") or {}
        pausada = set()
        if pausa and ganho.lotes_neutros_seguidos(self.raiz) >= pausa.get("apos_lotes_neutros", 3):
            pausada = set(pausa.get("areas", []))
            self._evento("caca-pausada", f"{pausa.get('apos_lotes_neutros', 3)} lotes seguidos sem ganho medido na CI: caça pausada em "
                         f"{', '.join(sorted(pausada))} até um lote dar ganho. Decisão do João: mudar o critério ou seguir.")
        for area in sorted(self.mapa.areas):
            if len(self.cacar) >= self.config["trabalhadores_ativos"]:
                break
            if area in pausada:
                continue
            if area in ocupadas or area in com_backlog:
                continue
            if area in anteriores and self.agora - datetime.fromisoformat(anteriores[area]) < intervalo:
                continue
            self.cacar.append(area)
        if self.cacar:
            self.caca_pedida = {**anteriores, **{a: self.quando for a in self.cacar}}
            self._evento("pedir-caca", f"Backlog fino ({len(planejaveis)} lacuna(s) planejável(is)): caçador pedido para "
                         f"{', '.join(self.cacar)}.")

    def atualizar_prs(self) -> None:
        """Só leitura. PR novo ou que mudou de estado numa lacuna do stage vira aviso; nada é aprovado."""
        if self.leitor_prs is None:
            return
        try:
            lidos = self.leitor_prs()
        except (ErroGh, ValueError) as erro:
            self.prs_nao_lidos = str(erro)
            return
        for l in self.quadro.por_status("aguardando-aprovacao"):
            pr = lidos.get(l.id)
            if pr and pr != self.prs.get(l.id):
                self._evento("alerta", f"{l.id} já tem PR #{pr['numero']} no Sentinel ({pr['estado']}); o quadro ainda "
                             "espera a decisão do João.")
        self.prs = lidos

    # ---------- execução ----------
    def parada_pedida(self) -> bool:
        """Botão de parada: a existência de `estado/STOP` faz a rodada não mexer em nada (nem quadro, nem reivindicações)."""
        return (self.raiz / "estado/STOP").exists()

    def rodar_parada(self) -> dict:
        self._evento("parada", "Rodada não executada: existe estado/STOP. Apague o arquivo para o enxame voltar a trabalhar.")
        if self.executar:
            for e in self.eventos:
                log.registrar(self.raiz / "estado/LOG.md", e["em"], e["onda"], e["mensagem"], e["evidencia"])
        return {"executado": self.executar, "parada": True, "onda": None, "despachar": [], "stage": [], "devolvidas": [],
                "verificar": [], "cacar": [], "eventos": self.eventos, "estado": {}}

    def rodar(self) -> dict:
        if self.parada_pedida():
            return self.rodar_parada()
        self.recolher()
        self.avaliar_propostas()
        self.peneirar()
        self.aplicar_segunda_leitura()
        self.soltar_reivindicacoes_do_stage()
        onda = self.garantir_onda()
        if onda is not None:
            fechada = onda.numero
            if self.fechar_onda_se_pronta(onda):
                self.retrospectiva(fechada)  # onda fechada: o enxame mede o próprio trabalho e propõe melhorias ao João
                onda = self.garantir_onda()  # backlog sobrando abre a próxima na mesma rodada
            if onda is not None and onda.status == "aberta":
                self.planejar(onda)
        self.pedir_caca()
        self.atualizar_prs()
        self.pilha = stage.itens(self.quadro, self.raiz, self.mapa, self.prs)
        foto = estado.montar_do_quadro(self.quadro, self.mapa, self.eventos,
                                       estado.eventos_anteriores(self.raiz / "estado/estado.json"), self.agora, self.pilha,
                                       self.config.get("trabalhadores_por_area", 1),
                                       self.config.get("intervalo_rodada_minutos"),
                                       {**retro.resumo_para_o_escritorio(self.quadro, self.raiz),
                                        "ganho": ganho.resumo_para_o_escritorio(self.raiz)},
                                       self.config.get("agenda_rodadas"))
        # Sem novidade: nada despachado, avaliado ou caçado, só o aviso de fila cheia e a mesma foto. Não grava, para a
        # sessão agendada poder encerrar sem commit.
        sem_novidade = (not (self.despachar or self.cacar or self.pareceres)
                        and all(e["tipo"] == "fila-cheia" for e in self.eventos)
                        and estado.mesma_foto(foto, self.raiz / "estado/estado.json"))
        if self.executar and not sem_novidade:
            self.gravar(foto)
        atual = self.quadro.onda_atual()
        return {"executado": self.executar, "sem_novidade": sem_novidade, "prs_nao_lidos": self.prs_nao_lidos,
                "onda": atual.numero if atual else None, "despachar": self.despachar,
                "cacar": self.cacar,
                "stage": [i["lacuna"] for i in self.pilha],
                "devolvidas": [l.id for l in self.quadro.por_status("devolvida")],
                "verificar": [i["lacuna"] for i in self.pilha if i["segunda_leitura"] == "pendente"],
                "eventos": self.eventos, "estado": foto}

    def gravar(self, foto: dict) -> None:
        for dados, vetos, pendentes in self.pareceres:
            proposta.escrever_parecer(self.raiz, dados, vetos, pendentes, self.quando, self.cfg_peneira["ativa"])
        if self.cfg_peneira["ativa"]:
            peneira.escrever(self.quadro, self.meritos, self.decisao_peneira, self.cfg_peneira, self.raiz, self.quando)
        self.quadro.salvar(self.raiz / "estado/quadro.json")
        (self.raiz / "estado/reivindicacoes.json").write_text(
            json.dumps({"ativas": [r.para_dict() for r in self.reivs]}, ensure_ascii=False, indent=2) + "\n", encoding="utf-8")
        estado.gravar(foto, self.raiz / "estado/estado.json")
        if self.leitor_prs is not None and not self.prs_nao_lidos:
            prs.gravar(self.raiz, self.prs)
        if self.caca_pedida:
            (self.raiz / "estado/caca.json").write_text(json.dumps(self.caca_pedida, ensure_ascii=False, indent=2) + "\n",
                                                        encoding="utf-8")
        stage.escrever(self.pilha, self.raiz / "stage/PILHA.md", self.quando)
        escritorio.gerar(foto, self.raiz / "escritorio/modelo.html", self.raiz / "escritorio/index.html")
        for e in self.eventos:
            log.registrar(self.raiz / "estado/LOG.md", e["em"], e["onda"], e["mensagem"], e["evidencia"])
