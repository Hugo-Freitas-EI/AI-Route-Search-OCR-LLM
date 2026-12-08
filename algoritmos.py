"""
algoritmos.py — Algoritmos de procura de caminhos.

Implementa 4 algoritmos:
  Procura Cega:
    - custo_uniforme()       : Uniform Cost Search (UCS)
    - profundidade_limitada(): Depth-Limited Search (DLS)
  Procura Heurística:
    - procura_sofrega()      : Greedy Best-First Search
    - astar()                : A* Search

Todos os algoritmos recebem (origem, destino) e devolvem (caminho, custo).
  - caminho : lista de cidades do percurso, ou None se não encontrado
  - custo   : distância total em km, ou None se não encontrado
"""

import heapq
from grafo import GRAFO, HEURISTICA


# ─────────────────────────────────────────────────────────────
# PROCURA CEGA
# ─────────────────────────────────────────────────────────────

def custo_uniforme(origem: str, destino: str):
    """
    Uniform Cost Search (UCS).

    Expande sempre o nó com menor custo acumulado g(n).
    Garante a solução ótima (menor distância total).

    Estrutura da fronteira: min-heap de (custo, cidade, caminho)
    """
    print("\n" + "="*60)
    print(f"  CUSTO UNIFORME: {origem} → {destino}")
    print("="*60)

    fronteira = [(0, origem, [origem])]  # (g, cidade, caminho)
    explorados = set()
    iteracao = 0

    while fronteira:
        custo, cidade, caminho = heapq.heappop(fronteira)

        if cidade in explorados:
            continue

        iteracao += 1
        print(f"  Iter {iteracao:>3} | Expandindo: {cidade:<20} | g={custo} km")

        if cidade == destino:
            print(f"\n  ✓ Destino encontrado!")
            return caminho, custo

        explorados.add(cidade)

        for vizinho, dist in GRAFO.get(cidade, []):
            if vizinho not in explorados:
                heapq.heappush(fronteira, (custo + dist, vizinho, caminho + [vizinho]))

    print("  ✗ Caminho não encontrado.")
    return None, None


def profundidade_limitada(origem: str, destino: str, limite: int = 10):
    """
    Depth-Limited Search (DLS).

    Explora em profundidade mas pára ao atingir o limite.
    Evita ciclos verificando se o vizinho já está no caminho atual.
    Não garante solução ótima.

    Estrutura da fronteira: pilha (LIFO) de (cidade, caminho, custo, profundidade)
    """
    print("\n" + "="*60)
    print(f"  PROFUNDIDADE LIMITADA (limite={limite}): {origem} → {destino}")
    print("="*60)

    pilha = [(origem, [origem], 0, 0)]  # (cidade, caminho, custo, prof)
    iteracao = 0

    while pilha:
        cidade, caminho, custo, prof = pilha.pop()
        iteracao += 1
        print(f"  Iter {iteracao:>3} | Expandindo: {cidade:<20} | Prof: {prof} | g={custo} km")

        if cidade == destino:
            print(f"\n  ✓ Destino encontrado!")
            return caminho, custo

        if prof < limite:
            for vizinho, dist in reversed(GRAFO.get(cidade, [])):
                if vizinho not in caminho:  # evita ciclos no caminho atual
                    pilha.append((vizinho, caminho + [vizinho], custo + dist, prof + 1))

    print("  ✗ Caminho não encontrado (limite atingido).")
    return None, None


# ─────────────────────────────────────────────────────────────
# PROCURA HEURÍSTICA
# ─────────────────────────────────────────────────────────────

def procura_sofrega(origem: str, destino: str):
    """
    Greedy Best-First Search.

    Expande sempre o nó com menor valor heurístico h(n),
    ignorando o custo já acumulado g(n).
    Mais rápido que UCS mas não garante solução ótima.

    Heurística usada: distância em linha reta até Faro.
    Estrutura da fronteira: min-heap de (h, cidade, caminho, custo_real)
    """
    print("\n" + "="*60)
    print(f"  PROCURA SÔFREGA: {origem} → {destino}")
    print("="*60)

    fronteira = [(HEURISTICA.get(origem, 0), origem, [origem], 0)]
    explorados = set()
    iteracao = 0

    while fronteira:
        h, cidade, caminho, custo = heapq.heappop(fronteira)

        if cidade in explorados:
            continue

        iteracao += 1
        print(f"  Iter {iteracao:>3} | Expandindo: {cidade:<20} | h={h:<5} | g={custo} km")

        if cidade == destino:
            print(f"\n  ✓ Destino encontrado!")
            return caminho, custo

        explorados.add(cidade)

        for vizinho, dist in GRAFO.get(cidade, []):
            if vizinho not in explorados:
                heapq.heappush(fronteira, (
                    HEURISTICA.get(vizinho, 0),
                    vizinho,
                    caminho + [vizinho],
                    custo + dist
                ))

    print("  ✗ Caminho não encontrado.")
    return None, None


def astar(origem: str, destino: str):
    """
    A* Search.

    Expande o nó com menor f(n) = g(n) + h(n), onde:
      g(n) = custo acumulado desde a origem
      h(n) = heurística (distância em linha reta até Faro)

    Com heurística admissível, A* é completo e ótimo.
    Estrutura da fronteira: min-heap de (f, g, cidade, caminho)
    """
    print("\n" + "="*60)
    print(f"  A*: {origem} → {destino}")
    print("="*60)

    fronteira = [(HEURISTICA.get(origem, 0), 0, origem, [origem])]
    explorados = {}  # cidade → melhor g conhecido
    iteracao = 0

    while fronteira:
        f, g, cidade, caminho = heapq.heappop(fronteira)

        if cidade in explorados and explorados[cidade] <= g:
            continue

        explorados[cidade] = g
        iteracao += 1
        print(f"  Iter {iteracao:>3} | Expandindo: {cidade:<20} | g={g:<5} | h={HEURISTICA.get(cidade,0):<5} | f={f} km")

        if cidade == destino:
            print(f"\n  ✓ Destino encontrado!")
            return caminho, g

        for vizinho, dist in GRAFO.get(cidade, []):
            novo_g = g + dist
            novo_f = novo_g + HEURISTICA.get(vizinho, 0)
            if vizinho not in explorados or explorados[vizinho] > novo_g:
                heapq.heappush(fronteira, (novo_f, novo_g, vizinho, caminho + [vizinho]))

    print("  ✗ Caminho não encontrado.")
    return None, None
