"""Deteccion del umbral Y de una palabra de parada (ej. "Total").

Este modulo expone getYCoordinates(), usada por extract_coordinates.py para
localizar la coordenada Y absoluta en el PDF donde aparece la palabra que
marca el final de la zona foliable de una pagina.
"""

from app.OCR.utils.normalize_word import normalizeWord


def getYCoordinates(ocr_data, coordinatesOCR, target_word):
    """
    Obtiene la coordenada Y superior (en espacio PDF) de una palabra objetivo.

    Esta función busca la primera ocurrencia exacta de una palabra en los
    resultados del OCR y calcula su coordenada Y absoluta dentro del PDF,
    usando los factores de escala proporcionados por applyOcrToAPage().

    La coordenada Y resultante se usa como "umbral de parada" para detener
    la foliación cuando se alcanza una palabra clave como "Total" o
    "Total de movimientos".

    Args:
        ocr_data (dict): Diccionario generado por applyOcrToAPage() con:
            - "data": Resultados de pytesseract.image_to_data
            - "x_scale": Factor de escala horizontal (actualmente no usado)
            - "y_scale": Factor de escala vertical (píxeles/punto PDF)

        coordinatesOCR (fitz.Rect): Región del PDF utilizada como base
            para calcular coordenadas absolutas. Formato: Rect(x0, y0, x1, y1).
            El y0 es crucial: coordenada Y superior de la región analizada.

        target_word (str): Palabra que se desea localizar.
            Ejemplos:
                - "Total" (Santander, BBVA)
                - "Total de movimientos" (otros bancos)
                - "OTROS" (Banorte)

    Returns:
        float | None:
            - Coordenada Y superior absoluta en el PDF si encuentra la palabra
            - None si no se detecta la palabra en los resultados OCR

    Examples:
        >>> ocr_data = applyOcrToAPage(page, Rect(122, 130, 155, 748))
        >>> y_pos = getYCoordinates(ocr_data, Rect(122, 130, 155, 748), "Total")
        >>> print(y_pos)
        685.34

    Trazabilidad:
        Llamada por:
            - extractCoordinates() en OCR/extractCoordinates.py
                * y_threshold_stop = getYCoordinates(ocr_data_total, ...)
                * Propósito: Obtener umbral Y para detener foliación

        Llama a:
            - normalizeWord() en OCR/utils/normalizeWord.py
                * Para comparar target_word con palabras OCR sin acentos

        Su salida es usada por:
            - foliationFromIndex() en OCR/foliationFromIndex.py
                * Parámetro: y_threshold_stop
                * Detiene foliación cuando y1_pdf >= y_threshold_stop

    Notes:
        - La coordenada Y en PDF crece de arriba hacia abajo
        - y_img es la coordenada "top" en píxeles de la imagen renderizada
        - Conversión: y1_pdf = y0_región + (y_img / y_scale)

        - x_scale está presente pero actualmente no se usa en el cálculo
          Se mantiene por consistencia con la estructura de ocr_data

        - Si hay múltiples ocurrencias de target_word, retorna la primera
          Esto es adecuado porque "Total" aparece una sola vez al final
    """
    data = ocr_data["data"]
    # x_scale = ocr_data["x_scale"]  # Actualmente no usado
    y_scale = ocr_data["y_scale"]

    # Normalizar palabra objetivo
    target = normalizeWord(target_word)

    # Buscar palabra en resultados OCR
    for i in range(len(data["text"])):
        w = normalizeWord(data["text"][i])

        if target == w:
            # Obtener coordenada Y en píxeles de la imagen
            y_img = data["top"][i]

            # Convertir a coordenada Y absoluta del PDF
            y1_pdf = coordinatesOCR.y0 + (y_img / y_scale)

            return y1_pdf

    return None
