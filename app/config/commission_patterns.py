"""
Patrones de deteccion de comisiones bancarias por banco.

Este modulo define dos colecciones complementarias para identificar si una
descripcion de transaccion corresponde a una comision bancaria:

    BANK_PATTERNS : Expresiones regulares precisas por banco. Permiten
                    detectar variaciones de formato (espacios, puntos, etc.)
                    que el OCR puede introducir al leer el texto del PDF.

    BANK_KEYWORDS : Palabras clave o frases fijas por banco. Se comparan
                    como subcadena despues de normalizar el texto (sin
                    acentos, en mayusculas).

Ambas colecciones se usan en is_commission() (foliation_from_index.py):
    - Si la descripcion contiene alguna keyword -> es comision.
    - Si la descripcion coincide con algun patron regex -> es comision.

Cuando se detecta una comision, el folio asignado es "C" en lugar de
un numero secuencial, y el contador de folios no se incrementa.

Palabras clave por banco:
    BBVA      : COMISION VENTAS DEBITO / CREDITO, IVA COM VENTAS DEBITO / CREDITO
    Santander : COBRO POR TASA DE DESCUENTO, COBRO IVA AFIL
    Banorte   : COM MEMB P.M. (membresia persona moral 1024),
                COMISION ORDEN DE PAGO SPEI, I.V.A. ORDEN DE PAGO SPEI
    Coppel    : RETENCION ISR, IVA COMISIONES EMPRESANET,
                COMISION X ANUALIDAD SERVICIO EMPRESANET

Trazabilidad:
    Utilizado por:
        - is_commission() en OCR/foliation_from_index.py
            Recibe la descripcion de la transaccion y el nombre del banco.
            Evalua keywords primero (O(n)), luego patrones regex (O(n*m)).

Notes:
    - Agregar nuevos patrones solo si las keywords no son suficientes.
    - Las keywords son case-insensitive despues de normalizacion NFD.
    - Los patrones regex usan flags re.IGNORECASE en la evaluacion.
"""

BANK_PATTERNS = {
    "bbva": {
        "comision_ventas_debito": r"COMISION\s+VENTAS\s+DEBITO",
        "iva_com_ventas_debito": r"IVA\s+COM\.?\s+VENTAS\s+DEBITO",
        "comision_ventas_credito": r"COMISION\s+VENTAS\s+CREDITO",
        "iva_com_ventas_credito": r"IVA\s+COM\.?\s+VENTAS\s+CREDITO",
        # BBVA 4003
        "W## COM TRANSACCIONES BNTC": r"^W\d+\s*COM\s*TRANSACCIONES?\s*BNTC$",
        "W## IVA COM TRANSACCIONE BNTC": r"^W\d+\s*IVA\s*COM\s*TRANSACCIONE?S?\s*BNTC$",
        "W## COM SERV BANCOMER NET CAS": r"^W\d+\s*COM\s*SERV\s*BANCOMER\s*NET\s*CAS$",
        "W## IIVA COM SERVICIOS BNTC": r"^W\d+\s*I?IVA\s*COM\s*SERVICIOS?\s*BNTC$",
        "W## IVA COM SERVICIOS BNTC": r"^W\d+\s*I?IVA\s*COM\s*SERVICIOS?\s*BNTC$",
        "A## COM.REPOSICION DE TARJETA": r"^A\d+\s*COM\.?\s*REPOSICION\s*DE\s*TARJETA$",
        "A## IVA COMISION REPOSICION": r"^A\d+\s*IVA\s*COMISION\s*REPOSICION$",
        # BBVA 4003 (sin W o A al inicio)
        "COM TRANSACCIONES BNTC": r"^COM\s*TRANSACCIONES?\s*BNTC$",
        "IVA COM TRANSACCIONE BNTC": r"^IVA\s*COM\s*TRANSACCIONE?S?\s*BNTC$",
        "COM SERV BANCOMER NET CAS": r"^COM\s*SERV\s*BANCOMER\s*NET\s*CAS$",
        "IIVA COM SERVICIOS BNTC": r"^I?IVA\s*COM\s*SERVICIOS?\s*BNTC$",
        "COM.REPOSICION DE TARJETA": r"^COM\.?\s*REPOSICION\s*DE\s*TARJETA$",
        "IVA COMISION REPOSICION": r"^IVA\s*COMISION\s*REPOSICION$",
        # bbva 0912
        "CUOTA TRANSACCION EXITOSA": r"CUOTA\s*TRANSACCI[OÓ]N\s*EXITOSA",
        "IVA TRANSACCION EXITOSA": r"IVA\s*TRANSACCI[OÓ]N\s*EXITOSA",
        "V## IVA TRANSACCION EXITOSA": r"^V\d+\s*IVA\s*TRANSACCI[OÓ]N\s*EXITOSA",
    },
    "santander": {
        "cobro_tasa_descuento": r"COBRO\s+POR\s+TASA\s+DE\s+DESCUENTO",
        "cobro_por_tasa_descuento": r"COBRO\s+POR\s+TASA\s+DE\s+DESCUENTO",
        "cobro_portasa_descuento": r"COBRO\s+PORTASA\s+DE\s+DESCUENTO",
        "cobro_iva_afil": r"COBRO\s+IVA\s+AFIL",
        "renta_terminal_punto_DEVENTA": r"RENTA\s+TERMINAL\s+PUNTO\s+DE\s+VENTA",
        "COM TRANSF INTERNAS ENLACE TRANSFERENCIAS": r"^COM\s*TRANSF\s*INTERNAS\s*ENLACE\s*TRANSFERENCIAS$",
        "I V A TRANSFERENCIAS": r"^I\s*[VY]\s*A\s*TRANSFERENCIAS$",
        "COMISION TRANSFERENCIA SPEI TIB MISMO DIA": r"^COMISION\s*TRANSFERENCIA\s*SPEI\s*TIB\s*MISMO\s*DIA$",
        "I V A TIB MISMO DIA": r"^I\s*[VY]\s*A\s*TIB\s*MISMO\s*DIA$",
        "COMISION CONSULTA ENLACE CONSULTAS": r"^COMISION\s*CONSULTA\s*ENLACE\s*CONSULTAS$",
        "I V A CONSULTAS": r"^I\s*[VY]\s*A\s*CONSULTAS$",
        "COM MEMBRESIA CUENTA E PYME OCT 2023": r"^COM\s*MEBRESIA\s*CUENTA\s*E\s*PYME\s*OCT\s*2023$",
        "COM MEMBRESIA CUENTA E PYME OCT 20##": r"^COM\s+MEMBRESIA\s+CUENTA\s+E\s+PYME\s+[A-Z]{3}\s+20\d{2}$",
        "I V A POR COMISION": r"^I\s*[VY]\s*A\s*POR\s*COMISION$",
        "CUOTA AFILIACION TPV": r"^CUOTA\s*AFILIACION\s*TP[VY]",
        "CUOTA AFILIACION TPY": r"^CUOTA\s*AFILIACION\s*TP[VY]",
        "I V A OCT 2023": r"^I\s*[VY]\s*A\s*OCT\s*2023$",
        "I V A OCT 20##": r"^I\s*[VY]\s*A\s+[A-Z]{3}\s+20\d{2}$",
        "I V A POR COMISION (dup)": r"^I\s*[VY]\s*A\s*POR\s*COMISION$",
        "COMISTON CERTIFICACION CHEQUE": r"COMIS[TI]ON\s+CERTIFICACION",
    },
    "banorte": {
        "com_membresia_pm": (
            r"COM\s+MEMB\s+P\.?M\.?\s+" r"COMISION\s+MEMBRESIA\s+P\.?\s+MORAL\s+1024"
        ),
        "iva_com_membresia_pm": (
            r"I\.?V\.?A\.?\s+COM\s+MEMB\s+P\.?M\.?\s+"
            r"COMISION\s+MEMBRESIA\s+P\.?\s+MORAL\s+1024"
        ),
        "comision_orden_spei": (
            r"COMISION\s+ORDEN\s+DE\s+PAGO\s+SPE[IL1]\s+REFERENCIA:?"
        ),
        "iva_orden_spei": (
            r"[I1]\.?V\.?A\.?\s+ORDEN\s+DE\s+PAGO\s+SPE[IL1]\s+REFERENCIA:?"
        ),
        "RENTA MENSUAL": r"^RENTA\s*MENSUAL$",
        "I.V.A. COMISION": r"^I\.?\s*V\.?\s*A\.?\s*COMISION$",
        "COMISION ORDEN DE PAGO SPEI REFERENCIA": r"^COMISION\s*ORDEN\s*DE\s*PAGO\s*SPEI\s*REFERENCIA$",
        "I.V.A. ORDEN DE PAGO SPEI REFERENCIA": r"^I\.?\s*V\.?\s*A\.?\s*ORDEN\s*DE\s*PAGO\s*SPEI\s*REFERENCIA$",
        "COM MEMB P.M . COMISION MEMEBRESIA P.MORAL": r"^COM\s*MEMB\s*P\.?\s*M\.?\s*\.?\s*COMISION\s*MEMEBRESIA\s*P\.?\s*MORAL$",
        "IVA COM MEB P.M. COMISION MEMBRESIA P. MORAL": r"^IVA\s*COM\s*MEB\s*P\.?\s*M\.?\s*COMISION\s*MEMBRESIA\s*P\.?\s*MORAL$",
        "VENTAS DEBITO": r"^VENTAS\s*DEBITO$",
        "V## VENTAS DEBITO": r"^V\d+\s*VENTAS\s*DEBITO$",
        "COMISION VENTAS DEBITO": r"^COMISION\s*VENTAS\s*DEBITO$",
        "V## COMISION VENTAS DEBITO": r"^V\d+\s*COMISION\s*VENTAS\s*DEBITO$",
        "ORDEN DE PAGO SPEI (sin prefijo)": r"^ORDEN\s*DE\s*PAGO\s*SPE[IL1]",
        "1.V.A. ORDEN DE PAGO SPEI": r"^[I1]\.?\s*V\.?\s*A\.?\s*ORDEN\s*DE\s*PAGO\s*SPE[IL1]",
        "COMISTON CERTIFICACION": r"COMIS[TI]ON\s+CERTIFICACION",
        "I V A CONSULTAS": r"^I\s*[VY]\s*A\s*CONSULTAS$",
    },
    # # Por si se echan para atras
    # "coppel": {
    #     "iva_comisiones_empresanet": (
    #         r"IVA\s+COMISIONES\s+IVA\s+COMISION\s+"
    #         r"X\s+ANUALIDAD\s+SERV(?:ICIO)?\s+EMPRESANET"
    #     ),
    #     "comision_empresanet": (
    #         r"COMISION\s+X\s+ANUALIDAD\s+" r"SERV(?:ICIO)?\s+EMPRESANET"
    #     ),
    # },
}
#

BANK_KEYWORDS = {
    "bbva": [
        "COMISION VENTAS DEBITO",
        "IVA COM VENTAS DEBITO",
        "COMISION VENTAS CREDITO",
        "IVA COM VENTAS CREDITO",
        "CUOTA TRANSACCION EXITOSA",
        "IVA TRANSACCION EXITOSA",
    ],
    "santander": [
        "COBRO POR TASA DE DESCUENTO",
        "COBRO IVA AFIL",
    ],
    "banorte": [
        "COMISION MEMBRESIA",
        "COMISION ORDEN DE PAGO SPEI",
        "IVA ORDEN DE PAGO SPEI",
    ],
    "coppel": [
        "RETENCION ISR",
        "IVA COMISIONES",
        "COMISION X ANUALIDAD",
        "EMPRESANET",
    ],
}
