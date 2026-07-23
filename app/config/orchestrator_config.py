"""
Configuración del Orquestador Inteligente
==========================================
Aquí puedes personalizar el comportamiento del sistema de foliado.
Modifica estos valores según tus necesidades específicas.
"""

import logging
from pathlib import Path

logger = logging.getLogger(__name__)

# ============================================================================
# CONFIGURACIÓN DE RUTAS
# ============================================================================


class PathConfig:
    """Configuración de rutas del sistema."""

    # Carpeta base de documentos (usar ruta relativa o absoluta según el entorno)
    BASE_DIR = Path(__file__).parent.parent  # Ruta relativa al proyecto

    # Carpeta de estados de cuenta
    EDC_DIR = BASE_DIR / "EDC_2024"

    # Carpeta de logs
    LOG_DIR = BASE_DIR / "logs"

    # Carpeta de errores
    ERROR_DIR = BASE_DIR / "error"

    # Carpeta de salida para PDFs foliados
    OUTPUT_DIR = None  # None = misma carpeta que el original


# ============================================================================
# CONFIGURACIÓN DE PROCESAMIENTO
# ============================================================================


class ProcessingConfig:
    """Configuración del procesamiento OCR."""

    # Número inicial de folio por defecto
    DEFAULT_FOLIO_START = 1

    # Procesamiento de páginas por defecto
    DEFAULT_PAGES = "all"  # o especificar rango: "3-10"

    # Generar CSV con coordenadas
    SAVE_CSV = True

    # Sufijo para archivos CSV
    CSV_SUFFIX = "_coordenadas"

    # Sufijo para PDFs foliados
    PDF_SUFFIX = "_FOLIADO"

    # Continuar procesamiento aunque falle un archivo
    CONTINUE_ON_ERROR = True

    # Saltar archivos que ya fueron foliados
    SKIP_ALREADY_PROCESSED = False


# ============================================================================
# CONFIGURACIÓN DE LOGGING
# ============================================================================


class LoggingConfig:
    """Configuración del sistema de logging."""

    # Nivel de logging: DEBUG, INFO, WARNING, ERROR, CRITICAL
    LOG_LEVEL = "INFO"

    # Formato de timestamp en logs
    TIMESTAMP_FORMAT = "%Y%m%d_%H%M%S"

    # Formato de mensajes de log
    LOG_FORMAT = "%(asctime)s - %(levelname)s - %(message)s"

    # Formato de fecha en mensajes
    DATE_FORMAT = "%Y-%m-%d %H:%M:%S"

    # Escribir logs en consola
    CONSOLE_OUTPUT = True

    # Escribir logs en archivo
    FILE_OUTPUT = True

    # Rotar logs cuando superen este tamaño (MB)
    MAX_LOG_SIZE_MB = 10

    # Número máximo de archivos de log a mantener
    MAX_LOG_FILES = 5


# ============================================================================
# CONFIGURACIÓN OCR
# ============================================================================


class OCRConfig:
    """Configuración específica del motor OCR."""

    # Factor de zoom para mejorar precisión
    # cambiar a 4 esta funcionado bien asi
    ZOOM_FACTOR = 4.0

    # Idioma de Tesseract
    TESSERACT_LANG = "spa"

    # Configuración PSM de Tesseract
    # 3 = Automatic page segmentation (default)
    # 6 = Uniform block of text
    # 11 = Sparse text
    TESSERACT_PSM = 3

    # Modo de extracción de Tesseract
    # 0 = OSD only
    # 1 = Automatic with OSD
    # 3 = Default
    TESSERACT_OEM = 3

    # Umbral mínimo de confianza (0-100)
    MIN_CONFIDENCE = 20

    # Configuración específica por banco
    BANK_SPECIFIC_CONFIG = {
        "banamex": {
            "ZOOM_FACTOR": 4.0,
            "TESSERACT_PSM": 3,  # Bloque uniforme de texto (mejor para columnas)
            "MIN_CONFIDENCE": 40,  # Mayor umbral para evitar falsos positivos
        },
        "santander": {
            "ZOOM_FACTOR": 5.0,
            "TESSERACT_PSM": 6,  # Single column - óptimo para columnas estrechas verticales
            "MIN_CONFIDENCE": 30,
        },
        "banorte": {
            "ZOOM_FACTOR": 4.0,
            "TESSERACT_PSM": 4,  # Single column - óptimo para columnas estrechas verticales
            "MIN_CONFIDENCE": 30,
        },
        "bbva": {
            "ZOOM_FACTOR": 4.0,
            "TESSERACT_PSM": 4,  # Single column - óptimo para columnas estrechas verticales
            "MIN_CONFIDENCE": 30,
        },
    }

    @classmethod
    def get_config(cls, bank_name=None):
        """Obtiene la configuración OCR para un banco específico.

        Args:
            bank_name (str, optional): Nombre del banco. Si es None, usa config por defecto.

        Returns:
            dict: Diccionario con ZOOM_FACTOR, TESSERACT_PSM, TESSERACT_OEM, MIN_CONFIDENCE, TESSERACT_LANG
        """
        default_config = {
            "ZOOM_FACTOR": cls.ZOOM_FACTOR,
            "TESSERACT_PSM": cls.TESSERACT_PSM,
            "TESSERACT_OEM": cls.TESSERACT_OEM,
            "MIN_CONFIDENCE": cls.MIN_CONFIDENCE,
            "TESSERACT_LANG": cls.TESSERACT_LANG,
        }

        if bank_name and bank_name.lower() in cls.BANK_SPECIFIC_CONFIG:
            # Mezclar configuración específica del banco con la por defecto
            bank_config = cls.BANK_SPECIFIC_CONFIG[bank_name.lower()].copy()
            default_config.update(bank_config)

        return default_config


# ============================================================================
# CONFIGURACIÓN DE VALIDACIÓN
# ============================================================================


class ValidationConfig:
    """Configuración de validación de resultados."""

    # Mínimo de palabras detectadas para considerar exitoso
    MIN_WORDS_REQUIRED = 1

    # Generar archivo aunque no haya palabras
    FORCE_OUTPUT = False

    # Validar coordenadas antes de insertar folios
    VALIDATE_COORDINATES = True

    # Permitir folios duplicados (no recomendado)
    ALLOW_DUPLICATE_FOLIOS = False


# ============================================================================
# CONFIGURACIÓN POR BANCO
# ============================================================================


class BankDefaults:
    """Configuración predeterminada por banco."""

    DEFAULTS = {
        "banorte": {"folio_start": 1, "pages": "all", "skip_first_page": True},
        "santander": {"folio_start": 1, "pages": "all", "skip_first_page": False},
        "banamex": {"folio_start": 1, "pages": "all", "skip_first_page": False},
        "bbva": {"folio_start": 1, "pages": "all", "skip_first_page": False},
        "bancoppel": {
            "folio_start": 1,
            "pages": "all",
            "skip_first_page": False,
            "invert_folio": True,
        },
    }

    @classmethod
    def get_default(cls, bank_name, key, fallback=None):
        """Obtiene configuración predeterminada para un banco."""
        bank_config = cls.DEFAULTS.get(bank_name.lower(), {})
        return bank_config.get(key, fallback)


# ============================================================================
# CONFIGURACIÓN DE NOTIFICACIONES
# ============================================================================


class NotificationConfig:
    """Configuración de notificaciones y alertas."""

    # Mostrar barra de progreso
    SHOW_PROGRESS = True

    # Notificar al finalizar procesamiento
    NOTIFY_ON_COMPLETE = False

    # Notificar solo si hay errores
    NOTIFY_ON_ERROR = False

    # Sonido al completar
    BEEP_ON_COMPLETE = False


# ============================================================================
# FUNCIONES AUXILIARES
# ============================================================================


def get_bank_config(bank_name):
    """
    Obtiene la configuración completa para un banco específico.

    Args:
        bank_name (str): Nombre del banco.

    Returns:
        dict: Configuración del banco.
    """
    return BankDefaults.DEFAULTS.get(bank_name.lower(), {})


def create_directories():
    """Crea las carpetas necesarias si no existen."""
    PathConfig.LOG_DIR.mkdir(exist_ok=True)
    PathConfig.ERROR_DIR.mkdir(exist_ok=True)
    if PathConfig.OUTPUT_DIR:
        PathConfig.OUTPUT_DIR.mkdir(parents=True, exist_ok=True)


def print_config():
    """Registra en el log la configuración actual del sistema."""
    logger.info("CONFIGURACIÓN DEL SISTEMA DE FOLIADO")
    logger.info(f"RUTAS - Base: {PathConfig.BASE_DIR} | EDC: {PathConfig.EDC_DIR} | Logs: {PathConfig.LOG_DIR}")
    logger.info(
        f"PROCESAMIENTO - Folio inicial: {ProcessingConfig.DEFAULT_FOLIO_START} | "
        f"Guardar CSV: {ProcessingConfig.SAVE_CSV} | "
        f"Continuar en errores: {ProcessingConfig.CONTINUE_ON_ERROR}"
    )
    logger.info(
        f"OCR - Zoom: {OCRConfig.ZOOM_FACTOR}x | Idioma: {OCRConfig.TESSERACT_LANG} | "
        f"Confianza mínima: {OCRConfig.MIN_CONFIDENCE}%"
    )
    logger.info(
        f"VALIDACIÓN - Palabras mínimas: {ValidationConfig.MIN_WORDS_REQUIRED} | "
        f"Forzar salida: {ValidationConfig.FORCE_OUTPUT}"
    )
    for bank, config in BankDefaults.DEFAULTS.items():
        logger.info(f"BANCO {bank.upper()}: {config}")


# ============================================================================
# INICIALIZACIÓN
# ============================================================================

if __name__ == "__main__":
    logging.basicConfig(level=logging.INFO)

    # Crear directorios necesarios
    create_directories()

    # Mostrar configuración actual
    print_config()

    # Probar obtención de configuración por banco
    config = get_bank_config("banorte")
    logger.info(f"EJEMPLO - Configuración para Banorte: {config}")
