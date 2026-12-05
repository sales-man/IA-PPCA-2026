from concurrent.futures import ProcessPoolExecutor
import csv
import importlib
import inspect
import os
import random
import statistics
import time

import mapa

DIRECOES = ["N", "L", "S", "O"]
MOVIMENTOS = {
    "N": (0, 1),
    "L": (1, 0),
    "S": (0, -1),
    "O": (-1, 0),
}

TAMANHOS = [4, 5, 10, 15, 20]
REPLICACOES = 30


# ==================================================
# AMBIENTE FIXO POR TAMANHO n (BASEADO EM MAPA.PY)
# ==================================================

class CenarioWumpus:
    def __init__(self, n, pocos, wumpus, ouro):
        self.n = n
        self.pocos = set(pocos)
        self.pocoes = self.pocos
        self.wumpus = wumpus
        self.ouro = ouro
        self.wumpus_vivo = True

    def percepcoes(self, x, y, wumpus_vivo=None):
        vivo = self.wumpus_vivo if wumpus_vivo is None else wumpus_vivo
        mundo_tmp = {
            "pocos": self.pocos,
            "wumpus": self.wumpus,
            "ouro": self.ouro,
        }
        return mapa.obter_percepcoes_dict((x, y), mundo_tmp, self.n, wumpus_vivo=vivo)


def gerar_cenario_fixo(n, seed):
    rng = random.Random(seed)
    prob_poco = 0.12 if n <= 5 else 0.10
    dados = mapa.gerar_mapa(n, (0, 0), rng=rng, prob_poco=prob_poco)
    return CenarioWumpus(
        n=n,
        pocos=dados["pocos"],
        wumpus=dados["wumpus"],
        ouro=dados["ouro"],
    )


# ==================================================
# CARREGAMENTO DOS MÓDULOS EXTERNOS
# ==================================================

def _carregar_classe(nome_modulo, candidatos_classe):
    modulo = importlib.import_module(nome_modulo)
    for nome_cls in candidatos_classe:
        if hasattr(modulo, nome_cls):
            return getattr(modulo, nome_cls)
    raise ImportError(
        f"Nenhuma das classes {candidatos_classe} foi encontrada em '{nome_modulo}.py'."
    )


def _instanciar_flexivel(cls, n, kwargs_ag, rng=None):
    sig = inspect.signature(cls.__init__)
    params = sig.parameters
    kwargs = {}

    if "n" in params:
        kwargs["n"] = n
    elif "tamanho" in params:
        kwargs["tamanho"] = n
    elif "TAMANHO" in params:
        kwargs["TAMANHO"] = n

    if rng is not None and "rng" in params:
        kwargs["rng"] = rng

    mapeamento_ag = {
        "tam_populacao": ["tam_populacao", "tam_pop", "populacao", "tamanho_populacao"],
        "geracoes": ["geracoes", "num_geracoes", "n_geracoes"],
        "taxa_cruzamento": ["taxa_cruzamento", "pc", "prob_cruzamento"],
        "taxa_mutacao": ["taxa_mutacao", "pm", "prob_mutacao"],
    }

    for chave_padrao, aliases in mapeamento_ag.items():
        if chave_padrao in kwargs_ag:
            for alias in aliases:
                if alias in params:
                    kwargs[alias] = kwargs_ag[chave_padrao]
                    break

    return cls(**kwargs)


def _chamar_avancar(agente, n):
    sig = inspect.signature(agente.avancar)
    pos_params = [
        p for name, p in sig.parameters.items()
        if name != "self" and p.kind in (inspect.Parameter.POSITIONAL_ONLY, inspect.Parameter.POSITIONAL_OR_KEYWORD)
    ]
    if len(pos_params) >= 2:
        return agente.avancar(n, MOVIMENTOS)
    if len(pos_params) == 1:
        return agente.avancar(n)
    return agente.avancar()


def _chamar_virar(agente, sentido):
    if sentido == "esquerda":
        metodo = getattr(agente, "virar_esquerda")
    else:
        metodo = getattr(agente, "virar_direita")

    sig = inspect.signature(metodo)
    pos_params = [
        p for name, p in sig.parameters.items()
        if name != "self" and p.kind in (inspect.Parameter.POSITIONAL_ONLY, inspect.Parameter.POSITIONAL_OR_KEYWORD)
    ]
    if len(pos_params) >= 1:
        return metodo(DIRECOES)
    return metodo()


# ==================================================
# ADAPTADOR PARA EXECUÇÃO UNIFORME
# ==================================================

class AdaptadorAgente:
    def __init__(self, versao, n, cenario, rng):
        self.versao = versao
        self.n = n
        self.cenario = cenario
        self.rng = rng
        self.plano = []
        self.cursor = 0

        if versao == "v1":
            cls = _carregar_classe("agente_v1", ["Agente_v1", "AgenteV1"])
            self.agente = _instanciar_flexivel(cls, n, {}, rng=rng)
        elif versao == "v2":
            cls = _carregar_classe("agente_v2", ["Agente_v2", "AgenteV2"])
            self.agente = _instanciar_flexivel(cls, n, {}, rng=rng)
        elif versao == "v3":
            cls = _carregar_classe("agente_v3", ["Agente_v3", "AgenteV3"])
            self.agente = _instanciar_flexivel(
                cls,
                n,
                {
                    "tam_populacao": 50,
                    "geracoes": 1000,
                    "taxa_cruzamento": 0.85,
                    "taxa_mutacao": 0.05,
                },
                rng=rng,
            )
            self._preparar_v3()
        else:
            raise ValueError(f"Versão inválida: {versao}")

        self.agente.x = getattr(self.agente, "x", 0)
        self.agente.y = getattr(self.agente, "y", 0)
        self.agente.direcao = getattr(self.agente, "direcao", "L")
        self.agente.tem_ouro = getattr(self.agente, "tem_ouro", False)
        self.agente.flecha = getattr(self.agente, "flecha", True)

    def _preparar_v3(self):
        ag = self.agente
        if hasattr(ag, "treinar"):
            sig = inspect.signature(ag.treinar)
            params = [p for name, p in sig.parameters.items() if name != "self"]
            if len(params) >= 1:
                ag.treinar(self.cenario)
            else:
                ag.treinar()

        if hasattr(ag, "resetar_estado"):
            ag.resetar_estado()

        for attr in ("melhor_cromossomo", "melhor_plano", "plano", "cromossomo"):
            if hasattr(ag, attr) and getattr(ag, attr):
                self.plano = list(getattr(ag, attr))
                break

    @property
    def x(self):
        return self.agente.x

    @property
    def y(self):
        return self.agente.y

    @property
    def direcao(self):
        return self.agente.direcao

    @property
    def tem_ouro(self):
        return bool(getattr(self.agente, "tem_ouro", False))

    @tem_ouro.setter
    def tem_ouro(self, valor):
        self.agente.tem_ouro = valor

    @property
    def flecha(self):
        return bool(getattr(self.agente, "flecha", False))

    @flecha.setter
    def flecha(self, valor):
        self.agente.flecha = valor

    def executar_passo_v2(self, perc, cenario, wumpus_vivo, ouro_no_mapa):
        ag = self.agente
        if hasattr(ag, "escolher_e_executar_acao"):
            acao = str(ag.escolher_e_executar_acao(perc, DIRECOES, MOVIMENTOS)).upper()
        elif hasattr(ag, "escolher_acao"):
            acao = str(ag.escolher_acao(perc)).upper()
        else:
            raise AttributeError("Agente_v2 não possui 'escolher_e_executar_acao'.")

        delta = -1
        morreu = False
        saiu = False

        if acao == "PEGAR_OURO":
            if not self.tem_ouro and (self.x, self.y) == ouro_no_mapa:
                self.tem_ouro = True
                ouro_no_mapa = None
        elif acao == "ATIRAR_FLECHA":
            if self.flecha:
                self.flecha = False
                dx, dy = MOVIMENTOS[self.direcao]
                fx, fy = self.x + dx, self.y + dy
                while 0 <= fx < self.n and 0 <= fy < self.n:
                    if wumpus_vivo and (fx, fy) == cenario.wumpus:
                        wumpus_vivo = False
                        if hasattr(ag, "wumpus_vivo"):
                            ag.wumpus_vivo = False
                        delta += 1000
                        break
                    fx += dx
                    fy += dy

        pos = (self.x, self.y)
        if pos in cenario.pocos or (wumpus_vivo and pos == cenario.wumpus):
            delta -= 1000
            morreu = True

        if not morreu and (acao == "SAIR" or (self.tem_ouro and pos == (0, 0))):
            if self.tem_ouro and pos == (0, 0):
                delta += 1000
            saiu = True

        return delta, wumpus_vivo, ouro_no_mapa, morreu, saiu


# ==================================================
# EXECUÇÃO DO EXPERIMENTO
# ==================================================

def simular_uma_vez(versao, cenario, seed):
    rng = random.Random(seed)
    adaptador = AdaptadorAgente(versao, cenario.n, cenario, rng)
    limite = max(100, 12 * (cenario.n ** 2))

    wumpus_vivo = True
    ouro_no_mapa = cenario.ouro
    pontuacao = 0
    acoes = 0
    sucesso = False

    for _ in range(limite):
        perc = cenario.percepcoes(adaptador.x, adaptador.y, wumpus_vivo)
        perc["brilho"] = (ouro_no_mapa is not None) and ((adaptador.x, adaptador.y) == ouro_no_mapa)

        if versao == "v2":
            acoes += 1
            delta, wumpus_vivo, ouro_no_mapa, morreu, saiu = adaptador.executar_passo_v2(
                perc, cenario, wumpus_vivo, ouro_no_mapa
            )
            pontuacao += delta
            if morreu:
                break
            if saiu:
                sucesso = adaptador.tem_ouro and ((adaptador.x, adaptador.y) == (0, 0))
                break
        else:
            if perc["brilho"] and not adaptador.tem_ouro:
                acao = "PEGAR_OURO"
            elif adaptador.tem_ouro and (adaptador.x, adaptador.y) == (0, 0):
                acao = "SAIR"
            elif versao == "v1":
                r = rng.random()
                acao = "AVANCAR" if r < 0.50 else ("VIRAR_ESQUERDA" if r < 0.75 else "VIRAR_DIREITA")
            else:
                if adaptador.cursor >= len(adaptador.plano):
                    acao = "SAIR"
                else:
                    gene = adaptador.plano[adaptador.cursor]
                    adaptador.cursor += 1
                    acao = gene.upper() if isinstance(gene, str) else {
                        0: "AVANCAR",
                        1: "VIRAR_ESQUERDA",
                        2: "VIRAR_DIREITA",
                        3: "PEGAR_OURO",
                        4: "ATIRAR_FLECHA",
                    }.get(gene, "AVANCAR")

            acoes += 1
            delta = -1
            morreu = False
            saiu = False

            if acao == "AVANCAR":
                if _chamar_avancar(adaptador.agente, adaptador.n):
                    pos = (adaptador.x, adaptador.y)
                    if pos in cenario.pocos or (wumpus_vivo and pos == cenario.wumpus):
                        delta -= 1000
                        morreu = True
            elif acao in ("VIRAR_ESQUERDA", "ESQUERDA"):
                _chamar_virar(adaptador.agente, "esquerda")
            elif acao in ("VIRAR_DIREITA", "DIREITA"):
                _chamar_virar(adaptador.agente, "direita")
            elif acao == "PEGAR_OURO":
                if not adaptador.tem_ouro and (adaptador.x, adaptador.y) == ouro_no_mapa:
                    adaptador.tem_ouro = True
                    ouro_no_mapa = None
            elif acao == "ATIRAR_FLECHA":
                if adaptador.flecha:
                    adaptador.flecha = False
                    dx, dy = MOVIMENTOS[adaptador.direcao]
                    fx, fy = adaptador.x + dx, adaptador.y + dy
                    while 0 <= fx < adaptador.n and 0 <= fy < adaptador.n:
                        if wumpus_vivo and (fx, fy) == cenario.wumpus:
                            wumpus_vivo = False
                            delta += 1000
                            break
                        fx += dx
                        fy += dy

            if not morreu and adaptador.tem_ouro and (adaptador.x, adaptador.y) == (0, 0):
                delta += 1000
                saiu = True
            elif acao == "SAIR":
                saiu = True

            pontuacao += delta
            if morreu:
                break
            if saiu:
                sucesso = adaptador.tem_ouro and ((adaptador.x, adaptador.y) == (0, 0))
                break

    return {
        "sucesso": 1 if sucesso else 0,
        "pontuacao": pontuacao,
        "acoes": acoes,
    }


def _rodar_replicacao(args):
    versao, cenario, seed = args
    return simular_uma_vez(versao, cenario, seed)


def main():
    linhas_csv = []
    max_workers = min(REPLICACOES, os.cpu_count() or 1)

    print(f"{'n':>3} | {'Agente':<4} | {'Sucesso (%)':>11} | {'Pont. Média':>11} | {'Ações Méd.':>10} | {'Tempo (s)':>9}")
    print("-" * 75)

    for n in TAMANHOS:
        cenario = gerar_cenario_fixo(n=n, seed=1000 + n)
        for versao in ("v1", "v2", "v3"):
            t0 = time.perf_counter()
            tarefas = [
                (versao, cenario, 5000 + n * 100 + r)
                for r in range(REPLICACOES)
            ]
            if versao == "v3" and max_workers > 1:
                with ProcessPoolExecutor(max_workers=max_workers) as pool:
                    rodadas = list(pool.map(_rodar_replicacao, tarefas))
            else:
                rodadas = [simular_uma_vez(*t) for t in tarefas]
            duracao = time.perf_counter() - t0

            sucesso_pct = 100.0 * statistics.mean(x["sucesso"] for x in rodadas)
            pont_media = statistics.mean(x["pontuacao"] for x in rodadas)
            acoes_media = statistics.mean(x["acoes"] for x in rodadas)

            print(
                f"{n:>3} | {versao:<4} | {sucesso_pct:>10.1f}% | {pont_media:>11.2f} | {acoes_media:>10.1f} | {duracao:>9.2f}"
            )

            linhas_csv.append({
                "tamanho_n": n,
                "agente": versao,
                "replicacoes": REPLICACOES,
                "taxa_sucesso_pct": round(sucesso_pct, 2),
                "pontuacao_media": round(pont_media, 2),
                "acoes_media": round(acoes_media, 2),
                "tempo_total_s": round(duracao, 2),
            })

    with open("resultados_wumpus.csv", "w", newline="", encoding="utf-8") as f:
        escritor = csv.DictWriter(f, fieldnames=list(linhas_csv[0].keys()))
        escritor.writeheader()
        escritor.writerows(linhas_csv)

    print("\nConcluído! Resultados salvos em 'resultados_wumpus.csv'.")


if __name__ == "__main__":
    main()