"""
Coordenadas OCR por banco para el sistema de foliado.

Este modulo define las regiones rectangulares (Rect) utilizadas para aplicar
OCR en areas especificas de cada estado de cuenta bancario. Cada banco tiene
un diseño de pagina diferente, por lo que las coordenadas son especificas
para cada institucion.

Regiones definidas por banco:
    stop_total            : Region donde aparece la palabra de parada global
                            (ej. "Total", "Total de movimientos", "OTROS").
    foliation             : Region de la columna de transacciones a foliar
                            (depositos, abonos, retiros o cargos segun tipo).
    commission_description: Region de descripciones usada para clasificar
                            comisiones en foliado de egresos (opcional).

Formato de coordenadas:
    Rect(x0, y0, x1, y1) en puntos PDF (1 punto = 1/72 pulgadas), donde:
        (x0, y0) es la esquina superior izquierda.
        (x1, y1) es la esquina inferior derecha.

Estructura del diccionario:
    {
        "nombre_banco": {
            "ingresos": {
                "stop_total"            : Rect(...),
                "foliation"             : Rect(...),
            },
            "egresos": {
                "stop_total"            : Rect(...),
                "foliation"             : Rect(...),
                "commission_description": Rect(...) | tuple | None,
            },
        }
    }

Trazabilidad:
    Utilizado por:
        - extractCoordinates() en OCR/extract_coordinates.py
            Asigna COORDS_STOP_TOTAL, COORDS_FOLIATION y
            COORDS_COMMISSION_DESCRIPTION segun banco y tipo_foliado.

Notes:
    - Coordenadas obtenidas mediante pruebas iterativas con PDFs reales.
    - Si el banco cambia el formato de su estado de cuenta, ajustar aqui.
    - commission_description puede ser Rect, tuple de 4 valores, o None.
"""

from fitz import Rect

bankCoordinates = {
    # Coordenadas ajustadas de Santander para PDFs antiguos (2020-2023)
    # "santander": {
    #     # Ingresos no se folia 2023
    #     "egresos": {
    #         "stop_total": Rect(
    #             118,
    #             62,
    #             140,
    #             760,
    #         ),  # Descripciones - área "Total"
    #         "foliation": Rect(
    #             430,
    #             62,
    #             501,
    #             760,
    #         ),  # Columna de DEPOSITOS
    #         "commission_description": (
    #             100,
    #             62,
    #             300,
    #             760,
    #         ),
    #     },
    # },
    # Coordenadas originales de Santander 2024 en adelante
    "santander": {
        "ingresos": {
            "stop_total": Rect(122, 130, 155, 748),  # Descripciones - área "Total"
            "foliation": Rect(362, 130, 431, 748),
            # Columna de DEPOSITOS - 362, 130, 431, 748
        },
        "egresos": {
            "stop_total": Rect(122, 130, 155, 748),  # Descripciones - área "Total"
            "foliation": Rect(432, 130, 500, 748),  # Columna de DEPOSITOS
            "commission_description": (
                113,
                143,
                360,
                735,
            ),
        },
    },
    "bbva": {
        "ingresos": {
            "stop_total": Rect(8.5, 130, 125, 740),  # descripciones - área "Total"
            "foliation": Rect(410, 130, 470, 744),  # Columna de ABONOS
        },
        "egresos": {
            "stop_total": Rect(8.5, 130, 125, 740),  # descripciones - área "Total"
            "foliation": Rect(
                350,
                130,
                400,
                744,
            ),  # Columna de CARGOS|
            "commission_description": (
                83,
                130,
                340,
                748,
            ),
        },
    },
    "bancoppel": {
        "ingresos": {
            "stop_total": Rect(30, 100, 94.5, 700),  # Pendiente de ajustar
            "foliation": Rect(
                413, 100, 496, 700
            ),  # Columna depositos: 413, 100, 496, 700
        },
        "egresos": {
            "stop_total": Rect(30, 100, 94.5, 700),  # Pendiente de ajustar
            "foliation": Rect(
                334, 100, 412, 700
            ),  # Columna retiros: 334, 100, 412, 700
            "commission_description": Rect(78, 115, 333, 685),
        },
    },
    "banamex": {
        "ingresos": {
            "stop_total": Rect(177, 100, 216, 745),  # Descripciones - área "TOTAL"
            "foliation": Rect(324, 100, 401, 745),
            # Columna de MONTO DEL DEPOSITO - 324, 100, 401, 745
        },
        "egresos": {
            "stop_total": Rect(177, 100, 216, 745),  # Pendiente de ajustar
            "foliation": Rect(240, 100, 330, 745),
            # Columna de MONTO DEL RETIRO - Ajustada: más ancha y centrada
            "commission_description": None,  # Coloca aquí Rect(...) para descripción de comisiones
        },
    },
    "banorte": {
        "ingresos": {
            "stop_total": Rect(260, 80, 352.5, 748),  # Descripciones - área "OTROS"
            "foliation": Rect(353, 80, 421, 738),  # Columna de MONTO DEL DEPOSITO
        },
        "egresos": {
            "stop_total": Rect(
                352,
                80,
                400,
                748,
            ),  # Descripciones - área "OTROS"
            "foliation": Rect(430, 80, 492, 750),  # Columna de MONTO DEL RETIRO
            "commission_description": (
                84.2,
                93,
                352,
                743,
            ),
        },
    },
}
