"""Motor de generacion de folios y clasificacion de comisiones.

Este modulo expone foliationFromIndex(), que recorre las palabras detectadas
por OCR en una pagina (a partir de la palabra de inicio) y les asigna un
numero de folio secuencial, respetando las condiciones de parada del banco.

Incluye ademas funciones de apoyo usadas exclusivamente por esa foliacion:
    es_monto                  : Valida si un token OCR es un monto monetario.
    normalize_text             : Normaliza texto (mayusculas, sin acentos).
    is_commission               : Clasifica una descripcion como comision.
    get_description_for_amount : Reconstruye la descripcion de una fila para
                                  poder clasificarla como comision.
"""

import re
import unicodedata
from app.config.commission_patterns import BANK_KEYWORDS, BANK_PATTERNS
from app.config.words_to_exclude import wordsToExclude

# Expresión regular para validar montos monetarios
# Formato requerido: SIEMPRE con punto decimal y exactamente 2 decimales
# Acepta: 390,000.00 / 390000.00 / 0.50 / 1,234.56 / 305.00. (trailing period stripped por OCR)
# Rechaza: 5340 / 09 / il / pesos / 00/100 / (55)
MONTO_PATTERN = re.compile(
    r"^\d{1,3}(?:,\d{3})*\.\d{2}$"   # estándar: 1,234,567.89
    r"|^\d+\.\d{2}$"                   # sin miles: 1234.89
    r"|^\d{1,3}(?:,\d{3})*,\d{2}$"   # OCR misread: punto decimal leído como coma: 1,234,567,89
)


def es_monto(token: str) -> bool:
    """
    Retorna True solo si el token es un número que representa un monto monetario.

    FORMATO OBLIGATORIO: Debe tener punto decimal y exactamente 2 decimales

    Acepta:  390,000.00 / 390000.00 / 1,234.56 / 0.50 / 305.00. (trailing period por OCR)
    Rechaza: 5340 / 09 / il / pesos / 00/100 / (55) / V46 / COMI

    Args:
        token (str): Texto a validar

    Returns:
        bool: True si es un monto monetario válido, False en caso contrario
    """
    token = token.strip().rstrip(".")
    return bool(MONTO_PATTERN.match(token))


def normalize_text(value: str) -> str:
    """Normaliza texto a mayusculas y sin acentos para comparacion flexible.

    Args:
        value (str): Texto a normalizar. Puede ser None o cadena vacia.

    Returns:
        str: Texto en mayusculas, sin acentos (NFD + remocion de marcas
            diacriticas) y con espacios multiples colapsados a uno solo.
    """
    value = unicodedata.normalize("NFD", value or "")
    value = "".join(char for char in value if unicodedata.category(char) != "Mn")
    return re.sub(r"\s+", " ", value.upper()).strip()


def is_commission(description: str, bankName: str | None = None) -> bool:
    """
    Clasifica una descripcion como comision usando keywords y regex por banco.

    El diccionario BANK_KEYWORDS se evalua primero (comparacion de subcadena
    tras normalizar); si ninguna keyword coincide, se evaluan las expresiones
    regulares de BANK_PATTERNS. Si hay banco, solo se evalúan sus patrones y
    keywords; si no hay banco, se evalúan los de todos los bancos.

    Args:
        description (str): Descripcion de la transaccion detectada por OCR
            (obtenida via get_description_for_amount()).
        bankName (str, optional): Nombre del banco para acotar los patrones
            evaluados. Si es None, se evaluan todos los bancos configurados.

    Returns:
        bool: True si la descripcion corresponde a una comision bancaria,
            False en caso contrario o si la descripcion esta vacia.
    """
    normalized_description = normalize_text(description)
    if not normalized_description:
        return False

    bank_key = (bankName or "").lower()
    patterns_by_bank = (
        {bank_key: BANK_PATTERNS[bank_key]}
        if bank_key in BANK_PATTERNS
        else BANK_PATTERNS
    )

    keywords_by_bank = (
        {bank_key: BANK_KEYWORDS[bank_key]}
        if bank_key in BANK_KEYWORDS
        else BANK_KEYWORDS
    )

    for keywords in keywords_by_bank.values():
        for keyword in keywords:
            if normalize_text(keyword) in normalized_description:
                return True

    for patterns in patterns_by_bank.values():
        for pattern in patterns.values():
            if re.search(pattern, normalized_description, flags=re.IGNORECASE):
                return True

    return False


def get_description_for_amount(
    ocr_data_commission_description,
    coordinates_commission_description,
    amount_y_pdf,
    y_tolerance=4,
):
    """Reconstruye el texto de descripcion alineado con un monto foliado.

    Busca, dentro de los resultados OCR de la region de descripciones, todas
    las palabras cuya coordenada Y (convertida a espacio PDF) cae dentro de
    y_tolerance puntos de amount_y_pdf, asumiendo que estan en la misma fila
    de la transaccion. Las ordena por posicion horizontal y las concatena.

    Args:
        ocr_data_commission_description (dict | None): Resultado de
            applyOcrToAPage() sobre la region de descripcion de comisiones.
            Si es None, no hay region configurada para el banco/tipo.
        coordinates_commission_description (fitz.Rect | None): Region del PDF
            usada como base para convertir coordenadas de imagen a PDF.
        amount_y_pdf (float): Coordenada Y absoluta (espacio PDF) del monto
            cuya descripcion se quiere reconstruir.
        y_tolerance (int, optional): Tolerancia en puntos PDF para considerar
            que una palabra pertenece a la misma fila que el monto. Por
            defecto 4.

    Returns:
        str: Descripcion reconstruida (palabras unidas por espacio, ordenadas
            de izquierda a derecha). Cadena vacia si no hay region configurada
            o no se encuentran palabras dentro de la tolerancia.
    """
    if (
        not ocr_data_commission_description
        or coordinates_commission_description is None
    ):
        return ""

    data = ocr_data_commission_description["data"]
    y_scale = ocr_data_commission_description["y_scale"]

    line_words = []
    for i, text in enumerate(data["text"]):
        word = text.strip()
        if not word:
            continue

        word_y_pdf = coordinates_commission_description.y0 + (data["top"][i] / y_scale)
        if abs(word_y_pdf - amount_y_pdf) <= y_tolerance:
            line_words.append((data["left"][i], word))

    line_words.sort(key=lambda item: item[0])
    return " ".join(word for _, word in line_words)


def foliationFromIndex(
    ocr_data,
    coordinatesOCR,
    pageNumber,
    currentFolio,
    results,
    startIndex,
    y_threshold_stop=None,
    stopWord=None,
    bankName=None,
    tipo_foliado="ingreso",
    ocr_data_commission_description=None,
    coordinates_commission_description=None,
    comissions=True,
):
    """
    Genera registros de foliado para todas las transacciones después de la palabra de inicio.

    Esta función es el motor principal de foliación. Recorre todas las palabras
    detectadas por OCR comenzando DESPUÉS del índice donde aparece la palabra de
    inicio (ej. "DEPOSITO", "ABONOS", "MONTO"), y asigna un número de folio
    incremental a cada transacción detectada.

    El proceso se detiene cuando:
    1. Encuentra la palabra de parada en la columna (stopWord)
    2. Alcanza el umbral Y de "Total" (y_threshold_stop)
    3. Se terminan las palabras en la página

    Cada palabra válida genera un registro completo con:
    - Número de folio
    - Página donde aparece
    - Texto detectado
    - Coordenadas absolutas en el PDF (x1, y1, x2, y2)
    - Nivel de confianza del OCR

    Args:
        ocr_data (dict): Diccionario generado por applyOcrToAPage() con:
            - "data": Resultados de pytesseract.image_to_data
            - "x_scale": Factor de escala horizontal
            - "y_scale": Factor de escala vertical

        coordinatesOCR (fitz.Rect): Región del PDF donde se evaluaron las
            transacciones. Usado como base para calcular coordenadas absolutas.

        pageNumber (int): Número de página actual en base 0 (PyMuPDF).
            Se convierte a base 1 al guardar en results.

        currentFolio (int): Número de folio actual. Se incrementa por cada
            transacción detectada.

        results (list): Lista de diccionarios donde se guardan los resultados.
            Cada elemento es un registro completo de foliación.
            Esta lista se modifica in-place (se agregan elementos).

        startIndex (int): Índice en data["text"] donde aparece la palabra de inicio
            (ej. "DEPOSITO"). La foliación comienza en startIndex + 1.

        y_threshold_stop (float | None, optional): Umbral Y absoluto para detener
            foliado al llegar a "Total". Si es None, no se aplica esta condición.
            Obtenido mediante getYCoordinates().

        stopWord (str | None, optional): Palabra que detiene la foliación
            en la columna procesada (depósitos o retiros).
            Ingresos: "SALDO FINAL", "RGOS", "ABONOS"
            Egresos: "PERIODO", "ABONOS", "DEPOSITOS"
            Si es None, no se aplica esta condición.

        bankName (str, optional): Nombre del banco para aplicar validaciones específicas.
            - BBVA: En página 1, valida que solo se folien montos monetarios.
            - BANORTE: En todas las páginas, valida que solo se folien montos monetarios.

    Returns:
        int: Nuevo valor del folio después de procesar todas las transacciones.
             Este valor se usa para continuar la foliación en la siguiente página.



    Trazabilidad:
        Llamada por:
            - extractCoordinates() en OCR/extractCoordinates.py
                * currentFolio = foliationFromIndex(...)
                * Se llama una vez por página que contiene transacciones

        Utiliza datos de:
            - applyOcrToAPage() → ocr_data
            - searchIndexDeposit() → sta (stopWordDeposits o stopWordexpenses)
            - getYCoordinates() → y_threshold_stop
            - bankTargetWords → stopWordDeposits

        Modifica:
            - results (lista global de foliación)
            - currentFolio (contador de folios)

    Notes:
        - Condición 1 (stopWord):
          Se detiene al encontrar palabras como "SALDO FINAL", "RGOS", "PERIODO"
          Útil para bancos donde hay texto después de las transacciones

        - Condición 2 (y_threshold_stop):
          Se detiene cuando y1_pdf >= y_threshold_stop
          Esto evita foliar texto que aparece después de "Total"

        - Palabras vacías se ignoran (word.strip() == "")
          OCR a veces detecta espacios como "palabras"

        - PROBLEMA BANORTE:
          Si startIndex apunta a "MONTO" (header), esta función foliará:
          1. Folio 1 → "DEL" (siguiente palabra después de "MONTO")
          2. Folio 2 → "DEPOSITO"
          3. Folio 3 → Primera transacción real

          Esto causa 2 folios de más en el header.
    """

    data = ocr_data["data"]
    x_scale = ocr_data["x_scale"]
    y_scale = ocr_data["y_scale"]
    tipo_foliado = (tipo_foliado or "ingreso").lower()

    for i in range(startIndex + 1, len(data["text"])):

        word = data["text"][i].strip()

        # Parada explícita por palabra de stop (ej: "SALDO FINAL", "PERIODO", "ABONOS")
        if word == stopWord:
            break

        if word == "" or word in wordsToExclude:
            continue

        # VALIDACION ESPECIAL BBVA: En la pagina 1 solo se folian montos monetarios
        if bankName == "bbva" and pageNumber == 0:
            if not es_monto(word):
                continue

        # VALIDACION ESPECIAL BANORTE: Solo se folian montos monetarios en todas las paginas
        if bankName == "banorte":
            if not es_monto(word):
                continue

            # Rechazar montos de cero (0.00, $0.00, etc.): no corresponden a transacciones
            # Eliminar simbolos monetarios y convertir a float para verificar
            clean_word = word.replace("$", "").replace(",", "")
            try:
                if float(clean_word) == 0.0:
                    continue
            except ValueError:
                pass  # Si no se puede convertir, continuar con la validación normal

        x_img, y_img = data["left"][i], data["top"][i]
        w_img, h_img = data["width"][i], data["height"][i]

        x1_pdf = coordinatesOCR.x0 + (x_img / x_scale)
        y1_pdf = coordinatesOCR.y0 + (y_img / y_scale)
        x2_pdf = coordinatesOCR.x0 + ((x_img + w_img) / x_scale)
        y2_pdf = coordinatesOCR.y0 + ((y_img + h_img) / y_scale)

        # Condición de parada por "TOTAL"
        if y_threshold_stop is not None and y1_pdf >= y_threshold_stop:
            break

        folio = currentFolio
        should_increment_folio = True

        if tipo_foliado == "egreso":
            if not es_monto(word):
                continue

            if comissions:
                description = get_description_for_amount(
                    ocr_data_commission_description,
                    coordinates_commission_description,
                    y1_pdf,
                )
                if is_commission(description, bankName):
                    folio = f"{currentFolio}C"

        results.append(
            {
                "folio": folio,
                "pagina": pageNumber + 1,
                "texto": word,
                "x1": round(x1_pdf, 2),
                "y1": round(y1_pdf, 2),
                "x2": round(x2_pdf, 2),
                "y2": round(y2_pdf, 2),
                "confianza": data["conf"][i],
            }
        )

        if should_increment_folio:
            currentFolio += 1

    return currentFolio
