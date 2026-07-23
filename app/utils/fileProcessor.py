"""
Procesamiento de archivos y carpetas para el orquestador.

⚠️ ARCHIVO LEGACY / NO USADO: la version vigente es
app/utils/file_processor.py (snake_case), importada por
app/smart_orchestrator.py. Este archivo depende de app.pdfProcessor
(tambien legacy) y no debe usarse para nuevo codigo. Conservar solo como
referencia historica o eliminar en una limpieza futura.
"""

import logging
from pathlib import Path
from app.pdfProcessor import processOnePDF

logger = logging.getLogger(__name__)


def process_single_file(path, pages, folio_start, bank_name, save_csv, tipo_foliado):
    """
    Procesa un archivo PDF individual.

    Args:
        path: Ruta del PDF
        pages: Páginas a procesar
        folio_start: Folio inicial
        bank_name: Nombre del banco (o None)
        save_csv: Si guardar CSV
        tipo_foliado: Tipo de foliado

    Returns:
        dict: Estadísticas de procesamiento
    """
    logger.info("📄 Tipo detectado: ARCHIVO INDIVIDUAL\n")

    result = processOnePDF(
        path,
        pages,
        folio_start,
        bank_name,
        save_csv=save_csv,
        tipo_foliado=tipo_foliado,
    )

    stats = {"total_files": 1, "successful": 0, "failed": 0, "skipped": 0}

    if result:
        stats["successful"] = 1
    elif result is None:
        stats["skipped"] = 1
    else:
        stats["failed"] = 1

    return stats


def process_folder(path, pages, folio_start, bank_name, save_csv, tipo_foliado):
    """
    Procesa carpeta con PDFs recursivamente.

    Args:
        path: Ruta de la carpeta
        pages: Páginas a procesar
        folio_start: Folio inicial
        bank_name: Nombre del banco (o None)
        save_csv: Si guardar CSV
        tipo_foliado: Tipo de foliado

    Returns:
        dict: Estadísticas de procesamiento
    """
    logger.info("📁 Tipo detectado: CARPETA (búsqueda recursiva)\n")

    # Crear carpeta de salida
    folder_name = path.name
    output_folder = path / f"{folder_name}_Foliado"
    output_folder.mkdir(exist_ok=True)
    logger.info(f"📂 Carpeta de salida: {output_folder.name}")
    logger.info(f"📂 Ruta completa: {output_folder.absolute()}\n")

    # Buscar PDFs
    pdf_files = list(path.rglob("*.pdf"))
    pdf_files = [f for f in pdf_files if not str(f).startswith(str(output_folder))]

    stats = {"total_files": len(pdf_files), "successful": 0, "failed": 0, "skipped": 0}

    if not pdf_files:
        logger.warning(f"⚠️ No se encontraron archivos PDF en: {path}")
        return stats

    # Procesar cada PDF
    for pdf_file in pdf_files:
        result = processOnePDF(
            pdf_file,
            pages,
            folio_start,
            bank_name,
            save_csv=save_csv,
            output_folder=output_folder,
            tipo_foliado=tipo_foliado,
        )

        if result:
            stats["successful"] += 1
        elif result is None:
            stats["skipped"] += 1
        else:
            stats["failed"] += 1

    return stats
