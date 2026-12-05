import copy
import random

DIRECOES = ["N", "L", "S", "O"]
MOVIMENTOS = {
    "N": (0, 1),
    "L": (1, 0),
    "S": (0, -1),
    "O": (-1, 0),
}

# Genes do cromossomo
ACAO_AVANCAR = 0
ACAO_ESQUERDA = 1
ACAO_DIREITA = 2
ACAO_PEGAR = 3
ACAO_ATIRAR = 4
ACOES_NOMES = {
    0: "AVANCAR",
    1: "VIRAR_ESQUERDA",
    2: "VIRAR_DIREITA",
    3: "PEGAR_OURO",
    4: "ATIRAR_FLECHA",
}


class AmbienteWumpus:
    """
    Gerador de ambientes n x n (n > 3) com poços, Wumpus e ouro,
    garantindo que (0, 0) e seus vizinhos imediatos sejam seguros.
    """

    def __init__(self, n=4, prob_poco=0.15, seed=None):
        if n <= 3:
            raise ValueError("A dimensão n deve ser maior que 3 (n > 3).")
        self.n = n
        self.rng = random.Random(seed)
        self.pocos = set()
        self.wumpus = None
        self.wumpus_vivo = True
        self.ouro = None
        self._gerar(prob_poco)

    def _gerar(self, prob_poco):
        zona_segura = {(0, 0), (0, 1), (1, 0)}
        candidatas = [
            (x, y)
            for x in range(self.n)
            for y in range(self.n)
            if (x, y) not in zona_segura
        ]

        self.ouro = self.rng.choice(candidatas)

        candidatas_wumpus = [c for c in candidatas if c != self.ouro]
        self.wumpus = self.rng.choice(candidatas_wumpus)

        for c in candidatas:
            if c != self.ouro and c != self.wumpus:
                if self.rng.random() < prob_poco:
                    self.pocos.add(c)

    def clonar(self):
        return copy.deepcopy(self)

    def percepcoes_em(self, x, y):
        vizinhos = [
            (x + dx, y + dy)
            for dx, dy in MOVIMENTOS.values()
            if 0 <= x + dx < self.n and 0 <= y + dy < self.n
        ]
        brisa = any(v in self.pocos for v in vizinhos)
        fedor = self.wumpus_vivo and (
            (x, y) == self.wumpus or any(v == self.wumpus for v in vizinhos)
        )
        brilho = (x, y) == self.ouro
        return {"brisa": brisa, "fedor": fedor, "brilho": brilho}


class Agente_v3:
    """
    Agente do Mundo de Wumpus com aprendizagem baseada em Algoritmos Genéticos.
    Aprende uma sequência de ações para sair de (0, 0), pegar o ouro e retornar a (0, 0).
    """

    def __init__(
        self,
        n=4,
        tam_populacao=50,
        geracoes=1000,
        taxa_cruzamento=0.85,
        taxa_mutacao=0.05,
        rng=None,
    ):
        if n <= 3:
            raise ValueError("A dimensão n deve ser maior que 3.")
        self.n = n
        self.tam_populacao = tam_populacao
        self.geracoes = geracoes
        self.taxa_cruzamento = taxa_cruzamento
        self.taxa_mutacao = taxa_mutacao
        self.rng = rng if rng is not None else random
        self.tamanho_cromossomo = min(4 * (n ** 2), 240)

        self.x = 0
        self.y = 0
        self.direcao = "L"
        self.tem_ouro = False
        self.flecha = True

        self.melhor_cromossomo = []
        self.historico_fitness = []

    def resetar_estado(self):
        self.x = 0
        self.y = 0
        self.direcao = "L"
        self.tem_ouro = False
        self.flecha = True

    def virar_esquerda(self, DIRECOES=DIRECOES):
        indice = DIRECOES.index(self.direcao)
        self.direcao = DIRECOES[(indice - 1) % 4]

    def virar_direita(self, DIRECOES=DIRECOES):
        indice = DIRECOES.index(self.direcao)
        self.direcao = DIRECOES[(indice + 1) % 4]

    def virar_randomico(self, DIRECOES=DIRECOES):
        escolha = self.rng.choice(["esquerda", "direita"])
        if escolha == "esquerda":
            self.virar_esquerda(DIRECOES)
        else:
            self.virar_direita(DIRECOES)
        return escolha

    def avancar(self, TAMANHO=None, MOVIMENTOS=MOVIMENTOS):
        limite = TAMANHO if TAMANHO is not None else self.n
        dx, dy = MOVIMENTOS[self.direcao]
        nx, ny = self.x + dx, self.y + dy
        if not (0 <= nx < limite and 0 <= ny < limite):
            return False
        self.x, self.y = nx, ny
        return True

    def posicao(self):
        return (self.x, self.y)

    # ==================================================
    # COMPONENTES DO ALGORITMO GENÉTICO
    # ==================================================

    def _gerar_gene_aleatorio(self):
        return self.rng.choices(
            [ACAO_AVANCAR, ACAO_ESQUERDA, ACAO_DIREITA, ACAO_PEGAR, ACAO_ATIRAR],
            weights=[0.45, 0.20, 0.20, 0.10, 0.05],
            k=1,
        )[0]

    def _criar_individuo(self):
        return [self._gerar_gene_aleatorio() for _ in range(self.tamanho_cromossomo)]

    def avaliar_fitness(self, cromossomo, ambiente_base):
        """
        Avalia um cromossomo simulando sua execução em `ambiente_base` sem usar
        deepcopy pesado a cada indivíduo.
        """
        n_grid = getattr(ambiente_base, "n", self.n)
        pocos = getattr(ambiente_base, "pocos", set())
        if not isinstance(pocos, set):
            pocos = set(pocos)
        wumpus_pos = getattr(ambiente_base, "wumpus", None)
        ouro_pos = getattr(ambiente_base, "ouro", None)
        wumpus_vivo = bool(getattr(ambiente_base, "wumpus_vivo", True))

        x, y = 0, 0
        direcao = "L"
        tem_ouro = False
        flecha = True
        ouro_no_mapa = ouro_pos

        visitadas = {(0, 0)}
        penalidades = 0.0
        bonus_eventos = 0.0
        giros_consecutivos = 0
        passos_executados = 0
        morreu = False
        concluiu = False

        for gene in cromossomo:
            passos_executados += 1

            if gene == ACAO_AVANCAR:
                giros_consecutivos = 0
                dx, dy = MOVIMENTOS[direcao]
                nx, ny = x + dx, y + dy
                if not (0 <= nx < n_grid and 0 <= ny < n_grid):
                    penalidades += 8.0
                else:
                    x, y = nx, ny
                    visitadas.add((x, y))
                    if (x, y) in pocos:
                        morreu = True
                        penalidades += 900.0
                        break
                    if wumpus_vivo and (x, y) == wumpus_pos:
                        morreu = True
                        penalidades += 900.0
                        break

            elif gene == ACAO_ESQUERDA:
                direcao = DIRECOES[(DIRECOES.index(direcao) - 1) % 4]
                giros_consecutivos += 1
                if giros_consecutivos > 2:
                    penalidades += 5.0

            elif gene == ACAO_DIREITA:
                direcao = DIRECOES[(DIRECOES.index(direcao) + 1) % 4]
                giros_consecutivos += 1
                if giros_consecutivos > 2:
                    penalidades += 5.0

            elif gene == ACAO_PEGAR:
                giros_consecutivos = 0
                if not tem_ouro and ouro_no_mapa is not None and (x, y) == ouro_no_mapa:
                    tem_ouro = True
                    ouro_no_mapa = None
                    bonus_eventos += 600.0
                else:
                    penalidades += 6.0

            elif gene == ACAO_ATIRAR:
                giros_consecutivos = 0
                if flecha:
                    flecha = False
                    dx, dy = MOVIMENTOS[direcao]
                    fx, fy = x + dx, y + dy
                    acertou = False
                    while 0 <= fx < n_grid and 0 <= fy < n_grid:
                        if wumpus_vivo and (fx, fy) == wumpus_pos:
                            wumpus_vivo = False
                            acertou = True
                            break
                        fx += dx
                        fy += dy
                    if acertou:
                        bonus_eventos += 250.0
                    else:
                        penalidades += 15.0
                else:
                    penalidades += 10.0

            if tem_ouro and (x, y) == (0, 0):
                concluiu = True
                bonus_eventos += 2000.0
                break

        dist_inicio = abs(x) + abs(y)
        if tem_ouro:
            progresso = 20.0 * (2 * n_grid - dist_inicio)
        elif ouro_pos is not None:
            ox, oy = ouro_pos
            dist_ouro = abs(x - ox) + abs(y - oy)
            progresso = 15.0 * (2 * n_grid - dist_ouro)
        else:
            progresso = 0.0

        exploracao = 12.0 * len(visitadas)
        custo_passos = 1.5 * passos_executados

        fitness = bonus_eventos + progresso + exploracao - penalidades - custo_passos
        return fitness, concluiu, morreu

    def _selecionar_torneio(self, populacao_avaliada, k=3):
        competidores = self.rng.sample(populacao_avaliada, min(k, len(populacao_avaliada)))
        competidores.sort(key=lambda item: item[1], reverse=True)
        return list(competidores[0][0])

    def _cruzar_dois_pontos(self, pai1, pai2):
        if self.rng.random() > self.taxa_cruzamento or len(pai1) < 4:
            return list(pai1), list(pai2)
        p1, p2 = sorted(self.rng.sample(range(1, len(pai1)), 2))
        filho1 = pai1[:p1] + pai2[p1:p2] + pai1[p2:]
        filho2 = pai2[:p1] + pai1[p1:p2] + pai2[p2:]
        return filho1, filho2

    def _mutar(self, cromossomo):
        for i in range(len(cromossomo)):
            if self.rng.random() < self.taxa_mutacao:
                cromossomo[i] = self._gerar_gene_aleatorio()

        if self.rng.random() < 0.10 and len(cromossomo) >= 4:
            ini = self.rng.randint(0, len(cromossomo) - 4)
            tam = self.rng.randint(2, 4)
            cromossomo[ini : ini + tam] = reversed(cromossomo[ini : ini + tam])
        return cromossomo

    def treinar(self, ambiente):
        """
        Executa o ciclo evolutivo completo no ambiente fornecido.
        """
        populacao = [self._criar_individuo() for _ in range(self.tam_populacao)]
        self.historico_fitness.clear()

        melhor_global = None
        melhor_fit_global = float("-inf")

        for _ in range(self.geracoes):
            avaliados = []
            for ind in populacao:
                fit, concluiu, _ = self.avaliar_fitness(ind, ambiente)
                avaliados.append((ind, fit, concluiu))
                if fit > melhor_fit_global:
                    melhor_fit_global = fit
                    melhor_global = list(ind)

            avaliados.sort(key=lambda item: item[1], reverse=True)
            self.historico_fitness.append(avaliados[0][1])

            nova_populacao = [list(avaliados[0][0]), list(avaliados[1][0])]

            while len(nova_populacao) < self.tam_populacao:
                p1 = self._selecionar_torneio(avaliados, k=3)
                p2 = self._selecionar_torneio(avaliados, k=3)
                f1, f2 = self._cruzar_dois_pontos(p1, p2)
                nova_populacao.append(self._mutar(f1))
                if len(nova_populacao) < self.tam_populacao:
                    nova_populacao.append(self._mutar(f2))

            populacao = nova_populacao

        self.melhor_cromossomo = melhor_global
        self.resetar_estado()
        return melhor_global, melhor_fit_global

    def executar_melhor_plano(self, ambiente):
        """
        Executa passo a passo o melhor cromossomo aprendido e retorna o relatório da trajetória.
        """
        n_grid = getattr(ambiente, "n", self.n)
        pocos = set(getattr(ambiente, "pocos", set()))
        wumpus_pos = getattr(ambiente, "wumpus", None)
        ouro_no_mapa = getattr(ambiente, "ouro", None)
        wumpus_vivo = bool(getattr(ambiente, "wumpus_vivo", True))

        self.resetar_estado()
        trajetoria = [(0, 0)]
        acoes_realizadas = []

        for gene in self.melhor_cromossomo:
            nome = ACOES_NOMES[gene]
            acoes_realizadas.append(nome)

            if gene == ACAO_AVANCAR:
                if self.avancar(n_grid, MOVIMENTOS):
                    trajetoria.append((self.x, self.y))
                    if (self.x, self.y) in pocos or (wumpus_vivo and (self.x, self.y) == wumpus_pos):
                        return {
                            "sucesso": False,
                            "motivo": "Morreu",
                            "trajetoria": trajetoria,
                            "acoes": acoes_realizadas,
                        }
            elif gene == ACAO_ESQUERDA:
                self.virar_esquerda()
            elif gene == ACAO_DIREITA:
                self.virar_direita()
            elif gene == ACAO_PEGAR:
                if not self.tem_ouro and ouro_no_mapa is not None and (self.x, self.y) == ouro_no_mapa:
                    self.tem_ouro = True
                    ouro_no_mapa = None
            elif gene == ACAO_ATIRAR and self.flecha:
                self.flecha = False
                dx, dy = MOVIMENTOS[self.direcao]
                fx, fy = self.x + dx, self.y + dy
                while 0 <= fx < n_grid and 0 <= fy < n_grid:
                    if wumpus_vivo and (fx, fy) == wumpus_pos:
                        wumpus_vivo = False
                        break
                    fx += dx
                    fy += dy

            if self.tem_ouro and (self.x, self.y) == (0, 0):
                return {
                    "sucesso": True,
                    "motivo": "Missão cumprida!",
                    "trajetoria": trajetoria,
                    "acoes": acoes_realizadas,
                }

        return {
            "sucesso": False,
            "motivo": "Tempo esgotado sem retorno",
            "trajetoria": trajetoria,
            "acoes": acoes_realizadas,
        }


if __name__ == "__main__":
    import mapa

    tamanho = 5
    inicio = (0, 0)
    mundo = mapa.gerar_mapa(tamanho, inicio)

    ambiente = AmbienteWumpus(n=tamanho)
    ambiente.pocos = set(mundo["pocos"])
    ambiente.wumpus = mundo["wumpus"]
    ambiente.ouro = mundo["ouro"]

    agente = Agente_v3(n=tamanho, tam_populacao=50, geracoes=300)
    _, melhor_fit = agente.treinar(ambiente)

    print(f"MUNDO DE WUMPUS ({tamanho}x{tamanho}) | Agente_v3 | Melhor Fitness: {melhor_fit:.2f}")
    mapa.mostrar_mapa(mundo, tamanho, agente)

    wumpus_vivo = True
    for passo, gene in enumerate(agente.melhor_cromossomo, start=1):
        nome = ACOES_NOMES.get(gene, "AVANCAR")
        pos_antes = agente.posicao()

        print("=" * 40)
        print(
            f"Passo {passo} | Ação: {nome} | Posição: {pos_antes} | "
            f"Direção: {agente.direcao} | Ouro: {agente.tem_ouro} | Flecha: {agente.flecha}"
        )

        if nome == "AVANCAR":
            if agente.avancar(tamanho, MOVIMENTOS):
                print(f"→ Avançou para {agente.posicao()}")
            else:
                print("→ Impacto na parede")
        elif nome == "VIRAR_ESQUERDA":
            agente.virar_esquerda()
            print(f"→ Virou para esquerda (agora: {agente.direcao})")
        elif nome == "VIRAR_DIREITA":
            agente.virar_direita()
            print(f"→ Virou para direita (agora: {agente.direcao})")
        elif nome == "PEGAR_OURO":
            if not agente.tem_ouro and agente.posicao() == mundo["ouro"]:
                agente.tem_ouro = True
                mundo["ouro"] = None
                print("✓ Ouro coletado!")
            else:
                print("→ Tentou pegar ouro, mas não havia ouro aqui")
        elif nome == "ATIRAR_FLECHA":
            if agente.flecha:
                agente.flecha = False
                dx, dy = MOVIMENTOS[agente.direcao]
                fx, fy = agente.x + dx, agente.y + dy
                acertou = False
                while 0 <= fx < tamanho and 0 <= fy < tamanho:
                    if wumpus_vivo and (fx, fy) == mundo["wumpus"]:
                        wumpus_vivo = False
                        acertou = True
                        print("✓ Wumpus eliminado!")
                        break
                    fx += dx
                    fy += dy
                if not acertou:
                    print("→ Atirou a flecha sem acertar")
            else:
                print("→ Sem flecha disponível")

        mapa.mostrar_mapa(mundo, tamanho, agente)

        pos_atual = agente.posicao()
        if pos_atual in set(mundo["pocos"]):
            print("☠ Caiu em um poço!")
            break
        if wumpus_vivo and pos_atual == mundo["wumpus"]:
            print("☠ Encontrou o Wumpus!")
            break
        if agente.tem_ouro and pos_atual == inicio:
            print("🏆 Retornou ao início com o ouro! Missão cumprida!")
            break