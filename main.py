"""
Trabalho Prático Final - Inteligência Artificial 2026
Métodos de Procura, OCR e LLM
"""

import heapq
import os
import sys
import requests
import json
from collections import deque

# ─────────────────────────────────────────
# 1. GRAFO DE CIDADES
# ─────────────────────────────────────────

GRAFO = {
    "Aveiro":          [("Porto", 68), ("Viseu", 95), ("Coimbra", 68), ("Leiria", 115)],
    "Braga":           [("Viana do Castelo", 48), ("Vila Real", 106), ("Porto", 53)],
    "Bragança":        [("Vila Real", 137), ("Guarda", 202)],
    "Beja":            [("Évora", 78), ("Faro", 152), ("Setúbal", 142)],
    "Castelo Branco":  [("Coimbra", 159), ("Guarda", 106), ("Portalegre", 80), ("Évora", 203)],
    "Coimbra":         [("Aveiro", 68), ("Viseu", 96), ("Leiria", 67), ("Castelo Branco", 159)],
    "Évora":           [("Lisboa", 150), ("Santarém", 117), ("Portalegre", 131), ("Setúbal", 103), ("Beja", 78), ("Castelo Branco", 203)],
    "Faro":            [("Setúbal", 249), ("Lisboa", 299), ("Beja", 152)],
    "Guarda":          [("Vila Real", 157), ("Viseu", 85), ("Bragança", 202), ("Castelo Branco", 106)],
    "Leiria":          [("Aveiro", 115), ("Lisboa", 129), ("Santarém", 70), ("Coimbra", 67)],
    "Lisboa":          [("Santarém", 78), ("Setúbal", 50), ("Évora", 150), ("Faro", 299), ("Leiria", 129)],
    "Portalegre":      [("Castelo Branco", 80), ("Évora", 131)],
    "Porto":           [("Aveiro", 68), ("Braga", 53), ("Viana do Castelo", 71), ("Vila Real", 116), ("Viseu", 133)],
    "Santarém":        [("Lisboa", 78), ("Leiria", 70), ("Évora", 117)],
    "Setúbal":         [("Lisboa", 50), ("Évora", 103), ("Beja", 142), ("Faro", 249)],
    "Viana do Castelo":[("Braga", 48), ("Porto", 71)],
    "Vila Real":       [("Braga", 106), ("Porto", 116), ("Bragança", 137), ("Guarda", 157), ("Viseu", 110)],
    "Viseu":           [("Aveiro", 95), ("Coimbra", 96), ("Guarda", 85), ("Porto", 133), ("Vila Real", 110)],
}

# Heurística: distância em linha reta até Faro
HEURISTICA_FARO = {
    "Aveiro": 366, "Braga": 454, "Bragança": 487, "Beja": 99,
    "Castelo Branco": 280, "Coimbra": 319, "Évora": 157, "Faro": 0,
    "Guarda": 352, "Leiria": 278, "Lisboa": 195, "Portalegre": 228,
    "Porto": 418, "Santarém": 231, "Setúbal": 168, "Viana do Castelo": 473,
    "Vila Real": 429, "Viseu": 363,
}

CIDADES = sorted(GRAFO.keys())

# ─────────────────────────────────────────
# 2. ALGORITMOS DE PROCURA
# ─────────────────────────────────────────

def custo_uniforme(origem, destino):
    """Uniform Cost Search - expande o nó com menor custo acumulado."""
    print("\n" + "="*60)
    print(f"  CUSTO UNIFORME: {origem} → {destino}")
    print("="*60)

    # (custo, cidade, caminho)
    fronteira = [(0, origem, [origem])]
    explorados = set()
    iteracao = 0

    while fronteira:
        custo, cidade, caminho = heapq.heappop(fronteira)

        if cidade in explorados:
            continue

        iteracao += 1
        print(f"  Iter {iteracao:>3} | Expandindo: {cidade:<20} | Custo acumulado: {custo} km")

        if cidade == destino:
            print(f"\n  ✓ Destino encontrado!")
            return caminho, custo

        explorados.add(cidade)

        for vizinho, dist in GRAFO.get(cidade, []):
            if vizinho not in explorados:
                novo_custo = custo + dist
                heapq.heappush(fronteira, (novo_custo, vizinho, caminho + [vizinho]))

    print("  ✗ Caminho não encontrado.")
    return None, None


def profundidade_limitada(origem, destino, limite=10):
    """Depth-Limited Search - explora em profundidade até um limite."""
    print("\n" + "="*60)
    print(f"  PROFUNDIDADE LIMITADA (limite={limite}): {origem} → {destino}")
    print("="*60)

    # (cidade, caminho, custo, profundidade)
    pilha = [(origem, [origem], 0, 0)]
    iteracao = 0

    while pilha:
        cidade, caminho, custo, prof = pilha.pop()
        iteracao += 1
        print(f"  Iter {iteracao:>3} | Expandindo: {cidade:<20} | Prof: {prof} | Custo: {custo} km")

        if cidade == destino:
            print(f"\n  ✓ Destino encontrado!")
            return caminho, custo

        if prof < limite:
            for vizinho, dist in reversed(GRAFO.get(cidade, [])):
                if vizinho not in caminho:  # evita ciclos
                    pilha.append((vizinho, caminho + [vizinho], custo + dist, prof + 1))

    print("  ✗ Caminho não encontrado (limite atingido).")
    return None, None


def procura_sofrega(origem, destino):
    """Greedy Best-First Search - expande o nó com menor heurística."""
    print("\n" + "="*60)
    print(f"  PROCURA SÔFREGA: {origem} → {destino}")
    print("="*60)

    h_destino = HEURISTICA_FARO  # heurística disponível: distância a Faro
    # (heurística, cidade, caminho, custo_real)
    fronteira = [(h_destino.get(origem, 0), origem, [origem], 0)]
    explorados = set()
    iteracao = 0

    while fronteira:
        h, cidade, caminho, custo = heapq.heappop(fronteira)

        if cidade in explorados:
            continue

        iteracao += 1
        print(f"  Iter {iteracao:>3} | Expandindo: {cidade:<20} | h={h:<5} | Custo real: {custo} km")

        if cidade == destino:
            print(f"\n  ✓ Destino encontrado!")
            return caminho, custo

        explorados.add(cidade)

        for vizinho, dist in GRAFO.get(cidade, []):
            if vizinho not in explorados:
                heapq.heappush(fronteira, (
                    h_destino.get(vizinho, 0),
                    vizinho,
                    caminho + [vizinho],
                    custo + dist
                ))

    print("  ✗ Caminho não encontrado.")
    return None, None


def astar(origem, destino):
    """A* Search - combina custo acumulado com heurística."""
    print("\n" + "="*60)
    print(f"  A*: {origem} → {destino}")
    print("="*60)

    h = HEURISTICA_FARO
    # (f = g + h, g = custo_real, cidade, caminho)
    fronteira = [(h.get(origem, 0), 0, origem, [origem])]
    explorados = {}
    iteracao = 0

    while fronteira:
        f, g, cidade, caminho = heapq.heappop(fronteira)

        if cidade in explorados and explorados[cidade] <= g:
            continue

        explorados[cidade] = g
        iteracao += 1
        print(f"  Iter {iteracao:>3} | Expandindo: {cidade:<20} | g={g:<5} | h={h.get(cidade,0):<5} | f={f} km")

        if cidade == destino:
            print(f"\n  ✓ Destino encontrado!")
            return caminho, g

        for vizinho, dist in GRAFO.get(cidade, []):
            novo_g = g + dist
            novo_f = novo_g + h.get(vizinho, 0)
            if vizinho not in explorados or explorados[vizinho] > novo_g:
                heapq.heappush(fronteira, (novo_f, novo_g, vizinho, caminho + [vizinho]))

    print("  ✗ Caminho não encontrado.")
    return None, None

# ─────────────────────────────────────────
# 3. OCR - LEITURA DE MATRÍCULA
# ─────────────────────────────────────────

def ler_matricula_ocr(caminho_imagem: str) -> str:
    """Lê uma matrícula de uma imagem usando fast-alpr.

    O fast-alpr usa internamente:
      1. YOLOv9 — para detetar e recortar a zona da matrícula na imagem
      2. OCR especializado — para ler os caracteres dentro dessa zona

    Isto resolve os três problemas clássicos:
      - Apanhar texto de outros carros ou sinalética (YOLO isola a matrícula certa)
      - Erros de caracteres em imagens com pouco contraste (OCR especializado)
      - Matrículas em ângulo ou longe (YOLO lida bem com perspetiva)
    """
    try:
        from fast_alpr import ALPR
        import re

        print("\n  🔍 A processar imagem com fast-alpr (YOLO + OCR)...")

        # Inicializa o leitor (descarrega modelos automaticamente na 1ª execução)
        alpr = ALPR(
            detector_model="yolo-v9-t-384-license-plate-end2end",
            ocr_model="global-plates-mobile-vit-v2-model",
        )

        resultados = alpr.predict(caminho_imagem)

        if not resultados:
            print("  ⚠ Nenhuma matrícula detetada.")
            return "ERRO-OCR"

        # Escolhe o resultado com maior confiança
        melhor = max(resultados, key=lambda r: r.ocr.confidence if r.ocr else 0)
        texto_raw = melhor.ocr.text if melhor.ocr else ""
        confianca = melhor.ocr.confidence if melhor.ocr else 0

        # Normaliza e formata: remove tudo exceto letras e números, formata XX-XX-XX
        limpo = re.sub(r'[^A-Z0-9]', '', texto_raw.upper())

        if len(limpo) >= 6:
            t = limpo[:6]
            matricula = f"{t[0:2]}-{t[2:4]}-{t[4:6]}"
        else:
            matricula = limpo or "ERRO-OCR"

        print(f"  ✓ Matrícula detetada: {matricula}  (confiança: {confianca:.1%})")

        # Mostra todas as deteções se houver mais de uma (útil para debug)
        if len(resultados) > 1:
            print(f"  ℹ {len(resultados)} matrículas detetadas na imagem — foi usada a de maior confiança.")

        return matricula

    except ImportError:
        print("  ⚠ fast-alpr não instalado.")
        print("  ⚠ Instala com: pip install fast-alpr")
        print("  ⚠ A usar matrícula de demonstração.")
        return "AB-12-CD"
    except Exception as e:
        print(f"  ⚠ Erro fast-alpr: {e}")
        print("  ⚠ A usar matrícula de demonstração.")
        return "AB-12-CD"


def login_ocr():
    """Sistema de login via OCR de matrícula."""
    print("\n" + "="*60)
    print("  LOGIN - LEITURA DE MATRÍCULA (OCR)")
    print("="*60)
    print("  Opções:")
    print("  1. Fornecer caminho para imagem de matrícula")
    print("  2. Usar matrícula de demonstração")

    opcao = input("\n  Escolha (1/2): ").strip()

    if opcao == "1":
        caminho = input("  Caminho da imagem: ").strip()
        if os.path.exists(caminho):
            matricula = ler_matricula_ocr(caminho)
        else:
            print("  ⚠ Ficheiro não encontrado. A usar demonstração.")
            matricula = "AB-12-CD"
    else:
        matricula = "AB-12-CD"
        print(f"  ✓ Matrícula de demonstração: {matricula}")

    return matricula

# ─────────────────────────────────────────
# 4. LLM LOCAL - ATRAÇÕES TURÍSTICAS
# ─────────────────────────────────────────

def obter_atracoes_llm(cidade: str) -> str:
    """Consulta LLM local (Ollama) para as 3 principais atrações de uma cidade."""
    prompt = (
        f"Lista as 3 principais atrações turísticas de {cidade}, Portugal. "
        f"Responde apenas com uma lista numerada, sem introdução nem conclusão."
    )
    try:
        response = requests.post(
            "http://localhost:11434/api/generate",
            json={"model": "llama3", "prompt": prompt, "stream": False},
            timeout=30
        )
        if response.status_code == 200:
            return response.json().get("response", "Sem resposta do modelo.").strip()
        else:
            return f"Erro HTTP {response.status_code}"
    except requests.exceptions.ConnectionError:
        # Fallback com dados estáticos quando Ollama não está disponível
        fallback = {
            "Aveiro": "1. Moliceiros no Canal Central\n2. Museu de Aveiro\n3. Praia da Costa Nova",
            "Braga": "1. Bom Jesus do Monte\n2. Sé de Braga\n3. Palácio dos Biscainhos",
            "Bragança": "1. Castelo de Bragança\n2. Cidadela Medieval\n3. Museu Abade de Baçal",
            "Beja": "1. Castelo de Beja\n2. Museu Regional Rainha D. Leonor\n3. Igreja de Santa Maria",
            "Castelo Branco": "1. Jardim do Paço Episcopal\n2. Museu Francisco Tavares Proença Júnior\n3. Castelo de Castelo Branco",
            "Coimbra": "1. Universidade de Coimbra\n2. Mosteiro de Santa Cruz\n3. Portugal dos Pequenitos",
            "Évora": "1. Templo Romano\n2. Sé de Évora\n3. Cromeleque dos Almendres",
            "Faro": "1. Cidade Velha de Faro\n2. Ria Formosa\n3. Igreja do Carmo e Capela dos Ossos",
            "Guarda": "1. Sé da Guarda\n2. Museu da Guarda\n3. Torre de Menagem",
            "Leiria": "1. Castelo de Leiria\n2. Praia da Nazaré\n3. Mosteiro de Alcobaça",
            "Lisboa": "1. Torre de Belém\n2. Mosteiro dos Jerónimos\n3. Castelo de São Jorge",
            "Portalegre": "1. Sé de Portalegre\n2. Museu da Tapeçaria\n3. Castelo de Portalegre",
            "Porto": "1. Ribeira do Porto\n2. Caves de Vinho do Porto\n3. Torre dos Clérigos",
            "Santarém": "1. Igreja de Santa Cruz\n2. Igreja de São João de Alporão\n3. Portas do Sol",
            "Setúbal": "1. Parque Natural da Arrábida\n2. Museu de Setúbal\n3. Castelo de São Filipe",
            "Viana do Castelo": "1. Basílica de Santa Luzia\n2. Centro Histórico\n3. Museu de Viana do Castelo",
            "Vila Real": "1. Casa de Mateus\n2. Parque Natural do Alvão\n3. Sé de Vila Real",
            "Viseu": "1. Sé de Viseu\n2. Museu Grão Vasco\n3. Centro Histórico de Viseu",
        }
        return fallback.get(cidade, "1. Centro Histórico\n2. Museu Local\n3. Igreja Principal")
    except Exception as e:
        return f"Erro ao contactar LLM: {e}"


def mostrar_atracoes_caminho(caminho: list):
    """Mostra as atrações turísticas para cada cidade no caminho."""
    print("\n" + "="*60)
    print("  🏛  ATRAÇÕES TURÍSTICAS POR CIDADE (via LLM)")
    print("="*60)
    for cidade in caminho:
        print(f"\n  📍 {cidade}:")
        atracoes = obter_atracoes_llm(cidade)
        for linha in atracoes.split("\n"):
            print(f"     {linha}")

# ─────────────────────────────────────────
# 5. INTERFACE DO PROGRAMA
# ─────────────────────────────────────────

def mostrar_resultado(caminho, custo, algoritmo, matricula):
    """Exibe o resultado final de forma formatada."""
    print("\n" + "="*60)
    print(f"  RESULTADO FINAL")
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
    matricula = login_ocr()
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
                mostrar_atracoes_caminho(caminho)

        # Continuar?
        continuar = input("\n  Nova procura? (s/n): ").strip().lower()
        if continuar != "s":
            print("\n  Até breve! 👋\n")
            break


if __name__ == "__main__":
    main()
