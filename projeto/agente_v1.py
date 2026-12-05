import random

DIRECOES_PADRAO = ["N", "L", "S", "O"]
MOVIMENTOS_PADRAO = {
    "N": (0, 1),
    "L": (1, 0),
    "S": (0, -1),
    "O": (-1, 0),
}


# ==================================================
# AGENTE REATIVO / ALEATÓRIO (V1)
# ==================================================

class Agente_v1:

    def __init__(self, tamanho=4, rng=None):
        self.tamanho = tamanho
        self.rng = rng if rng is not None else random
        self.x = 0
        self.y = 0

        # Começa olhando para Leste
        self.direcao = "L"

        self.tem_ouro = False
        self.flecha = True

    # ----------------------------------------------

    def virar_esquerda(self, DIRECOES=DIRECOES_PADRAO):
        indice = DIRECOES.index(self.direcao)
        self.direcao = DIRECOES[(indice - 1) % 4]

    # ----------------------------------------------

    def virar_direita(self, DIRECOES=DIRECOES_PADRAO):
        indice = DIRECOES.index(self.direcao)
        self.direcao = DIRECOES[(indice + 1) % 4]

    # ----------------------------------------------

    def virar_randomico(self, DIRECOES=DIRECOES_PADRAO):
        escolha = self.rng.choice(["esquerda", "direita"])
        if escolha == "esquerda":
            self.virar_esquerda(DIRECOES)
        else:
            self.virar_direita(DIRECOES)
        return escolha

    # ----------------------------------------------

    def avancar(self, TAMANHO=None, MOVIMENTOS=MOVIMENTOS_PADRAO):
        limite = TAMANHO if TAMANHO is not None else self.tamanho
        dx, dy = MOVIMENTOS[self.direcao]

        novo_x = self.x + dx
        novo_y = self.y + dy

        if not (0 <= novo_x < limite and 0 <= novo_y < limite):
            return False

        self.x = novo_x
        self.y = novo_y
        return True

    # ----------------------------------------------

    def posicao(self):
        return (self.x, self.y)

    # ----------------------------------------------

    def decidir_acao(self, percepcoes=None):
        """
        Decisão reativa simples para o Agente_v1:
        - Coleta o ouro se perceber brilho
        - Sai se já tiver o ouro e estiver em (0, 0)
        - Caso contrário, escolhe entre avançar ou girar aleatoriamente
        """
        if isinstance(percepcoes, dict):
            tem_brilho = bool(percepcoes.get("brilho"))
        elif isinstance(percepcoes, (list, tuple, set)):
            tem_brilho = "brilho" in percepcoes
        else:
            tem_brilho = False

        if tem_brilho and not self.tem_ouro:
            return "PEGAR_OURO"

        if self.tem_ouro and (self.x, self.y) == (0, 0):
            return "SAIR"

        r = self.rng.random()
        if r < 0.50:
            return "AVANCAR"
        if r < 0.75:
            return "VIRAR_ESQUERDA"
        return "VIRAR_DIREITA"

if __name__ == "__main__":
    import mapa

    tamanho = 5
    inicio = (0, 0)
    mundo = mapa.gerar_mapa(tamanho, inicio)
    agente = Agente_v1(tamanho=tamanho)
    wumpus_vivo = True

    print(f"MUNDO DE WUMPUS ({tamanho}x{tamanho}) | Agente_v1")
    mapa.mostrar_mapa(mundo, tamanho, agente)

    for passo in range(1, 51):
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

        percepcoes = mapa.obter_percepcoes(pos, mundo, tamanho, wumpus_vivo=wumpus_vivo)
        print("Percepções:", percepcoes)

        if "brilho" in percepcoes and not agente.tem_ouro:
            print("✓ Ouro coletado!")
            agente.tem_ouro = True
            mundo["ouro"] = None
            mapa.mostrar_mapa(mundo, tamanho, agente)
            continue

        if agente.tem_ouro and pos == inicio:
            print("🏆 Retornou ao início com o ouro! Missão concluída!")
            mapa.mostrar_mapa(mundo, tamanho, agente)
            break

        if "fedor" in percepcoes and agente.flecha:
            agente.flecha = False
            print("→ Atirou a flecha")
            dx, dy = MOVIMENTOS_PADRAO[agente.direcao]
            fx, fy = pos[0] + dx, pos[1] + dy
            while 0 <= fx < tamanho and 0 <= fy < tamanho:
                if wumpus_vivo and (fx, fy) == mundo["wumpus"]:
                    wumpus_vivo = False
                    print("✓ Wumpus eliminado!")
                    break
                fx += dx
                fy += dy
        elif "brisa" in percepcoes:
            escolha = agente.virar_randomico()
            print(f"→ Sentiu brisa, virou para {escolha}")
            if agente.avancar(tamanho, MOVIMENTOS_PADRAO):
                print("→ Avançou após mudar direção")
        else:
            if agente.avancar(tamanho, MOVIMENTOS_PADRAO):
                print("→ Avançou")
            else:
                escolha = agente.virar_randomico()
                print(f"→ Impacto na parede, virou para {escolha}")

        mapa.mostrar_mapa(mundo, tamanho, agente)