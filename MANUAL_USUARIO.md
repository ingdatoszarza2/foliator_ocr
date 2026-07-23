# Manual de Usuario — foliatorOCR

Guía paso a paso para instalar, configurar y ejecutar el sistema de foliado automático, pensada para cualquier persona que use el proyecto por primera vez — tenga o no experiencia con Python.

---

## Índice

1. [¿Qué hace este programa?](#1-qué-hace-este-programa)
2. [Antes de empezar: qué necesitas](#2-antes-de-empezar-qué-necesitas)
3. [Instalar Python](#3-instalar-python)
4. [Instalar Tesseract OCR](#4-instalar-tesseract-ocr)
5. [Descargar y preparar el proyecto](#5-descargar-y-preparar-el-proyecto)
6. [Crear el entorno virtual e instalar dependencias](#6-crear-el-entorno-virtual-e-instalar-dependencias)
7. [Configurar el archivo `.env`](#7-configurar-el-archivo-env)
8. [Dónde colocar tus PDFs](#8-dónde-colocar-tus-pdfs)
9. [Cómo nombrar tus archivos para que el banco se detecte solo](#9-cómo-nombrar-tus-archivos-para-que-el-banco-se-detecte-solo)
10. [Ejecutar el foliado](#10-ejecutar-el-foliado)
11. [Cómo leer el resultado](#11-cómo-leer-el-resultado)
12. [Dónde queda el PDF foliado](#12-dónde-queda-el-pdf-foliado)
13. [Usarlo con tu propio código Python](#13-usarlo-con-tu-propio-código-python)
14. [Opciones avanzadas](#14-opciones-avanzadas)
    14.1. [Guía completa de `app/config/` (ajustes avanzados)](#141-guía-completa-de-appconfig-ajustes-avanzados)
15. [Solución de problemas](#15-solución-de-problemas)
16. [Preguntas frecuentes](#16-preguntas-frecuentes)

---

## 1. ¿Qué hace este programa?

Toma un PDF de un estado de cuenta bancario y le imprime, al lado de cada depósito o retiro, un número de folio consecutivo — el mismo trabajo que haría una persona con un sello y un lápiz, pero en segundos y sin errores de conteo.

El programa:

1. Abre el PDF.
2. Verifica que el nombre del archivo contenga la palabra de un banco soportado (no adivina: busca "santander", "bbva", "bancoppel", "banamex" o "banorte" como subcadena).
3. Usa un motor de reconocimiento de texto (OCR) para "leer" los montos en la columna correcta.
4. Numera cada transacción encontrada.
5. Guarda una copia nueva del PDF con los folios ya impresos (el original **no se modifica**).

---

## 2. Antes de empezar: qué necesitas

| Necesitas...                               | Para qué                                            |
| ------------------------------------------ | --------------------------------------------------- |
| Una computadora con Windows, macOS o Linux | Ejecutar el programa                                |
| Los PDFs de los estados de cuenta          | Es lo que vas a foliar                              |
| Conexión a internet (solo una vez)         | Para descargar Python, Tesseract y las dependencias |
| ~15-20 minutos la primera vez              | Instalación inicial (después, foliar toma segundos) |

No necesitas saber programar para usar este manual. Los pasos con código son para copiar y pegar tal cual.

---

## 3. Instalar Python

1. Ve a [python.org/downloads](https://www.python.org/downloads/).
2. Descarga la versión más reciente de **Python 3** (mínimo 3.8).
3. **Windows:** al ejecutar el instalador, marca la casilla **"Add Python to PATH"** antes de darle a "Install Now". Es el error más común si luego los comandos no funcionan.
4. Verifica la instalación abriendo una terminal (en Windows: `cmd` o PowerShell) y escribiendo:

   ```bash
   python --version
   ```

   Debe mostrar algo como `Python 3.11.5`. Si dice que el comando no existe, reinicia la terminal o reinstala marcando la opción del PATH.

---

## 4. Instalar Tesseract OCR

Tesseract es el motor que "lee" el texto dentro de las imágenes del PDF. Es un programa aparte de Python — hay que instalarlo por separado.

### Windows

1. Descarga el instalador desde: **[github.com/UB-Mannheim/tesseract/wiki](https://github.com/UB-Mannheim/tesseract/wiki)**.
2. Ejecuta el instalador. Cuando te pregunte qué idiomas instalar, **asegúrate de incluir "Spanish"** — los estados de cuenta mexicanos se leen mejor con el idioma español activado.
3. Anota (o deja por defecto) la carpeta de instalación, normalmente:
   `C:\Program Files\Tesseract-OCR`
4. Verifica en una terminal:

   ```bash
   tesseract --version
   ```

   Si el comando no se reconoce, el instalador no agregó Tesseract al PATH del sistema. Puedes:
   - Reinstalar marcando la opción "Add to PATH" (si la ofrece), o
   - Indicarle manualmente la ruta al programa (ver [sección 15](#15-solución-de-problemas)).

### macOS

```bash
brew install tesseract tesseract-lang
tesseract --version
```

### Linux (Ubuntu / Debian)

```bash
sudo apt update
sudo apt install tesseract-ocr tesseract-ocr-spa
tesseract --version
```

---

## 5. Descargar y preparar el proyecto

Si te compartieron el proyecto como carpeta comprimida (`.zip`), descomprímela en una ubicación fácil de recordar, por ejemplo:

```
C:\Users\TuUsuario\Documents\foliatorOCR
```

Si lo vas a clonar desde un repositorio Git:

```bash
git clone <url-del-repositorio>
cd foliatorOCR
```

A partir de aquí, todos los comandos de este manual se ejecutan **dentro de esa carpeta**.

---

## 6. Crear el entorno virtual e instalar dependencias

Un entorno virtual mantiene las librerías de este proyecto separadas de otros programas de Python en tu computadora. Es opcional pero muy recomendable.

```bash
# 1. Crear el entorno virtual (una sola vez)
python -m venv venv

# 2. Activarlo (cada vez que abras una terminal nueva para trabajar en el proyecto)
venv\Scripts\activate        # Windows
source venv/bin/activate     # macOS / Linux

# 3. Instalar las dependencias del proyecto (una sola vez, o cuando cambien)
pip install -r requirements.txt

# 4. Comprobar que todo se instaló bien
python -c "import pytesseract, fitz; print('Instalación exitosa')"
```

Si el paso 4 imprime `Instalación exitosa`, ya tienes todo listo para configurar el proyecto.

> 💡 Sabrás que el entorno virtual está activo porque la terminal muestra `(venv)` al principio de la línea.

---

## 7. Configurar el archivo `.env`

El archivo `.env` le dice al programa dónde están tus PDFs, sin que tengas que editar el código.

1. Dentro de la carpeta del proyecto, copia la plantilla:

   ```bash
   copy example.env .env    # Windows
   cp example.env .env      # macOS / Linux
   ```

2. Abre el archivo `.env` recién creado con cualquier editor de texto (Notepad, VS Code, etc.).
3. Reemplaza los valores de ejemplo por rutas reales de tu computadora. Como mínimo, define:

   ```env
   # Ruta a UN solo PDF (si vas a foliar un archivo a la vez)
   PATH_FILE=C:\Users\TuUsuario\Documents\estados_cuenta\17-BBVA.pdf

   # Ruta a una CARPETA con varios PDFs (si vas a foliar por lote)
   PATH_FILES=C:\Users\TuUsuario\Documents\estados_cuenta
   ```

4. Guarda el archivo.

Las demás variables (`PATH_OCR`, `PDF_CUT`, `PDF_TO_DRAW`, `PDF_CUT_DRAW`) solo se usan para depurar coordenadas manualmente; puedes dejarlas con el valor de ejemplo si no las vas a usar.

> ⚠️ El archivo `.env` **no se sube al repositorio** (está en `.gitignore`) porque suele contener rutas o datos específicos de tu equipo. Cada persona que use el proyecto debe crear su propio `.env` a partir de `.env.example`.

---

## 8. Dónde colocar tus PDFs

No hay una carpeta obligatoria — tú decides dónde viven tus PDFs, y simplemente apuntas `PATH_FILE` o `PATH_FILES` hacia esa ubicación en el paso anterior.

Recomendación práctica:

```
Documents/
└── estados_cuenta/
    ├── enero/
    │   ├── 17-BBVA.pdf
    │   └── 09-SANTANDER.pdf
    └── febrero/
        └── 41-BANCOPPEL.pdf
```

Si apuntas `PATH_FILES` a `estados_cuenta/`, el programa buscará PDFs **en todas las subcarpetas automáticamente** (búsqueda recursiva) — no es necesario que estén todos en el mismo nivel.

---

## 9. Cómo nombrar tus archivos para que el banco se detecte solo

El programa identifica el banco buscando su nombre **dentro del nombre del archivo** (no distingue mayúsculas/minúsculas). Asegúrate de que el nombre incluya una de estas palabras:

| Banco     | Palabra que debe contener el nombre del archivo |
| --------- | ----------------------------------------------- |
| Banorte   | `banorte`                                       |
| Santander | `santander`                                     |
| BBVA      | `bbva`                                          |
| Banamex   | `banamex`                                       |
| Bancoppel | `bancoppel`                                     |

✅ Ejemplos válidos:

```
17-BBVA 5514.pdf
estado_santander_2024.pdf
41-BANCOPPEL_enero.pdf
```

❌ Si el nombre no contiene ninguna de esas palabras (ej. `estado_cuenta.pdf`), el programa se detendrá con un error `UnsupportedBankError`. En ese caso, o renombra el archivo, o indica el banco manualmente (ver [sección 14](#14-opciones-avanzadas)).

---

## 10. Ejecutar el foliado

### Opción A — Ejecutar el script principal (recomendado para no programadores)

1. Abre `app.py` con un editor de texto.
2. Revisa qué bloque está activo (sin `#` al inicio de las líneas). Por defecto, el proyecto viene configurado para procesar **una carpeta completa** (`PATH_FILES`) en modo egreso.
3. Ajusta si quieres `tipo_foliado="ingreso"` o `"egreso"` según lo que necesites foliar.
4. Guarda el archivo.
5. En la terminal, con el entorno virtual activado, ejecuta:

   ```bash
   python app.py
   ```

6. Espera a que termine. Verás mensajes de progreso en la terminal y al final un resumen como:

   ```
   Resultado final: {'total_files': 12, 'successful': 11, 'failed': 0, 'skipped': 1}
   ```

### Opción B — Llamar a `orchestrate()` desde tu propio script

Ver [sección 13](#13-usarlo-con-tu-propio-código-python).

> ⚠️ **Caso especial Bancoppel:** este banco imprime sus movimientos en orden inverso al resto. Por eso su configuración trae `invert_folio=True` (ver [sección 14](#14-opciones-avanzadas)): el sistema numera normal y al final invierte la numeración de folios (sin tocar las comisiones, que se dejan intactas), para que el folio quede correcto contra el orden real impreso en el PDF.

---

## 11. Cómo leer el resultado

Al terminar, el programa devuelve (e imprime) un diccionario con cuatro números:

| Campo         | Significado                                                                                                                                             |
| ------------- | ------------------------------------------------------------------------------------------------------------------------------------------------------- |
| `total_files` | Cuántos PDFs se intentaron procesar                                                                                                                     |
| `successful`  | Cuántos se foliaron correctamente (se generó su `_FOLIADO.pdf`)                                                                                         |
| `skipped`     | Cuántos **no** generaron archivo porque no se detectaron palabras clave (el documento no tenía el formato esperado, o era una imagen sin texto legible) |
| `failed`      | Cuántos fallaron por un error real (PDF corrupto, banco no soportado, etc.)                                                                             |

Además, cada ejecución genera un archivo de log dentro de la carpeta `logs/`, con nombre `foliado_AAAAMMDD_HHMMSS.log`, donde queda registrado el detalle de cada archivo procesado. Revísalo si algo salió distinto a lo esperado.

---

## 12. Dónde queda el PDF foliado

- **Modo archivo individual:** el PDF foliado se guarda en la **misma carpeta** que el original, con el sufijo `_FOLIADO`:

  ```
  17-BBVA.pdf  →  17-BBVA_FOLIADO.pdf
  ```

- **Modo carpeta:** el programa crea una subcarpeta nueva llamada `{nombre_de_la_carpeta}_Foliado/` dentro de la carpeta de entrada, y ahí guarda todos los PDFs procesados, respetando la misma estructura de subcarpetas del original:

  ```
  estados_cuenta/
  ├── enero/17-BBVA.pdf
  └── estados_cuenta_Foliado/
      └── enero/17-BBVA_FOLIADO.pdf
  ```

El PDF original **nunca se sobrescribe ni se modifica**.

Si activaste `save_csv=True`, junto al PDF foliado también se genera un archivo `{nombre}_coordenadas.csv` con el detalle de cada folio detectado (útil para revisar visualmente que todo se detectó bien, por ejemplo abriéndolo en Excel).

---

## 13. Usarlo con tu propio código Python

Si sabes Python, puedes controlar el foliado directamente en lugar de editar `app.py`:

```python
from app.smart_orchestrator import orchestrate

# Procesar un solo archivo
resultado = orchestrate(
    path=r"C:\Users\TuUsuario\Documents\estados_cuenta\17-BBVA.pdf",
    tipo_foliado="ingreso",
)

# Procesar una carpeta completa, con CSV de depuración
resultado = orchestrate(
    path=r"C:\Users\TuUsuario\Documents\estados_cuenta",
    tipo_foliado="egreso",
    save_csv=True,
)

print(resultado)
```

---

## 14. Opciones avanzadas

Todas se pasan como argumentos de `orchestrate()`:

| Opción         | Cuándo usarla                                                                                                                                                                                                                                                                            | Ejemplo                 |
| -------------- | ---------------------------------------------------------------------------------------------------------------------------------------------------------------------------------------------------------------------------------------------------------------------------------------- | ----------------------- |
| `bank_name`    | El nombre del archivo no contiene el banco, o quieres forzar uno distinto al detectado                                                                                                                                                                                                   | `bank_name="santander"` |
| `pages`        | Solo quieres foliar un rango de páginas (por ejemplo, para probar antes de correr todo el documento)                                                                                                                                                                                     | `pages="10-50"`         |
| `folio_start`  | Quieres que la numeración empiece en un número distinto de 1 (por ejemplo, para continuar un lote anterior)                                                                                                                                                                              | `folio_start=100`       |
| `tipo_foliado` | `"ingreso"` para depósitos (folio azul) o `"egreso"` para retiros (folio rojo)                                                                                                                                                                                                           | `tipo_foliado="egreso"` |
| `comissions`   | Solo aplica con `tipo_foliado="egreso"`. `True` marca comisiones con sufijo `"C"` (ej. `"5C"`); `False` las numera igual que cualquier transacción                                                                                                                                       | `comissions=False`      |
| `invert_folio` | Invierte el orden de la numeración de folios manteniendo el orden de las filas (comisiones sin tocar). Se activa automáticamente para **Bancoppel** (`invert_folio=True` por default en `BankDefaults`); normalmente no necesitas pasarlo a mano, solo si quieres forzarlo en otro banco | `invert_folio=True`     |
| `save_csv`     | Quieres revisar exactamente qué coordenadas y texto detectó el OCR                                                                                                                                                                                                                       | `save_csv=True`         |

---

## 14.1. Guía completa de `app/config/` (ajustes avanzados)

Todo lo que hace que el programa se comporte distinto según el banco vive en la carpeta `app/config/`. **No necesitas tocar nada de esto para uso normal.** Pero si algún día un banco cambia el diseño de su estado de cuenta, aparecen folios mal ubicados, o quieres agregar un banco nuevo, esta es la carpeta donde se ajusta — sin tocar el motor OCR.

| Archivo                  | Qué controla                                                                                                                                                                    | Cuándo tocarlo                                                                          |
| ------------------------ | ------------------------------------------------------------------------------------------------------------------------------------------------------------------------------- | --------------------------------------------------------------------------------------- |
| `bank_coordinates.py`    | Los rectángulos (áreas) donde el OCR "mira" en cada página: dónde está la columna de transacciones, dónde aparece "Total", y dónde está la descripción para detectar comisiones | El banco cambió el diseño de su estado de cuenta y las columnas ya no están donde antes |
| `bank_target_words.py`   | Las palabras que le dicen al programa "empieza a foliar aquí" y "detente aquí" (ej. "DEPOSITO", "Total")                                                                        | El banco cambió el texto de sus encabezados                                             |
| `coordinate_folio.py`    | La posición horizontal (X) donde se imprime el número de folio sobre el PDF final                                                                                               | Los folios salen desalineados, encimados con el texto o fuera de la columna             |
| `commission_patterns.py` | Las palabras y patrones que identifican una comisión bancaria (para marcarla con sufijo `"C"` en vez de numerarla normal)                                                       | Un banco tiene un tipo de comisión nuevo que no se está marcando correctamente          |
| `words_to_exclude.py`    | Una "lista negra" de palabras sueltas que el OCR detecta por accidente (textos legales, conectores como "de"/"en"/"y") y que **no** deben convertirse en un folio               | El programa está foliando basura (palabras que no son montos)                           |
| `orchestrator_config.py` | Ajustes generales: cuántas páginas saltar por banco, qué tan "agresivo" es el OCR (zoom, nivel de confianza), rutas por defecto, formato de logs                                | El OCR detecta mal el texto de un banco en particular (ver detalle abajo)               |
| `logging_setup.py`       | Formato y ubicación de los archivos de log (`logs/foliado_*.log`)                                                                                                               | Casi nunca — solo si quieres cambiar dónde o cómo se guardan los logs                   |

### `bank_coordinates.py` en detalle

Por cada banco hay dos (o tres) rectángulos, definidos como `Rect(x0, y0, x1, y1)` en puntos PDF:

- **`stop_total`**: la zona donde aparece la palabra que indica "aquí se acabaron los movimientos" (ej. "Total", "OTROS").
- **`foliation`**: la columna donde están los montos que sí se numeran (depósitos o retiros, según el tipo).
- **`commission_description`** (solo egresos, opcional): la zona de descripciones que se usa para reconocer si un movimiento es una comisión. Puede no existir para algún banco (`None`) — en ese caso ese banco simplemente no clasifica comisiones automáticamente.

Si los folios no aparecen, o aparecen en la columna equivocada, casi siempre es porque estos rectángulos ya no coinciden con el PDF real (el banco cambió su plantilla). Para volver a calibrarlos: recorta una página de muestra y usa las utilidades de `app/UtilsApp/` para dibujar rectángulos de prueba hasta encontrar las coordenadas correctas.

### `orchestrator_config.py` en detalle (el más denso)

Este archivo agrupa varios ajustes en "bloques" (clases de Python), pero **no todos están realmente conectados** al programa — algunos son configuración preparada a futuro que hoy no hace nada si la cambias. Antes de tocar algo aquí, esta tabla te dice si vale la pena:

| Bloque                                                                                      | ¿Cambia algo si lo edito?                                                                                                                                             |
| ------------------------------------------------------------------------------------------- | --------------------------------------------------------------------------------------------------------------------------------------------------------------------- |
| `OCRConfig`                                                                                 | ✅ Sí — controla directamente qué tan bien lee el OCR                                                                                                                 |
| `BankDefaults`                                                                              | ✅ Sí — controla si se salta la página 1 y si se invierte el orden de folios                                                                                          |
| `PathConfig`, `ProcessingConfig`, `LoggingConfig`, `ValidationConfig`, `NotificationConfig` | ⚠️ No — hoy no hay nada en el programa que lea estos valores. Cambiar `MIN_WORDS_REQUIRED` o activar `BEEP_ON_COMPLETE`, por ejemplo, no tendrá ningún efecto visible |

#### `OCRConfig`: el que sí ajusta qué tan bien lee el OCR

Por cada banco puedes definir 4 valores en `OCRConfig.BANK_SPECIFIC_CONFIG`. Si un banco no aparece ahí, usa los valores por defecto (`ZOOM_FACTOR=4.0`, `MIN_CONFIDENCE=20`, etc.):

- **`ZOOM_FACTOR`** — qué tanto se "acerca" la imagen antes de leerla. **Subirlo** (ej. de 4.0 a 5.0) ayuda cuando el texto es chico o la columna es angosta (por eso Santander usa 5.0). El costo es que el proceso se vuelve un poco más lento y pesado por página. **Bajarlo** lo hace más rápido, pero si el texto ya es pequeño, el OCR empieza a fallar y se pierden transacciones.
- **`TESSERACT_PSM`** — le dice a Tesseract cómo está organizado el texto que va a leer (si es una columna limpia, un bloque de texto, texto disperso, etc.). Los valores que ya se usan en el proyecto (`3`, `4`, `6`) están calibrados por banco; solo tiene sentido tocarlo si, después de subir el zoom, el OCR sigue leyendo mal una columna que visualmente se ve limpia y ordenada.
- **`TESSERACT_OEM`** — qué motor interno de reconocimiento usa Tesseract. Hoy todos los bancos usan el mismo valor (`3`); no hay necesidad práctica de cambiarlo salvo que tu instalación de Tesseract sea muy antigua.
- **`MIN_CONFIDENCE`** — en teoría, un umbral (0-100) para descartar palabras poco confiables. **En la versión actual del programa esto no filtra nada** — el valor se calcula pero ningún paso del proceso lo usa todavía para decidir si aceptar o rechazar una palabra. No pierdas tiempo ajustándolo esperando ver un cambio.

👉 **En la práctica:** si un banco detecta mal sus montos, el primer ajuste a probar siempre es subir `ZOOM_FACTOR` un poco (de 0.5 en 0.5) y volver a correr con `save_csv=True` para comparar.

#### `BankDefaults`: los dos interruptores que sí hacen algo

- **`skip_first_page`**: `True` = el programa ignora por completo la primera página del PDF (útil cuando esa página es solo portada/índice sin movimientos, como en Banorte). `False` = procesa la página 1 normal.
- **`invert_folio`**: `True` = al terminar, el programa invierte el orden de los números de folio para que coincidan con el orden real en que aparecen impresos en el PDF (necesario en Bancoppel, que imprime sus movimientos al revés que los demás bancos). Actívalo para un banco nuevo solo si notas, revisando el CSV de depuración, que los folios quedaron en orden contrario al PDF.

### `commission_patterns.py` y `words_to_exclude.py`

Estos dos son "listas de palabras" que se ajustan con el tiempo, a medida que se van encontrando casos nuevos en PDFs reales:

- Si el programa **no** está marcando una comisión que debería llevar sufijo `"C"`, probablemente falta agregar su texto exacto (o una variante con errores de OCR) en `commission_patterns.py`, dentro del banco correspondiente.
- Si el programa **sí está foliando algo que no es un monto** (un pedazo de texto legal, un conector, un encabezado repetido), agrega esa palabra a la lista en `words_to_exclude.py`.

Ambos archivos son listas simples de texto — no requieren entender el resto del código para editarlos, solo copiar el texto exacto (o muy parecido) que aparece en el PDF problemático.

> ⚠️ Editar estos archivos requiere abrir el PDF con un lector normal, ubicar visualmente el texto exacto que está fallando, y copiarlo tal cual (o como variante) al archivo correspondiente. Si no te sientes cómodo editando código Python, pide apoyo a quien te compartió el proyecto — un error de sintaxis en estos archivos puede romper el foliado para **todos** los bancos, no solo el que estás ajustando.

---

## 15. Solución de problemas

### "tesseract is not installed or it's not in your PATH"

Tesseract no está instalado, o está instalado pero el sistema no lo encuentra. Soluciones:

1. Confirma que `tesseract --version` funciona en una terminal nueva.
2. Si no funciona, reinstala Tesseract (ver [sección 4](#4-instalar-tesseract-ocr)) asegurándote de agregarlo al PATH.
3. Si prefieres no tocar el PATH del sistema, indica la ruta directamente al inicio de tu script:

   ```python
   import pytesseract
   pytesseract.pytesseract.tesseract_cmd = r"C:\Program Files\Tesseract-OCR\tesseract.exe"
   ```

### El resultado dice `"skipped": 1` (no se generó ningún PDF)

Significa que el OCR no encontró ninguna de las palabras clave esperadas (ej. "DEPOSITO", "Total"). Causas típicas:

- El PDF es una imagen escaneada de baja calidad y el OCR no puede leer el texto con suficiente confianza.
- El banco cambió el diseño de su estado de cuenta y las coordenadas configuradas en `app/config/bank_coordinates.py` ya no apuntan a la columna correcta.

**Cómo diagnosticarlo:** vuelve a ejecutar con `save_csv=True` y revisa si el CSV generado tiene contenido; si sale vacío, el problema es de detección OCR, no de foliado.

### Error `UnsupportedBankError`

El nombre del archivo no contiene ninguno de los bancos soportados. Renombra el archivo (ver [sección 9](#9-cómo-nombrar-tus-archivos-para-que-el-banco-se-detecte-solo)) o pasa `bank_name="..."` manualmente.

### Los folios aparecen desalineados en el PDF final

La coordenada horizontal (`x`) configurada para ese banco no coincide con el ancho real de la columna en tu documento. Ajusta los valores en `app/config/coordinate_folio.py` (busca la entrada del banco correspondiente, claves `x_incomes` / `x_expenses`).

### `python` o `pip` "no se reconoce como un comando"

Python no quedó agregado al PATH del sistema durante la instalación. Reinstala Python marcando la casilla "Add Python to PATH" (Windows), o reinicia la terminal después de instalar.

### El programa tarda mucho en una carpeta grande

Es esperado: el OCR procesa página por página (~2-3 páginas por segundo). Para probar rápido, usa el parámetro `pages="1-5"` sobre un solo archivo antes de correr el lote completo.

---

## 16. Preguntas frecuentes

**¿El programa modifica mis PDFs originales?**
No. Siempre genera una copia nueva con el sufijo `_FOLIADO`. El archivo original queda intacto.

**¿Necesito internet para foliar una vez instalado todo?**
No. Una vez instalados Python, Tesseract y las dependencias, el foliado funciona completamente sin conexión.

**¿Puedo foliar bancos que no están en la lista?**
No de forma automática. Habría que agregar sus coordenadas y palabras clave en `app/config/bank_coordinates.py` y `app/config/bank_target_words.py`. Esto requiere conocimientos de Python y revisar visualmente el PDF del banco nuevo.

**¿Qué pasa si foliar un archivo falla a mitad de un lote grande?**
El programa registra el error en el log y continúa con el siguiente PDF de la carpeta — no se detiene todo el proceso por un solo archivo problemático.

**¿Dónde reporto un problema o pido soporte?**
Revisa primero el archivo de log generado en `logs/` de esa ejecución; casi siempre indica la causa exacta. Si el problema persiste, una lloradita siempre ayuda, respira y tu puedes jajajaja si yo pude desarrollarlo de cero, tu puedes resolver el bug.
