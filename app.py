"""
Punto de entrada principal del sistema de foliado OCR.

Este script ejecuta el pipeline completo de foliado para un archivo PDF
o una carpeta de PDFs. La ruta del archivo y los parametros de configuracion
se leen desde variables de entorno definidas en el archivo .env.

Uso tipico:
    Configurar las variables de entorno en .env y ejecutar:
        python app.py

Variables de entorno requeridas:
    PATH_FILE  : Ruta absoluta al PDF individual a procesar.
    PATH_FILES : Ruta absoluta a la carpeta con multiples PDFs (modo carpeta).

Variables de entorno opcionales:
    PATH_OCR   : Ruta al PDF usado para depuracion de OCR.
    PDF_CUT    : Ruta al PDF usado para pruebas de recorte.
    PDF_TO_DRAW: Ruta al PDF usado para pruebas de coordenadas visuales.
"""

import logging
from app.smart_orchestrator import orchestrate
from pathlib import Path
from dotenv import load_dotenv
import os

load_dotenv()

logger = logging.getLogger(__name__)

if __name__ == "__main__":
    # # Procesar un solo archivo con detección automática de banco
    # # El banco se detecta automáticamente desde el nombre del archivo: "41-BANCOPPEL.pdf"
    # resultado = orchestrate(
    #     path=Path(os.getenv("PATH_FILE")),
    #     tipo_foliado="egreso",  # "ingreso" o "egreso"
    #     comissions=False,  # solo aplica en egreso: True = numero+"C", False = solo numeros
    # )

    # Ejemplo 2: Procesar carpeta completa con detección automática
    # Crea carpeta "{MES}_Foliado" con todos los PDFs procesados
    # # CSV desactivado por defecto (producción)
    resultado = orchestrate(
        path=Path(os.getenv("PATH_FILES")),
        save_csv=False,  # False = producción (sin CSV), True = debugging/desarrollo
        pages="all",
        folio_start=1,
        tipo_foliado="egreso",  # "ingreso" o "egreso"
        comissions=False,  # solo aplica en egreso: True = numero+"C", False = solo numeros
    )

    # Ejemplo 3: Procesar con CSV habilitado para debugging
    # resultado = orchestrate(
    #     path=Path(os.getenv("PATH_FILES")),
    #     save_csv=True,  # Genera archivos CSV con coordenadas
    #     bank_name="banorte",  # Forzar banco manualmente
    #     tipo_foliado="egreso",  # Tipo de foliado
    # )

    logger.info(f"Resultado final: {resultado}")
