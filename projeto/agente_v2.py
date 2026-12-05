from collections import deque
import random

DIRECOES = ["N", "L", "S", "O"]
MOVIMENTOS = {
    "N": (0, 1),
    "L": (1, 0),
    "S": (0, -1),
    "O": (-1, 0),
}


class Agente_v2:
    """
    Evolução do Agente_v1 seguindo o fluxo:
    Percepção -> Memória (Matriz) -> Inferência/Planejamento -> Seleção de Regra.
    """

    def __init__(self, tamanho=4, rng=None):
        self.x = 0
        self.y = 0
        self.direcao = "L"
        self.tem_ouro = False
        self.flecha = True
        self.tamanho = tamanho
        self.rng = rng if rng is not None else random

        self.memoria = [
            [
                {
                    "visitada": False,
                    "segura": None,
                    "risco_abismo": 0.0,
                    "risco_wumpus": 0.0,
                    "percepcoes": {},
                    "tem_ouro_visto": False,
                }
                for _ in range(tamanho)
            ]
            for _ in range(tamanho)
        ]

        self.memoria[0][0]["visitada"] = True
        self.memoria[0][0]["segura"] = True
        self.memoria[0][0]["risco_abismo"] = 0.0
        self.memoria[0][0]["risco_wumpus"] = 0.0
        self.wumpus_vivo = True
        self.plano_atual = []
        self._giros_consecutivos = 0

    # ==================================================
    # MÉTODOS BÁSICOS (COMPATÍVEIS COM AGENTE_V1)
    # ==================================================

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

    # ==================================================
    # MEMÓRIA, INFERÊNCIA E PLANEJAMENTO
    # ==================================================

    def _normalizar_percepcoes(self, percepcoes):
        if isinstance(percepcoes, dict):
            return {
                "brisa": bool(percepcoes.get("brisa", False)),
                "fedor": bool(percepcoes.get("fedor", False)),
                "brilho": bool(percepcoes.get("brilho", False)),
                "grito": bool(percepcoes.get("grito", False)),
            }
        if isinstance(percepcoes, (list, tuple, set)):
            return {
                "brisa": "brisa" in percepcoes,
                "fedor": "fedor" in percepcoes,
                "brilho": "brilho" in percepcoes,
                "grito": "grito" in percepcoes,
            }
        return {"brisa": False, "fedor": False, "brilho": False, "grito": False}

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
        Registra percepções e atualiza a matriz de memória por inferência espacial.
        """
        perc = self._normalizar_percepcoes(percepcoes)
        cel_atual = self.memoria[self.y][self.x]
        cel_atual["visitada"] = True
        cel_atual["segura"] = True
        cel_atual["risco_abismo"] = 0.0
        cel_atual["risco_wumpus"] = 0.0
        cel_atual["percepcoes"] = dict(perc)

        if perc.get("grito"):
            self.wumpus_vivo = False
            for linha in self.memoria:
                for cel in linha:
                    cel["risco_wumpus"] = 0.0

        if perc.get("brilho"):
            cel_atual["tem_ouro_visto"] = True

        viz = self._vizinhos(self.x, self.y)
        viz_nao_visitados = [(vx, vy) for vx, vy in viz if not self.memoria[vy][vx]["visitada"]]

        tem_brisa = bool(perc.get("brisa"))
        tem_fedor = bool(perc.get("fedor")) and self.wumpus_vivo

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
        Encontra o caminho mais curto (x, y) da posição atual até `destino` via BFS.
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
                    return novo_caminho[1:]
                visitados_bfs.add((nx, ny))
                fila.append(((nx, ny), novo_caminho))

        return None

    def planejar(self):
        """
        Define a meta atual e gera a sequência de coordenadas até o alvo.
        """
        cel_atual = self.memoria[self.y][self.x]

        if cel_atual["tem_ouro_visto"] and not self.tem_ouro:
            self.plano_atual = []
            return "PEGAR_OURO"

        if self.tem_ouro:
            if (self.x, self.y) == (0, 0):
                self.plano_atual = []
                return "SAIR"
            caminho_casa = self._bfs_caminho((0, 0), apenas_seguros=True) or self._bfs_caminho(
                (0, 0), apenas_seguros=False
            )
            self.plano_atual = caminho_casa or []
            return "RETORNAR_INICIO"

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

    def _passos_para_virar(self, direcao_alvo, direcoes=DIRECOES):
        idx_atual = direcoes.index(self.direcao)
        idx_alvo = direcoes.index(direcao_alvo)
        diff = (idx_alvo - idx_atual) % 4
        if diff == 0:
            return []
        if diff == 1:
            return ["VIRAR_DIREITA"]
        if diff == 3:
            return ["VIRAR_ESQUERDA"]
        return ["VIRAR_DIREITA", "VIRAR_DIREITA"]

    def _direcao_para(self, destino_x, destino_y, movimentos=MOVIMENTOS):
        dx = destino_x - self.x
        dy = destino_y - self.y
        for d, (mx, my) in movimentos.items():
            if (mx, my) == (dx, dy):
                return d
        return None

    def _pontuar_acao(self, acao, proximo_alvo=None, direcoes=DIRECOES, movimentos=MOVIMENTOS):
        """
        Pontua regras candidatas quando há múltiplas escolhas possíveis.
        """
        if acao == "PEGAR_OURO":
            return 1000.0
        if acao == "SAIR":
            return 950.0

        if acao == "AVANCAR":
            dx, dy = movimentos[self.direcao]
            nx, ny = self.x + dx, self.y + dy
            if not (0 <= nx < self.tamanho and 0 <= ny < self.tamanho):
                return -999.0

            cel_prox = self.memoria[ny][nx]
            if cel_prox["segura"] is False:
                return -500.0

            score = 100.0
            if proximo_alvo == (nx, ny):
                score += 90.0
            if not cel_prox["visitada"]:
                score += 40.0
            elif not self.tem_ouro:
                score -= 15.0

            score -= self._custo_risco(nx, ny) * 120.0
            return score

        if acao in ("VIRAR_ESQUERDA", "VIRAR_DIREITA"):
            nova_dir = (
                direcoes[(direcoes.index(self.direcao) - 1) % 4]
                if acao == "VIRAR_ESQUERDA"
                else direcoes[(direcoes.index(self.direcao) + 1) % 4]
            )
            dx, dy = movimentos[nova_dir]
            nx, ny = self.x + dx, self.y + dy

            score = 20.0 - (self._giros_consecutivos * 10.0)
            if 0 <= nx < self.tamanho and 0 <= ny < self.tamanho:
                if proximo_alvo == (nx, ny):
                    score += 70.0
                if self.memoria[ny][nx]["segura"] is False:
                    score -= 200.0
                else:
                    score -= self._custo_risco(nx, ny) * 60.0
            else:
                score -= 80.0
            return score

        return 0.0

    def _wumpus_confirmado_na_frente(self, movimentos=MOVIMENTOS):
        if not self.wumpus_vivo or not self.flecha:
            return False
        dx, dy = movimentos[self.direcao]
        fx, fy = self.x + dx, self.y + dy
        while 0 <= fx < self.tamanho and 0 <= fy < self.tamanho:
            if self.memoria[fy][fx]["risco_wumpus"] >= 0.99:
                return True
            fx += dx
            fy += dy
        return False

    def escolher_e_executar_acao(self, percepcoes=None, DIRECOES=DIRECOES, MOVIMENTOS=MOVIMENTOS):
        """
        Executa o ciclo completo: percepção -> memória/inferência -> planejamento -> decisão/ação.
        """
        direcoes = DIRECOES if DIRECOES is not None else globals().get("DIRECOES", ["N", "L", "S", "O"])
        movimentos = MOVIMENTOS if MOVIMENTOS is not None else globals().get(
            "MOVIMENTOS",
            {"N": (0, 1), "L": (1, 0), "S": (0, -1), "O": (-1, 0)},
        )

        perc = self._normalizar_percepcoes(percepcoes)
        self.perceber_e_atualizar(perc)

        if self.tem_ouro and (self.x, self.y) == (0, 0):
            self._giros_consecutivos = 0
            return "SAIR"

        if perc["brilho"] and not self.tem_ouro:
            self.tem_ouro = True
            self.plano_atual = []
            self._giros_consecutivos = 0
            return "PEGAR_OURO"

        if self._wumpus_confirmado_na_frente(movimentos):
            self._giros_consecutivos = 0
            return "ATIRAR_FLECHA"

        meta = self.planejar()
        if meta == "SAIR":
            self._giros_consecutivos = 0
            return "SAIR"
        if meta == "PEGAR_OURO":
            self.tem_ouro = True
            self._giros_consecutivos = 0
            return "PEGAR_OURO"

        proximo_alvo = self.plano_atual[0] if self.plano_atual else None
        if proximo_alvo is not None:
            dir_desejada = self._direcao_para(proximo_alvo[0], proximo_alvo[1], movimentos)
            if dir_desejada is not None and dir_desejada != self.direcao:
                giros = self._passos_para_virar(dir_desejada, direcoes)
                acao_giro = giros[0]
                if acao_giro == "VIRAR_ESQUERDA":
                    self.virar_esquerda(direcoes)
                else:
                    self.virar_direita(direcoes)
                self._giros_consecutivos += 1
                return acao_giro

            if dir_desejada == self.direcao and self.avancar(self.tamanho, movimentos):
                self.plano_atual.pop(0)
                self._giros_consecutivos = 0
                return "AVANCAR"

        # Fallback avaliando regras candidatas via _pontuar_acao
        candidatas = ["AVANCAR", "VIRAR_ESQUERDA", "VIRAR_DIREITA"]
        melhor_acao = max(
            candidatas,
            key=lambda a: self._pontuar_acao(a, proximo_alvo=proximo_alvo, direcoes=direcoes, movimentos=movimentos),
        )

        if melhor_acao == "AVANCAR" and self.avancar(self.tamanho, movimentos):
            if self.plano_atual and (self.x, self.y) == self.plano_atual[0]:
                self.plano_atual.pop(0)
            self._giros_consecutivos = 0
            return "AVANCAR"

        if melhor_acao == "VIRAR_ESQUERDA":
            self.virar_esquerda(direcoes)
            self._giros_consecutivos += 1
            return "VIRAR_ESQUERDA"

        self.virar_direita(direcoes)
        self._giros_consecutivos += 1
        return "VIRAR_DIREITA"

if __name__ == "__main__":
    import mapa

    tamanho = 5
    inicio = (0, 0)
    mundo = mapa.gerar_mapa(tamanho, inicio)
    agente = Agente_v2(tamanho=tamanho)
    wumpus_vivo = True

    print(f"MUNDO DE WUMPUS ({tamanho}x{tamanho}) | Agente_v2")
    mapa.mostrar_mapa(mundo, tamanho, agente)

    for passo in range(1, 101):
        pos = agente.posicao()
        print("=" * 40)
        print(f"Passo {passo} | Posição: {pos} | Direção: {agente.direcao} | Ouro: {agente.tem_ouro} | Flecha: {agente.flecha}")

        if pos in set(mundo["pocos"]):
            print("☠ Caiu em um poço!")
            mapa.mostrar_mapa(mundo, tamanho, agente)
            break

        if wumpus_vivo and pos == mundo["wumpus"]:
            print("☠ Encontrou o Wumpus!")
            mapa.mostrar_mapa(mundo, tamanho, agente)
            break

        percepcoes = mapa.obter_percepcoes_dict(pos, mundo, tamanho, wumpus_vivo=wumpus_vivo)
        print("Percepções:", percepcoes)

        acao = agente.escolher_e_executar_acao(percepcoes, DIRECOES, MOVIMENTOS)
        print(f"→ Ação v2: {acao}")

        if acao == "PEGAR_OURO" and pos == mundo["ouro"]:
            mundo["ouro"] = None
            print("✓ Ouro coletado!")
        elif acao == "ATIRAR_FLECHA" and agente.flecha:
            agente.flecha = False
            dx, dy = MOVIMENTOS[agente.direcao]
            fx, fy = pos[0] + dx, pos[1] + dy
            while 0 <= fx < tamanho and 0 <= fy < tamanho:
                if wumpus_vivo and (fx, fy) == mundo["wumpus"]:
                    wumpus_vivo = False
                    agente.wumpus_vivo = False
                    print("✓ Wumpus eliminado!")
                    break
                fx += dx
                fy += dy
        elif acao == "SAIR":
            print("🏆 Missão encerrada!")
            mapa.mostrar_mapa(mundo, tamanho, agente)
            break

        mapa.mostrar_mapa(mundo, tamanho, agente)