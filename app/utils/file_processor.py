"""
Procesamiento de archivos y carpetas individuales para el orquestador.

Este modulo contiene las funciones que el orquestador delega para procesar
un archivo PDF individual o una carpeta completa de PDFs. Abstrae la logica
de iteracion y gestion de estadisticas del orquestador principal.

Funciones:
    process_single_file : Procesa un unico archivo PDF y devuelve estadisticas.
    process_folder      : Descubre y procesa todos los PDFs en una carpeta,
                          guardando los resultados en una subcarpeta foliada.
"""

import logging
from pathlib import Path
from app.pdf_processor import processOnePDF

logger = logging.getLogger(__name__)


def process_single_file(
    path, pages, folio_start, bank_name, save_csv, tipo_foliado, comissions=True
):
    """
    Procesa un archivo PDF individual y devuelve estadisticas de resultado.

    Delega el procesamiento a processOnePDF() y clasifica el resultado en
    exitoso, omitido (sin palabras detectadas) o fallido.

    Args:
        path (Path)      : Ruta absoluta del archivo PDF a procesar.
        pages (str)      : Paginas a procesar ("all" o rango "inicio-fin").
        folio_start (int): Numero de folio inicial.
        bank_name (str)  : Nombre del banco, o None para deteccion automatica.
        save_csv (bool)  : Si True, genera CSV con coordenadas extraidas.
        tipo_foliado (str): Tipo de foliado: "ingreso" o "egreso".

    Returns:
        dict: Estadisticas con las claves:
            - total_files (int): Total de archivos intentados (siempre 1).
            - successful  (int): 1 si el PDF fue foliado correctamente.
            - failed      (int): 1 si ocurrio un error durante el procesamiento.
            - skipped     (int): 1 si no se detectaron palabras objetivo.
    """
    logger.info("📄 Tipo detectado: ARCHIVO INDIVIDUAL\n")

    result = processOnePDF(
        path,
        pages,
        folio_start,
        bank_name,
        save_csv=save_csv,
        tipo_foliado=tipo_foliado,
        comissions=comissions,
    )

    stats = {"total_files": 1, "successful": 0, "failed": 0, "skipped": 0}

    if result:
        stats["successful"] = 1
    elif result is None:
        stats["skipped"] = 1
    else:
        stats["failed"] = 1

    return stats


def process_folder(
    path, pages, folio_start, bank_name, save_csv, tipo_foliado, comissions=True
):
    """
    Descubre y procesa todos los PDFs en una carpeta de forma recursiva.

    Crea una subcarpeta "{nombre_carpeta}_Foliado" dentro de la carpeta
    de entrada y guarda ahi todos los PDFs foliados. Los PDFs ya generados
    en esa subcarpeta son excluidos automaticamente para evitar reprocesado.

    Args:
        path (Path)      : Ruta absoluta de la carpeta a procesar.
        pages (str)      : Paginas a procesar ("all" o rango "inicio-fin").
        folio_start (int): Numero de folio inicial para cada PDF.
        bank_name (str)  : Nombre del banco, o None para deteccion automatica.
        save_csv (bool)  : Si True, genera CSV con coordenadas para cada PDF.
        tipo_foliado (str): Tipo de foliado: "ingreso" o "egreso".

    Returns:
        dict: Estadisticas acumuladas con las claves:
            - total_files (int): Total de PDFs encontrados en la carpeta.
            - successful  (int): PDFs foliados correctamente.
            - failed      (int): PDFs con error durante el procesamiento.
            - skipped     (int): PDFs sin palabras objetivo detectadas.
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
        # Espejo de estructura de subcarpetas dentro de _Foliado
        relative_dir = pdf_file.parent.relative_to(path)
        file_output_folder = output_folder / relative_dir
        file_output_folder.mkdir(parents=True, exist_ok=True)

        result = processOnePDF(
            pdf_file,
            pages,
            folio_start,
            bank_name,
            save_csv=save_csv,
            output_folder=file_output_folder,
            tipo_foliado=tipo_foliado,
            comissions=comissions,
        )

        if result:
            stats["successful"] += 1
        elif result is None:
            stats["skipped"] += 1
        else:
            stats["failed"] += 1

    return stats
