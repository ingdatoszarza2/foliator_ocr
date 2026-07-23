"""Normalizacion de texto OCR para comparaciones flexibles.

Este modulo expone normalizeWord(), usada en todo el pipeline OCR para
comparar palabras detectadas por Tesseract contra las palabras clave de
configuracion (app/config/bank_target_words.py) sin que acentos, mayusculas
o caracteres especiales generen falsos negativos.
"""

import re
import unicodedata


def normalizeWord(s: str) -> str:
    """
    Normaliza texto: mayúsculas, sin acentos, sin caracteres especiales.

    Esta función es utilizada para la búsqueda flexible de palabras
    de inicio y parada (ej. 'DEPOSITO', 'SALDO FINAL'). Convierte
    el texto a mayúsculas, elimina acentos mediante descomposición Unicode,
    y remueve caracteres especiales dejando solo letras, números y espacios.

    Args:
        s (str): Texto a normalizar. Puede ser None.

    Returns:
        str: Texto normalizado en mayúsculas, sin acentos ni caracteres especiales.
             Si s es None, retorna cadena vacía "".

    Examples:
        >>> normalizeWord("Depósito")
        'DEPOSITO'
        >>> normalizeWord("SALDO FINAL")
        'SALDO FINAL'
        >>> normalizeWord("Monto@del#Depósito")
        'MONTO DEL DEPOSITO'

    Trazabilidad:
        Llamada por:
            - searchIndexDeposit() en OCR/searchIndexDeposit.py
            - getYCoordinates() en OCR/getYCoordinates.py

        Utilizada para:
            - Comparación flexible de palabras clave sin importar acentuación
            - Búsqueda de palabras de inicio (DEPOSITO, ABONOS, MONTO)
            - Búsqueda de palabras de parada (Total, SALDO FINAL)

    Notes:
        - Utiliza normalización NFD (Canonical Decomposition) de Unicode
        - Categoría 'Mn' representa Nonspacing Mark (acentos diacríticos)
        - Los espacios múltiples se reducen a un solo espacio
    """
    if s is None:
        return ""
    s = str(s).strip().upper()
    s = unicodedata.normalize("NFD", s)
    s = "".join(ch for ch in s if unicodedata.category(ch) != "Mn")
    s = re.sub(r"[^A-Z0-9\s]", " ", s)
    s = re.sub(r"\s+", " ", s).strip()
    return s
