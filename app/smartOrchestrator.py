"""
Orquestador Inteligente de Foliado OCR
======================================
Punto de entrada principal que coordina el procesamiento de archivos PDF.

Responsabilidad ÚNICA:
- Coordinar el flujo de procesamiento delegando a módulos especializados

⚠️ ARCHIVO LEGACY / NO USADO: app.py importa desde app/smart_orchestrator.py
(snake_case), no desde este archivo. Esta version camelCase quedo como
duplicado de una version anterior del proyecto y no recibe las features
mas recientes (ej. parametro `comissions`, `invert_folio`). Conservar solo
como referencia historica o eliminar en una limpieza futura.
"""

from pathlib import Path

from app.utils.pathValidation import validate_path_exists
from app.utils.orchestrationLogger import (
    log_orchestration_start,
    log_orchestration_summary,
)
from app.utils.fileProcessor import process_single_file, process_folder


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
            path, pages, folio_start, bank_name, save_csv, tipo_foliado
        )
    elif path.is_dir():
        stats = process_folder(
            path, pages, folio_start, bank_name, save_csv, tipo_foliado
        )
    else:
        raise ValueError(f"La ruta no es un archivo PDF válido ni una carpeta: {path}")

    # Registrar resumen
    log_orchestration_summary(stats)

    return stats
