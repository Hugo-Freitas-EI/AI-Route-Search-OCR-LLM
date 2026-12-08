"""
ocr.py — Leitura de matrícula por OCR.

Usa fast-alpr, que internamente combina:
  1. YOLOv9  — deteta e recorta a zona da matrícula na imagem
  2. OCR especializado — lê os caracteres dentro dessa zona

Funções públicas:
  - ler_matricula(caminho_imagem) → str   (lê a matrícula de um ficheiro)
  - login()                       → str   (fluxo completo de login por OCR)
"""

import os
import re


def ler_matricula(caminho_imagem: str) -> str:
    """
    Lê uma matrícula de uma imagem usando fast-alpr.

    Parâmetros:
      caminho_imagem : caminho para o ficheiro de imagem (jpg, png, webp, etc.)

    Devolve:
      Matrícula no formato XX-XX-XX, ou "AB-12-CD" em caso de erro.
    """
    try:
        from fast_alpr import ALPR

        print("\n  🔍 A processar imagem com fast-alpr (YOLO + OCR)...")

        alpr = ALPR(
            detector_model="yolo-v9-t-384-license-plate-end2end",
            ocr_model="global-plates-mobile-vit-v2-model",
        )

        resultados = alpr.predict(caminho_imagem)

        if not resultados:
            print("  ⚠ Nenhuma matrícula detetada na imagem.")
            return "AB-12-CD"

        # Seleciona o resultado com maior confiança
        melhor = max(resultados, key=lambda r: r.ocr.confidence if r.ocr else 0)
        texto_raw = melhor.ocr.text if melhor.ocr else ""
        confianca = melhor.ocr.confidence if melhor.ocr else 0

        matricula = _formatar_matricula(texto_raw)

        print(f"  ✓ Matrícula detetada: {matricula}  (confiança: {confianca:.1%})")

        if len(resultados) > 1:
            print(f"  ℹ {len(resultados)} matrículas detetadas — usada a de maior confiança.")

        return matricula

    except ImportError:
        print("  ⚠ fast-alpr não instalado. Corre: pip install fast-alpr onnxruntime")
        return "AB-12-CD"
    except Exception as e:
        print(f"  ⚠ Erro na leitura OCR: {e}")
        return "AB-12-CD"


def login() -> str:
    """
    Fluxo de login por OCR de matrícula.

    Oferece duas opções ao utilizador:
      1. Fornecer caminho para imagem de matrícula
      2. Usar matrícula de demonstração (AB-12-CD)

    Devolve a matrícula lida ou de demonstração.
    """
    print("\n" + "="*60)
    print("  LOGIN - LEITURA DE MATRÍCULA (OCR)")
    print("="*60)
    print("  1. Fornecer caminho para imagem de matrícula")
    print("  2. Usar matrícula de demonstração")

    opcao = input("\n  Escolha (1/2): ").strip()

    if opcao == "1":
        # O "Copiar como caminho" do Windows envolve o caminho em aspas
        caminho = input("  Caminho da imagem: ").strip().strip("\"'")
        if os.path.exists(caminho):
            return ler_matricula(caminho)
        else:
            print("  ⚠ Ficheiro não encontrado. A usar demonstração.")
            return "AB-12-CD"
    else:
        print("  ✓ Matrícula de demonstração: AB-12-CD")
        return "AB-12-CD"


# ─────────────────────────────────────────────────────────────
# FUNÇÕES AUXILIARES (uso interno)
# ─────────────────────────────────────────────────────────────

def _formatar_matricula(texto: str) -> str:
    """
    Normaliza e formata o texto lido pelo OCR para o formato XX-XX-XX.

    Passos:
      1. Remove tudo exceto letras e dígitos
      2. Toma os primeiros 6 caracteres
      3. Formata como XX-XX-XX
    """
    limpo = re.sub(r'[^A-Z0-9]', '', texto.upper())
    if len(limpo) >= 6:
        t = limpo[:6]
        return f"{t[0:2]}-{t[2:4]}-{t[4:6]}"
    return limpo or "AB-12-CD"
