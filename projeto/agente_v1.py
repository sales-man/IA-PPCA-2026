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