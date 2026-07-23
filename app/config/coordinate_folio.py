"""
Coordenadas horizontales de insercion de folios por banco.

Este modulo define la posicion X (en puntos PDF) donde se insertan los numeros
de folio en el documento final. La coordenada varia segun el banco y el tipo
de foliado, ya que cada estado de cuenta tiene columnas en posiciones distintas.

Estructura del diccionario:
    {
        "nombre_banco": {
            "x_incomes" : int,  # Coordenada X para folios de ingresos (azul)
            "x_expenses": int,  # Coordenada X para folios de egresos (rojo)
        }
    }

Trazabilidad:
    Utilizado por:
        - insertFolio() en Foliator/foliator.py
            Selecciona la clave "x_incomes" o "x_expenses" segun tipo_foliado
            para determinar la posicion horizontal del texto del folio.

Notes:
    - Los valores son en puntos PDF (1 punto = 1/72 pulgadas).
    - Coordenadas obtenidas mediante ajuste visual con PDFs reales de cada banco.
    - Si el formato del estado de cuenta cambia, ajustar los valores aqui.
"""

folio_x_coordinate = {
    "santander": {"x_incomes": 340, "x_expenses": 340},
    "bbva":      {"x_incomes": 330, "x_expenses": 310},
    "bancoppel": {"x_incomes": 413, "x_expenses": 340},
    "banamex":   {"x_incomes": 324, "x_expenses": 250},
    "banorte":   {"x_incomes": 355, "x_expenses": 430},
}
