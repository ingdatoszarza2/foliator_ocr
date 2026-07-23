"""Recorte de paginas de un PDF a un subconjunto (una pagina o un rango).

Este modulo expone cropPagesPDF(), usada en dos contextos:
    - app/pdf_processor.py: recorta el PDF de entrada cuando el usuario
      pasa un rango de paginas distinto de "all" en orchestrate().
    - app/UtilsApp/crop&draw.py: recorta paginas para depuracion visual
      de coordenadas OCR.

El PDF recortado se guarda como un archivo nuevo (no modifica el original).
"""

from pypdf import PdfReader, PdfWriter
import os
import sys
from pathlib import Path
from dotenv import load_dotenv

load_dotenv()

# Agregar la raíz del proyecto al path para poder importar módulos
project_root = Path(__file__).parent.parent.parent.parent
sys.path.insert(0, str(project_root))

from app.exceptions import (
    PDFPageRangeError,
    PDFNotFoundError,
    PDFProcessingError,
)


# 1 sola pagina o un rango de paginas
def cropPagesPDF(sourceInputFile, pages, output_directory=None, output_filename=None):
    r"""
    Recorta el PDF extrayendo página(s) específica(s).

    Args:
        sourceInputFile: Ruta del archivo PDF de origen
        pages: Página(s) a extraer. Formatos aceptados:
            - int: Una sola página (ej: 5 → extrae solo la página 5)
            - str sin guión: Una sola página (ej: "5" → extrae solo la página 5)
            - str con guión: Rango de páginas (ej: "3-10" → extrae páginas 3 a 10 inclusive)
        output_directory: Carpeta de salida (default: carpeta zzz del proyecto)
        output_filename: Nombre del archivo de salida (default: croopedPDF_pagX.pdf)

    Ejemplos:
        cropPagesPDF("archivo.pdf", 5)  # Solo página 5
        cropPagesPDF("archivo.pdf", "5")  # Solo página 5
        cropPagesPDF("archivo.pdf", "3-10")  # Páginas 3 a 10
        cropPagesPDF("archivo.pdf", 5, r"C:\output", "resultado.pdf")  # Personalizado
    """
    # Validar que el archivo exista
    if not os.path.exists(sourceInputFile):
        raise PDFNotFoundError(
            "Archivo PDF de origen no encontrado", details={"pdf_path": sourceInputFile}
        )

    # Argumento variable: Determina páginas a extraer
    if isinstance(pages, int):
        # UNA SOLA PÁGINA: int → extrae únicamente esa página
        pagesToExtract = [pages - 1]  # -1 porque PyPDF usa índice 0
        default_name = f"croopedPDF_pag{pages}.pdf"
    elif isinstance(pages, str):
        if "-" in pages:
            # RANGO DE PÁGINAS: "3-160" → extrae de la página 3 a la 160 (inclusive)
            start, end = map(int, pages.split("-"))
            pagesToExtract = list(range(start - 1, end))  # end se incluye en el rango
            default_name = f"croopedPDF_pag{start}-{end}.pdf"
        else:
            # STRING DE UNA SOLA PÁGINA: "132" → extrae únicamente esa página
            page_num = int(pages)
            pagesToExtract = [page_num - 1]
            default_name = f"croopedPDF_pag{page_num}.pdf"
    else:
        raise PDFPageRangeError(
            "Formato de páginas inválido",
            details={
                "page_range": str(pages),
                "reason": "El parámetro debe ser un número (int/str) o un rango 'inicio-fin'",
            },
        )

    # Abrir PDF con manejo de errores
    try:
        reader = PdfReader(sourceInputFile)
    except Exception as e:
        raise PDFProcessingError(
            "Error al leer el archivo PDF",
            details={
                "pdf_path": sourceInputFile,
                "operation": "read",
                "reason": str(e),
            },
        )

    writer = PdfWriter()

    # Validar que las páginas existan dentro del PDF
    total_pages = len(reader.pages)

    # Validar rango de páginas
    invalid_pages = [i for i in pagesToExtract if i >= total_pages or i < 0]
    if invalid_pages:
        raise PDFPageRangeError(
            "Rango de páginas fuera de los límites del PDF",
            details={
                "page_range": str(pages),
                "total_pages": total_pages,
                "invalid_pages": [i + 1 for i in invalid_pages],
                "reason": f"El PDF solo tiene {total_pages} páginas",
            },
        )

    pagesToExtract = [i for i in pagesToExtract if i < total_pages]
    if not pagesToExtract:
        raise PDFPageRangeError(
            "Ninguna página válida en el rango especificado",
            details={"page_range": str(pages), "total_pages": total_pages},
        )

    # Extraer páginas solicitadas
    for i in pagesToExtract:
        writer.add_page(reader.pages[i])

    # Determinar carpeta de salida
    if output_directory is None:
        # Usar carpeta zzz por defecto
        destino = os.path.join(project_root, "zzz")
    else:
        destino = output_directory

    # Determinar nombre del archivo de salida
    if output_filename is None:
        output_pdf = default_name
    else:
        # Asegurar que tenga extensión .pdf
        if not output_filename.lower().endswith(".pdf"):
            output_pdf = f"{output_filename}.pdf"
        else:
            output_pdf = output_filename

    os.makedirs(destino, exist_ok=True)  # crea la carpeta si no existe
    output_path = os.path.join(destino, output_pdf)

    # Guardar con manejo de errores
    try:
        with open(output_path, "wb") as f:
            writer.write(f)
    except Exception as e:
        raise PDFProcessingError(
            "Error al guardar el PDF recortado",
            details={
                "pdf_path": sourceInputFile,
                "output_path": output_path,
                "operation": "write",
                "reason": str(e),
            },
        )

    print(f"✅ Nuevo PDF creado: {output_path}")

    # Mensaje claro sobre lo que se extrajo
    if len(pagesToExtract) == 1:
        print(
            f"📄 Página extraída: {pagesToExtract[0] + 1} de {total_pages} páginas totales"
        )
    else:
        print(
            f"📄 Páginas extraídas: {len(pagesToExtract)} páginas (de la {pagesToExtract[0] + 1} a la {pagesToExtract[-1] + 1}) de {total_pages} totales"
        )

    return output_path


# Ejemplo de uso: Extraer UNA sola página (132) del PDF
if __name__ == "__main__":
    sourceInputFile = os.getenv("PDF_CUT")
    cropPagesPDF(
        sourceInputFile=sourceInputFile,
        pages="3",  # Extrae páginas 3 a 6
        output_directory=project_root / "pdf_cropped",
        output_filename="COMISIONES_OCR_DEBUG_Santander_3.pdf",
    )

    # Otros ejemplos:
    # cropPagesPDF(sourceInputFile, "1-50")  # Extrae páginas 1 a 50
    # cropPagesPDF(sourceInputFile, 1)  # Extrae solo la página 1
    # cropPagesPDF(sourceInputFile, "25")  # Extrae solo la página 25
