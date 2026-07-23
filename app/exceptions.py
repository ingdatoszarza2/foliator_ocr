"""
Excepciones Personalizadas para el Sistema de Foliado OCR
=========================================================
Este módulo define todas las excepciones personalizadas utilizadas
en el sistema de foliado automático de PDFs con OCR.

Jerarquía de Excepciones:
    FoliadorBaseError
    ├── OCRError
    │   ├── NoWordsDetectedError
    │   ├── OCRProcessingError
    │   └── CoordinatesExtractionError
    ├── PDFError
    │   ├── PDFNotFoundError
    │   ├── PDFCorruptedError
    │   ├── PDFPageRangeError
    │   └── PDFProcessingError
    ├── BankConfigurationError
    │   ├── UnsupportedBankError
    │   └── MissingBankConfigError
    └── FoliationError
        ├── FolioInsertionError
        └── CoordinatesMismatchError

Uso:
    from exceptions import NoWordsDetectedError, UnsupportedBankError

    try:
        coordinates = extractCoordinates(pdf_path, bank_name="banorte")
    except NoWordsDetectedError as e:
        logger.error(f"No se detectaron palabras: {e}")
    except UnsupportedBankError as e:
        logger.error(f"Banco no soportado: {e}")
"""

# ============================================================================
# EXCEPCIÓN BASE
# ============================================================================


class FoliadorBaseError(Exception):
    """
    Excepción base para todos los errores del sistema de foliado.

    Todas las excepciones personalizadas del proyecto heredan de esta clase,
    permitiendo capturar cualquier error del sistema con un solo except.

    Attributes:
        message (str): Mensaje descriptivo del error.
        details (dict): Detalles adicionales del contexto del error.
    """

    def __init__(self, message, details=None):
        self.message = message
        self.details = details or {}
        super().__init__(self.message)

    def __str__(self):
        if self.details:
            details_str = ", ".join(f"{k}={v}" for k, v in self.details.items())
            return f"{self.message} [{details_str}]"
        return self.message


# ============================================================================
# ERRORES DE OCR
# ============================================================================


class OCRError(FoliadorBaseError):
    """Excepción base para errores relacionados con OCR."""

    pass


class NoWordsDetectedError(OCRError):
    """
    Se lanza cuando el OCR no detecta ninguna palabra clave en el documento.

    Este error indica que el documento no contiene las palabras objetivo
    necesarias para el foliado (ej: DEPOSITO, TOTAL, etc.), por lo que
    no se debe generar archivo de salida.

    Args:
        pdf_path (str): Ruta del archivo PDF procesado.
        bank_name (str): Nombre del banco configurado.
        target_words (list): Lista de palabras que se buscaban.

    Example:
        raise NoWordsDetectedError(
            "No se encontraron palabras clave en el documento",
            details={
                "pdf_path": "estado_cuenta.pdf",
                "bank_name": "banorte",
                "target_words": ["DEPOSITO", "TOTAL"]
            }
        )
    """

    pass


class OCRProcessingError(OCRError):
    """
    Se lanza cuando falla el procesamiento OCR de una página.

    Este error puede ocurrir por:
    - Imagen de mala calidad
    - Página corrupta en el PDF
    - Fallo en Tesseract OCR
    - Falta de memoria durante el procesamiento

    Args:
        page_number (int): Número de página donde ocurrió el error.
        reason (str): Razón específica del fallo.
    """

    pass


class CoordinatesExtractionError(OCRError):
    """
    Se lanza cuando no se pueden extraer coordenadas válidas del OCR.

    Este error indica que aunque el OCR se ejecutó, no se pudieron
    obtener coordenadas válidas para insertar los folios.

    Args:
        page_number (int): Página donde falló la extracción.
        reason (str): Descripción del problema.
    """

    pass


# ============================================================================
# ERRORES DE PDF
# ============================================================================


class PDFError(FoliadorBaseError):
    """Excepción base para errores relacionados con archivos PDF."""

    pass


class PDFNotFoundError(PDFError):
    """
    Se lanza cuando el archivo PDF no existe en la ruta especificada.

    Args:
        pdf_path (str): Ruta del archivo que no se encontró.

    Example:
        raise PDFNotFoundError(
            "Archivo PDF no encontrado",
            details={"pdf_path": "/ruta/inexistente.pdf"}
        )
    """

    pass


class PDFCorruptedError(PDFError):
    """
    Se lanza cuando el archivo PDF está corrupto o no se puede abrir.

    Este error ocurre cuando:
    - El archivo no es un PDF válido
    - El PDF está protegido con contraseña
    - El archivo está dañado

    Args:
        pdf_path (str): Ruta del archivo corrupto.
        reason (str): Descripción del problema detectado.
    """

    pass


class PDFPageRangeError(PDFError):
    """
    Se lanza cuando el rango de páginas especificado es inválido.

    Casos de error:
    - Rango fuera de los límites del PDF
    - Formato de rango incorrecto (ej: "10-5")
    - Páginas negativas o cero

    Args:
        page_range (str): Rango de páginas solicitado.
        total_pages (int): Total de páginas del PDF.
        reason (str): Descripción del problema.

    Example:
        raise PDFPageRangeError(
            "Rango de páginas inválido",
            details={
                "page_range": "1-200",
                "total_pages": 150,
                "reason": "El rango supera el total de páginas"
            }
        )
    """

    pass


class PDFProcessingError(PDFError):
    """
    Se lanza cuando falla el procesamiento general del PDF.

    Este error cubre fallos en:
    - Recorte de páginas
    - Lectura de contenido
    - Conversión de formato

    Args:
        pdf_path (str): Ruta del PDF siendo procesado.
        operation (str): Operación que falló (crop, read, convert, etc.).
        reason (str): Descripción del fallo.
    """

    pass


# ============================================================================
# ERRORES DE CONFIGURACIÓN DE BANCO
# ============================================================================


class BankConfigurationError(FoliadorBaseError):
    """Excepción base para errores de configuración de bancos."""

    pass


class UnsupportedBankError(BankConfigurationError):
    """
    Se lanza cuando se intenta procesar un banco no soportado.

    El sistema solo soporta bancos configurados en bankCoordinates.py
    y bankTargetWords.py.

    Args:
        bank_name (str): Nombre del banco solicitado.
        supported_banks (list): Lista de bancos soportados.

    Example:
        raise UnsupportedBankError(
            "Banco no soportado",
            details={
                "bank_name": "hsbc",
                "supported_banks": ["banorte", "santander", "bbva", "banamex"]
            }
        )
    """

    pass


class MissingBankConfigError(BankConfigurationError):
    """
    Se lanza cuando falta configuración requerida para un banco.

    Este error ocurre cuando un banco está parcialmente configurado:
    - Tiene coordenadas pero no palabras clave
    - Tiene palabras clave pero no coordenadas
    - Falta algún parámetro crítico

    Args:
        bank_name (str): Nombre del banco.
        missing_config (str): Configuración faltante.

    Example:
        raise MissingBankConfigError(
            "Configuración incompleta para el banco",
            details={
                "bank_name": "banorte",
                "missing_config": "stopWordDescriptions"
            }
        )
    """

    pass


# ============================================================================
# ERRORES DE FOLIACIÓN
# ============================================================================


class FoliationError(FoliadorBaseError):
    """Excepción base para errores durante el proceso de foliación."""

    pass


class FolioInsertionError(FoliationError):
    """
    Se lanza cuando falla la inserción de folios en el PDF.

    Este error puede ocurrir por:
    - Fallo al escribir en el PDF
    - Permisos insuficientes
    - Espacio en disco insuficiente
    - Coordenadas inválidas

    Args:
        pdf_path (str): Ruta del PDF.
        page_number (int): Página donde falló.
        folio_number (int): Número de folio que se intentaba insertar.
        reason (str): Descripción del fallo.

    Example:
        raise FolioInsertionError(
            "Error al insertar folio en el PDF",
            details={
                "pdf_path": "estado_cuenta.pdf",
                "page_number": 5,
                "folio_number": 42,
                "reason": "Coordenadas fuera de los límites de la página"
            }
        )
    """

    pass


class CoordinatesMismatchError(FoliationError):
    """
    Se lanza cuando las coordenadas no coinciden con el formato esperado.

    Este error indica un problema en el DataFrame de coordenadas:
    - Columnas faltantes
    - Tipos de datos incorrectos
    - Valores nulos en campos críticos

    Args:
        expected_columns (list): Columnas esperadas.
        actual_columns (list): Columnas encontradas.
        reason (str): Descripción de la discrepancia.

    Example:
        raise CoordinatesMismatchError(
            "DataFrame de coordenadas inválido",
            details={
                "expected_columns": ["folio", "pagina", "x1", "y1", "y2"],
                "actual_columns": ["folio", "pagina", "x1"],
                "reason": "Faltan columnas y1 e y2"
            }
        )
    """

    pass


# ============================================================================
# FUNCIONES DE UTILIDAD
# ============================================================================


def formatExceptionMessage(exception):
    """
    Formatea un mensaje de excepción para logging.

    Args:
        exception (Exception): La excepción a formatear.

    Returns:
        str: Mensaje formateado con tipo, mensaje y detalles.

    Example:
        try:
            # código que puede fallar
        except FoliadorBaseError as e:
            formatted = formatExceptionMessage(e)
            logger.error(formatted)
    """
    exc_type = type(exception).__name__
    message = str(exception)

    if isinstance(exception, FoliadorBaseError) and exception.details:
        return f"[{exc_type}] {exception.message}\nDetalles: {exception.details}"

    return f"[{exc_type}] {message}"


def isRecoverableError(exception):
    """
    Determina si un error es recuperable o fatal.

    Errores recuperables:
    - NoWordsDetectedError (se puede intentar con otro documento)
    - PDFPageRangeError (se puede corregir el rango)

    Errores fatales:
    - PDFCorruptedError (el archivo está dañado)
    - UnsupportedBankError (configuración no existe)

    Args:
        exception (Exception): Excepción a evaluar.

    Returns:
        bool: True si es recuperable, False si es fatal.

    Example:
        try:
            # procesamiento
        except FoliadorBaseError as e:
            if isRecoverableError(e):
                logger.warning(f"Error recuperable: {e}")
                # intentar alternativa
            else:
                logger.error(f"Error fatal: {e}")
                raise
    """
    recoverable_errors = (
        NoWordsDetectedError,
        PDFPageRangeError,
        CoordinatesExtractionError,
    )

    return isinstance(exception, recoverable_errors)
