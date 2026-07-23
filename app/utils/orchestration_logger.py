"""
Funciones de logging para el orquestador de foliado.

Centraliza los mensajes de inicio y resumen del orquestador para mantener
un formato uniforme en los registros del sistema. Ambas funciones escriben
a traves del logger estandar del modulo, por lo que respetan la configuracion
de nivel y destino definida en logging_setup.py.

Funciones:
    log_orchestration_start   : Registra los parametros de la sesion al inicio.
    log_orchestration_summary : Registra el resumen de resultados al finalizar.
"""

import logging

logger = logging.getLogger(__name__)


def log_orchestration_start(
    path, bank_name, tipo_foliado, pages, folio_start, save_csv
):
    """
    Registra los parametros de configuracion al inicio de una sesion de foliado.

    Args:
        path (Path)       : Ruta del archivo o carpeta a procesar.
        bank_name (str)   : Nombre del banco especificado, o None si es automatico.
        tipo_foliado (str): Tipo de foliado ("ingreso" o "egreso").
        pages (str)       : Paginas a procesar ("all" o rango "inicio-fin").
        folio_start (int) : Numero de folio inicial de la sesion.
        save_csv (bool)   : Indica si se generaran archivos CSV de coordenadas.
    """
    logger.info("=" * 70)
    logger.info("🚀 INICIANDO ORQUESTADOR INTELIGENTE DE FOLIADO")
    logger.info("=" * 70)
    logger.info(f"Ruta: {path}")
    logger.info(f"Banco: {bank_name if bank_name else 'Detección automática'}")
    logger.info(f"Tipo de foliado: {tipo_foliado.upper()}")
    logger.info(f"Páginas: {pages}")
    logger.info(f"Folio inicial: {folio_start}")
    logger.info(f"Guardar CSV: {'Sí' if save_csv else 'No'}")
    logger.info("-" * 70)


def log_orchestration_summary(stats):
    """
    Registra el resumen de resultados al finalizar una sesion de foliado.

    Args:
        stats (dict): Diccionario de estadisticas devuelto por process_single_file()
                      o process_folder(), con las claves:
                      - total_files (int): Total de archivos procesados.
                      - successful  (int): Archivos foliados correctamente.
                      - skipped     (int): Archivos sin palabras objetivo.
                      - failed      (int): Archivos con error.
    """
    logger.info("=" * 70)
    logger.info("📊 RESUMEN DE PROCESAMIENTO")
    logger.info("=" * 70)
    logger.info(f"Total archivos: {stats['total_files']}")
    logger.info(f"✅ Exitosos: {stats['successful']}")
    logger.info(f"⚠️ Sin resultados: {stats['skipped']}")
    logger.info(f"❌ Fallidos: {stats['failed']}")
    logger.info("=" * 70)
