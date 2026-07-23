"""
Lista de palabras que deben excluirse del proceso de foliación.

Este módulo contiene una lista de palabras que el OCR detecta pero que NO deben
ser foliadas, tales como:
- Encabezados de columnas (MONTO, DEL, DEPOSITO)
- Conectores y preposiciones (de, en, su, y)
- Fragmentos de texto legal/informativo que aparece en estados de cuenta
- Caracteres especiales y puntuación
- Identificadores que no corresponden a transacciones

Trazabilidad:
    Utilizado por:
        - foliationFromIndex() en OCR/foliationFromIndex.py
            * Filtra palabras antes de asignar folios
            * Condición: if word in wordsToExclude.wordsToExclude

Usage:
    from config.wordsToExclude import wordsToExclude

    if palabra in wordsToExclude:
        continue  # No foliar esta palabra

Notes:
    - Para agregar nuevas palabras, simplemente añádelas a la lista
    - Las comparaciones son exactas (case-sensitive)
    - Si el OCR detecta variaciones (e.g., "Monto", "MONTO"), agregar ambas
"""

wordsToExclude = [
    "MONTO",
    "DEL",
    "DEPOSITO",
    "lad",
    "de",
    "N/A",
    "Quinc",
    "(+)",
    "INTERESES",
    "AP!",
    "ente",
    "estado",
    "de",
    "cuen",
    "contabilidad",
    "como",
    "re",
    "tenida",
    "en",
    "su",
    "estado",
    "y",
    "no",
    "haya",
    "dado",
    "inst",
    ",",
    "tiene",
    "derecho",
    "a",
    "soli",
    "go",
    "cubriendo,",
    "en",
    "su",
    "de",
    "que",
    "su",
    "informa(",
    "s",
    "consultas,",
    "reclama:",
    "lonia",
    "Cuauhtémoc,",
    "(",
    "uiera",
    "de",
    "sus",
    "sucursal",
    "odrá",
    "acudir",
    "a",
    "la",
    "Com",
    "ención",
    "en",
    "la",
    "Ciudad",
    "«",
    "O",
    ")",
    ",",
    "de",
    "Cuenta:",
    "detalle",
    "de",
    "modificad",
    "wnww.bbva.",
    "DEL",
    "RETIRO",
    # Palabras adicionales de Banamex
    "a",
    "CLABE",
    "L:",
    "0816",
    "N:",
    "miento",
    "Liquidación",
    "Ir",
    "Operación",
    "Ini",
    "5",
    "/",
    "Abonos",
    "(+)",
    "Cargos",
    "(-)",
    "al",
    "Fit",
    "medio",
    "Mínim",
    "luctos",
    "incluidc",
    ")",
    "|",
    "Product",
    "N/A",
    "J",
    "É)",
    "tiene",
    "má",
    "to",
    "ha",
    "sid",
    "ucursal",
    "«",
    "te.",
    "CARGOS",
    "CARGOS",
    "»",
    ",",
    "Cliente,",
    "nte,",
    "ite,",
    "|te,",
    "Cliente,",
    "$0.0",
    "0.0",
    "$0.00",
    "0.00",
]
