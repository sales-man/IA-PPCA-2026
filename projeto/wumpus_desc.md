# Mundo de Wumpus - Sistema de Localização e Conjunto de Regras

## Versão 1

- Nesta versão utiliza-se um **agente sem memória**;
- Toma decisões com base nas percepções atuais;
- Sem armazenar informações anteriores ou locais visitados.

---

# 1. Sistema de Localização

Representação por matriz simples, uma grade de dimensões 4 × 4, onde cada célula tem uma coordenada `(x,y)`.

## Representação do Ambiente

```text
(1,4) (2,4) (3,4) (4,4)
(1,3) (2,3) (3,3) (4,3)
(1,2) (2,2) (3,2) (4,2)
(1,1) (2,1) (3,1) (4,1)
```

O agente inicia sua execução na posição:

```text
(1,1)
```


## Orientação do Agente

Além da posição, o agente possui uma orientação que indica a direção para a qual está voltado.

As orientações possíveis são:

* Norte (N)
* Sul (S)
* Leste (L)
* Oeste (O)

O estado atual do agente é representado por:

```text
Agente = (x, y, direção)
```

Exemplo:

```text
Agente = (2,3,N)
```

O agente está na posição `(2,3)` orientado para o `Norte`.

## Movimentação

### Avançar

O avanço depende da orientação atual.

#### Norte

```text
(x,y) → (x,y+1)
```

#### Sul

```text
(x,y) → (x,y−1)
```

#### Leste

```text
(x,y) → (x+1,y)
```

#### Oeste

```text
(x,y) → (x−1,y)
```

## Rotação

### Virar à Direita

```text
Norte → Leste
Leste → Sul
Sul → Oeste
Oeste → Norte
```

### Virar à Esquerda

```text
Norte → Oeste
Oeste → Sul
Sul → Leste
Leste → Norte
```

---

# 2. Conjunto de Regras

## Percepções do Agente

Para cada posição recebe apenas percepções locais.

| Percepção | Significado                  |
| --------- | ---------------------------- |
| Brisa     | Poço em uma sala adjacente   |
| Fedor     | Wumpus em uma sala adjacente |
| Brilho    | Ouro está na sala atual      |
| Impacto   | Colidiu com uma parede       |
| Grito     | Wumpus eliminado             |

Decisões tomadas exclusivamente com base nas percepções atuais.
(Agente sem memoria)

## Regra 1

```text
SE brilho
ENTÃO pegar_ouro
```

## Regra 2

```text
SE fedor
ENTÃO atirar
```

## Regra 3

```text
SE brisa
ENTÃO mudar_direcao (random)
```

## Regra 4

```text
SE impacto
ENTÃO mudar_direcao(random)
```

## Regra 5

```text
SE nenhuma percepção
ENTÃO avançar
```

**Justificativa:** Ausência de sinais == ausencia de perigo ou objetivo.

---

## Representação Formal das Regras

As regras podem ser representadas da seguinte forma:

```text
R1: brilho  → pegar_ouro

R2: fedor   → atirar

R3: brisa   → mudar_direcao (esquerda ou direita)

R4: impacto → mudar_direcao (esquerda ou direita)

R5: ¬brilho ∧ ¬fedor ∧ ¬brisa ∧ ¬impacto
    → avançar
```

---

## Fluxo de Decisão do Agente

```text
INÍCIO

Receber percepções

SE brilho
    pegar_ouro

SENÃO SE fedor
    atirar

SENÃO SE brisa
    mudar_direcao (esquerda ou direita)

SENÃO SE impacto
    mudar_direcao (esquerda ou direita)

SENÃO
    avançar

FIM
```

---