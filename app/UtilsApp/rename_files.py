"""
Script para renombrar archivos PDF agregando mes y año del nombre de la carpeta
===============================================================================
Transforma: 17-BBVA 5514.pdf → 17-BBVA_5514_AGOSTO_2024.pdf

Utilidad independiente del pipeline de foliado (no es importada por
app.py ni por smart_orchestrator.py). Se ejecuta manualmente como script.

Nota: el bloque `if __name__ == "__main__":` referencia la variable `stats`
fuera de cualquier asignacion (las lineas que llaman a
rename_files_in_folder() estan comentadas). Descomentar esas lineas antes
de ejecutar el script, o el `input()` final lanzara NameError.
"""

import os
import re
from pathlib import Path


def extract_month_year(folder_name):
    """
    Extrae mes y año del nombre de la carpeta.

    Ejemplos:
        "EDOS DE CUENTA OCS AGOSTO 2024" → ("AGOSTO", "2024")
        "Estados de cuenta OCS Enero 2025" → ("ENERO", "2025")
    """
    # Normalizar a mayúsculas para búsqueda
    folder_upper = folder_name.upper()

    # Meses en español
    months = [
        "ENERO",
        "FEBRERO",
        "MARZO",
        "ABRIL",
        "MAYO",
        "JUNIO",
        "JULIO",
        "AGOSTO",
        "SEPTIEMBRE",
        "OCTUBRE",
        "NOVIEMBRE",
        "DICIEMBRE",
    ]

    # Buscar mes
    month = None
    for m in months:
        if m in folder_upper:
            month = m
            break

    # Buscar año (4 dígitos)
    year_match = re.search(r"\b(20\d{2})\b", folder_name)
    year = year_match.group(1) if year_match else None

    return month, year


def generate_new_filename(original_name, month, year):
    """
    Genera el nuevo nombre del archivo.

    Args:
        original_name: "17-BBVA 5514.pdf"
        month: "AGOSTO"
        year: "2024"

    Returns:
        "17-BBVA_5514_AGOSTO_2024.pdf"
    """
    # Separar nombre y extensión
    name_without_ext, ext = os.path.splitext(original_name)

    # Reemplazar espacios por guiones bajos
    name_normalized = name_without_ext.replace(" ", "_")

    # Agregar mes y año
    new_name = f"{name_normalized}_{month}_{year}{ext}"

    return new_name


def rename_files_in_folder(base_path, dry_run=True):
    """
    Renombra todos los PDFs en las subcarpetas.

    Args:
        base_path: Ruta base de EdosCuentaPendientes
        dry_run: Si True, solo muestra los cambios sin aplicarlos
    """
    base_path = Path(base_path)

    if not base_path.exists():
        print(f"❌ Error: La ruta {base_path} no existe")
        return

    # Estadísticas
    stats = {
        "total_folders": 0,
        "total_files": 0,
        "renamed": 0,
        "skipped": 0,
        "errors": 0,
    }

    changes = []

    # Iterar por todas las subcarpetas
    for folder in sorted(base_path.iterdir()):
        if not folder.is_dir():
            continue

        stats["total_folders"] += 1
        folder_name = folder.name

        # Extraer mes y año
        month, year = extract_month_year(folder_name)

        if not month or not year:
            print(f"\n⚠️ Carpeta: {folder_name}")
            print(f"   No se pudo extraer mes/año - SALTANDO")
            continue

        print(f"\n📁 Carpeta: {folder_name}")
        print(f"   Mes: {month}, Año: {year}")

        # Buscar todos los PDFs en la carpeta
        pdf_files = list(folder.glob("*.pdf"))

        if not pdf_files:
            print(f"   ℹ️  No hay archivos PDF en esta carpeta")
            continue

        for pdf_file in pdf_files:
            stats["total_files"] += 1
            original_name = pdf_file.name

            # Verificar si ya tiene el formato correcto
            if f"_{month}_{year}" in original_name:
                print(f"   ⏭️  {original_name} → Ya tiene formato correcto")
                stats["skipped"] += 1
                continue

            # Generar nuevo nombre
            new_name = generate_new_filename(original_name, month, year)
            new_path = pdf_file.parent / new_name

            # Verificar si el archivo destino ya existe
            if new_path.exists():
                print(f"   ⚠️  {original_name} → {new_name}")
                print(f"       ERROR: El archivo destino ya existe")
                stats["errors"] += 1
                continue

            # Mostrar cambio
            print(f"   ✅ {original_name}")
            print(f"      → {new_name}")

            changes.append(
                {"original": pdf_file, "new_path": new_path, "folder": folder_name}
            )

            # Aplicar cambio si no es dry_run
            if not dry_run:
                try:
                    pdf_file.rename(new_path)
                    stats["renamed"] += 1
                except Exception as e:
                    print(f"       ERROR al renombrar: {e}")
                    stats["errors"] += 1
            else:
                stats["renamed"] += 1

    # Resumen
    print("\n" + "=" * 70)
    print("📊 RESUMEN")
    print("=" * 70)
    print(f"Carpetas procesadas: {stats['total_folders']}")
    print(f"Archivos encontrados: {stats['total_files']}")
    print(f"✅ Para renombrar: {stats['renamed']}")
    print(f"⏭️  Ya con formato correcto: {stats['skipped']}")
    print(f"❌ Errores: {stats['errors']}")
    print("=" * 70)

    if dry_run and stats["renamed"] > 0:
        print("\n⚠️  MODO PREVIEW - No se aplicaron cambios")
        print("Para aplicar los cambios, ejecuta:")
        print("    rename_files_in_folder(base_path, dry_run=False)")

    return changes, stats


if __name__ == "__main__":
    # Ruta base - AJUSTAR SEGÚN TU SISTEMA
    from pathlib import Path

    # Opción 1: Usar ruta relativa al proyecto
    # base_path = Path(__file__).parent.parent / "EdosCuentaPendientes"

    # Opción 2: Usar ruta absoluta personalizada
    base_path = r"ruta/a/tu/carpeta/EdosCuentaPendientes"

    print("⚠️ ADVERTENCIA: Configura la ruta base antes de ejecutar")
    print("Edita la variable 'base_path' en este archivo.\n")

    # Descomentar para ejecutar:
    # print("=" * 70)
    # print("RENOMBRADOR DE ARCHIVOS PDF")
    # print("=" * 70)
    # print(f"Ruta base: {base_path}")
    # print("\nMODO PREVIEW - Mostrando cambios sin aplicarlos...\n")
    #
    # # Ejecutar en modo preview
    # changes, stats = rename_files_in_folder(base_path, dry_run=True)

    # Preguntar si aplicar cambios
    if stats["renamed"] > 0:
        print("\n" + "=" * 70)
        response = input("¿Aplicar los cambios? (si/no): ").strip().lower()

        if response in ["si", "sí", "s", "yes", "y"]:
            print("\n✅ Aplicando cambios...\n")
            rename_files_in_folder(base_path, dry_run=False)
            print("\n✅ ¡Cambios aplicados exitosamente!")
        else:
            print("\n❌ Operación cancelada - No se aplicaron cambios")
