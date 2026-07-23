"""
Procesamiento de un archivo PDF individual en el pipeline de foliado.

Este modulo implementa la funcion processOnePDF(), que ejecuta el pipeline
completo de foliado para un solo documento: deteccion de banco, recorte de
paginas (si aplica), extraccion de coordenadas por OCR, exportacion a CSV
(opcional) e insercion de folios en el PDF final.

Es el bloque de trabajo central invocado por file_processor.py tanto en
modo archivo individual como en modo carpeta.
"""

import logging
from pathlib import Path

from app.OCR.extract_coordinates import extractCoordinates
from app.UtilsApp.UtilsComponents.crop_pages_pdf import cropPagesPDF
from app.Foliator.foliator import insertFolio
from app.utils.bank_detection import detectBankFromFilename
from app.exceptions import (
    PDFNotFoundError,
    UnsupportedBankError,
    NoWordsDetectedError,
    PDFProcessingError,
    FolioInsertionError,
    formatExceptionMessage,
)

logger = logging.getLogger(__name__)


class _PrefixedLoggerAdapter(logging.LoggerAdapter):
    """LoggerAdapter que antepone self.extra['prefix'] a todos los mensajes."""

    def process(self, msg, kwargs):
        return f"{self.extra['prefix']} | {msg}", kwargs


def _extraer_periodo(pdf_path):
    """Deriva año y mes de la ruta del PDF, asumiendo la estructura AÑO/MES/BANCO/archivo.pdf.

    Args:
        pdf_path (Path): Ruta absoluta del PDF.

    Returns:
        tuple[str, str]: (anio, mes) leídos de los nombres de carpeta padre.
            "desconocido" si el PDF no vive bajo esa estructura de carpetas.
    """
    parents = pdf_path.parents
    mes = parents[1].name if len(parents) > 1 else "desconocido"
    anio = parents[2].name if len(parents) > 2 else "desconocido"
    return anio, mes


def _pdf_logger(anio, mes, bank_name, pdf_path):
    """Logger con prefijo fijo 'año | mes | banco | archivo.pdf' en cada línea.

    Args:
        anio (str): Año procesado (carpeta abuela del PDF).
        mes (str): Mes procesado (carpeta padre del PDF).
        bank_name (str | None): Banco detectado/especificado, o None si aún no se resuelve.
        pdf_path (Path): Ruta del PDF.

    Returns:
        logging.LoggerAdapter: Adapter que antepone el prefijo a todos los niveles (info/debug/warning/error).
    """
    prefix = f"{anio} | {mes} | {bank_name or 'desconocido'} | {pdf_path.name}"
    return _PrefixedLoggerAdapter(logger, {"prefix": prefix})


def processOnePDF(
    pdf_path,
    pages="all",
    folio_start=1,
    bank_name=None,
    save_csv=False,
    output_folder=None,
    tipo_foliado="ingreso",
    comissions=True,
):
    """
    Procesa un único archivo PDF aplicando el pipeline completo de foliado.

    Pipeline:
        1. Detectar banco (si no se proporciona)
        2. Recortar páginas (opcional)
        3. Extraer coordenadas mediante OCR
        4. Validar que se detectaron palabras
        5. Guardar CSV con coordenadas (solo si save_csv=True)
        6. Insertar folios en el PDF

    Args:
        pdf_path (Path): Ruta del archivo PDF a procesar.
        pages (str): Rango de páginas ("3-10" o "all").
        folio_start (int): Número inicial de folio.
        bank_name (str, optional): Nombre del banco. Si no se proporciona,
                                   se detecta automáticamente del nombre del archivo.
        save_csv (bool, optional): Si True, guarda CSV con coordenadas. Por defecto False.
        output_folder (Path, optional): Carpeta donde guardar PDF foliado. Si None, usa carpeta original.
        tipo_foliado (str, optional): Tipo de foliado: "ingreso" o "egreso". Por defecto "ingreso".

    Returns:
        str: Ruta del PDF foliado si fue exitoso, None si falló.

    Raises:
        ValueError: Si el banco no es soportado.
        FileNotFoundError: Si el archivo no existe.
    """
    anio, mes = _extraer_periodo(pdf_path)
    log = _pdf_logger(anio, mes, bank_name, pdf_path)

    try:
        # Validar existencia del archivo
        if not pdf_path.exists():
            raise PDFNotFoundError(
                "Archivo PDF no encontrado", details={"pdf_path": str(pdf_path)}
            )

        # PASO 0: Detectar banco automáticamente si no se proporciona
        if bank_name is None:
            bank_name = detectBankFromFilename(pdf_path)
            log = _pdf_logger(anio, mes, bank_name, pdf_path)
            log.info(f"✅ Banco detectado automáticamente: {bank_name}")
        else:
            # Normalizar nombre del banco proporcionado
            bank_name = bank_name.strip().lower()
            log = _pdf_logger(anio, mes, bank_name, pdf_path)

        # PASO 1: Recortar páginas si es necesario
        if pages != "all":
            log.info(f"✂️ Recortando páginas: {pages}")
            pdf_to_process = cropPagesPDF(str(pdf_path), pages)
        else:
            pdf_to_process = str(pdf_path)

        # PASO 2: Extraer coordenadas mediante OCR
        log.info(f"🔍 Aplicando OCR | Tipo: {tipo_foliado}")

        # Obtener configuración de skip_first_page desde orchestrator_config
        from app.config.orchestrator_config import BankDefaults

        skip_first_page = BankDefaults.get_default(bank_name, "skip_first_page", False)
        invert_folio = BankDefaults.get_default(bank_name, "invert_folio", False)
        log.debug(f"⚙️ Configuración skip_first_page: {skip_first_page}")
        log.debug(f"⚙️ Configuración invert_folio: {invert_folio}")

        df_coordinates = extractCoordinates(
            pdf_to_process,
            folio_start=folio_start,
            bankName=bank_name,
            tipo_foliado=tipo_foliado,
            skip_first_page=skip_first_page,
            invert_folio=invert_folio,
            comissions=comissions,
        )

        # PASO 3: Validar resultados
        if df_coordinates.empty or len(df_coordinates) == 0:
            raise NoWordsDetectedError(
                "No se detectaron palabras objetivo para foliar",
                details={
                    "pdf_path": str(pdf_path),
                    "bank_name": bank_name,
                    "pages": pages,
                },
            )

        # PASO 4: Guardar CSV (solo si save_csv=True)
        if save_csv:
            csv_name = pdf_path.stem + "_coordenadas.csv"
            csv_output_folder = output_folder if output_folder else pdf_path.parent
            csv_path = csv_output_folder / csv_name
            df_coordinates.to_csv(csv_path, index=False, encoding="utf-8-sig")
            log.info(f"💾 Coordenadas guardadas: {csv_name}")
        else:
            log.debug("⏭️ Generación de CSV desactivada")

        # PASO 5: Insertar folios
        log.info(f"📝 Insertando {len(df_coordinates)} folios ({tipo_foliado})...")
        pdf_final = insertFolio(
            pdf_to_process,
            df_coordinates,
            bank_name,
            output_folder=output_folder,
            tipo_foliado=tipo_foliado,
        )
        log.info(f"✅ PDF foliado generado: {Path(pdf_final).name}")
        log.info(f"📂 Ruta completa: {Path(pdf_final).absolute()}")

        return pdf_final

    except NoWordsDetectedError as e:
        log.warning(
            f"⚠️ No se detectaron palabras objetivo (páginas: {pages}) — "
            f"no se generará archivo foliado."
        )
        return None

    except (UnsupportedBankError, PDFNotFoundError) as e:
        log.error(f"❌ {formatExceptionMessage(e)}")
        return None

    except (PDFProcessingError, FolioInsertionError) as e:
        log.error(f"❌ Error procesando: {formatExceptionMessage(e)}")
        return None

    except Exception as e:
        log.error(f"❌ Error inesperado procesando: {e}")
        return None
