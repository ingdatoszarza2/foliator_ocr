# Project Guide — foliatorOCR

Guía de arquitectura y flujo de trabajo para **nuevos desarrolladores** que se integren al proyecto. Si buscas cómo instalar y usar el programa como usuario final, ve a [MANUAL_USUARIO.md](MANUAL_USUARIO.md). Si buscas la referencia rápida de la API pública, ve a [README.md](README.md).

---

## 1. Qué problema resuelve el código

Un estado de cuenta bancario en PDF tiene columnas de depósitos/retiros en posiciones fijas (coordenadas X/Y), pero **distintas por banco**. El sistema:

1. Detecta el banco por el nombre del archivo.
2. Recorta/renderiza la región exacta de esa columna a imagen.
3. Corre Tesseract OCR sobre esa imagen.
4. Interpreta el texto detectado como una lista ordenada de transacciones.
5. Asigna un folio secuencial a cada una y lo estampa en el PDF.

Todo el diseño gira alrededor de una idea: **las coordenadas y palabras clave están centralizadas en `app/config/`, la lógica de negocio no las conoce**. Agregar un banco nuevo no debería requerir tocar el motor OCR.

---

## 2. Flujo de datos (quién llama a quién)

```
app.py
  └── app/smart_orchestrator.py :: orchestrate()
        ├── app/utils/path_validation.py :: validate_path_exists()
        ├── app/utils/orchestration_logger.py :: log_orchestration_start() / log_orchestration_summary()
        └── app/utils/file_processor.py :: process_single_file() / process_folder()
              └── app/pdf_processor.py :: processOnePDF()
                    ├── app/utils/bank_detection.py :: detectBankFromFilename()
                    ├── app/UtilsApp/UtilsComponents/crop_pages_pdf.py :: cropPagesPDF()
                    ├── app/config/orchestrator_config.py :: BankDefaults.get_default()
                    ├── app/OCR/extract_coordinates.py :: extractCoordinates()
                    │     ├── app/OCR/image_to_text_ocr.py :: applyOcrToAPage()   (x2 por pagina)
                    │     ├── app/OCR/get_y_coordinates.py :: getYCoordinates()
                    │     ├── app/OCR/search_index_deposit.py :: searchIndexDeposit()
                    │     └── app/OCR/foliation_from_index.py :: foliationFromIndex()
                    │           ├── es_monto() / normalize_text() / is_commission()
                    │           └── get_description_for_amount()
                    └── app/Foliator/foliator.py :: insertFolio()
```

Cada capa tiene una sola responsabilidad:

| Capa                     | Responsabilidad                                             | No debe hacer                          |
| -------------------------- | ---------------------------------------------------------------- | ------------------------------------------ |
| `smart_orchestrator.py`    | Validar entrada, decidir archivo vs. carpeta, loggear            | Lógica de OCR o de PDF                    |
| `file_processor.py`        | Iterar archivos, acumular estadísticas                           | Saber cómo se folia un PDF                |
| `pdf_processor.py`         | Pipeline de UN PDF: detectar banco → OCR → CSV → insertar folio  | Iterar sobre carpetas                     |
| `extract_coordinates.py`   | Recorrer páginas, decidir cuándo empezar/detener el foliado      | Ejecutar Tesseract directamente           |
| `image_to_text_ocr.py`     | Única capa que llama a `pytesseract`                              | Interpretar el significado del texto      |
| `foliation_from_index.py`  | Convertir palabras OCR en filas de folio + detectar comisiones   | Saber en qué página está ni abrir el PDF  |
| `foliator.py`              | Escribir el número de folio sobre el PDF                          | Decidir qué folio le corresponde a cada fila |

---

## 3. Config-driven design: cómo agregar un banco nuevo

Todo banco nuevo requiere tocar **solo** estos archivos (nunca la lógica del motor OCR):

1. **`app/config/bank_coordinates.py`** — agrega las regiones (`fitz.Rect`) de `stop_total` y `foliation` para `ingresos` y `egresos`. Estas coordenadas se obtienen por prueba y error visual (ver `app/UtilsApp/` más abajo).
2. **`app/config/bank_target_words.py`** — agrega las palabras de inicio/parada (`startWordDeposits`, `stopWordDeposits`, `stopWordDescriptions`, etc.).
3. **`app/config/coordinate_folio.py`** — agrega la coordenada X donde se imprimirá el número de folio (`x_incomes` / `x_expenses`).
4. **`app/utils/bank_detection.py`** — agrega el nombre del banco a `supported_banks` para que se detecte automáticamente por nombre de archivo.
5. *(Opcional)* **`app/config/orchestrator_config.py`** — si el banco necesita un zoom o umbral de confianza de OCR distinto al default, agrégalo en `OCRConfig.BANK_SPECIFIC_CONFIG` y en `BankDefaults.DEFAULTS` (ej. `skip_first_page`, `invert_folio`).
6. *(Opcional, solo egresos)* **`app/config/commission_patterns.py`** — si el banco tiene comisiones recurrentes que quieres marcar con sufijo `"C"`, agrega sus keywords/regex.

**No necesitas tocar** `extract_coordinates.py`, `foliation_from_index.py`, `image_to_text_ocr.py` ni `foliator.py` para soportar un banco nuevo — solo si el banco introduce un caso de negocio genuinamente distinto (como la lógica especial de página 1 de BBVA en `extract_coordinates.py`).

### Cómo encontrar las coordenadas de un banco nuevo

1. Coloca un PDF de muestra de ese banco en tu carpeta de trabajo.
2. Usa `app/UtilsApp/UtilsComponents/crop_pages_pdf.py` para aislar una sola página.
3. Usa `app/UtilsApp/UtilsComponents/draw_rectangle.py` (función `drawRectangle`) para dibujar un rectángulo de prueba sobre esa página y ajustar `x1, y1, x2, y2` hasta que cubra exactamente la columna deseada.
4. Copia esas coordenadas a `bank_coordinates.py`.

> Nota: `app/UtilsApp/crop&draw.py` pretende combinar ambos pasos en uno (`cropAndDrawPDF`), pero actualmente importa una función (`drawRectangleAllPages`) que no existe en `draw_rectangle.py` — está roto. Usa los dos módulos por separado mientras no se corrija (ver [CHANGELOG.md](CHANGELOG.md#known-issues)).

### 3.1 Referencia completa de cada archivo en `app/config/`

Los 7 módulos de `app/config/` concentran **todo** el conocimiento específico de banco. Ninguno importa nada de `OCR/` ni de `Foliator/` — la dependencia va en un solo sentido (el motor OCR importa configuración, nunca al revés).

| Archivo                   | Estructura de datos                                              | Consumido por                                    |
| -------------------------- | ------------------------------------------------------------------ | --------------------------------------------------- |
| `bank_coordinates.py`      | `dict[banco][tipo_key]["stop_total" / "foliation" / "commission_description"] -> fitz.Rect \| tuple \| None` | `extractCoordinates()` (asigna `COORDS_*`)          |
| `bank_target_words.py`     | `dict[banco]["startWordDeposits" / "stopWordDeposits" / "stopWordDescriptions" / "startWordexpenses" / "stopWordexpenses"] -> str \| None` | `extractCoordinates()`, `searchIndexDeposit()`, `foliationFromIndex()` |
| `coordinate_folio.py`      | `dict[banco]["x_incomes" / "x_expenses"] -> int`                    | `insertFolio()` en `Foliator/foliator.py`           |
| `commission_patterns.py`   | `BANK_PATTERNS[banco][nombre] -> regex str`, `BANK_KEYWORDS[banco] -> list[str]` | `is_commission()` en `foliation_from_index.py`      |
| `words_to_exclude.py`      | `wordsToExclude -> list[str]` (comparación exacta, case-sensitive) | `foliationFromIndex()` (filtra antes de asignar folio) |
| `orchestrator_config.py`   | Clases: `PathConfig`, `ProcessingConfig`, `LoggingConfig`, `OCRConfig`, `ValidationConfig`, `BankDefaults`, `NotificationConfig` | `pdf_processor.py`, `smart_orchestrator.py`         |
| `logging_setup.py`         | Función `setupLogger()` — un logger con `FileHandler` + `StreamHandler` | `smart_orchestrator.py` (una vez por sesión)        |

**Notas de implementación que no son obvias leyendo un solo archivo:**

- `bank_coordinates.py::commission_description` es inconsistente a propósito en su tipo: puede ser `Rect`, `tuple` de 4 valores, o `None`. `extract_coordinates.py` normaliza esto con `isinstance(..., Rect)` antes de usarlo (línea ~238) — si agregas un banco nuevo, cualquiera de las dos formas funciona, pero sé consistente con lo que ya hay en el archivo (tuplas planas, no `Rect`, salvo Bancoppel).
- `bank_target_words.py`: el flujo real de parada casi nunca usa `stopWordDeposits` — para la mayoría de bancos la parada efectiva es el umbral Y de `stopWordDescriptions` (detectado por coordenada, no por texto en la misma columna). Los comentarios inline en Santander lo dejan explícito ("stopWordDeposits es INEFECTIVO"); asume que aplica igual a los demás bancos salvo que se pruebe lo contrario.
- `orchestrator_config.py::OCRConfig.get_config(bank_name)` hace merge de `BANK_SPECIFIC_CONFIG[banco]` sobre los defaults de la clase — si agregas un banco sin entrada en `BANK_SPECIFIC_CONFIG`, simplemente hereda `ZOOM_FACTOR=4.0`, `PSM=3`, `MIN_CONFIDENCE=20`. No hace falta declarar el banco ahí a menos que necesite algo distinto.
- `orchestrator_config.py::BankDefaults.DEFAULTS` es donde vive `invert_folio` (hoy solo `True` para Bancoppel) y `skip_first_page` por banco — **no** están hardcodeados en `extract_coordinates.py` salvo el caso especial de Banorte (`skip_first_page = True if bankName == "banorte" else False` cuando el caller no pasa el argumento explícitamente).

### 3.2 `orchestrator_config.py` a fondo: qué clases están realmente conectadas

El archivo declara **7 clases de configuración**, pero solo 2 tienen un consumidor real en el pipeline. Antes de tocar cualquier valor aquí, vale saber cuál es cuál:

| Clase                | ¿Conectada al pipeline?                                                                 | Consumidor real                                  |
| ---------------------- | ------------------------------------------------------------------------------------------ | ----------------------------------------------------- |
| **`OCRConfig`**         | ✅ Sí — es la que efectivamente cambia el comportamiento de Tesseract por banco             | `applyOcrToAPage()` vía `OCRConfig.get_config(bank_name)` ([image_to_text_ocr.py:35-36](app/OCR/image_to_text_ocr.py#L35-L36)) |
| **`BankDefaults`**      | ✅ Sí — determina `skip_first_page` / `invert_folio` reales por banco                       | `processOnePDF()` vía `BankDefaults.get_default()` ([pdf_processor.py:106-107](app/pdf_processor.py#L106-L107)) |
| `PathConfig`            | ⚠️ No — nada fuera de este archivo la importa. Las rutas reales vienen de `.env` (`PATH_FILE`/`PATH_FILES`), no de aquí | Solo `create_directories()` / `print_config()`, funciones que nadie llama en el flujo normal |
| `ProcessingConfig`      | ⚠️ No — `orchestrate()` recibe `folio_start`, `pages`, `save_csv` como argumentos explícitos, no lee esta clase | Ninguno en el flujo normal                            |
| `LoggingConfig`         | ⚠️ No — el logging real lo arma `logging_setup.py::setupLogger()` con sus propios valores hardcodeados, independiente de esta clase | Ninguno                                               |
| `ValidationConfig`      | ⚠️ No — declarada pero sin ningún import en `OCR/` ni `Foliator/`                            | Ninguno                                               |
| `NotificationConfig`    | ⚠️ No — declarada pero sin ningún import en el resto del proyecto                            | Ninguno                                               |

**Implicación práctica:** si cambias `ValidationConfig.MIN_WORDS_REQUIRED` o `NotificationConfig.BEEP_ON_COMPLETE` esperando que algo pase, no pasará nada — no hay código que las lea. Son config declarativa preparada para una integración futura que no se completó. Si vas a implementar esa integración, ese es el lugar donde engancharla; si vas a limpiar el proyecto, son candidatas seguras a marcar como código muerto (a diferencia de los legacy de la sección 5, que sí hay que verificar caso por caso).

#### `OCRConfig`: qué hace subir o bajar cada parámetro

Estos 4 valores viajan juntos como el `config` de `pytesseract.image_to_data()` ([image_to_text_ocr.py:61-71](app/OCR/image_to_text_ocr.py#L61-L71)):

| Parámetro          | Qué es                                                                 | Efecto al **subir**                                                      | Efecto al **bajar**                                                  |
| -------------------- | -------------------------------------------------------------------------- | ---------------------------------------------------------------------------- | ------------------------------------------------------------------------ |
| `ZOOM_FACTOR`        | Factor de escala con el que PyMuPDF renderiza la región a imagen antes de pasarla a Tesseract (`fitz.Matrix(zoom, zoom)`) | Más nítido en columnas angostas o fuentes pequeñas (Santander usa 5.0 por eso) — pero imagen más grande = más lento y más RAM por página (el costo crece con el cuadrado del zoom) | Más rápido y liviano, pero texto pequeño/fuentes finas se vuelven ilegibles para Tesseract → más `None` en `searchIndexDeposit()` y filas perdidas |
| `TESSERACT_PSM`      | Page Segmentation Mode: cómo Tesseract asume que está organizado el texto en la imagen. `3`=automático completo (default), `4`=una sola columna de texto de tamaño variable, `6`=bloque uniforme de texto, `11`=texto disperso sin estructura | Modos más "estructurados" (4, 6) ayudan cuando la región recortada es limpiamente una columna — hoy Banorte y BBVA usan `4` porque su columna de montos es angosta y vertical | `11` (sparse) ayuda si la región tiene texto suelto sin alineación clara, pero puede fragmentar números que deberían leerse como una sola palabra |
| `TESSERACT_OEM`      | OCR Engine Mode: qué motor de reconocimiento usa Tesseract internamente (`0`=legacy, `1`=solo redes LSTM, `2`=legacy+LSTM, `3`=el que esté disponible, default) | Hoy **todos** los bancos usan `3` — no hay ganancia documentada de tocarlo; solo importa si tu instalación de Tesseract no trae los modelos LSTM | Bajar a `0`/`legacy` solo tendría sentido en instalaciones muy antiguas de Tesseract sin soporte LSTM — no es el caso de este proyecto |
| `MIN_CONFIDENCE`     | Umbral de confianza (0-100) que en teoría filtraría palabras poco confiables | — **actualmente no filtra nada.** `get_config()` lo calcula y lo devuelve, pero ningún punto del pipeline lo compara contra `data["conf"]` | — mismo caso: cambiarlo hoy no tiene ningún efecto observable en el foliado |

**Regla práctica para ajustar un banco que lee mal:** empieza subiendo `ZOOM_FACTOR` en pasos de 0.5 (los valores en uso van de 4.0 a 5.0) y valida con `save_csv=True`; solo cambia `TESSERACT_PSM` si el zoom no resuelve el problema y la región OCR es visualmente una sola columna limpia de texto (ahí `4` o `6` suelen ganarle a `3`). No pierdas tiempo ajustando `MIN_CONFIDENCE` esperando que filtre nada — hoy es un valor de solo lectura para futuro.

#### `BankDefaults`: los dos interruptores que sí importan

`BankDefaults.DEFAULTS` es un diccionario plano por banco, leído con `.get_default(bank_name, key, fallback)`. Hoy solo dos claves cambian comportamiento real:

- **`skip_first_page`** (`bool`): si `True`, `extractCoordinates()` ignora la página 1 completa (portada/índice) antes de empezar a buscar la palabra de inicio. Solo Banorte lo trae en `True`. Súbelo (actívalo) si un banco nuevo también imprime una portada sin transacciones en la página 1; dejalo en `False` si la página 1 ya contiene movimientos reales (como Santander, BBVA, Banamex, Bancoppel).
- **`invert_folio`** (`bool`): si `True`, al terminar de foliar todas las páginas, `extractCoordinates()` invierte el orden de los folios numéricos (dejando intactas las comisiones) para que coincidan con el orden real impreso en el PDF. Solo Bancoppel lo necesita porque ese banco imprime sus movimientos en orden cronológico inverso al resto. Actívalo para un banco nuevo únicamente si, al revisar el CSV de depuración, ves que el orden de folios queda invertido contra el orden visual del PDF.

`folio_start` y `pages` también están en `DEFAULTS`, pero en la práctica siempre se sobreescriben por los argumentos que le pasas a `orchestrate()` — no hace falta tocarlos aquí.
- `commission_patterns.py` evalúa primero `BANK_KEYWORDS` (substring, O(n)) y solo si no matchea recurre a `BANK_PATTERNS` (regex, O(n·m)) — al agregar un patrón nuevo, prefiere agregarlo como keyword literal si no necesita variabilidad (espacios, puntos), es más barato en runtime.
- `words_to_exclude.py` es comparación **exacta** (no substring) y case-sensitive — si el OCR detecta la misma palabra basura en mayúsculas y minúsculas, hay que listar ambas variantes (el archivo ya tiene ese patrón para `"de"`/`"en"`/`"su"` repetidos con distinto casing en distintos puntos de la lista).
- `bank_coordinates.py` conserva bloques comentados (ej. Santander 2020-2023) como historial de formatos anteriores del banco — no son código muerto a eliminar sin revisar primero si ese formato de PDF sigue circulando en archivos antiguos que alguien podría re-procesar.

---

## 4. Excepciones: por qué existe `app/exceptions.py`

El pipeline nunca usa `except Exception` de forma silenciosa a nivel de negocio — cada capa lanza una excepción tipada de `FoliadorBaseError` con `details` estructurados, y es `pdf_processor.py::processOnePDF()` el único lugar que decide qué hacer con cada tipo de error (log + `return None` para que el lote continúe con el siguiente archivo).

Si agregas un caso de error nuevo, sigue el mismo patrón: crea una subclase específica en `exceptions.py`, no reutilices `ValueError` genérico.

---

## 5. Archivos legacy: qué NO editar

El repositorio contiene tres archivos duplicados en camelCase que **no están conectados a `app.py`** y deben tratarse como código muerto:

| Legacy (no tocar)          | Vigente (edita aquí)          |
| ---------------------------- | -------------------------------- |
| `app/smartOrchestrator.py`   | `app/smart_orchestrator.py`      |
| `app/pdfProcessor.py`        | `app/pdf_processor.py`           |
| `app/utils/fileProcessor.py` | `app/utils/file_processor.py`    |

Si vas a hacer una limpieza, es seguro eliminarlos — ningún import vigente los referencia. Detalle completo en [CHANGELOG.md](CHANGELOG.md#known-issues).

---

## 6. Convenciones del proyecto

- **Nombres de archivo**: snake_case para módulos (`extract_coordinates.py`). Los nombres de función dentro del motor OCR heredan camelCase histórico (`extractCoordinates`, `insertFolio`) — se mantiene por consistencia con el código existente, no lo mezcles con snake_case en el mismo módulo.
- **Docstrings**: estilo Google en toda función/clase pública. Ver ejemplos extensos en `app/OCR/extract_coordinates.py` y `app/OCR/foliation_from_index.py`.
- **Nunca lanzar excepciones genéricas** (`ValueError`, `Exception`) para errores de negocio esperables — usar la jerarquía de `app/exceptions.py`.
- **No modificar el PDF de entrada**: toda función de escritura genera un archivo nuevo (`_FOLIADO.pdf`, `_marked.pdf`, `croopedPDF_*.pdf`).
- **Configuración > código**: si un ajuste varía por banco, va en `app/config/`, no en un `if bankName == "..."` dentro del motor OCR (excepción: BBVA/Banorte tienen reglas de negocio genuinamente distintas, documentadas inline donde ocurren).

---

## 7. Cómo correr y depurar localmente

Ver [MANUAL_USUARIO.md](MANUAL_USUARIO.md) para instalación completa. Para desarrollo:

```bash
# Activar entorno
venv\Scripts\activate

# Probar el pipeline completo con CSV de depuración activado
python -c "
from app.smart_orchestrator import orchestrate
orchestrate(path=r'ruta\a\tu\prueba.pdf', save_csv=True, tipo_foliado='ingreso')
"
```

- El CSV generado (`{archivo}_coordenadas.csv`) muestra fila por fila qué texto y coordenadas detectó el OCR — es la primera herramienta de diagnóstico ante cualquier bug de foliado.
- Los logs de cada corrida quedan en `logs/foliado_YYYYMMDD_HHMMSS.log`.
- Para depurar visualmente una región OCR sin correr todo el pipeline, usa `app/OCR/image_to_text_ocr.py` directamente (tiene un bloque `if __name__ == "__main__":` que imprime cada palabra detectada por Tesseract con su nivel de confianza).

---

## 8. Antes de abrir un Pull Request

- [ ] ¿Agregaste/modificaste coordenadas de un banco? Corre el flujo completo sobre un PDF real de ese banco con `save_csv=True` y valida el CSV.
- [ ] ¿Tocaste `foliation_from_index.py` o `extract_coordinates.py`? Corre contra al menos dos bancos existentes para confirmar que no rompiste su lógica (BBVA y Banorte tienen ramas especiales — son los casos más frágiles).
- [ ] ¿Agregaste una función o clase pública? Debe tener docstring estilo Google (Args/Returns/Raises).
- [ ] ¿Cambiaste el comportamiento de `orchestrate()`? Actualiza la tabla de parámetros en README.md y agrega una entrada en CHANGELOG.md.
