"""
llm.py — Integração com LLM local (Ollama) para atrações turísticas.

Para cada cidade do caminho encontrado, consulta o modelo llama3
a correr localmente via Ollama (http://localhost:11434).

Se o Ollama não estiver disponível, usa dados de fallback embutidos.

Funções públicas:
  - obter_atracoes(cidade)        → str  (3 atrações da cidade)
  - mostrar_atracoes(caminho)            (imprime atrações de todo o caminho)
"""

import requests

# Configuração do Ollama
OLLAMA_URL   = "http://localhost:11434/api/generate"
OLLAMA_MODEL = "llama3"
TIMEOUT      = 30  # segundos

# Dados de fallback — usados quando o Ollama não está disponível
_FALLBACK = {
    "Aveiro":           "1. Moliceiros no Canal Central\n2. Museu de Aveiro\n3. Praia da Costa Nova",
    "Braga":            "1. Bom Jesus do Monte\n2. Sé de Braga\n3. Palácio dos Biscainhos",
    "Bragança":         "1. Castelo de Bragança\n2. Cidadela Medieval\n3. Museu Abade de Baçal",
    "Beja":             "1. Castelo de Beja\n2. Museu Regional Rainha D. Leonor\n3. Igreja de Santa Maria",
    "Castelo Branco":   "1. Jardim do Paço Episcopal\n2. Museu Francisco Tavares Proença Júnior\n3. Castelo de Castelo Branco",
    "Coimbra":          "1. Universidade de Coimbra\n2. Mosteiro de Santa Cruz\n3. Portugal dos Pequenitos",
    "Évora":            "1. Templo Romano\n2. Sé de Évora\n3. Cromeleque dos Almendres",
    "Faro":             "1. Cidade Velha de Faro\n2. Ria Formosa\n3. Igreja do Carmo e Capela dos Ossos",
    "Guarda":           "1. Sé da Guarda\n2. Museu da Guarda\n3. Torre de Menagem",
    "Leiria":           "1. Castelo de Leiria\n2. Praia da Nazaré\n3. Mosteiro de Alcobaça",
    "Lisboa":           "1. Torre de Belém\n2. Mosteiro dos Jerónimos\n3. Castelo de São Jorge",
    "Portalegre":       "1. Sé de Portalegre\n2. Museu da Tapeçaria\n3. Castelo de Portalegre",
    "Porto":            "1. Ribeira do Porto\n2. Caves de Vinho do Porto\n3. Torre dos Clérigos",
    "Santarém":         "1. Igreja de Santa Cruz\n2. Igreja de São João de Alporão\n3. Portas do Sol",
    "Setúbal":          "1. Parque Natural da Arrábida\n2. Museu de Setúbal\n3. Castelo de São Filipe",
    "Viana do Castelo": "1. Basílica de Santa Luzia\n2. Centro Histórico\n3. Museu de Viana do Castelo",
    "Vila Real":        "1. Casa de Mateus\n2. Parque Natural do Alvão\n3. Sé de Vila Real",
    "Viseu":            "1. Sé de Viseu\n2. Museu Grão Vasco\n3. Centro Histórico de Viseu",
}


def obter_atracoes(cidade: str) -> str:
    """
    Devolve as 3 principais atrações turísticas de uma cidade.

    Tenta consultar o Ollama (llama3) primeiro.
    Em caso de falha de ligação, usa os dados de fallback embutidos.

    Parâmetros:
      cidade : nome da cidade portuguesa

    Devolve:
      String com lista numerada das 3 atrações.
    """
    prompt = (
        f"Lista as 3 principais atrações turísticas de {cidade}, Portugal. "
        f"Responde apenas com uma lista numerada, sem introdução nem conclusão."
    )
    try:
        resposta = requests.post(
            OLLAMA_URL,
            json={"model": OLLAMA_MODEL, "prompt": prompt, "stream": False},
            timeout=TIMEOUT
        )
        if resposta.status_code == 200:
            return resposta.json().get("response", "").strip()
        return _usar_fallback(cidade, f"Erro HTTP {resposta.status_code}")

    except requests.exceptions.ConnectionError:
        return _usar_fallback(cidade, "Ollama não disponível")
    except Exception as e:
        return _usar_fallback(cidade, str(e))


def mostrar_atracoes(caminho: list):
    """
    Imprime as atrações turísticas de todas as cidades de um caminho.

    Parâmetros:
      caminho : lista de nomes de cidades
    """
    print("\n" + "="*60)
    print("  🏛  ATRAÇÕES TURÍSTICAS POR CIDADE (via LLM)")
    print("="*60)
    for cidade in caminho:
        print(f"\n  📍 {cidade}:")
        atracoes = obter_atracoes(cidade)
        for linha in atracoes.split("\n"):
            if linha.strip():
                print(f"     {linha}")


# ─────────────────────────────────────────────────────────────
# FUNÇÕES AUXILIARES (uso interno)
# ─────────────────────────────────────────────────────────────

def _usar_fallback(cidade: str, motivo: str) -> str:
    """Usa dados estáticos quando o Ollama não está acessível."""
    print(f"  ⚠ LLM indisponível ({motivo}) — a usar dados locais.")
    return _FALLBACK.get(cidade, "1. Centro Histórico\n2. Museu Local\n3. Igreja Principal")
