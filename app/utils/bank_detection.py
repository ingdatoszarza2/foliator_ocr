"""
Deteccion automatica de banco a partir del nombre del archivo PDF.

Este modulo permite que el sistema identifique el banco sin que el usuario
tenga que especificarlo manualmente. La deteccion se basa en buscar el nombre
del banco como subcadena en el nombre del archivo (case-insensitive).

Bancos soportados: santander, bbva, bancoppel, banamex, banorte.

Convencion de nombres de archivo recomendada:
    "41-BANCOPPEL_ENERO_2024.pdf"
    "EdoCuenta_SANTANDER_2024.pdf"
    "estado-banamex-enero.pdf"
"""

from app.exceptions import UnsupportedBankError


def detectBankFromFilename(pdf_path):
    """
    Detecta automáticamente el banco a partir del nombre del archivo PDF.

    Busca palabras clave de bancos soportados en el nombre del archivo
    para eliminar la necesidad de especificar manualmente el parámetro bank_name.

    Args:
        pdf_path (Path): Ruta del archivo PDF.

    Returns:
        str: Nombre del banco detectado (en minúsculas).

    Raises:
        UnsupportedBankError: Si no se detecta ningún banco conocido.

    Examples:
        >>> detectBankFromFilename(Path("41-BANCOPPEL.pdf"))
        'bancoppel'
        >>> detectBankFromFilename(Path("EdoCuenta_SANTANDER_2024.pdf"))
        'santander'
        >>> detectBankFromFilename(Path("estado-banamex-enero.pdf"))
        'banamex'
    """
    # Bancos soportados (deben coincidir con bankCoordinates.py y bankTargetWords.py)
    supported_banks = ["santander", "bbva", "bancoppel", "banamex", "banorte"]

    # Normalizar nombre del archivo a minúsculas para búsqueda case-insensitive
    filename = pdf_path.stem.lower()

    # Buscar cada banco en el nombre del archivo
    for bank in supported_banks:
        if bank in filename:
            return bank

    # Si no se encuentra ningún banco, lanzar error
    raise UnsupportedBankError(
        "No se pudo detectar automáticamente el banco en el nombre del archivo",
        details={
            "filename": pdf_path.name,
            "supported_banks": supported_banks,
            "hint": "El nombre del archivo debe contener: santander, bbva, bancoppel, banamex o banorte",
        },
    )
