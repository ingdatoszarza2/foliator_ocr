"""
Procesamiento de archivos PDF individuales.

⚠️ ARCHIVO LEGACY / NO USADO: la version vigente es app/pdf_processor.py
(snake_case), importada por app/utils/file_processor.py. Este archivo no
soporta `comissions` ni `invert_folio` y no debe usarse para nuevo codigo.
Conservar solo como referencia historica o eliminar en una limpieza futura.
"""

import logging
from pathlib import Path

from app.OCR.extractCoordinates import extractCoordinates
from app.UtilsApp.UtilsComponents.cropPagesPDF import cropPagesPDF
from app.Foliator.foliator import insertFolio
from app.utils.bankDetection import detectBankFromFilename
from app.exceptions import (
    PDFNotFoundError,
    UnsupportedBankError,
    NoWordsDetectedError,
    PDFProcessingError,
    FolioInsertionError,
    formatExceptionMessage,
)

logger = logging.getLogger(__name__)


def processOnePDF(
    pdf_path,
    pages="all",
    folio_start=1,
    bank_name=None,
    save_csv=False,
    output_folder=None,
    tipo_foliado="ingreso",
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
    logger.info(f"📄 Procesando: {pdf_path.name}")

    try:
        # Validar existencia del archivo
        if not pdf_path.exists():
            raise PDFNotFoundError(
                "Archivo PDF no encontrado", details={"pdf_path": str(pdf_path)}
            )

        # PASO 0: Detectar banco automáticamente si no se proporciona
        if bank_name is None:
            logger.info("🤖 Banco no especificado, iniciando detección automática...")
            bank_name = detectBankFromFilename(pdf_path)
        else:
            # Normalizar nombre del banco proporcionado
            bank_name = bank_name.strip().lower()
            logger.info(f"🏦 Banco especificado manualmente: {bank_name}")

        # PASO 1: Recortar páginas si es necesario
        if pages != "all":
            logger.info(f"✂️ Recortando páginas: {pages}")
            pdf_to_process = cropPagesPDF(str(pdf_path), pages)
        else:
            pdf_to_process = str(pdf_path)

        # PASO 2: Extraer coordenadas mediante OCR
        logger.info(
            f"🔍 Aplicando OCR con configuración de banco: {bank_name} | Tipo: {tipo_foliado}"
        )

        # Obtener configuración de skip_first_page desde orchestrator_config
        from app.config.orchestratorConfig import BankDefaults

        skip_first_page = BankDefaults.get_default(bank_name, "skip_first_page", False)
        logger.debug(
            f"⚙️ Configuración skip_first_page para {bank_name}: {skip_first_page}"
        )

        df_coordinates = extractCoordinates(
            pdf_to_process,
            folio_start=folio_start,
            bankName=bank_name,
            tipo_foliado=tipo_foliado,
            skip_first_page=skip_first_page,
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
            logger.info(f"💾 Coordenadas guardadas: {csv_name}")
        else:
            logger.debug("⏭️ Generación de CSV desactivada")

        # PASO 5: Insertar folios
        logger.info(f"📝 Insertando {len(df_coordinates)} folios ({tipo_foliado})...")
        pdf_final = insertFolio(
            pdf_to_process,
            df_coordinates,
            bank_name,
            output_folder=output_folder,
            tipo_foliado=tipo_foliado,
        )
        logger.info(f"✅ PDF foliado generado: {Path(pdf_final).name}")
        logger.info(f"📂 Ruta completa: {Path(pdf_final).absolute()}\n")

        return pdf_final

    except NoWordsDetectedError as e:
        logger.warning(
            f"⚠️ No se detectaron palabras objetivo en: {pdf_path.name}\n"
            f"   Banco: {bank_name} | Páginas: {pages}\n"
            f"   ❌ No se generará archivo foliado."
        )
        return None

    except (UnsupportedBankError, PDFNotFoundError) as e:
        logger.error(f"❌ {formatExceptionMessage(e)}")
        return None

    except (PDFProcessingError, FolioInsertionError) as e:
        logger.error(
            f"❌ Error procesando {pdf_path.name}: {formatExceptionMessage(e)}"
        )
        return None

    except Exception as e:
        logger.error(f"❌ Error inesperado procesando {pdf_path.name}: {e}")
        return None
