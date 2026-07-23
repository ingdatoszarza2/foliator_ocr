"""Wrapper de Tesseract OCR sobre regiones renderizadas de un PDF.

Este modulo expone applyOcrToAPage(), que renderiza una region rectangular
de una pagina PyMuPDF a imagen (con zoom configurable por banco) y ejecuta
pytesseract.image_to_data() sobre ella. Es la unica funcion del proyecto que
invoca Tesseract directamente; todo el resto del pipeline OCR consume su
salida (data + factores de escala x_scale/y_scale).
"""

import logging
import fitz
import pytesseract
from PIL import Image
from app.exceptions import OCRProcessingError
from app.config.orchestrator_config import OCRConfig
from pathlib import Path

logger = logging.getLogger(__name__)


def applyOcrToAPage(page, coordinatesOCR, bank_name=None):
    """
    Aplica OCR sobre una región específica de una página PDF con zoom configurable.

    Args:
        page (fitz.Page): Página de PyMuPDF sobre la cual se aplicará OCR
        coordinatesOCR (fitz.Rect): Región rectangular dentro del PDF que será
            recortada y analizada por OCR
        bank_name (str, optional): Nombre del banco para usar configuración específica

    Returns:
        dict: Diccionario con tres elementos:
            - "data" (dict): Salida completa de pytesseract.image_to_data
            - "x_scale" (float): Factor de escala horizontal
            - "y_scale" (float): Factor de escala vertical
    """
    # Obtener configuración específica del banco o usar por defecto
    ocr_config = OCRConfig.get_config(bank_name)
    zoom_factor = ocr_config["ZOOM_FACTOR"]

    # Renderizar región con zoom configurable
    try:
        mat = fitz.Matrix(zoom_factor, zoom_factor)
        pix = page.get_pixmap(matrix=mat, clip=coordinatesOCR)
    except Exception as e:
        raise OCRProcessingError(
            "Error al renderizar región del PDF",
            details={"coordinates": str(coordinatesOCR), "reason": str(e)},
        )

    # Convertir pixmap de PyMuPDF a imagen PIL
    try:
        img = Image.frombytes("RGB", [pix.width, pix.height], pix.samples)
    except Exception as e:
        raise OCRProcessingError(
            "Error al convertir imagen para OCR", details={"reason": str(e)}
        )

    # Calcular factores de escala
    x_scale = pix.width / (coordinatesOCR.x1 - coordinatesOCR.x0)
    y_scale = pix.height / (coordinatesOCR.y1 - coordinatesOCR.y0)

    # Aplicar OCR con configuración específica
    tesseract_config = (
        f"--psm {ocr_config['TESSERACT_PSM']} --oem {ocr_config['TESSERACT_OEM']}"
    )

    try:
        data = pytesseract.image_to_data(
            img,
            lang=ocr_config["TESSERACT_LANG"],
            config=tesseract_config,
            output_type=pytesseract.Output.DICT,
        )
    except pytesseract.TesseractNotFoundError:
        raise OCRProcessingError(
            "Tesseract OCR no está instalado o no se encuentra en el PATH",
            details={
                "reason": "Ejecutar: pip install pytesseract y descargar Tesseract"
            },
        )
    except Exception as e:
        raise OCRProcessingError(
            "Error al ejecutar Tesseract OCR", details={"reason": str(e)}
        )

    # Debug: Imprimir todas las palabras detectadas (descomentar para activar)
    # if page.number == 0:  # Solo imprimir para la primera pagina
    #     print("\n Palabras detectadas por OCR:")
    #     for palabra in data["text"]:
    #         if palabra.strip():
    #             print(palabra)
    # print("\n🔍 Palabras detectadas por OCR:")
    # for palabra in data["text"]:
    #     if palabra.strip():
    #         print(palabra)

    return {
        "data": data,
        "x_scale": x_scale,
        "y_scale": y_scale,
    }


if __name__ == "__main__":
    from pathlib import Path
    from dotenv import load_dotenv
    import os

    load_dotenv()  # Cargar variables de entorno desde .env
    # Usar ruta relativa al proyecto
    pdf_path = Path(os.getenv("PATH_OCR"))

    logging.basicConfig(level=logging.INFO)

    if not pdf_path.exists():
        logger.error(f"Archivo no encontrado: {pdf_path}. Ajusta la ruta o crea el archivo de prueba.")
        exit(1)

    page_number = 0

    # Abrir PDF
    doc = fitz.open(str(pdf_path))
    if page_number < 0 or page_number >= len(doc):
        logger.error(f"El PDF tiene {len(doc)} páginas, no {page_number}")
        exit(1)

    page = doc[page_number]

    # Definir región de OCR
    # coordinatesOCR = fitz.Rect(432, 130, 500, 748) # Retiros
    coordinatesOCR = fitz.Rect(
        100,
        62,
        300,
        760,
    )  # Depositos

    # Aplicar OCR
    result = applyOcrToAPage(page, coordinatesOCR)

    # Mostrar resultados OCR
    logger.info("Resultados OCR:")
    for i, (text, conf) in enumerate(
        zip(result["data"]["text"], result["data"]["conf"])
    ):
        if text.strip():
            logger.info(f"{i}: '{text}' (conf={conf})")

    # Factores de escala
    logger.info(f"Factores de escala: x={result['x_scale']:.2f}, y={result['y_scale']:.2f}")

    doc.close()
