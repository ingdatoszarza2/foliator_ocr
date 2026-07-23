# Changelog

Todos los cambios relevantes de este proyecto se documentan en este archivo.

El formato sigue las convenciones de [Keep a Changelog](https://keepachangelog.com/es-ES/1.0.0/).

## [Unreleased]

### Added

- `CHANGELOG.md` (este archivo) para llevar el historial de cambios del proyecto.
- `MANUAL_USUARIO.md` con guia paso a paso para instalar, configurar y ejecutar el foliado (para desarrolladores y usuarios no tecnicos).
- `example.env` documentando cada variable de entorno usada por `app.py` y por los scripts de depuracion (`PATH_FILE`, `PATH_FILES`, `PATH_OCR`, `PDF_CUT`, `PDF_TO_DRAW`, `PDF_CUT_DRAW`).
- `PROJECT_GUIDE.md` con guia de arquitectura y flujo de trabajo para nuevos desarrolladores.
- `versionar_codigo.md` agregado a `.gitignore` (instrucciones internas, no debe publicarse).
- Docstrings de modulo (estilo Google) en los archivos de `app/OCR/` que no los tenian: `extract_coordinates.py`, `get_y_coordinates.py`, `image_to_text_ocr.py`, `search_index_deposit.py`.
- Docstrings en las funciones auxiliares de `app/OCR/foliation_from_index.py` que no los tenian: `normalize_text()`, `get_description_for_amount()`; docstring de `is_commission()` ampliado para reflejar que evalua keywords antes de regex.
- Docstrings de modulo en `app/UtilsApp/UtilsComponents/crop_pages_pdf.py`, `app/UtilsApp/UtilsComponents/draw_rectangle.py` y `app/UtilsApp/crop&draw.py`.
- Docstrings de paquete en `app/__init__.py` y `__init__.py` (raiz), antes vacios.
- README.md renovado: instalación con enlaces de descarga (Python, Tesseract OCR por sistema operativo), guía de uso, arquitectura y solución de problemas, alineado con el código real del repositorio.

### Changed

- N/A (esta es la primera pasada de documentación formal del proyecto).

### Known Issues

- **Módulos duplicados sin uso (legacy):** `app/smartOrchestrator.py`, `app/pdfProcessor.py` y `app/utils/fileProcessor.py` son versiones antiguas (camelCase) de `app/smart_orchestrator.py`, `app/pdf_processor.py` y `app/utils/file_processor.py` respectivamente. **No son importados por `app.py`** y no incluyen funcionalidad reciente (`comissions`, `invert_folio`). Se documentaron con una advertencia visible en cada archivo; se recomienda eliminarlos en una limpieza futura para evitar confusión.
- **Import roto en utilidad de depuración:** `app/UtilsApp/crop&draw.py` importa `drawRectangleAllPages` desde `app/UtilsApp/UtilsComponents/draw_rectangle.py`, pero esa función no existe en ese módulo (solo existe `drawRectangle`, para una sola página). El script falla al ejecutarse hasta corregir el nombre de la función o implementarla.
- **Bug latente en `app/UtilsApp/rename_files.py`:** el bloque `if __name__ == "__main__":` referencia la variable `stats` fuera de cualquier asignación (las líneas que la definen están comentadas). Ejecutar el script tal cual lanza `NameError`.
- **Duplicidad de archivos de configuración:** `app/config/orchestrator_config.py` es usado por la versión vigente del pipeline; `app/config/orchestratorConfig.py` (referenciado solo por los módulos legacy) no existe físicamente en el repositorio, por lo que los módulos legacy fallarían al ejecutarse.
- **PROBLEMA BANORTE documentado en código:** en `extractCoordinates()`, si la palabra de inicio detectada es "MONTO" (encabezado de columna), el foliado puede generar 1-2 folios de más antes de la primera transacción real. Ver nota en `app/OCR/extract_coordinates.py`.

## [5.0.0] - 2026 (estado actual del proyecto)

Snapshot funcional del sistema tal como existe hoy en el repositorio (no hay historial de commits previo por tratarse de la primera versión formalizada).

### Added

- Orquestador inteligente (`app/smart_orchestrator.py`) con detección automática de banco a partir del nombre del archivo.
- Soporte para 5 bancos: Banorte, Santander, BBVA, Banamex y Bancoppel.
- Doble modalidad de foliado: **ingresos** (depósitos/abonos, folio en azul) y **egresos** (retiros/cargos, folio en rojo).
- Clasificación automática de comisiones en egresos (`comissions=True`): folios de comisión se marcan con sufijo `"C"` y no consumen numeración secuencial.
- Inversión opcional de numeración de folios por banco (`invert_folio`, usado en Bancoppel).
- Exportación opcional a CSV de las coordenadas detectadas, útil para depuración (`save_csv=True`).
- Recorte de rango de páginas antes de foliar (`pages="10-50"`).
- Sistema de excepciones personalizado (`app/exceptions.py`) con jerarquía `FoliadorBaseError` para distinguir errores de OCR, PDF, configuración de banco y foliación.
- Utilidades de depuración visual: recorte de páginas (`crop_pages_pdf.py`) y dibujo de rectángulos de referencia (`draw_rectangle.py`) para validar coordenadas OCR.
- Logging estructurado a archivo (`logs/foliado_YYYYMMDD_HHMMSS.log`) y consola.

---

**Nota sobre versionado:** este proyecto no seguía Semantic Versioning de forma estricta antes de este changelog. A partir de aquí, usa `MAJOR.MINOR.PATCH`:
- **MAJOR**: cambios que rompen compatibilidad en la firma de `orchestrate()` o en la estructura de salida.
- **MINOR**: nuevos bancos, nuevas opciones de `orchestrate()`, nuevas utilidades.
- **PATCH**: correcciones de coordenadas por banco, ajustes de palabras clave, correcciones de bugs.
