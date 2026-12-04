import csv
from collections import defaultdict
import matplotlib.pyplot as plt


def carregar_dados(caminho_csv="resultados_wumpus.csv"):
    dados = defaultdict(dict)
    tamanhos = set()
    agentes = []

    with open(caminho_csv, mode="r", encoding="utf-8") as arquivo:
        leitor = csv.DictReader(arquivo)
        for linha in leitor:
            n = int(linha["tamanho_n"])
            agente = linha["agente"].strip()
            sucesso = float(linha["taxa_sucesso_pct"])
            pontuacao = float(linha["pontuacao_media"])

            tamanhos.add(n)
            if agente not in agentes:
                agentes.append(agente)

            dados[agente][n] = {
                "sucesso": sucesso,
                "pontuacao": pontuacao,
            }

    return sorted(tamanhos), agentes, dados


def plotar_metrica(tamanhos, agentes, dados, chave, titulo, rotulo_y, nome_arquivo):
    plt.figure(figsize=(9, 5.5))

    x_labels = [f"{n}x{n}" for n in tamanhos]
    x_pos = list(range(len(tamanhos)))

    for agente in agentes:
        valores = [dados[agente].get(n, {}).get(chave, 0.0) for n in tamanhos]
        plt.plot(x_pos, valores, marker="o", linewidth=2.2, markersize=7, label=f"Agente {agente}")

        for idx, val in enumerate(valores):
            plt.annotate(
                f"{val:.1f}",
                (x_pos[idx], val),
                textcoords="offset points",
                xytext=(0, 8),
                ha="center",
                fontsize=8.5,
            )

    plt.axhline(0, color="gray", linestyle="--", linewidth=0.9, alpha=0.7)
    plt.xticks(x_pos, x_labels)
    plt.xlabel("Dimensão do Ambiente (n x n)")
    plt.ylabel(rotulo_y)
    plt.title(titulo)
    plt.grid(True, linestyle=":", alpha=0.5)
    plt.legend()
    plt.tight_layout()
    plt.savefig(nome_arquivo, dpi=300)
    plt.close()
    print(f"Gráfico salvo em: {nome_arquivo}")


def main():
    tamanhos, agentes, dados = carregar_dados("resultados_wumpus.csv")

    plotar_metrica(
        tamanhos=tamanhos,
        agentes=agentes,
        dados=dados,
        chave="sucesso",
        titulo="Taxa de Sucesso Média por Dimensão do Ambiente (30 execuções)",
        rotulo_y="Taxa de Sucesso (%)",
        nome_arquivo="grafico_taxa_sucesso.png",
    )

    plotar_metrica(
        tamanhos=tamanhos,
        agentes=agentes,
        dados=dados,
        chave="pontuacao",
        titulo="Pontuação Média por Dimensão do Ambiente (30 execuções)",
        rotulo_y="Pontuação Média",
        nome_arquivo="grafico_pontuacao_media.png",
    )


if __name__ == "__main__":
    main()