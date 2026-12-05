import random


# ==================================================
# GERAÇÃO DO MAPA
# ==================================================

def gerar_mapa(TAMANHO, INICIO=(0, 0), rng=None, prob_poco=0.12):
    """
    Gera um mapa n x n para o Mundo de Wumpus.
    Mantém compatibilidade com chamadas `gerar_mapa(TAMANHO, INICIO)` e
    permite passar um `random.Random` em `rng` para cenários reprodutíveis.
    """
    if TAMANHO <= 1:
        raise ValueError("TAMANHO deve ser maior que 1.")

    gerador = rng if rng is not None else random

    zona_segura = {INICIO}
    for dx, dy in ((0, 1), (1, 0)):
        vx, vy = INICIO[0] + dx, INICIO[1] + dy
        if 0 <= vx < TAMANHO and 0 <= vy < TAMANHO:
            zona_segura.add((vx, vy))

    posicoes_livres = [
        (x, y)
        for y in range(TAMANHO)
        for x in range(TAMANHO)
        if (x, y) not in zona_segura
    ]

    # Fallback caso o mapa seja muito pequeno (ex.: 2x2) e zona_segura ocupe tudo
    if len(posicoes_livres) < 2:
        posicoes_livres = [
            (x, y)
            for y in range(TAMANHO)
            for x in range(TAMANHO)
            if (x, y) != INICIO
        ]

    candidatas = list(posicoes_livres)

    ouro = gerador.choice(candidatas)
    candidatas.remove(ouro)

    wumpus = gerador.choice(candidatas)
    candidatas.remove(wumpus)

    # Quantidade de poços proporcional ao tamanho do ambiente
    if TAMANHO <= 5:
        qtd_alvo = max(1, min(len(candidatas), gerador.randint(2, 4)))
    else:
        qtd_alvo = max(2, min(len(candidatas), int(round((TAMANHO ** 2) * prob_poco))))

    pocos = gerador.sample(candidatas, qtd_alvo)
    restantes = [c for c in candidatas if c not in pocos]

    return {
        "tamanho": TAMANHO,
        "inicio": INICIO,
        "wumpus": wumpus,
        "ouro": ouro,
        "pocos": pocos,
        "posicoes": restantes,
    }


# ==================================================
# EXIBIÇÃO DO MAPA
# ==================================================

def mostrar_mapa(mundo, tamanho, agente):
    pocos_set = set(mundo.get("pocos", []))
    pos_agente = agente.posicao() if hasattr(agente, "posicao") else (agente.x, agente.y)

    print("\nMAPA")
    for y in reversed(range(tamanho)):
        linha = []
        for x in range(tamanho):
            pos = (x, y)
            if pos == pos_agente:
                linha.append("A")
            elif pos == mundo.get("wumpus"):
                linha.append("W")
            elif pos == mundo.get("ouro"):
                linha.append("G")
            elif pos in pocos_set:
                linha.append("P")
            else:
                linha.append(".")
        print(" ".join(linha))


# ==================================================
# FUNÇÕES AUXILIARES
# ==================================================

def adjacentes(x, y, TAMANHO):
    vizinhos = []
    for dx, dy in ((0, 1), (0, -1), (1, 0), (-1, 0)):
        nx, ny = x + dx, y + dy
        if 0 <= nx < TAMANHO and 0 <= ny < TAMANHO:
            vizinhos.append((nx, ny))
    return vizinhos


def obter_percepcoes(posicao, mundo, TAMANHO, wumpus_vivo=True):
    """
    Retorna a lista de percepções ativas na `posicao` (compatível com `main.py`).
    """
    x, y = posicao
    pocos_set = set(mundo.get("pocos", []))
    wumpus = mundo.get("wumpus")
    ouro = mundo.get("ouro")

    percepcoes = []

    if ouro is not None and posicao == ouro:
        percepcoes.append("brilho")

    vizinhos = adjacentes(x, y, TAMANHO)

    if wumpus_vivo and wumpus is not None:
        if posicao == wumpus or any(v == wumpus for v in vizinhos):
            percepcoes.append("fedor")

    if any(v in pocos_set for v in vizinhos):
        percepcoes.append("brisa")

    return percepcoes


def obter_percepcoes_dict(posicao, mundo, TAMANHO, wumpus_vivo=True):
    """
    Retorna as percepções no formato de dicionário booleano.
    """
    lista = obter_percepcoes(posicao, mundo, TAMANHO, wumpus_vivo=wumpus_vivo)
    return {
        "brisa": "brisa" in lista,
        "fedor": "fedor" in lista,
        "brilho": "brilho" in lista,
    }