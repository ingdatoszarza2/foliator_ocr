"""
Orquestador principal del sistema de foliado OCR.

Este modulo expone la funcion orchestrate(), que es el punto de entrada
publico de la libreria. Recibe una ruta (archivo o carpeta) y los parametros
de sesion, valida la ruta, registra el inicio, delega el procesamiento a los
modulos especializados y registra el resumen final.

Responsabilidad:
    Coordinar el flujo de alto nivel sin contener logica de negocio propia.
    Toda la logica de procesamiento vive en pdf_processor.py y utils/.

Flujo de ejecucion:
    1. validate_path_exists()      - Verifica que la ruta exista.
    2. log_orchestration_start()   - Registra parametros de sesion.
    3. process_single_file()
       o process_folder()          - Delega el procesamiento.
    4. log_orchestration_summary() - Registra estadisticas de resultado.
    5. Retorna dict con estadisticas.
"""

from pathlib import Path

from app.config.logging_setup import setupLogger
from app.utils.path_validation import validate_path_exists
from app.utils.orchestration_logger import (
    log_orchestration_start,
    log_orchestration_summary,
)
from app.utils.file_processor import process_single_file, process_folder

setupLogger()


# ============================================================================
# ORQUESTACIÓN PRINCIPAL
# ============================================================================


def orchestrate(
    path,
    save_csv=False,
    pages="all",
    folio_start=1,
    bank_name=None,
    tipo_foliado="ingreso",
    comissions=True,
):
    """
    Orquestador inteligente que coordina el procesamiento de PDFs.

    Responsabilidades:
    - Validar ruta de entrada
    - Determinar tipo (archivo/carpeta)
    - Delegar procesamiento a módulos especializados
    - Recopilar y reportar estadísticas

    Args:
        path (str): Ruta del archivo PDF o carpeta con PDFs
        save_csv (bool): Guardar CSV con coordenadas
        pages (str): Rango de páginas ("all" o "3-10")
        folio_start (int): Número de folio inicial
        bank_name (str, optional): Nombre del banco (detección automática si es None)
        tipo_foliado (str): Tipo de foliado ("ingreso" o "egreso")
        comissions (bool): Solo aplica si tipo_foliado="egreso".
            True: folios de comisiones llevan numero + "C" (ej. "5C").
            False: se folia solo con numeros, igual que ingreso.

    Returns:
        dict: Estadísticas de procesamiento (total_files, successful, failed, skipped)
    """
    path = Path(path)

    # Validar ruta
    validate_path_exists(path)

    # Registrar inicio
    log_orchestration_start(path, bank_name, tipo_foliado, pages, folio_start, save_csv)

    # Procesar según tipo
    if path.is_file() and path.suffix.lower() == ".pdf":
        stats = process_single_file(
            path, pages, folio_start, bank_name, save_csv, tipo_foliado, comissions
        )
    elif path.is_dir():
        stats = process_folder(
            path, pages, folio_start, bank_name, save_csv, tipo_foliado, comissions
        )
    else:
        raise ValueError(f"La ruta no es un archivo PDF válido ni una carpeta: {path}")

    # Registrar resumen
    log_orchestration_summary(stats)

    return stats
