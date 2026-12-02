import random
import mapa, agente_v1, agente_v2, agente_v3

# ==================================================
# CONFIGURAÇÃO DO AMBIENTE
# ==================================================

TAMANHO = 5

DIRECOES = ["N", "L", "S", "O"]

MOVIMENTOS = {
    "N": (0, 1),
    "S": (0, -1),
    "L": (1, 0),
    "O": (-1, 0)
}

INICIO = (0, 0)

PASSOS = 15

MUNDO = mapa.gerar_mapa(TAMANHO, INICIO)

AGENTE = agente_v3.Agente_v3()


# ==================================================
# SIMULAÇÃO
# ==================================================

def executar():

    #mundo = mapa.gerar_mapa(TAMANHO, INICIO)

    #agente = Agente()

    print("MUNDO DE WUMPUS")
    mapa.mostrar_mapa(MUNDO, TAMANHO, AGENTE)

    for passo in range(PASSOS):

        pos = AGENTE.posicao()

        print("=" * 40)
        print(f"Passo {passo + 1}")
        print(f"Posição: {pos}")
        print(f"Direção: {AGENTE.direcao}")

        # morreu?
        if pos in MUNDO["pocos"]:
            print("☠ Caiu em um poço!")
            break

        if pos == MUNDO["wumpus"]:
            print("☠ Encontrou o Wumpus!")
            break

        percepcoes = mapa.obter_percepcoes(pos, MUNDO, TAMANHO)

        print("Percepções:", percepcoes)

        # -----------------------------
        # REGRAS DO AGENTE
        # -----------------------------

        if "brilho" in percepcoes:

            print("✓ Ouro encontrado!")
            AGENTE.tem_ouro = True
            break

        elif "fedor" in percepcoes:

            if AGENTE.flecha:
                print("→ Atirou a flecha")
                AGENTE.flecha = False

                wx, wy = MUNDO["wumpus"]

                ax, ay = AGENTE.posicao()

                if AGENTE.direcao == "N" and wx == ax and wy > ay:
                    print("✓ Wumpus eliminado")

                elif AGENTE.direcao == "S" and wx == ax and wy < ay:
                    print("✓ Wumpus eliminado")

                elif AGENTE.direcao == "L" and wy == ay and wx > ax:
                    print("✓ Wumpus eliminado")

                elif AGENTE.direcao == "O" and wy == ay and wx < ax:
                    print("✓ Wumpus eliminado")

                atirou = AGENTE.avancar(TAMANHO, MOVIMENTOS)
                if atirou:
                    print("→ Avançou após atirar")


        elif "brisa" in percepcoes:
            print("→ Sentiu brisa")
            AGENTE.virar_randomico(DIRECOES)

            virou = AGENTE.avancar(TAMANHO, MOVIMENTOS)
            if virou:
                print("→ Avançou após mudar direção")

        else:

            avancou = AGENTE.avancar(TAMANHO, MOVIMENTOS)

            if avancou:
                print("→ Avançou")

            else:
                print("→ Impacto na parede")
                AGENTE.virar_randomico(DIRECOES)

        mapa.mostrar_mapa(MUNDO, TAMANHO, AGENTE)

    print("\nFIM DA SIMULAÇÃO")


# ==================================================

if __name__ == "__main__":
    executar()