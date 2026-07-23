"""Busqueda de la palabra que marca el inicio del foliado en una pagina.

Este modulo expone searchIndexDeposit(), usada por extract_coordinates.py
para localizar el indice, dentro de los resultados de Tesseract, donde
aparece la palabra de inicio configurada para el banco (ej. "DEPOSITO",
"ABONOS", "RETIRO", "CARGOS"). El foliado de la pagina comienza justo
despues de ese indice.
"""

from app.OCR.utils.normalize_word import normalizeWord
from app.exceptions import MissingBankConfigError


def searchIndexDeposit(data, startWord=None):
    """
    Busca la palabra de inicio de foliación en los resultados OCR.

    Esta función recorre los resultados del OCR (proporcionados por Tesseract)
    y busca la primera ocurrencia de la palabra clave que indica dónde debe
    comenzar la foliación (ej. "DEPOSITO", "ABONOS", "RETIRO", "CARGOS").

    La búsqueda normaliza tanto la palabra objetivo como las palabras detectadas
    por OCR para evitar problemas con acentos, mayúsculas/minúsculas y caracteres
    especiales.

    Args:
        data (dict): Diccionario de Tesseract con las siguientes claves:
            - "text": Lista de palabras detectadas por OCR
            - "conf": Lista de niveles de confianza
            - "left", "top", "width", "height": Coordenadas de cada palabra
        startWord (str, optional): Palabra clave a buscar.
            Ingresos: "DEPOSITO", "ABONOS", "MONTO"
            Egresos: "RETIRO", "CARGOS", "MONTO"
            Si es None, lanza MissingBankConfigError.

    Returns:
        int | None:
            - Índice de la lista donde aparece la palabra clave
            - None si no encuentra la palabra en ningún elemento

    Raises:
        MissingBankConfigError: Si startWord es None.

    Examples:
        >>> data = {"text": ["FECHA", "DESCRIPCION", "DEPOSITO", "100.00"]}
        >>> searchIndexDeposit(data, "DEPOSITO")
        2
        >>> searchIndexDeposit(data, "RETIRO")
        None

    Trazabilidad:
        Llamada por:
            - extractCoordinates() en OCR/extractCoordinates.py
                * Variable: indice_dep = searchIndexDeposit(...)
                * Propósito: Obtener índice donde comienza foliación

        Llama a:
            - normalizeWord() en OCR/utils/normalizeWord.py
                * Para comparar palabras sin acentos ni caracteres especiales

        Dependencias de datos:
            - data proviene de applyOcrToAPage() → pytesseract.image_to_data()
            - startWord proviene de:
              * bankTargetWords[bankName]["startWordDeposits"] (ingresos)
              * bankTargetWords[bankName]["startWordexpenses"] (egresos)

    Notes:
        - La comparación es exacta después de normalizar (no es búsqueda parcial)
        - Si "MONTO DEL DEPOSITO" está en el PDF, pero startWord="MONTO",
          detectará solo "MONTO" (primer token) y comenzará ahí
        - Para palabras compuestas, OCR las detecta como tokens separados
        - Función genérica: sirve tanto para ingresos como egresos
    """
    if startWord is None:
        raise MissingBankConfigError(
            "Palabra de inicio de foliación no configurada",
            details={
                "missing_config": "startWord",
                "reason": "La configuración del banco debe incluir 'startWordDeposits' o 'startWordexpenses'",
            },
        )

    target_normalized = normalizeWord(startWord)

    for i, word in enumerate(data["text"]):
        word_normalized = normalizeWord(word)
        if word_normalized == target_normalized:
            return i

    return None
