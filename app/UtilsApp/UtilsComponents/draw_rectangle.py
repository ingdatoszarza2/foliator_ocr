"""Utilidad de depuracion visual: dibuja rectangulos de referencia en un PDF.

Permite verificar visualmente si una region de coordenadas (Rect) definida en
app/config/bank_coordinates.py cubre la zona correcta de un estado de cuenta,
dibujando un rectangulo de color sobre una copia del PDF.

Nota: app/UtilsApp/crop&draw.py importa `drawRectangleAllPages` de este
modulo, pero esa funcion no esta definida aqui (solo existe `drawRectangle`,
para una sola pagina). Ese import fallara hasta que se agregue la funcion
o se actualice el import.
"""

import fitz  # PyMuPDF
import os
from pathlib import Path
from dotenv import load_dotenv

load_dotenv()


def drawRectangle(
    pdf_path,
    page_number,
    x1,
    y1,
    x2,
    y2,
    output_path=None,
    output_filename=None,
    color=(1, 0, 0),
):
    """
    Abre un PDF, dibuja un rectángulo en base a coordenadas y guarda el resultado.

    Args:
        pdf_path: Ruta del PDF original
        page_number: Número de página (1-based)
        x1, y1, x2, y2: Coordenadas del rectángulo
        output_path: Ruta completa de salida (opcional). Tiene prioridad sobre output_filename
        output_filename: Nombre del archivo de salida (opcional). Se guarda en carpeta '{carpeta_padre}-foliada'
        color: Color del rectángulo en formato RGB normalizado (0-1). Default: (1, 0, 0) = rojo
               Ejemplos: (1, 0, 0) = rojo, (0, 1, 0) = verde, (0, 0, 1) = azul, (0, 0, 0) = negro

    Ejemplos:
        drawRectangle(pdf, 1, 10, 20, 30, 40)  # archivo_marked.pdf en carpeta-foliada (rojo)
        drawRectangle(pdf, 1, 10, 20, 30, 40, color=(0, 1, 0))  # rectángulo verde
        drawRectangle(pdf, 1, 10, 20, 30, 40, output_filename="resultado.pdf", color=(0, 0, 1))  # azul
    """

    # Abrir PDF
    doc = fitz.open(pdf_path)
    page = doc[page_number - 1]

    # Obtener altura de página
    page_height = page.rect.height

    # Convertir coordenadas Camelot → PyMuPDF (invertir eje Y)
    # fitz_y1 = page_height - y2
    # fitz_y2 = page_height - y1

    # Dibujar rectángulo
    # rect = fitz.Rect(x1, fitz_y1, x2, fitz_y2)
    rect = fitz.Rect(x1, y1, x2, y2)

    page.draw_rect(rect, color=color, width=2)

    # Determinar ruta de salida
    if output_path is None:
        # Obtener información del archivo original
        pdf_path_obj = Path(pdf_path)
        parent_dir = pdf_path_obj.parent  # Directorio que contiene el PDF
        parent_folder_name = parent_dir.name  # Nombre de la carpeta contenedora
        grandparent_dir = parent_dir.parent  # Directorio que contiene la carpeta padre

        # Crear nombre de la nueva carpeta: {carpeta_padre}-foliada
        new_folder_name = f"{parent_folder_name}-MARKED"
        new_folder_path = grandparent_dir / new_folder_name

        # Crear la carpeta si no existe
        os.makedirs(new_folder_path, exist_ok=True)

        # Determinar nombre del archivo de salida
        if output_filename is None:
            # Usar nombre por defecto: {nombre_original}_marked.pdf
            final_filename = pdf_path_obj.stem + "_marked" + pdf_path_obj.suffix
        else:
            # Usar nombre personalizado (agregar .pdf si no lo tiene)
            if not output_filename.lower().endswith(".pdf"):
                final_filename = f"{output_filename}.pdf"
            else:
                final_filename = output_filename

        output_path = str(new_folder_path / final_filename)

    # Guardar resultado
    doc.save(output_path)
    doc.close()

    print(f"✅ Rectángulo dibujado y guardado en: {output_path}")
    return output_path


# Ejemplo: Si el archivo está en C:\...\zzz\bbva\1-bbva.pdf
# Se creará la carpeta C:\...\zzz\bbva-foliada\
# Por defecto: C:\...\zzz\bbva-foliada\1-bbva_marked.pdf
# Con nombre personalizado: C:\...\zzz\bbva-foliada\mi_documento.pdf
if __name__ == "__main__":
    from pathlib import Path

    # Usar ruta relativa al proyecto
    project_root = Path(__file__).parent.parent.parent
    sourceFileToDraw = Path(
        os.getenv("PDF_TO_DRAW")
    )  # Ajusta la variable de entorno o pon la ruta directamente

    # Verificar que el archivo exista antes de procesar
    if not sourceFileToDraw.exists():
        print(f"⚠️ Archivo no encontrado: {sourceFileToDraw}")
        print("Ajusta la ruta en el código o crea el archivo de prueba.")
    else:
        page = 1

        # Coordenada para folio en banorte = x = 355
        # Con nombre personalizado y color verde:
        drawRectangle(
            str(sourceFileToDraw),
            1,  # Stop word "Total" Santander
            430,
            62,
            501,
            760,
            output_filename="MONTO_COORDENADAS_SANTANDER_2B.pdf",
            color=(0, 1, 1),  # Cyan
        )

    # Otros ejemplos de colores:
    # color=(1, 0, 0)  # Rojo (default)
    # color=(0, 1, 0)  # Verde
    # color=(0, 0, 1)  # Azul
    # color=(0, 0, 0)  # Negro
    # color=(1, 1, 0)  # Amarillo - Stop total
    # color=(1, 0, 1)  # Magenta
    # color=(0, 1, 1)  # Cyan

    # Sin nombre personalizado (usa nombre por defecto):
    # drawRectangle(sourceFileToDraw, 1, 340, 130, 405, 740)
