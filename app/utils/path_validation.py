"""
Validacion de rutas de entrada para el sistema de foliado.

Proporciona una funcion unica de validacion que lanza una excepcion tipada
cuando la ruta especificada no existe, permitiendo que el orquestador
detecte errores de configuracion antes de iniciar el procesamiento OCR.
"""

from pathlib import Path
from app.exceptions import PDFNotFoundError


def validate_path_exists(path):
    """
    Valida que la ruta especificada exista en el sistema de archivos.

    Debe llamarse al inicio del orquestador, antes de cualquier procesamiento,
    para garantizar un mensaje de error claro cuando el usuario configura
    una ruta incorrecta en las variables de entorno.

    Args:
        path (Path): Ruta absoluta del archivo PDF o carpeta a validar.

    Raises:
        PDFNotFoundError: Si la ruta no existe, con el valor de path en details.
    """
    if not path.exists():
        raise PDFNotFoundError(
            "La ruta especificada no existe", details={"path": str(path)}
        )
