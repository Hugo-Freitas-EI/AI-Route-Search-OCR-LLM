"""
main.py — Ponto de entrada da aplicação.

Orquestra os restantes módulos:
  - grafo.py      : grafo de cidades, heurística e lista de cidades
  - algoritmos.py : algoritmos de procura (UCS, DLS, Sôfrega, A*)
  - ocr.py        : login por leitura de matrícula (fast-alpr)
  - llm.py        : atrações turísticas via LLM local (Ollama)

Este módulo trata apenas dos menus e do ciclo principal da aplicação.
"""

from grafo import CIDADES
from algoritmos import custo_uniforme, profundidade_limitada, procura_sofrega, astar
import ocr
import llm


def mostrar_resultado(caminho, custo, algoritmo, matricula):
    """Exibe o resultado final de forma formatada."""
    print("\n" + "="*60)
    print("  RESULTADO FINAL")
    print("="*60)
    if caminho:
        print(f"  Algoritmo  : {algoritmo}")
        print(f"  Matrícula  : {matricula}")
        print(f"  Caminho    : {' → '.join(caminho)}")
        print(f"  Distância  : {custo} km")
        print(f"  Nº paragens: {len(caminho) - 1}")
    else:
        print("  ✗ Não foi possível encontrar um caminho.")


def selecionar_cidade(prompt: str) -> str:
    """Mostra lista de cidades e pede escolha ao utilizador."""
    print(f"\n  {prompt}")
    for i, cidade in enumerate(CIDADES, 1):
        print(f"  {i:>2}. {cidade}")
    while True:
        try:
            escolha = int(input("\n  Número da cidade: "))
            if 1 <= escolha <= len(CIDADES):
                return CIDADES[escolha - 1]
            print("  ⚠ Número inválido.")
        except ValueError:
            print("  ⚠ Introduz um número.")


def selecionar_algoritmo() -> str:
    """Menu de seleção de algoritmo."""
    print("\n  Escolha o algoritmo de procura:")
    print("  1. Custo Uniforme (procura cega)")
    print("  2. Profundidade Limitada (procura cega)")
    print("  3. Procura Sôfrega (heurística)")
    print("  4. A* (heurística)")
    while True:
        try:
            op = int(input("\n  Opção: "))
            if 1 <= op <= 4:
                return str(op)
            print("  ⚠ Opção inválida.")
        except ValueError:
            print("  ⚠ Introduz um número.")


def main():
    print("\n" + "█"*60)
    print("  SISTEMA DE PROCURA DE CAMINHOS - IA 2026")
    print("  Trabalho Prático Final")
    print("█"*60)

    # Login por OCR
    matricula = ocr.login()
    print(f"\n  ✓ Sessão iniciada com matrícula: {matricula}")

    while True:
        # Seleção de cidades
        origem = selecionar_cidade("Cidade de ORIGEM:")
        destino = selecionar_cidade("Cidade de DESTINO:")

        if origem == destino:
            print("  ⚠ Origem e destino são iguais. Escolhe cidades diferentes.")
            continue

        # Seleção de algoritmo
        opcao = selecionar_algoritmo()

        # Execução do algoritmo
        if opcao == "1":
            caminho, custo = custo_uniforme(origem, destino)
            algoritmo = "Custo Uniforme"
        elif opcao == "2":
            limite = input("  Limite de profundidade (Enter = 10): ").strip()
            limite = int(limite) if limite.isdigit() else 10
            caminho, custo = profundidade_limitada(origem, destino, limite)
            algoritmo = f"Profundidade Limitada (limite={limite})"
        elif opcao == "3":
            caminho, custo = procura_sofrega(origem, destino)
            algoritmo = "Procura Sôfrega"
        else:
            caminho, custo = astar(origem, destino)
            algoritmo = "A*"

        # Resultado
        mostrar_resultado(caminho, custo, algoritmo, matricula)

        # Atrações turísticas via LLM
        if caminho:
            ver_atracoes = input("\n  Ver atrações turísticas das cidades? (s/n): ").strip().lower()
            if ver_atracoes == "s":
                llm.mostrar_atracoes(caminho)

        # Continuar?
        continuar = input("\n  Nova procura? (s/n): ").strip().lower()
        if continuar != "s":
            print("\n  Até breve! 👋\n")
            break


if __name__ == "__main__":
    main()
