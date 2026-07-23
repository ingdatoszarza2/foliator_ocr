"""Paquete principal del sistema de foliado OCR (Sistema de Foliado Automatico con OCR).

Submodulos:
    OCR/       : Motor de extraccion de coordenadas via Tesseract OCR.
    Foliator/  : Insercion de folios en el PDF final.
    UtilsApp/  : Utilidades de recorte, dibujo de rectangulos y renombrado.
    config/    : Configuracion centralizada (coordenadas, palabras clave, logging).
    utils/     : Utilidades de orquestacion (validacion de rutas, deteccion de
                 banco, logging del orquestador, procesamiento de archivos).

Punto de entrada publico: app.smart_orchestrator.orchestrate().
"""
