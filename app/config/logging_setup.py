"""
Configuracion del sistema de logging para el foliador OCR.

Crea un logger con dos handlers simultaneos:
    - FileHandler  : Escribe en logs/foliado_YYYYMMDD_HHMMSS.log
    - StreamHandler: Muestra mensajes en la consola (stdout)

Formato de mensajes: "YYYY-MM-DD HH:MM:SS - LEVEL - mensaje"

Uso:
    from app.config.logging_setup import setupLogger
    logger = setupLogger()
"""

import logging
from pathlib import Path
from datetime import datetime


def setupLogger():
    """Configura el sistema de logging para registrar errores y advertencias."""
    log_dir = Path("logs")
    log_dir.mkdir(exist_ok=True)

    timestamp = datetime.now().strftime("%Y%m%d_%H%M%S")
    log_file = log_dir / f"foliado_{timestamp}.log"

    logging.basicConfig(
        level=logging.INFO,
        format="%(asctime)s - %(levelname)s - %(message)s",
        handlers=[
            logging.FileHandler(log_file, encoding="utf-8"),
            logging.StreamHandler(),
        ],
    )

    return logging.getLogger(__name__)
