"""
main.py — Ponto de entrada do programa.

Orquestra os módulos:
  grafo.py      → dados das cidades e heurística
  algoritmos.py → 4 algoritmos de procura
  ocr.py        → login por leitura de matrícula
  llm.py        → atrações turísticas via LLM local

Uso:
  python main.py
"""

from grafo      import CIDADES
from algoritmos import custo_uniforme, profundidade_limitada, procura_sofrega, astar
from ocr        import login
from llm        import mostrar_atracoes


# ─────────────────────────────────────────────────────────────
# INTERFACE — menus e apresentação de resultados
# ─────────────────────────────────────────────────────────────

def selecionar_cidade(prompt: str) -> str:
    """Apresenta a lista de cidades e devolve a escolha do utilizador."""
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
    """Apresenta o menu de algoritmos e devolve a opção escolhida."""
    print("\n  Escolha o algoritmo de procura:")
    print("  1. Custo Uniforme         (procura cega — ótimo)")
    print("  2. Profundidade Limitada  (procura cega — não ótimo)")
    print("  3. Procura Sôfrega        (heurística   — não ótimo)")
    print("  4. A*                     (heurística   — ótimo)")
    while True:
        try:
            op = int(input("\n  Opção: "))
            if 1 <= op <= 4:
                return str(op)
            print("  ⚠ Opção inválida.")
        except ValueError:
            print("  ⚠ Introduz um número.")


def executar_algoritmo(opcao: str, origem: str, destino: str):
    """Corre o algoritmo escolhido e devolve (caminho, custo, nome_algoritmo)."""
    if opcao == "1":
        caminho, custo = custo_uniforme(origem, destino)
        return caminho, custo, "Custo Uniforme"

    elif opcao == "2":
        limite = input("  Limite de profundidade (Enter = 10): ").strip()
        limite = int(limite) if limite.isdigit() else 10
        caminho, custo = profundidade_limitada(origem, destino, limite)
        return caminho, custo, f"Profundidade Limitada (limite={limite})"

    elif opcao == "3":
        caminho, custo = procura_sofrega(origem, destino)
        return caminho, custo, "Procura Sôfrega"

    else:
        caminho, custo = astar(origem, destino)
        return caminho, custo, "A*"


def mostrar_resultado(caminho, custo, algoritmo: str, matricula: str):
    """Apresenta o resultado final de forma formatada."""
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


# ─────────────────────────────────────────────────────────────
# PONTO DE ENTRADA
# ─────────────────────────────────────────────────────────────

def main():
    print("\n" + "█"*60)
    print("  SISTEMA DE PROCURA DE CAMINHOS - IA 2026")
    print("  Trabalho Prático Final")
    print("█"*60)

    # 1. Login por OCR
    matricula = login()
    print(f"\n  ✓ Sessão iniciada com matrícula: {matricula}")

    # 2. Ciclo principal
    while True:
        # Seleção de cidades
        origem  = selecionar_cidade("Cidade de ORIGEM:")
        destino = selecionar_cidade("Cidade de DESTINO:")

        if origem == destino:
            print("  ⚠ Origem e destino são iguais. Escolhe cidades diferentes.")
            continue

        # Seleção e execução do algoritmo
        opcao = selecionar_algoritmo()
        caminho, custo, algoritmo = executar_algoritmo(opcao, origem, destino)

        # Resultado
        mostrar_resultado(caminho, custo, algoritmo, matricula)

        # Atrações turísticas via LLM
        if caminho:
            ver = input("\n  Ver atrações turísticas das cidades? (s/n): ").strip().lower()
            if ver == "s":
                mostrar_atracoes(caminho)

        # Continuar?
        if input("\n  Nova procura? (s/n): ").strip().lower() != "s":
            print("\n  Até breve! 👋\n")
            break


if __name__ == "__main__":
    main()
