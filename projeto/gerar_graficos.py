import csv
from collections import defaultdict
from pathlib import Path
import matplotlib.pyplot as plt


ORDEM_AGENTES = ["v1", "v2", "v3"]


def carregar_dados(caminho_csv="resultados_wumpus.csv"):
    caminho = Path(caminho_csv)
    if not caminho.exists():
        raise FileNotFoundError(f"Arquivo '{caminho_csv}' não encontrado.")

    dados = defaultdict(dict)
    tamanhos = set()
    agentes_encontrados = []

    with caminho.open(mode="r", encoding="utf-8") as arquivo:
        leitor = csv.DictReader(arquivo)
        for linha in leitor:
            n = int(linha["tamanho_n"])
            agente = linha["agente"].strip()

            tamanhos.add(n)
            if agente not in agentes_encontrados:
                agentes_encontrados.append(agente)

            dados[agente][n] = {
                "sucesso": float(linha["taxa_sucesso_pct"]),
                "pontuacao": float(linha["pontuacao_media"]),
                "acoes": float(linha.get("acoes_media", 0.0)),
                "tempo": float(linha.get("tempo_total_s", 0.0)),
            }

    if not tamanhos or not agentes_encontrados:
        raise ValueError(f"Arquivo '{caminho_csv}' não contém registros válidos.")

    agentes_ordenados = [a for a in ORDEM_AGENTES if a in agentes_encontrados] + [
        a for a in agentes_encontrados if a not in ORDEM_AGENTES
    ]
    return sorted(tamanhos), agentes_ordenados, dados


def plotar_metrica(
    tamanhos,
    agentes,
    dados,
    chave,
    titulo,
    rotulo_y,
    nome_arquivo,
    linha_zero=False,
    formato_rotulo="{:.1f}",
):
    plt.figure(figsize=(9, 5.5))

    x_labels = [f"{n}x{n}" for n in tamanhos]
    x_pos = list(range(len(tamanhos)))
    todos_valores = []

    for idx_ag, agente in enumerate(agentes):
        valores = [dados[agente].get(n, {}).get(chave, 0.0) for n in tamanhos]
        todos_valores.extend(valores)

        plt.plot(
            x_pos,
            valores,
            marker="o",
            linewidth=2.2,
            markersize=7,
            label=f"Agente {agente}",
        )

        # Pequeno deslocamento vertical por agente para evitar sobreposição de textos
        offset_y = 8 + (idx_ag - 1) * 11 if len(agentes) == 3 else 8
        for idx, val in enumerate(valores):
            plt.annotate(
                formato_rotulo.format(val),
                (x_pos[idx], val),
                textcoords="offset points",
                xytext=(0, offset_y),
                ha="center",
                fontsize=8.2,
            )

    if todos_valores:
        vmin, vmax = min(todos_valores), max(todos_valores)
        margem = max((vmax - vmin) * 0.15, 5.0)
        plt.ylim(vmin - margem, vmax + margem)

    if linha_zero:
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


def main(caminho_csv="resultados_wumpus.csv"):
    tamanhos, agentes, dados = carregar_dados(caminho_csv)

    plotar_metrica(
        tamanhos=tamanhos,
        agentes=agentes,
        dados=dados,
        chave="sucesso",
        titulo="Taxa de Sucesso Média por Dimensão do Ambiente (30 execuções)",
        rotulo_y="Taxa de Sucesso (%)",
        nome_arquivo="grafico_taxa_sucesso.png",
        linha_zero=False,
        formato_rotulo="{:.1f}%",
    )

    plotar_metrica(
        tamanhos=tamanhos,
        agentes=agentes,
        dados=dados,
        chave="pontuacao",
        titulo="Pontuação Média por Dimensão do Ambiente (30 execuções)",
        rotulo_y="Pontuação Média",
        nome_arquivo="grafico_pontuacao_media.png",
        linha_zero=True,
        formato_rotulo="{:.1f}",
    )

    plotar_metrica(
        tamanhos=tamanhos,
        agentes=agentes,
        dados=dados,
        chave="acoes",
        titulo="Média de Ações por Dimensão do Ambiente (30 execuções)",
        rotulo_y="Média de Ações",
        nome_arquivo="grafico_acoes_media.png",
        linha_zero=False,
        formato_rotulo="{:.1f}",
    )

    plotar_metrica(
        tamanhos=tamanhos,
        agentes=agentes,
        dados=dados,
        chave="tempo",
        titulo="Tempo Total de Execução por Dimensão do Ambiente (30 execuções)",
        rotulo_y="Tempo Total (s)",
        nome_arquivo="grafico_tempo_execucao.png",
        linha_zero=False,
        formato_rotulo="{:.2f}s",
    )


if __name__ == "__main__":
    main()