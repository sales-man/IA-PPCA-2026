import mapa
import agente_v1
import agente_v2
import agente_v3

# ==================================================
# CONFIGURAÇÃO DO AMBIENTE
# ==================================================

TAMANHO = 5
VERSAO_AGENTE = "v3"  # Opções: "v1", "v2", "v3"

DIRECOES = ["N", "L", "S", "O"]

MOVIMENTOS = {
    "N": (0, 1),
    "S": (0, -1),
    "L": (1, 0),
    "O": (-1, 0),
}

INICIO = (0, 0)
PASSOS = max(30, 6 * (TAMANHO ** 2))


class _AdaptadorMapaParaV3:
    """Adapta o dicionário de `mapa.gerar_mapa` à interface esperada por `Agente_v3`."""

    def __init__(self, mundo, tamanho, wumpus_vivo=True):
        self.n = tamanho
        self.pocos = set(mundo.get("pocos", []))
        self.wumpus = mundo.get("wumpus")
        self.ouro = mundo.get("ouro")
        self.wumpus_vivo = wumpus_vivo

    def clonar(self):
        copia = _AdaptadorMapaParaV3(
            {
                "pocos": set(self.pocos),
                "wumpus": self.wumpus,
                "ouro": self.ouro,
            },
            self.n,
            wumpus_vivo=self.wumpus_vivo,
        )
        return copia


def _criar_agente(versao, tamanho, mundo):
    if versao == "v1":
        agente = agente_v1.Agente_v1()
    elif versao == "v2":
        agente = agente_v2.Agente_v2(tamanho=tamanho)
    elif versao == "v3":
        agente = agente_v3.Agente_v3(n=tamanho, tam_populacao=50, geracoes=200)
        ambiente_v3 = _AdaptadorMapaParaV3(mundo, tamanho)
        agente.treinar(ambiente_v3)
        agente.resetar_estado()
    else:
        raise ValueError(f"Versão de agente inválida: {versao}")

    agente.x, agente.y = INICIO
    agente.direcao = "L"
    agente.tem_ouro = False
    agente.flecha = True
    return agente


def _percepcoes_dict(lista_percepcoes):
    return {
        "brisa": "brisa" in lista_percepcoes,
        "fedor": "fedor" in lista_percepcoes,
        "brilho": "brilho" in lista_percepcoes,
    }


def _atirar_flecha(agente, mundo, tamanho, wumpus_vivo):
    if not getattr(agente, "flecha", False):
        print("→ Sem flecha disponível")
        return wumpus_vivo

    agente.flecha = False
    print("→ Atirou a flecha")

    wx, wy = mundo.get("wumpus")
    ax, ay = agente.posicao()
    dx, dy = MOVIMENTOS[agente.direcao]
    fx, fy = ax + dx, ay + dy

    while 0 <= fx < tamanho and 0 <= fy < tamanho:
        if wumpus_vivo and (fx, fy) == (wx, wy):
            print("✓ Wumpus eliminado!")
            return False
        fx += dx
        fy += dy

    print("→ A flecha não acertou o Wumpus")
    return wumpus_vivo


# ==================================================
# SIMULAÇÃO
# ==================================================

def executar(versao=VERSAO_AGENTE, tamanho=TAMANHO, passos=PASSOS):
    mundo = mapa.gerar_mapa(tamanho, INICIO)
    agente = _criar_agente(versao, tamanho, mundo)
    wumpus_vivo = True
    cursor_v3 = 0
    plano_v3 = getattr(agente, "melhor_cromossomo", []) or []

    print(f"MUNDO DE WUMPUS ({tamanho}x{tamanho}) | Agente: {versao}")
    mapa.mostrar_mapa(mundo, tamanho, agente)

    for passo in range(passos):
        pos = agente.posicao()

        print("=" * 40)
        print(f"Passo {passo + 1} | Posição: {pos} | Direção: {agente.direcao} | Ouro: {agente.tem_ouro} | Flecha: {agente.flecha}")

        pocos_set = set(mundo.get("pocos", []))
        if pos in pocos_set:
            print("☠ Caiu em um poço!")
            mapa.mostrar_mapa(mundo, tamanho, agente)
            break

        if wumpus_vivo and pos == mundo.get("wumpus"):
            print("☠ Encontrou o Wumpus!")
            mapa.mostrar_mapa(mundo, tamanho, agente)
            break

        percepcoes_lista = mapa.obter_percepcoes(pos, mundo, tamanho, wumpus_vivo=wumpus_vivo)
        percepcoes_map = _percepcoes_dict(percepcoes_lista)
        print("Percepções:", percepcoes_lista)

        if "brilho" in percepcoes_lista and not agente.tem_ouro:
            print("✓ Ouro coletado!")
            agente.tem_ouro = True
            mundo["ouro"] = None
            mapa.mostrar_mapa(mundo, tamanho, agente)
            continue

        if agente.tem_ouro and pos == INICIO:
            print("🏆 Retornou ao início com o ouro! Missão concluída!")
            mapa.mostrar_mapa(mundo, tamanho, agente)
            break

        if versao == "v1":
            if "fedor" in percepcoes_lista and agente.flecha:
                wumpus_vivo = _atirar_flecha(agente, mundo, tamanho, wumpus_vivo)
            elif "brisa" in percepcoes_lista:
                print("→ Sentiu brisa")
                agente.virar_randomico(DIRECOES)
                if agente.avancar(tamanho, MOVIMENTOS):
                    print("→ Avançou após mudar direção")
            else:
                if agente.avancar(tamanho, MOVIMENTOS):
                    print("→ Avançou")
                else:
                    print("→ Impacto na parede")
                    agente.virar_randomico(DIRECOES)

        elif versao == "v2":
            acao = agente.escolher_e_executar_acao(percepcoes_map, DIRECOES, MOVIMENTOS)
            print(f"→ Ação v2: {acao}")
            if acao == "ATIRAR_FLECHA":
                wumpus_vivo = _atirar_flecha(agente, mundo, tamanho, wumpus_vivo)
            elif acao == "SAIR":
                mapa.mostrar_mapa(mundo, tamanho, agente)
                break

        elif versao == "v3":
            if cursor_v3 >= len(plano_v3):
                print("→ Fim do plano genético")
                mapa.mostrar_mapa(mundo, tamanho, agente)
                break

            gene = plano_v3[cursor_v3]
            cursor_v3 += 1
            nome_acao = agente_v3.ACOES_NOMES.get(gene, "AVANCAR")
            print(f"→ Gene v3 ({gene}): {nome_acao}")

            if nome_acao == "AVANCAR":
                if agente.avancar(tamanho, MOVIMENTOS):
                    print("→ Avançou")
                else:
                    print("→ Impacto na parede")
            elif nome_acao == "VIRAR_ESQUERDA":
                agente.virar_esquerda(DIRECOES)
            elif nome_acao == "VIRAR_DIREITA":
                agente.virar_direita(DIRECOES)
            elif nome_acao == "PEGAR_OURO":
                if not agente.tem_ouro and pos == mundo.get("ouro"):
                    print("✓ Ouro coletado!")
                    agente.tem_ouro = True
                    mundo["ouro"] = None
            elif nome_acao == "ATIRAR_FLECHA":
                wumpus_vivo = _atirar_flecha(agente, mundo, tamanho, wumpus_vivo)

        mapa.mostrar_mapa(mundo, tamanho, agente)

    print("\nFIM DA SIMULAÇÃO")


if __name__ == "__main__":
    executar()