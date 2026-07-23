"""Motor OCR principal: extraccion de coordenadas de foliado por pagina.

Este modulo expone extractCoordinates(), la funcion que recorre paginas de
un PDF aplicando OCR sobre las regiones definidas por banco, detecta la
palabra de inicio y de parada, y genera un DataFrame con una fila por
transaccion foliada (folio, pagina, texto y coordenadas absolutas).

Es invocado por app/pdf_processor.py (processOnePDF) y depende de:
    - app/config/bank_coordinates.py   : regiones OCR por banco.
    - app/config/bank_target_words.py  : palabras de inicio/parada por banco.
    - app/OCR/image_to_text_ocr.py     : ejecucion de Tesseract por region.
    - app/OCR/search_index_deposit.py  : busqueda de la palabra de inicio.
    - app/OCR/get_y_coordinates.py     : umbral Y de la palabra de parada.
    - app/OCR/foliation_from_index.py  : generacion de los folios.
"""

import logging
import fitz
import pandas as pd
from fitz import Rect
from app.config.bank_target_words import bankTargetWords
from app.OCR.foliation_from_index import foliationFromIndex
from app.OCR.get_y_coordinates import getYCoordinates
from app.OCR.search_index_deposit import searchIndexDeposit
from app.OCR.image_to_text_ocr import applyOcrToAPage
from app.config.bank_coordinates import bankCoordinates
from app.exceptions import (
    UnsupportedBankError,
    NoWordsDetectedError,
    PDFCorruptedError,
    MissingBankConfigError,
    OCRProcessingError,
)

logger = logging.getLogger(__name__)


def extractCoordinates(
    source_file,
    folio_start=1,
    bankName=None,
    tipo_foliado="ingreso",
    skip_first_page=None,
    invert_folio=False,
    comissions=True,
):
    """Extrae coordenadas de foliado aplicando OCR con reglas por banco (Versión 10).

    Pipeline de Procesamiento OCR
    ==============================
    1. Validación de parámetros y configuración
    2. Selección de coordenadas según tipo de foliado (ingresos/egresos)
    3. Selección de palabras clave según tipo de foliado
    4. Procesamiento página por página con OCR
    5. Detección de palabra de inicio y generación de folios
    6. Detección de palabra de parada (TOTAL) para finalizar

    Características por Banco
    ==========================
    * Banorte:
      - skip_first_page=True (configuración por defecto)
      - Procesa desde página 2

    * Santander:
      - skip_first_page=False (configurable vía orchestrator_config)
      - Soporta PDFs de 1 página para pruebas

    * BBVA:
      - Estrategia especial: inicia foliado automático en página 1
      - Ignora "Total" en encabezados de primeras páginas

    * Banamex/Bancoppel:
      - Procesamiento estándar con búsqueda de palabra inicial
      - Continúa foliando en páginas subsecuentes

    Soporte de Tipo de Foliado
    ===========================
    * INGRESO:
      - Usa coordenadas de columna de depósitos/abonos
      - Busca: "DEPOSITO", "ABONOS", "MONTO"
      - Se detiene con: "SALDO FINAL", "RGOS", "Total"

    * EGRESO:
      - Usa coordenadas de columna de retiros/cargos
      - Busca: "RETIRO", "CARGOS", "MONTO"
      - Se detiene con: "PERIODO", "ABONOS", "Total"

    Args:
        source_file (str):
            Ruta absoluta del PDF a procesar.

        folio_start (int, optional):
            Número de folio inicial. Por defecto 1.

        bankName (str):
            Nombre del banco: "banorte", "santander", "bbva", "banamex", "bancoppel"
            (case-insensitive).

        tipo_foliado (str, optional):
            Tipo de transacciones a foliar:
            - "ingreso": Depósitos/abonos (por defecto)
            - "egreso": Retiros/cargos

        skip_first_page (bool, optional):
            Controla si se salta la primera página (portada/índice).
            - None: Usa configuración por defecto del banco
            - True: Salta página 1 (índice 0)
            - False: Procesa desde página 1
            Por defecto None.

    Returns:
        pandas.DataFrame:
            DataFrame con las siguientes columnas:
            - folio (int): Número de folio asignado
            - pagina (int): Número de página (base 1)
            - texto (str): Texto de la transacción detectada
            - x1, y1, x2, y2 (float): Coordenadas absolutas en el PDF
            - confianza (int): Nivel de confianza del OCR (0-100)

    Raises:
        UnsupportedBankError:
            Si el banco no está en bankCoordinates.

        MissingBankConfigError:
            Si el banco no tiene configuración en bankTargetWords.

        PDFCorruptedError:
            Si el PDF no se puede abrir o está corrupto.

        OCRProcessingError:
            Si hay error al aplicar OCR en alguna página.

        ValueError:
            Si tipo_foliado no es "ingreso" o "egreso".

    Examples:
        >>> # Foliar ingresos de Santander
        >>> df = extractCoordinates(
        ...     "estado_cuenta.pdf",
        ...     bankName="santander",
        ...     tipo_foliado="ingreso"
        ... )

        >>> # Foliar egresos de BBVA desde folio 100
        >>> df = extractCoordinates(
        ...     "estado_cuenta.pdf",
        ...     bankName="bbva",
        ...     tipo_foliado="egreso",
        ...     folio_start=100
        ... )

        >>> # Procesar Banorte sin saltar primera página
        >>> df = extractCoordinates(
        ...     "estado_cuenta.pdf",
        ...     bankName="banorte",
        ...     skip_first_page=False
        ... )

    Trazabilidad:
        Llamada por:
            - smart_orchestrator.py → processPDFFile()

        Llama a:
            - applyOcrToAPage() → Ejecuta OCR en región específica
            - searchIndexDeposit() → Busca palabra de inicio
            - getYCoordinates() → Detecta umbral Y de "Total"
            - foliationFromIndex() → Genera folios desde índice encontrado

        Utiliza configuraciones de:
            - config/bankCoordinates.py → Coordenadas de regiones OCR
            - config/bankTargetWords.py → Palabras clave por banco
            - config/orchestrator_config.py → skip_first_page por banco

    Notes:
        - Las coordenadas están optimizadas para cada banco específico
        - Si cambió el formato del PDF del banco, ajustar bankCoordinates.py
        - La lógica de ingresos es robusta y ampliamente probada
        - La lógica de egresos replica exactamente el comportamiento de ingresos
        - El flag start_word_found permite continuidad entre páginas

    See Also:
        - config/bankCoordinates.py: Coordenadas de regiones OCR
        - config/bankTargetWords.py: Palabras clave de control
        - config/orchestrator_config.py: Configuración por banco

    Version History:
        - v10: Soporte completo para egresos con árbol de decisión
        - v10: Integración con skip_first_page configurable
        - v9: Árbol de decisión para coordenadas según tipo_foliado
        - v8: Lógica especial para BBVA
        - v7: Flag de palabra inicial para continuidad
    """
    bankName = bankName.lower()
    tipo_foliado = tipo_foliado.lower()

    # Validar que el banco esté soportado
    if bankName not in bankCoordinates:
        raise UnsupportedBankError(
            "Banco no soportado",
            details={
                "bank_name": bankName,
                "supported_banks": list(bankCoordinates.keys()),
            },
        )

    # Validar que el banco tenga configuración completa
    if bankName not in bankTargetWords:
        raise MissingBankConfigError(
            "Configuración de palabras objetivo no encontrada",
            details={"bank_name": bankName, "missing_config": "bankTargetWords"},
        )

    # Validar tipo de foliado
    tipo_mapping = {"ingreso": "ingresos", "egreso": "egresos"}
    if tipo_foliado not in tipo_mapping:
        raise ValueError(
            f"Tipo de foliado no válido: '{tipo_foliado}'. Opciones válidas: 'ingreso', 'egreso'"
        )

    # Seleccionar coordenadas segun tipo de foliado
    tipo_key = tipo_mapping[tipo_foliado]

    # Aplicar valor por defecto de skip_first_page si no se especifico explicitamente
    if skip_first_page is None:
        # Banorte omite la pagina 1 (portada/indice); los demas bancos la procesan
        skip_first_page = True if bankName == "banorte" else False

    # Coordenadas: "TOTAL" o "Total de movimientos"
    COORDS_STOP_TOTAL = bankCoordinates[bankName][tipo_key]["stop_total"]
    # Igual a "DEPOSITO" o "ABONOS"
    COORDS_FOLIATION = bankCoordinates[bankName][tipo_key]["foliation"]
    # Descripción/concepto para clasificar comisiones en egresos.
    COORDS_COMMISSION_DESCRIPTION = bankCoordinates[bankName][tipo_key].get(
        "commission_description"
    )
    if COORDS_COMMISSION_DESCRIPTION is not None and not isinstance(
        COORDS_COMMISSION_DESCRIPTION, Rect
    ):
        COORDS_COMMISSION_DESCRIPTION = Rect(*COORDS_COMMISSION_DESCRIPTION)

    # Palabra: Total, Total de movimientos
    stopWordDescriptions = bankTargetWords[bankName]["stopWordDescriptions"]

    # Seleccionar palabras de inicio y parada segun tipo de foliado
    if tipo_foliado == "ingreso":
        # Palabra : DEPOSITO, ABONOS
        startWord = bankTargetWords[bankName]["startWordDeposits"]
        # Palabra : SALDO FINAL, (vacío)
        stopWord = bankTargetWords[bankName]["stopWordDeposits"]
    else:  # egreso
        # Palabra : RETIRO, CARGOS
        startWord = bankTargetWords[bankName]["startWordexpenses"]
        # Palabra : PERIODO, ABONOS
        stopWord = bankTargetWords[bankName]["stopWordexpenses"]

    # Abrir PDF con manejo de errores
    try:
        doc = fitz.open(source_file)
    except Exception as e:
        raise PDFCorruptedError(
            "No se pudo abrir el archivo PDF",
            details={"pdf_path": source_file, "reason": str(e)},
        )

    results = []
    currentFolio = folio_start
    should_stop_pages = False
    start_word_found = False  # Flag para rastrear si ya se encontró la palabra inicial

    for pageNumber, page in enumerate(doc):
        # Omitir primera pagina si la configuracion del banco lo indica
        if skip_first_page and pageNumber == 0:
            continue

        if should_stop_pages:
            break

        # OCR en área TOTAL con manejo de errores
        try:
            ocr_data_total = applyOcrToAPage(page, COORDS_STOP_TOTAL, bankName)
        except Exception as e:
            raise OCRProcessingError(
                "Error al aplicar OCR en área TOTAL",
                details={"page_number": pageNumber + 1, "reason": str(e)},
            )

        y_threshold_stop = getYCoordinates(
            ocr_data_total, COORDS_STOP_TOTAL, stopWordDescriptions
        )

        if y_threshold_stop is not None:
            # Para BBVA y Santander, ignorar "Total" en la primera página (índice 0)
            if bankName in ["bbva", "santander"] and pageNumber < 1:
                y_threshold_stop = (
                    None  # Resetear para NO detener el foliado en esta página
                )
            else:
                should_stop_pages = True

        # OCR en área transacciones con manejo de errores
        try:
            ocr_data_transacciones = applyOcrToAPage(page, COORDS_FOLIATION, bankName)
        except Exception as e:
            raise OCRProcessingError(
                "Error al aplicar OCR en área de transacciones",
                details={"page_number": pageNumber + 1, "reason": str(e)},
            )

        ocr_data_commission_description = None
        if tipo_foliado == "egreso" and COORDS_COMMISSION_DESCRIPTION is not None:
            try:
                ocr_data_commission_description = applyOcrToAPage(
                    page, COORDS_COMMISSION_DESCRIPTION, bankName
                )
            except Exception as e:
                raise OCRProcessingError(
                    "Error al aplicar OCR en área de descripción de comisiones",
                    details={"page_number": pageNumber + 1, "reason": str(e)},
                )

        indice_dep = searchIndexDeposit(ocr_data_transacciones["data"], startWord)

        # Para BBVA: estrategia especial de inicio
        if bankName == "bbva":
            if pageNumber == 0 and indice_dep is None:
                # Página 1 de BBVA: foliar desde el inicio aunque no encuentre palabra inicial
                indice_dep = -1  # Comenzará desde índice 0
                start_word_found = True
            elif indice_dep is not None:
                # Se encontró palabra inicial
                start_word_found = True
            elif start_word_found:
                # Ya se activó el foliado, continuar foliando todo
                indice_dep = -1
            else:
                continue
        else:
            # Para otros bancos: lógica normal con flag de inicio
            if indice_dep is not None:
                start_word_found = True
            elif start_word_found and bankName in [
                "banamex",
                "bancoppel",
                "santander",
            ]:
                # Bancos que también usan lógica continua después de encontrar palabra inicial
                indice_dep = -1
            else:
                continue

        currentFolio = foliationFromIndex(
            ocr_data_transacciones,
            COORDS_FOLIATION,
            pageNumber,
            currentFolio,
            results,
            indice_dep,
            y_threshold_stop,
            stopWord,
            bankName,
            tipo_foliado,
            ocr_data_commission_description,
            COORDS_COMMISSION_DESCRIPTION,
            comissions,
        )

    doc.close()

    if invert_folio and results:
        # Invierte la numeracion de folios manteniendo el orden de las filas.
        # Las comisiones (folio con sufijo "C") no participan de la numeracion, se dejan intactas.
        numeric_indices = [
            i for i, r in enumerate(results) if not isinstance(r["folio"], str)
        ]
        numeric_values = [results[i]["folio"] for i in numeric_indices]
        for idx, value in zip(numeric_indices, reversed(numeric_values)):
            results[idx]["folio"] = value

    df = pd.DataFrame(results)

    if len(df) > 0:
        logger.debug(f"Total detectado: {len(df)} palabras foliadas")
    else:
        logger.debug("No se detectaron palabras para foliar.")
        # No lanzar excepción aquí, dejar que el orquestador lo maneje

    return df

