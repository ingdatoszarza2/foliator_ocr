# 📄 foliatorOCR

> Folia automáticamente miles de páginas de estados de cuenta bancarios usando OCR — sin tocar una sola coordenada a mano.

<div align="center">

![Python](https://img.shields.io/badge/Python-3.8+-blue.svg)
![PyMuPDF](https://img.shields.io/badge/PyMuPDF-1.23+-green.svg)
![Tesseract](https://img.shields.io/badge/Tesseract-OCR-orange.svg)
![pandas](https://img.shields.io/badge/pandas-2.0+-150458.svg)
![Status](https://img.shields.io/badge/Status-Production-success.svg)
![License](https://img.shields.io/badge/License-MIT-lightgrey.svg)

</div>

---

## El problema

Foliar (numerar) manualmente cientos de páginas de estados de cuenta bancarios — para auditoría, contabilidad o trámites legales — es lento, repetitivo y propenso a errores humanos. Cada banco además imprime sus columnas de depósitos y retiros en posiciones distintas, así que no existe una plantilla única.

## La solución

**foliatorOCR** detecta el banco desde el nombre del archivo, aplica OCR (Tesseract) sobre las regiones exactas donde ese banco imprime sus transacciones, y estampa el número de folio correspondiente directamente sobre el PDF — en segundos, sin intervención manual.

```python
from app.smart_orchestrator import orchestrate

orchestrate(
    path=r"ruta/a/17-BBVA.pdf",
    tipo_foliado="ingreso",  # o "egreso"
)
```

```
📄 Procesando: 17-BBVA.pdf
✅ Banco detectado automáticamente: bbva
🔍 Aplicando OCR con configuración: bbva | Tipo: ingreso
✅ Total detectado: 245 palabras foliadas
📝 Insertando 245 folios...
✅ PDF foliado generado: 17-BBVA_FOLIADO.pdf
```

---

## Características

| Característica            | Descripción                                                               |
| ------------------------- | ------------------------------------------------------------------------- |
| 🤖 Detección automática   | Identifica el banco a partir del nombre del archivo (sin configuración)   |
| 🏦 Multi-banco            | Banorte, Santander, BBVA, Banamex y Bancoppel                             |
| 🔍 OCR de doble zona      | Procesa la columna de transacciones y la zona de "Total" simultáneamente  |
| 🎯 Ingresos / Egresos     | Folia depósitos (azul) o retiros (rojo) según se necesite                 |
| 💳 Comisiones             | Clasifica automáticamente comisiones bancarias (sufijo `"C"` en el folio) |
| 📁 Procesamiento por lote | Recorre carpetas completas de forma recursiva y organiza la salida        |
| 🛡️ Errores tipados        | Jerarquía de excepciones propia; un PDF con error no detiene el lote      |
| 📝 CSV de depuración      | Exporta las coordenadas detectadas para validar visualmente el resultado  |
| 📋 Logging estructurado   | Registro de cada sesión en `logs/foliado_YYYYMMDD_HHMMSS.log`             |

---

## Arquitectura

```mermaid
flowchart TD
    U["Usuario"] -->|"path, tipo_foliado, ..."| ORCH["orchestrate()<br/>smart_orchestrator.py"]

    ORCH --> VAL["validate_path_exists()"]
    ORCH --> FP{"¿Archivo o carpeta?"}

    FP -->|archivo| PSF["process_single_file()"]
    FP -->|carpeta| PF["process_folder()<br/>(recursivo)"]

    PSF --> POP["processOnePDF()<br/>pdf_processor.py"]
    PF --> POP

    POP --> BD["detectBankFromFilename()"]
    POP --> CROP["cropPagesPDF()<br/>(si pages != 'all')"]
    POP --> EXT["extractCoordinates()<br/>OCR/extract_coordinates.py"]

    EXT --> OCR1["applyOcrToAPage()<br/>zona 'Total'"]
    EXT --> OCR2["applyOcrToAPage()<br/>zona transacciones"]
    OCR1 --> GY["getYCoordinates()<br/>umbral Y de parada"]
    OCR2 --> SID["searchIndexDeposit()<br/>palabra de inicio"]
    SID --> FFI["foliationFromIndex()<br/>genera folios + detecta comisiones"]
    GY --> FFI

    FFI --> CSV["(opcional) guardar CSV"]
    FFI --> INS["insertFolio()<br/>Foliator/foliator.py"]
    INS --> OUT["*_FOLIADO.pdf"]
```

### Módulos principales

| Módulo                            | Responsabilidad                                               |
| --------------------------------- | ------------------------------------------------------------- |
| `app/smart_orchestrator.py`       | Punto de entrada público (`orchestrate()`), coordina el flujo |
| `app/pdf_processor.py`            | Pipeline completo para **un** PDF                             |
| `app/utils/file_processor.py`     | Iteración de archivo único / carpeta y estadísticas           |
| `app/utils/bank_detection.py`     | Detección automática de banco por nombre de archivo           |
| `app/OCR/extract_coordinates.py`  | Orquesta el OCR página por página                             |
| `app/OCR/image_to_text_ocr.py`    | Wrapper de Tesseract (`pytesseract.image_to_data`)            |
| `app/OCR/search_index_deposit.py` | Ubica la palabra de inicio (ej. "DEPOSITO")                   |
| `app/OCR/get_y_coordinates.py`    | Ubica el umbral Y de la palabra de parada (ej. "Total")       |
| `app/OCR/foliation_from_index.py` | Genera los folios y clasifica comisiones                      |
| `app/OCR/utils/normalize_word.py` | Normaliza texto OCR (sin acentos, mayúsculas)                 |
| `app/Foliator/foliator.py`        | Inserta el número de folio en el PDF final                    |
| `app/config/*.py`                 | Coordenadas, palabras clave y ajustes por banco               |
| `app/UtilsApp/`                   | Utilidades de depuración: recorte y dibujo de rectángulos     |
| `app/exceptions.py`               | Jerarquía de excepciones del sistema                          |

---

## Stack técnico

| Capa                | Tecnología                                                                                                            |
| ------------------- | --------------------------------------------------------------------------------------------------------------------- |
| Lenguaje            | Python 3.8+                                                                                                           |
| Manipulación de PDF | [PyMuPDF (fitz)](https://pymupdf.readthedocs.io/), [pypdf](https://pypdf.readthedocs.io/)                             |
| Motor OCR           | [Tesseract OCR](https://github.com/tesseract-ocr/tesseract) vía [pytesseract](https://github.com/madmaze/pytesseract) |
| Imágenes            | [Pillow](https://pillow.readthedocs.io/)                                                                              |
| Datos               | [pandas](https://pandas.pydata.org/)                                                                                  |
| Configuración       | [python-dotenv](https://pypi.org/project/python-dotenv/)                                                              |

---

## Instalación

### 1. Requisitos previos

| Componente         | Versión | Descarga                                                                                                                            |
| ------------------ | ------- | ----------------------------------------------------------------------------------------------------------------------------------- |
| **Python**         | 3.8+    | [python.org/downloads](https://www.python.org/downloads/)                                                                           |
| **Tesseract OCR**  | 4.0+    | Windows: [UB-Mannheim/tesseract (instalador .exe)](https://github.com/UB-Mannheim/tesseract/wiki) · Linux/macOS: ver comandos abajo |
| **Idioma español** | —       | Incluido en el instalador de Windows; en Linux instalar `tesseract-ocr-spa` (ver abajo)                                             |

### 2. Instalar Tesseract OCR

<details>
<summary><b>🪟 Windows</b></summary>

```bash
# 1. Descargar el instalador desde:
#    https://github.com/UB-Mannheim/tesseract/wiki
# 2. Ejecutar el instalador. Durante la instalación, asegurate de marcar
#    el paquete de idioma "Spanish".
# 3. Agregar al PATH (por defecto: C:\Program Files\Tesseract-OCR)
tesseract --version
```

Si `tesseract` no se reconoce como comando, apunta la ruta manualmente al inicio de tu script:

```python
import pytesseract
pytesseract.pytesseract.tesseract_cmd = r"C:\Program Files\Tesseract-OCR\tesseract.exe"
```

</details>

<details>
<summary><b>🐧 Linux (Ubuntu/Debian)</b></summary>

```bash
sudo apt update
sudo apt install tesseract-ocr tesseract-ocr-spa
tesseract --version
```

</details>

<details>
<summary><b>🍎 macOS</b></summary>

```bash
brew install tesseract tesseract-lang
tesseract --version
```

</details>

### 3. Instalar el proyecto

```bash
# Clonar el repositorio
git clone <url-del-repositorio>
cd foliatorOCR

# Crear y activar entorno virtual
python -m venv venv
venv\Scripts\activate        # Windows
source venv/bin/activate     # Linux/macOS

# Instalar dependencias
pip install -r requirements.txt

# Verificar instalación
python -c "import pytesseract, fitz; print('Instalación exitosa')"
```

### 4. Configurar variables de entorno

```bash
copy example.env .env    # Windows
cp example.env .env      # Linux/macOS
```

Edita `.env` con las rutas reales de tus PDFs. Cada variable está documentada dentro del archivo. Ver también [MANUAL_USUARIO.md](MANUAL_USUARIO.md) para el detalle paso a paso.

---

## Uso rápido

### Procesar un archivo

```python
from app.smart_orchestrator import orchestrate

# El banco se detecta automáticamente del nombre: "17-BBVA.pdf" → bbva
resultado = orchestrate(
    path=r"ruta/a/17-BBVA.pdf",
    tipo_foliado="ingreso",   # "ingreso" o "egreso"
)
print(resultado)  # {'total_files': 1, 'successful': 1, 'failed': 0, 'skipped': 0}
```

### Procesar una carpeta completa

```python
resultado = orchestrate(
    path=r"ruta/a/carpeta/estados_cuenta",
    tipo_foliado="egreso",
    comissions=True,   # marca comisiones como "5C" en vez de solo "5"
    save_csv=True,     # genera CSV de coordenadas para depurar
)
```

Esto crea automáticamente una subcarpeta `{carpeta}_Foliado/` con todos los PDFs procesados, respetando la estructura de subcarpetas original.

### Ejecutar desde línea de comandos

```bash
python app.py
```

`app.py` lee `PATH_FILE` / `PATH_FILES` desde `.env` y llama a `orchestrate()`. Ver [MANUAL_USUARIO.md](MANUAL_USUARIO.md) para editar qué modo (archivo o carpeta) se ejecuta.

### Parámetros de `orchestrate()`

| Parámetro      | Tipo   | Default     | Descripción                                                                          |
| -------------- | ------ | ----------- | ------------------------------------------------------------------------------------ |
| `path`         | `str`  | _requerido_ | Ruta de un PDF o de una carpeta                                                      |
| `tipo_foliado` | `str`  | `"ingreso"` | `"ingreso"` (depósitos, azul) o `"egreso"` (retiros, rojo)                           |
| `bank_name`    | `str`  | `None`      | Fuerza el banco manualmente; si es `None` se detecta del nombre del archivo          |
| `pages`        | `str`  | `"all"`     | `"all"` o rango `"10-50"`                                                            |
| `folio_start`  | `int`  | `1`         | Número de folio inicial                                                              |
| `save_csv`     | `bool` | `False`     | Exporta un CSV con las coordenadas detectadas (útil para depuración)                 |
| `comissions`   | `bool` | `True`      | Solo aplica en egresos: `True` → comisiones con sufijo `"C"`; `False` → solo números |

---

## Bancos soportados

| Banco         | Código      | Inicia en (ingresos) | Inicia en (egresos) | Palabra de parada |
| ------------- | ----------- | -------------------- | ------------------- | ----------------- |
| **Banorte**   | `banorte`   | MONTO                | Monto               | OTROS             |
| **Santander** | `santander` | DEPOSITO             | RETIRO              | Total             |
| **BBVA**      | `bbva`      | ABONOS               | CARGOS              | Total             |
| **Banamex**   | `banamex`   | DEPOSITOS            | RETIROS             | SALDO             |
| **Bancoppel** | `bancoppel` | Depósitos            | Retiros             | Movimientos       |

El banco se detecta buscando estas cadenas (sin importar mayúsculas/minúsculas) dentro del **nombre del archivo**:

```
"17-BBVA 5514.pdf"           → bbva
"estado_santander_2024.pdf"  → santander
"41-BANCOPPEL.pdf"           → bancoppel
```

Si el nombre del archivo no contiene ninguno de estos identificadores, pásalo explícitamente con `bank_name="banorte"`.

---

## ⏱️ Rendimiento: ¿por qué "egreso" tarda un poco más que "ingreso"?

Es normal notar que foliar egresos (retiros/cargos) toma un poco más de tiempo que foliar ingresos (depósitos/abonos) sobre el mismo PDF. No es un bug, es el propio diseño del OCR.

Por cada página del PDF, el motor ([extract_coordinates.py](app/OCR/extract_coordinates.py)) le pide a Tesseract que "lea" ciertas zonas rectangulares de la imagen. Cuántas zonas lea depende del tipo de foliado:

| Tipo      | Zonas OCR por página                                                                  | Total |
| --------- | ------------------------------------------------------------------------------------- | ----- |
| `ingreso` | 🔲 zona "Total" (para saber dónde parar) + 🔲 zona de transacciones                   | **2** |
| `egreso`  | 🔲 zona "Total" + 🔲 zona de transacciones + 🔲 zona de **descripción de comisiones** | **3** |

Esa tercera zona extra en egresos existe porque los retiros/cargos pueden incluir comisiones bancarias, y el sistema necesita leer la descripción de cada movimiento para poder clasificar automáticamente cuáles son comisión (y marcarlas con el sufijo `"C"` en el folio, ver parámetro `comissions` más arriba). Los depósitos no tienen ese problema, así que ingresos se ahorra esa pasada.

En corto: **una pasada más de OCR por página × cientos de páginas = el tiempo extra que notas**. No hay nada mal configurado — es el costo de poder distinguir comisiones automáticamente en los egresos.

> 💡 Si no necesitas la clasificación de comisiones, `comissions=False` evita el sufijo `"C"` en el folio, pero la zona de OCR igual se lee (la detección en sí no se puede saltar sin perder la posibilidad de clasificar). El ahorro real de tiempo vendría de optimizar esa tercera pasada, no de desactivar el parámetro.

---

## Estructura del proyecto

```
foliatorOCR/
├── app.py                        # Punto de entrada CLI (lee variables de .env)
├── requirements.txt              # Dependencias del proyecto
├── .env.example                  # Plantilla de variables de entorno documentada
├── README.md                     # Este archivo
├── CHANGELOG.md                  # Historial de cambios
├── MANUAL_USUARIO.md             # Guía paso a paso para desarrolladores/usuarios
│
└── app/
    ├── smart_orchestrator.py     # ⭐ orchestrate() — punto de entrada programático
    ├── pdf_processor.py          # Pipeline completo para un solo PDF
    ├── exceptions.py             # Jerarquía de excepciones del sistema
    │
    ├── OCR/                      # 🔍 Motor OCR
    │   ├── extract_coordinates.py
    │   ├── image_to_text_ocr.py
    │   ├── search_index_deposit.py
    │   ├── get_y_coordinates.py
    │   ├── foliation_from_index.py
    │   └── utils/normalize_word.py
    │
    ├── Foliator/
    │   └── foliator.py           # Inserta el folio en el PDF final
    │
    ├── config/                   # ⚙️ Configuración por banco
    │   ├── bank_coordinates.py
    │   ├── bank_target_words.py
    │   ├── coordinate_folio.py
    │   ├── commission_patterns.py
    │   ├── words_to_exclude.py
    │   ├── orchestrator_config.py
    │   └── logging_setup.py
    │
    ├── utils/                     # Utilidades del orquestador
    │   ├── path_validation.py
    │   ├── bank_detection.py
    │   ├── orchestration_logger.py
    │   └── file_processor.py
    │
    └── UtilsApp/                  # 🔧 Utilidades de depuración visual
        ├── UtilsComponents/
        │   ├── crop_pages_pdf.py
        │   └── draw_rectangle.py
        ├── crop&draw.py
        └── rename_files.py
```

> ⚠️ El repositorio también contiene `app/smartOrchestrator.py`, `app/pdfProcessor.py` y `app/utils/fileProcessor.py` (camelCase). Son versiones **legacy sin uso** — `app.py` importa exclusivamente las versiones `snake_case` listadas arriba. Ver detalle en [CHANGELOG.md](CHANGELOG.md#known-issues).

---

## Manejo de errores

```
FoliadorBaseError
├── OCRError
│   ├── NoWordsDetectedError        # No se encontraron palabras clave
│   ├── OCRProcessingError          # Falla al ejecutar Tesseract
│   └── CoordinatesExtractionError
├── PDFError
│   ├── PDFNotFoundError
│   ├── PDFCorruptedError
│   ├── PDFPageRangeError
│   └── PDFProcessingError
├── BankConfigurationError
│   ├── UnsupportedBankError
│   └── MissingBankConfigError
└── FoliationError
    ├── FolioInsertionError
    └── CoordinatesMismatchError
```

Al procesar una **carpeta**, un error en un PDF individual se registra en el log y el lote continúa con el siguiente archivo — nunca detiene todo el procesamiento.

---

## Solución de problemas

| Síntoma                  | Causa probable                                                                                                     | Solución                                                                                             |
| ------------------------ | ------------------------------------------------------------------------------------------------------------------ | ---------------------------------------------------------------------------------------------------- |
| `TesseractNotFoundError` | Tesseract no está en el PATH                                                                                       | Instalar Tesseract (ver [Instalación](#instalación)) o fijar `pytesseract.pytesseract.tesseract_cmd` |
| No se detectan palabras  | El PDF es una imagen sin capa de texto reconocible, o las coordenadas no coinciden con el formato actual del banco | Habilitar `save_csv=True` para inspeccionar lo detectado; ajustar `app/config/bank_coordinates.py`   |
| `UnsupportedBankError`   | El nombre del archivo no contiene el banco                                                                         | Renombrar el archivo o pasar `bank_name="..."` explícitamente                                        |
| Folios mal posicionados  | Coordenada X desalineada para ese banco                                                                            | Ajustar `app/config/coordinate_folio.py`                                                             |

Ver la guía completa de diagnóstico en [MANUAL_USUARIO.md](MANUAL_USUARIO.md#solución-de-problemas).

---

## Documentación adicional

- 📘 [MANUAL_USUARIO.md](MANUAL_USUARIO.md) — guía detallada paso a paso (instalación, dónde colocar archivos, cómo ejecutar, cómo interpretar resultados)
- 🧭 [PROJECT_GUIDE.md](PROJECT_GUIDE.md) — arquitectura y guía de onboarding para nuevos desarrolladores
- 🧾 [CHANGELOG.md](CHANGELOG.md) — historial de cambios y known issues

---

## Roadmap

- [ ] Eliminar módulos legacy duplicados (`smartOrchestrator.py`, `pdfProcessor.py`, `fileProcessor.py`)
- [ ] Agregar tests automatizados por banco
- [ ] Panel de progreso para lotes grandes

---

<div align="center">

**⭐ Si este proyecto te fue útil, considera darle una estrella ⭐**

</div>
