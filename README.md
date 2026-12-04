# Agentes Inteligentes e Algoritmos Genéticos Aplicados ao Mundo de Wumpus

Este repositório contém os projetos práticos, implementações de agentes e experimentos desenvolvidos ao longo da disciplina **Inteligência Artificial (`PPCAP0048`)**, ministrada pelo Prof. Dr. Otávio Noura Teixeira em 2026, como parte do Programa de Pós-graduação em Computação Aplicada (PPCA), vinculado ao Núcleo de Desenvolvimento Amazônico em Engenharia (NDAE), da Universidade Federal do Pará (UFPA)[cite: 1, 2, 4].

O projeto aborda desde a modelagem estocástica de ambientes parcialmente observáveis até a evolução de comportamentos autônomos por meio de computação bioinspirada (Algoritmos Genéticos)[cite: 19, 22, 85, 203].

## 📌 Visão Geral

O ambiente de aplicação prática adotado na disciplina é o clássico **Mundo de Wumpus**, formulado como uma caverna em grade quadrada de dimensão $n \times n$ ($n \ge 3$) contendo poços sem fundo (`P`), um monstro Wumpus (`W`) e uma barra de ouro (`O`)[cite: 19, 78, 79]. O objetivo central de cada agente é partir da casa inicial `(0,0)`, localizar e coletar o ouro e retornar com segurança à origem maximizando sua medida de desempenho[cite: 19, 22, 23].

Ao longo das atividades avaliativas (Projeto de Desenvolvimento), foram projetadas, implementadas e comparadas **três arquiteturas progressivas de agentes inteligentes**, evoluindo de um sistema puramente reativo sem memória até um agente baseado em aprendizagem evolutiva[cite: 20, 21, 22, 23].

---

## 🧠 Arquiteturas dos Agentes Implementados

### 1. Gerador Aleatório de Ambientes (Etapa 1)
* **Parametrização Dinâmica:** Geração de matrizes quadradas de ordem $n \ge 3$ com quantidade configurável (manual ou proporcional a $n$) de poços, Wumpus e ouro[cite: 19].
* **Restrições de Integridade:** Garantia de que a posição inicial `(0,0)` permaneça livre de objetos e de que poços não se sobreponham ao ouro ou ao Wumpus, propagando automaticamente as percepções adjacentes (`Brisa`, `Fedor`, `Brilho`)[cite: 19, 80].

### 2. Agente Reativo Simples — Versão 1 (Etapa 2)
* **Base de Conhecimento Tabular:** Comportamento guiado estritamente por regras de produção do tipo `Se <percepções> então <ação>`[cite: 20].
* **Limitações Estruturais:** Ausência de memória interna ou histórico de estados; em caso de conflito entre múltiplas regras aplicáveis, a seleção ocorre de forma **aleatória**[cite: 20]. Dispõe de apenas uma flecha[cite: 20].

### 3. Agente Reativo Baseado em Modelo — Versão 2 (Etapa 3)
* **Estrutura de Memória Interna:** Incorpora uma réplica matricial/lista do ambiente para registrar casas visitadas, percepções passadas e inferências sobre regiões seguras ou perigosas[cite: 21].
* **Resolução Inteligente de Conflitos:** Substitui a escolha aleatória da v.1 por critérios heurísticos e de planejamento baseados no estado interno acumulado, enquadrando-se no *Modelo Linear de Estruturas de Agentes*[cite: 21, 140].

### 4. Agente de Aprendizagem via Algoritmos Genéticos — Versão 3 (Etapa 4)
* **Otimização Evolutiva de Rotas:** Emprega Algoritmos Genéticos (AG) para evoluir sequências de ações ($M = \{N, S, L, O\}$) capazes de sair de `(0,0)`, coletar o ouro e retornar à origem desviando de poços e do Wumpus[cite: 22, 215].
* **Componentes Evolutivos:** Implementação de codificação cromossômica de caminhos, seleção (ex.: Torneio), operadores de cruzamento e mutação, além do refinamento iterativo da **Função de Avaliação (Fitness)**[cite: 22, 211].

---

## 📊 Protocolo Experimental e Métricas de Avaliação

Para validar a escalabilidade e a eficiência de cada abordagem, os agentes (`v.1`, `v.2` e `v.3`) são submetidos a um protocolo padronizado de experimentos[cite: 23]:

* **Dimensões de Ambiente ($n$):** `4x4`, `5x5`, `10x10`, `15x15` e `20x20` (com configuração fixa de objetos por cenário)[cite: 23].
* **Replicações Estatísticas:** **30 execuções** independentes por versão de agente em cada tamanho de ambiente para extração do comportamento médio[cite: 23].
* **Sistema de Pontuação (Medida de Desempenho):**
  * Sair da caverna `(0,0)` com o ouro: `+1.000` pontos[cite: 23]
  * Matar o Wumpus: `+1.000` pontos[cite: 23]
  * Cair em um poço ou ser devorado pelo Wumpus: `-1.000` pontos[cite: 23]
  * Custo por ação executada: `-1` ponto[cite: 23]

### Parâmetros Fixos do Algoritmo Genético (Agente v.3)

| Parâmetro | Valor Configurado |
| :--- | :---: |
| **Quantidade de Gerações** | `1.000` |
| **Tamanho da População** | `50` |
| **Taxa de Cruzamento** | `85%` |
| **Taxa de Mutação** | `5%` |

*(Nota: Os resultados comparativos entre as versões `v.1`, `v.2` e `v.3`, bem como as curvas de evolução de Fitness — melhor, pior e média por geração — estão consolidados nos notebooks/relatórios de resultados deste repositório[cite: 25].)*

---

## 📁 Estrutura do Repositório

```text
├── ambiente/                    <-- Gerador aleatório de ambientes do Mundo de Wumpus (Etapa 1)
├── agentes/
│   ├── v1_reativo_simples/      <-- Implementação do Agente Reativo sem memória (Etapa 2)
│   ├── v2_reativo_modelo/       <-- Implementação do Agente com memória e inferência (Etapa 3)
│   └── v3_algoritmo_genetico/   <-- Implementação do Agente Evolutivo via AG (Etapa 4)
├── experimentos/                <-- Scripts de execução (30x por mapa), logs e gráficos de Fitness (Etapa 5)
├── docs/                        <-- Materiais da disciplina, especificações e relatórios das atividades
└── README.md