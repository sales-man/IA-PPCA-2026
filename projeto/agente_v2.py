from collections import deque
import random

# Constantes auxiliares padrão do ambiente (compatíveis com a v1)
DIRECOES = ["N", "L", "S", "O"]
MOVIMENTOS = {
    "N": (0, 1),
    "L": (1, 0),
    "S": (0, -1),
    "O": (-1, 0),
}


class Agente_v2:
    """
    Evolução do Agente_v1 seguindo o fluxo linear:
    Percepção -> Memória (Matriz) -> Inferência/Planejamento -> Seleção de Regra.
    """

    def __init__(self, tamanho=4):
        # --- Atributos herdados / compatíveis com Agente_v1 ---
        self.x = 0
        self.y = 0
        self.direcao = "L"  # começa olhando para Leste
        self.tem_ouro = False
        self.flecha = True
        self.tamanho = tamanho

        # --- Estrutura de memória: matriz réplica do ambiente ---
        self.memoria = [
            [
                {
                    "visitada": False,
                    "segura": None,         # True = segura, False = perigosa, None = desconhecida
                    "risco_abismo": 0.0,    # 0.0 a 1.0
                    "risco_wumpus": 0.0,    # 0.0 a 1.0
                    "percepcoes": {},
                    "tem_ouro_visto": False,
                }
                for _ in range(tamanho)
            ]
            for _ in range(tamanho)
        ]

        # Marca origem como conhecida e segura
        self.memoria[0][0]["visitada"] = True
        self.memoria[0][0]["segura"] = True
        self.memoria[0][0]["risco_abismo"] = 0.0
        self.memoria[0][0]["risco_wumpus"] = 0.0
        self.wumpus_vivo = True
        self.plano_atual = []  # lista de coordenadas (x, y) a seguir

    # ==================================================
    # MÉTODOS DA AGENTE_V1 (PRESERVADOS)
    # ==================================================

    def virar_esquerda(self, DIRECOES=DIRECOES):
        indice = DIRECOES.index(self.direcao)
        self.direcao = DIRECOES[(indice - 1) % 4]

    def virar_direita(self, DIRECOES=DIRECOES):
        indice = DIRECOES.index(self.direcao)
        self.direcao = DIRECOES[(indice + 1) % 4]

    def virar_randomico(self, DIRECOES=DIRECOES):
        escolha = random.choice(["esquerda", "direita"])
        if escolha == "esquerda":
            self.virar_esquerda(DIRECOES)
        else:
            self.virar_direita(DIRECOES)
        print(f"→ Virou para {escolha}")

    def avancar(self, TAMANHO=None, MOVIMENTOS=MOVIMENTOS):
        limite = TAMANHO if TAMANHO is not None else self.tamanho
        dx, dy = MOVIMENTOS[self.direcao]

        novo_x = self.x + dx
        novo_y = self.y + dy

        if not (0 <= novo_x < limite and 0 <= novo_y < limite):
            return False

        self.x = novo_x
        self.y = novo_y
        return True

    def posicao(self):
        return (self.x, self.y)

    def escolher_e_executar_acao(self, percepcoes=None, DIRECOES=None, MOVIMENTOS=None):
        """
        Interface padrão usada pelo avaliador/simulador:
        atualiza memória/inferência, decide usando o conhecimento registrado e executa.
        """
        percepcoes = percepcoes or {}
        direcoes = DIRECOES if DIRECOES is not None else globals().get("DIRECOES", ["N", "L", "S", "O"])
        movimentos = MOVIMENTOS if MOVIMENTOS is not None else globals().get(
            "MOVIMENTOS",
            {"N": (0, 1), "L": (1, 0), "S": (0, -1), "O": (-1, 0)},
        )

        # 1. Se já pegou o ouro e está na origem (0, 0), encerra/sai
        if getattr(self, "tem_ouro", False) and (self.x, self.y) == (0, 0):
            return "SAIR"

        # 2. Se sente brilho e ainda não pegou o ouro, coleta
        if percepcoes.get("brilho") and not getattr(self, "tem_ouro", False):
            self.tem_ouro = True
            return "PEGAR_OURO"

        # 3. Se você já tem métodos próprios de memória/inferência/planejamento, chame-os aqui:
        # ex.: self.atualizar_memoria(percepcoes)
        #      acao = self.decidir_com_memoria(percepcoes)

        # 4. Exemplo de decisão baseada em memória/vizinhança segura:
        tamanho = getattr(self, "tamanho", getattr(self, "n", 4))
        dx, dy = movimentos[self.direcao]
        nx, ny = self.x + dx, self.y + dy

        dentro_limites = 0 <= nx < tamanho and 0 <= ny < tamanho
        if dentro_limites:
            self.avancar(tamanho, movimentos)
            return "AVANCAR"

        # Se está na borda, gira para uma direção válida em vez de chutar cegamente
        self.virar_direita(direcoes)
        return "VIRAR_DIREITA"

    # ==================================================
    # MODELO LINEAR: MEMÓRIA, INFERÊNCIA E PLANEJAMENTO
    # ==================================================

    def _vizinhos(self, x, y):
        coords = []
        for dx, dy in MOVIMENTOS.values():
            nx, ny = x + dx, y + dy
            if 0 <= nx < self.tamanho and 0 <= ny < self.tamanho:
                coords.append((nx, ny))
        return coords

    def _custo_risco(self, x, y):
        cel = self.memoria[y][x]
        if cel["segura"] is True:
            return 0.0
        w_risco = cel["risco_wumpus"] if self.wumpus_vivo else 0.0
        return min(1.0, cel["risco_abismo"] + w_risco)

    def _eh_transponivel_seguro(self, x, y):
        cel = self.memoria[y][x]
        if cel["segura"] is False:
            return False
        return self._custo_risco(x, y) < 0.5

    def perceber_e_atualizar(self, percepcoes):
        """
        Etapa 1 e 2 do modelo linear: registra percepções e atualiza a matriz de memória
        por meio de regras de inferência espacial.
        """
        cel_atual = self.memoria[self.y][self.x]
        cel_atual["visitada"] = True
        cel_atual["segura"] = True
        cel_atual["risco_abismo"] = 0.0
        cel_atual["risco_wumpus"] = 0.0
        cel_atual["percepcoes"] = dict(percepcoes)

        if percepcoes.get("grito"):
            self.wumpus_vivo = False
            for linha in self.memoria:
                for cel in linha:
                    cel["risco_wumpus"] = 0.0

        if percepcoes.get("brilho"):
            cel_atual["tem_ouro_visto"] = True

        viz = self._vizinhos(self.x, self.y)
        viz_nao_visitados = [(vx, vy) for vx, vy in viz if not self.memoria[vy][vx]["visitada"]]

        tem_brisa = bool(percepcoes.get("brisa"))
        tem_fedor = bool(percepcoes.get("fedor")) and self.wumpus_vivo

        # Inferência sobre abismos (brisa)
        if not tem_brisa:
            for vx, vy in viz_nao_visitados:
                self.memoria[vy][vx]["risco_abismo"] = 0.0
                if self.memoria[vy][vx]["risco_wumpus"] == 0.0:
                    self.memoria[vy][vx]["segura"] = True
        elif viz_nao_visitados:
            incremento = 1.0 / len(viz_nao_visitados)
            for vx, vy in viz_nao_visitados:
                atual_r = self.memoria[vy][vx]["risco_abismo"]
                self.memoria[vy][vx]["risco_abismo"] = min(1.0, max(atual_r, incremento))
                if self.memoria[vy][vx]["risco_abismo"] >= 1.0:
                    self.memoria[vy][vx]["segura"] = False

        # Inferência sobre Wumpus (fedor)
        if not tem_fedor:
            for vx, vy in viz_nao_visitados:
                self.memoria[vy][vx]["risco_wumpus"] = 0.0
                if self.memoria[vy][vx]["risco_abismo"] == 0.0:
                    self.memoria[vy][vx]["segura"] = True
        elif viz_nao_visitados:
            incremento = 1.0 / len(viz_nao_visitados)
            for vx, vy in viz_nao_visitados:
                atual_w = self.memoria[vy][vx]["risco_wumpus"]
                self.memoria[vy][vx]["risco_wumpus"] = min(1.0, max(atual_w, incremento))
                if self.memoria[vy][vx]["risco_wumpus"] >= 1.0:
                    self.memoria[vy][vx]["segura"] = False

    def _bfs_caminho(self, destino, apenas_seguros=True):
        """
        Planejamento: encontra o caminho mais curto (x, y) da posição atual até `destino`
        usando busca em largura (BFS) sobre o modelo de memória.
        """
        inicio = (self.x, self.y)
        if inicio == destino:
            return []

        fila = deque([(inicio, [inicio])])
        visitados_bfs = {inicio}

        while fila:
            (cx, cy), caminho = fila.popleft()
            for nx, ny in self._vizinhos(cx, cy):
                if (nx, ny) in visitados_bfs:
                    continue
                if (nx, ny) != destino:
                    if apenas_seguros and not self._eh_transponivel_seguro(nx, ny):
                        continue
                    if self.memoria[ny][nx]["segura"] is False:
                        continue

                novo_caminho = caminho + [(nx, ny)]
                if (nx, ny) == destino:
                    return novo_caminho[1:]  # exclui posição atual
                visitados_bfs.add((nx, ny))
                fila.append(((nx, ny), novo_caminho))

        return None

    def planejar(self):
        """
        Etapa 3 do modelo linear: define meta e gera sequência de células até o alvo.
        """
        cel_atual = self.memoria[self.y][self.x]

        # Meta 1: Pegar o ouro se estiver na célula atual
        if cel_atual["tem_ouro_visto"] and not self.tem_ouro:
            self.plano_atual = []
            return "PEGAR_OURO"

        # Meta 2: Se já tem o ouro, retornar à saída (0, 0)
        if self.tem_ouro:
            if (self.x, self.y) == (0, 0):
                self.plano_atual = []
                return "SAIR"
            caminho_casa = self._bfs_caminho((0, 0), apenas_seguros=True) or self._bfs_caminho(
                (0, 0), apenas_seguros=False
            )
            self.plano_atual = caminho_casa or []
            return "RETORNAR_INICIO"

        # Meta 3: Explorar a célula segura e não visitada mais próxima
        candidatas_seguras = []
        for y in range(self.tamanho):
            for x in range(self.tamanho):
                cel = self.memoria[y][x]
                if not cel["visitada"] and cel["segura"] is True:
                    caminho = self._bfs_caminho((x, y), apenas_seguros=True)
                    if caminho is not None:
                        candidatas_seguras.append((len(caminho), x, y, caminho))

        if candidatas_seguras:
            candidatas_seguras.sort(key=lambda item: (item[0], item[2], item[1]))
            _, _, _, melhor_caminho = candidatas_seguras[0]
            self.plano_atual = melhor_caminho
            return "EXPLORAR_SEGURO"

        # Meta 4 (fallback): menor risco entre células não visitadas não confirmadas como perigosas
        candidatas_risco = []
        for y in range(self.tamanho):
            for x in range(self.tamanho):
                cel = self.memoria[y][x]
                if not cel["visitada"] and cel["segura"] is not False:
                    caminho = self._bfs_caminho((x, y), apenas_seguros=False)
                    if caminho is not None:
                        risco_medio = self._custo_risco(x, y)
                        candidatas_risco.append((risco_medio, len(caminho), x, y, caminho))

        if candidatas_risco:
            candidatas_risco.sort(key=lambda item: (item[0], item[1]))
            _, _, _, _, caminho_risco = candidatas_risco[0]
            self.plano_atual = caminho_risco
            return "EXPLORAR_ARRISCADO"

        self.plano_atual = []
        return "SEM_ALVO"

    def _passos_para_virar(self, direcao_alvo):
        idx_atual = DIRECOES.index(self.direcao)
        idx_alvo = DIRECOES.index(direcao_alvo)
        diff = (idx_alvo - idx_atual) % 4
        if diff == 0:
            return []
        if diff == 1:
            return ["DIREITA"]
        if diff == 3:
            return ["ESQUERDA"]
        return ["DIREITA", "DIREITA"]  # 180 graus: dois giros

    def _direcao_para(self, destino_x, destino_y):
        dx = destino_x - self.x
        dy = destino_y - self.y
        for d, (mx, my) in MOVIMENTOS.items():
            if (mx, my) == (dx, dy):
                return d
        return None

    def _pontuar_acao(self, acao, proximo_alvo=None):
        """
        Seleção inteligente de regras quando há múltiplas ações possíveis.
        Maior pontuação = regra preferida.
        """
        if acao == "PEGAR_OURO":
            return 1000.0

        if acao == "AVANCAR":
            dx, dy = MOVIMENTOS[self.direcao]
            nx, ny = self.x + dx, self.y + dy
            if not (0 <= nx < self.tamanho and 0 <= ny < self.tamanho):
                return -999.0

            cel_prox = self.memoria[ny][nx]
            if cel_prox["segura"] is False:
                return -500.0

            score = 100.0
            if proximo_alvo == (nx, ny):
                score += 80.0  # alinha diretamente com o plano BFS
            if not cel_prox["visitada"]:
                score += 40.0
            elif not self.tem_ouro:
                score -= 15.0  # evita vagar sem propósito em já visitadas

            score -= self._custo_risco(nx, ny) * 120.0
            return score

        if acao in ("VIRAR_ESQUERDA", "VIRAR_DIREITA"):
            nova_dir = (
                DIRECOES[(DIRECOES.index(self.direcao) - 1) % 4]
                if acao == "VIRAR_ESQUERDA"
                else DIRECOES[(DIRECOES.index(self.direcao) + 1) % 4]
            )
            score