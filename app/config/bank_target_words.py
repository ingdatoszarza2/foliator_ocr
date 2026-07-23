"""
Diccionario de palabras clave para iniciar y detener la foliación por banco.

Este módulo define palabras específicas que el sistema busca en cada
tipo de estado de cuenta para controlar el proceso de foliación.

Estructura del diccionario:
    {
        "nombre_banco": {
            "startWordDeposits": str,      # Palabra que inicia la foliación
            "stopWordDeposits": str,       # Palabra que detiene en columna de depósitos
            "stopWordDescriptions": str    # Palabra que detiene todo el proceso
        }
    }

Flujo de control de foliación:
    1. El sistema busca "startWordDeposits" en la columna de depósitos/abonos
    2. A partir de esa palabra, comienza a enumerar las transacciones
    3. Se detiene si encuentra:
       a) "stopWordDeposits" en la misma columna (parada temporal)
       b) "stopWordDescriptions" en columna de descripciones (parada definitiva)

Trazabilidad:
    Utilizado por:
        - extractCoordinates() en OCR/extractCoordinates.py
            * Define stopWordDescriptions (parada global)
            * Define startWordDeposit (inicio de foliación)
            * Define stopWordDeposits (parada en columna)

        - searchIndexDeposit() en OCR/searchIndexDeposit.py
            * Busca startWordDeposit en datos OCR

        - foliationFromIndex() en OCR/foliationFromIndex.py
            * Detiene foliación al encontrar stopWordDeposits

    Dependencias:
        - Las palabras se comparan usando normalizeWord() para evitar problemas con acentos

Notes:
    - Las palabras deben coincidir exactamente con lo que aparece en el PDF
    - Se recomienda usar palabras únicas que no se repitan en otras columnas
    - Si una palabra clave cambia en el formato del banco, actualizar aquí
"""

# Nota Santander:
# stopWordDescriptions "Total" es la parada real (detectada por coordenada Y).
# stopWordDeposits "SALDO FINAL" nunca se ejecuta porque esa cadena no esta
# dentro de la region escaneada (COORDS_FOLIATION). La parada efectiva es
# siempre el umbral Y de "Total".
bankTargetWords = {
    # "santander": {
    #     # 2023
    #     "startWordDeposits": "DEPOSITO",  # Columna DEPOSITOS - Inicia foliación
    #     "stopWordDeposits": "CERTIFIC",  # Columna DEPOSITOS - Parada temporal
    #     "stopWordDescriptions": "TOTAL",  #  stopWordDeposits es INEFECTIVO para Santander.a
    #     "startWordexpenses": "RETIROS",  # No se usa en foliación de ingresos, pero se podría usar para foliación de egresos
    #     "stopWordexpenses": "TOTAL",  #  stopWordexpenses es INEFECTIVO para Santander.
    # },
    "santander": {
        "startWordDeposits": "DEPOSITO",  # Columna DEPOSITOS - Inicia foliación
        "stopWordDeposits": "SALDO FINAL",  # Columna DEPOSITOS - Parada temporal
        "stopWordDescriptions": "Total",  #  stopWordDeposits es INEFECTIVO para Santander.a
        "startWordexpenses": "RETIRO",  # No se usa en foliación de ingresos, pero se podría usar para foliación de egresos
        "stopWordexpenses": "PERIODO",  #  stopWordexpenses es INEFECTIVO para Santander.
    },
    "bbva": {
        "startWordDeposits": "ABONOS",  # Columna ABONOS - Inicia foliación
        "stopWordDeposits": "RGOS",  # Columna ABONOS - Parada temporal
        "stopWordDescriptions": "Total",  # Columna descripciones - Parada definitiva
        "startWordexpenses": "CARGOS",
        "stopWordexpenses": "RGOS",
    },
    "bancoppel": {
        "startWordDeposits": "Depósitos",  # Columna DEPOSITOS - Inicia foliación
        "stopWordDeposits": None,  # Opcional, para más control, el pdf no ofrece una palabra de control o de stop
        "stopWordDescriptions": "Movimientos",  # Columna fecha & Conceptos
        "startWordexpenses": "Retiros",  # No se usa en foliación de ingresos, pero se podría usar para foliación de egresos
        "stopWordexpenses": None,  #  stopWordexpenses es INEFECTIVO para Santander.
    },
    "banamex": {
        "startWordDeposits": "DEPOSITOS",  # Pendiente de configurar
        "stopWordDeposits": "Cuenta",  # Pendiente de configurar
        "stopWordDescriptions": "SALDO",  # Pendiente de configurar
        "startWordexpenses": "RETIROS",
        "stopWordexpenses": "SALDO",
    },
    "banorte": {
        "startWordDeposits": "MONTO",  # Columna MONTO - Inicia foliación
        # PROBLEMA: Detecta solo "MONTO" de "MONTO DEL DEPOSITO" Esto causa que se folíe la palabra "MONTO" (header)
        "stopWordDeposits": "$15,000",  # Columna MONTO - Parada temporal
        "stopWordDescriptions": "OTROS",  # Columna descripciones - Parada definitiva
        "startWordexpenses": "Monto",  # No se usa en foliación de ingresos, pero se podría usar para foliación de egresos
        "stopWordexpenses": "$15,000",
    },
}
