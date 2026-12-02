import random


# ==================================================
# GERAÇÃO DO MAPA
# ==================================================

def gerar_mapa(TAMANHO, INICIO):
    # todas as posições possíveis exceto a inicial
    posicoes = [
        (x, y)
        for x in range(TAMANHO)
        for y in range(TAMANHO)
        if (x, y) != INICIO
    ]

    # sorteia posição do Wumpus
    wumpus = random.choice(posicoes)
    posicoes.remove(wumpus)

    # sorteia posição do Ouro
    ouro = random.choice(posicoes)
    posicoes.remove(ouro)

    # sorteia entre 2 e 4 poços
    quantidade_pocos = random.randint(1, 2)

    pocos = random.sample(posicoes, quantidade_pocos)

    # cria mapa vazio
    mapa = [["." for _ in range(TAMANHO)] for _ in range(TAMANHO)]

    #print_mapa(mapa)

    return {
        "wumpus": wumpus,
        "ouro": ouro,
        "pocos": pocos,
        "posicoes": posicoes
    }


# ==================================================
# EXIBIÇÃO DO MAPA
# ==================================================

def mostrar_mapa(mundo, tamanho, agente):

    print()

    print("\nMAPA")

    for y in reversed(range(tamanho)):

        linha = []

        for x in range(tamanho):

            pos = (x, y)

            if pos == agente.posicao():
                linha.append("A")

            elif pos == mundo["wumpus"]:
                linha.append("W")

            elif pos == mundo["ouro"]:
                linha.append("G")

            elif pos in mundo["pocos"]:
                linha.append("P")

            else:
                linha.append(".")

        print(" ".join(linha))


# ==================================================
# FUNÇÕES AUXILIARES
# ==================================================

def adjacentes(x, y, TAMANHO):
    vizinhos = []

    for dx, dy in [(0,1),(0,-1),(1,0),(-1,0)]:
        nx = x + dx
        ny = y + dy

        if 0 <= nx < TAMANHO and 0 <= ny < TAMANHO:
            vizinhos.append((nx, ny))

    return vizinhos


def obter_percepcoes(posicao, mundo, TAMANHO):

    x, y = posicao

    percepcoes = []

    if posicao == mundo["ouro"]:
        percepcoes.append("brilho")

    for vizinho in adjacentes(x, y, TAMANHO):

        if vizinho == mundo["wumpus"]:
            percepcoes.append("fedor")

        if vizinho in mundo["pocos"]:
            percepcoes.append("brisa")

    return percepcoes