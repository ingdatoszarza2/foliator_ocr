"""Utilidad de depuracion: recorta paginas y dibuja el rectangulo OCR sobre ellas.

Combina crop_pages_pdf.cropPagesPDF() y draw_rectangle.drawRectangleAllPages()
para validar visualmente, en pocos pasos, si una region de coordenadas
propuesta para un banco cubre la columna correcta del estado de cuenta.

Nota: al momento de escribir esto, drawRectangleAllPages no esta definida en
draw_rectangle.py (solo existe drawRectangle, de una sola pagina), por lo que
este script falla al importarse hasta corregir esa dependencia.
"""

import sys
import os
from dotenv import load_dotenv

load_dotenv()

BASE_DIR = os.path.dirname(os.path.dirname(os.path.abspath(__file__)))
sys.path.append(BASE_DIR)

from app.UtilsApp.UtilsComponents.crop_pages_pdf import cropPagesPDF
from app.UtilsApp.UtilsComponents.draw_rectangle import drawRectangleAllPages


def cropAndDrawPDF(
    sourceFile: str,
    pages: str,
    x,
    y,
    x2,
    y2,
    outputCroppedPath=None,
):
    """
    Recorta paginas de un PDF y dibuja un rectangulo de referencia en todas ellas.

    Utilidad de depuracion para verificar visualmente que las coordenadas OCR
    definidas en bank_coordinates.py cubren la region correcta del documento.
    El flujo es: recortar paginas solicitadas -> dibujar rectangulo en cada pagina.

    Args:
        sourceFile (str)      : Ruta absoluta del PDF de origen.
        pages (str)           : Paginas a extraer ("all" o rango "inicio-fin").
        x  (float)            : Coordenada x0 (borde izquierdo del rectangulo).
        y  (float)            : Coordenada y0 (borde superior del rectangulo).
        x2 (float)            : Coordenada x1 (borde derecho del rectangulo).
        y2 (float)            : Coordenada y1 (borde inferior del rectangulo).
        outputCroppedPath (str, optional): Ruta de salida para el PDF recortado.
                                           Si es None, usa la carpeta zzz del proyecto.

    Notes:
        - La funcion imprime la ruta del PDF resultante al terminar.
        - El rectangulo se dibuja en rojo por defecto (comportamiento de
          drawRectangleAllPages).
        - Los valores de coordenadas de referencia por banco se encuentran
          en los comentarios al pie de este archivo.
    """
    # 1ro recortamos el pdf
    pdfToDraw = cropPagesPDF(sourceFile, pages)
    # 2do dibujamos los rectángulos en las páginas recortadas
    outputPathProcessedPDF = drawRectangleAllPages(
        pdfToDraw,
        x1=x,
        y1=y,
        x2=x2,
        y2=y2,
    )
    print(f"✅ Proceso completado. PDF final guardado en: {outputPathProcessedPDF}")


# BBVA x, y, x2, y2 = 410, 130, 470, 740 & 8.5, 130, 125, 740
# Santander x, y, x2, y2 = 362, 130, 431, 748
if __name__ == "__main__":
    x, y, x2, y2 = 8.5, 130, 125, 740

    # Ejemplo de uso:
    cropAndDrawPDF(
        sourceFile=os.getenv("PDF_CUT_DRAW"),
        pages=2,
        x=x,
        y=y,
        x2=x2,
        y2=y2,
    )

    print("⚠️ Este es un módulo de utilidad. Descomenta el ejemplo y ajusta la ruta.")

# Santander:
# coordenada total: 122, 130, 155, 748
# 405.5, 147.0, 429.0, 153.0 coordenada texto
# 442, 147.0, 429.0, 153.0 coordenada OCR
