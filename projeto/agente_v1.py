import random

# ==================================================
# AGENTE
# ==================================================

class Agente_v1:

    def __init__(self):

        self.x = 0
        self.y = 0

        # começa olhando para Leste
        self.direcao = "L"

        self.tem_ouro = False
        self.flecha = True

    # ----------------------------------------------

    def virar_esquerda(self, DIRECOES):

        indice = DIRECOES.index(self.direcao)
        self.direcao = DIRECOES[(indice - 1) % 4]

    # ----------------------------------------------

    def virar_direita(self, DIRECOES):

        indice = DIRECOES.index(self.direcao)
        self.direcao = DIRECOES[(indice + 1) % 4]

    # ----------------------------------------------

    def virar_randomico(self, DIRECOES):

        escolha = random.choice(["esquerda", "direita"])

        if escolha == "esquerda":
            self.virar_esquerda(DIRECOES)
        else:
            self.virar_direita(DIRECOES)

        print(f"→ Virou para {escolha}")

    # ----------------------------------------------

    def avancar(self, TAMANHO, MOVIMENTOS):

        dx, dy = MOVIMENTOS[self.direcao]

        novo_x = self.x + dx
        novo_y = self.y + dy

        if not (0 <= novo_x < TAMANHO and 0 <= novo_y < TAMANHO):
            return False

        self.x = novo_x
        self.y = novo_y

        return True

    # ----------------------------------------------

    def posicao(self):
        return (self.x, self.y)