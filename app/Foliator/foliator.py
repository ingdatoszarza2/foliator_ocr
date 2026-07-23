"""Insercion visual de folios en el PDF final.

Este modulo expone insertFolio(), la ultima etapa del pipeline de foliado.
Toma el DataFrame de coordenadas generado por extract_coordinates.py y
estampa el numero de folio sobre el PDF original (o recortado), generando
una copia nueva con sufijo "_FOLIADO.pdf". El PDF de entrada nunca se
modifica in-place.
"""

import logging
import fitz  # PyMuPDF
from pathlib import Path
from app.config.coordinate_folio import folio_x_coordinate
from app.exceptions import (
    CoordinatesMismatchError,
    FolioInsertionError,
    PDFCorruptedError,
)

logger = logging.getLogger(__name__)


def insertFolio(
    source_file,
    df_coordinates,
    bankName,
    offset_x=-80,
    output_folder=None,
    tipo_foliado="ingreso",
):
    """
    Inserta números de folio en un PDF utilizando las coordenadas generadas por OCR.

    Esta función es la etapa FINAL del pipeline de foliación. Toma el DataFrame
    con todas las coordenadas calculadas por extractCoordinates() y coloca
    visualmente los números de folio en el PDF original.

    Proceso:
    1. Abrir el PDF original
    2. Por cada fila del DataFrame (representa una palabra/transacción):
       - Obtener página, folio y coordenadas
       - Calcular posición vertical centrada entre y1 y y2
       - Insertar texto del folio (azul para ingresos, rojo para egresos)
    3. Guardar PDF con terminación "_FOLIADO.pdf"

    Args:
        source_file (str): Ruta del PDF original o recortado.
            Puede ser:
            - PDF original completo
            - PDF recortado por cropPagesPDF()

        df_coordinates (pandas.DataFrame): DataFrame generado por extractCoordinates()
            con las siguientes columnas obligatorias:
            - folio (int): Número de folio a insertar
            - pagina (int): Número de página en base 1
            - x1, y1, y2 (float): Coordenadas para posicionamiento

            Columnas opcionales (no usadas aquí):
            - x2, texto, confianza

        offset_x (int, optional): Desplazamiento horizontal desde x1.
            Actualmente NO SE UTILIZA en el código (posición es fija en 320).
            Se mantiene por compatibilidad futura. Por defecto: -80.

        output_folder (Path, optional): Carpeta donde guardar el PDF foliado.
            Si es None, guarda en la misma carpeta que el archivo fuente.
            Por defecto: None.

        tipo_foliado (str, optional): Tipo de foliado que determina el color:
            - "ingreso": Folios en color azul (0, 0, 1)
            - "egreso": Folios en color rojo (1, 0, 0)
            Por defecto: "ingreso".

    Returns:
        str: Ruta del archivo PDF foliado generado.
            Formato: "nombre_original_FOLIADO.pdf"

    Examples:
        >>> df = extractCoordinates("estado_cuenta.pdf", bankName="santander")
        >>> pdf_foliado = insertFolio("estado_cuenta.pdf", df)
        >>> print(pdf_foliado)
        'estado_cuenta_FOLIADO.pdf'

    Trazabilidad:
        Llamada por:
            - orchestrator_final() en app.py
                * pdf_final = insertFolio(pdfCroppedPath, df_coordinates)
                * Último paso del pipeline completo

        Utiliza datos de:
            - extractCoordinates() → df_coordinates
                * Cada fila representa una transacción con su folio

        Función hermana:
            - extractCoordinates(): Genera las coordenadas
            - insertFolio(): Usa esas coordenadas para insertar texto

    Variables clave:
        - folio_x: Posición horizontal obtenida del diccionario folio_x_coordinate
                   según el banco y tipo de foliado (x_incomes o x_expenses)
        - folio_y: Calculado como punto medio entre y1 y y2
        - folio_y + 1.8: Ajuste fino para centrado vertical perfecto

    Notes:
        - PyMuPDF usa índice de página base 0, por eso se resta 1 a 'pagina'

        - Coordenadas X por banco y tipo:
          La posición horizontal se obtiene del diccionario folio_x_coordinate
          que contiene x_incomes y x_expenses para cada banco.
          Esto permite tener columnas diferentes para ingresos y egresos.

        - Color según tipo de foliado:
          Ingreso = azul (0, 0, 1) para distinguir visualmente
          Egreso = rojo (1, 0, 0) para identificar salidas de dinero
          Formato RGB normalizado (0-1)

        - Tamaño de fuente: 10 puntos
          Suficientemente visible pero no invasivo

        - overlay=True: Coloca el folio SOBRE el contenido existente
          Si fuera False, podría quedar oculto detrás de elementos gráficos

        - Ajuste +1.8 en folio_y:
          Compensación empírica para centrado visual perfecto
          Sin este ajuste, el folio aparece ligeramente descentrado

        - offset_x no se usa actualmente:
          La posición horizontal se obtiene de folio_x_coordinate[banco][tipo]
          donde tipo es "x_incomes" o "x_expenses" según tipo_foliado
          Se puede activar offset_x en el futuro si se necesita ajuste adicional:
          folio_x = folio_x_coordinate[banco][tipo] + offset_x

        - Cada iteración imprime progreso (implícito en el código original)
          Útil para monitorear el proceso en PDFs grandes

    Posibles mejoras futuras:
        - Agregar opción de tamaño de fuente variable
        - Implementar offset_x si se necesita posicionamiento relativo adicional
        - Agregar más opciones de color personalizables
    """
    bankName = bankName.lower()

    # Validar columnas requeridas en el DataFrame
    required_columns = ["folio", "pagina", "x1", "y1", "y2"]
    missing_columns = [
        col for col in required_columns if col not in df_coordinates.columns
    ]

    if missing_columns:
        raise CoordinatesMismatchError(
            "DataFrame de coordenadas inválido",
            details={
                "expected_columns": required_columns,
                "actual_columns": list(df_coordinates.columns),
                "missing_columns": missing_columns,
            },
        )

    # Validar que el DataFrame no esté vacío
    if df_coordinates.empty or len(df_coordinates) == 0:
        raise CoordinatesMismatchError(
            "DataFrame de coordenadas vacío",
            details={"reason": "No hay coordenadas para insertar folios"},
        )

    # Determinar ruta de salida
    source_path = Path(source_file)
    if output_folder:
        # Guardar en la carpeta especificada con el mismo nombre pero _FOLIADO
        output_folder = Path(output_folder)
        outputFile = str(output_folder / f"{source_path.stem}_FOLIADO.pdf")
    else:
        # Guardar en la misma carpeta que el archivo fuente
        outputFile = source_file.replace(".pdf", "_FOLIADO.pdf")

    # Abrir PDF con manejo de errores
    try:
        doc = fitz.open(source_file)
    except Exception as e:
        raise PDFCorruptedError(
            "No se pudo abrir el archivo PDF para foliar",
            details={"pdf_path": source_file, "reason": str(e)},
        )

    for _, row in df_coordinates.iterrows():
        try:
            folio = row["folio"]
            pagina = row["pagina"] - 1  # PyMuPDF usa índice base 0
            x1 = row["x1"]
            y1 = row["y1"]
            y2 = row["y2"]

            # Obtener la página
            page = doc[pagina]

            # Calcular posición del folio
            # Determinar la coordenada X según el tipo de foliado
            coord_key = (
                "x_expenses" if tipo_foliado.lower() == "egreso" else "x_incomes"
            )
            folio_x = folio_x_coordinate[bankName][coord_key]
            folio_y = y1 + (y2 - y1) / 2  # Centrado verticalmente

            # Determinar color según tipo de foliado
            # Ingreso = azul (0, 0, 1) | Egreso = rojo (1, 0, 0)
            folio_color = (1, 0, 0) if tipo_foliado.lower() == "egreso" else (0, 0, 1)

            # Insertar folio en el PDF
            page.insert_text(
                (folio_x, folio_y + 1.8),
                str(folio),
                fontsize=10,
                color=folio_color,
                overlay=True,
            )
        except Exception as e:
            raise FolioInsertionError(
                "Error al insertar folio en el PDF",
                details={
                    "pdf_path": source_file,
                    "page_number": (
                        int(row["pagina"]) if "pagina" in row else "desconocida"
                    ),
                    "folio_number": (
                        int(row["folio"]) if "folio" in row else "desconocido"
                    ),
                    "reason": str(e),
                },
            )

    # Guardar PDF foliado con manejo de errores
    try:
        doc.save(outputFile)
        doc.close()
    except Exception as e:
        raise FolioInsertionError(
            "Error al guardar el PDF foliado",
            details={
                "pdf_path": source_file,
                "output_path": outputFile,
                "reason": str(e),
            },
        )

    logger.debug(f"PDF foliado guardado en: {outputFile}")

    return outputFile
