from __future__ import annotations

import logging
import unicodedata
from pathlib import Path

from fastapi import FastAPI, File, HTTPException, UploadFile

from analizador.aplicacion.lector_eml import (
    TAMANO_MAXIMO,
    analizar_correo
)


logging.basicConfig(level=logging.INFO)
logger = logging.getLogger("analizador.eml")

MAXIMO_NOMBRE_ARCHIVO = 120


app = FastAPI(
    title="Analizador local de correos",
    description="Servicio local para procesar archivos EML.",
    version="0.2.0"
)


def normalizar_nombre_archivo(nombre: str | None) -> str:
    """
    Obtiene un nombre seguro y sencillo, sin conservar rutas
    procedentes del ordenador del usuario.
    """

    if not nombre:
        raise HTTPException(
            status_code=400,
            detail="El archivo no tiene un nombre válido."
        )

    nombre = unicodedata.normalize("NFC", nombre)

    # Unificar separadores de Windows y Linux.
    nombre = nombre.replace("\\", "/")

    # Conservar únicamente el nombre final.
    nombre = nombre.rsplit("/", 1)[-1]

    # Eliminar caracteres de control.
    nombre = "".join(
        caracter
        for caracter in nombre
        if unicodedata.category(caracter) != "Cc"
    )

    nombre = nombre.strip().strip(".")

    if not nombre:
        raise HTTPException(
            status_code=400,
            detail="El nombre del archivo no es válido."
        )

    if len(nombre) > MAXIMO_NOMBRE_ARCHIVO:
        raise HTTPException(
            status_code=400,
            detail="El nombre del archivo supera el límite permitido."
        )

    if Path(nombre).suffix.lower() != ".eml":
        raise HTTPException(
            status_code=400,
            detail="Solo se permiten archivos con extensión .eml."
        )

    return nombre


@app.get("/salud")
def comprobar_salud():
    return {
        "estado": "correcto",
        "servicio": "analizador-eml",
        "version": "0.2.0"
    }


@app.post("/analizar-correo")
async def recibir_correo(archivo: UploadFile = File(...)):
    nombre = normalizar_nombre_archivo(archivo.filename)

    try:
        # Leer como máximo un byte adicional para detectar exceso.
        contenido = await archivo.read(TAMANO_MAXIMO + 1)

    finally:
        await archivo.close()

    if len(contenido) > TAMANO_MAXIMO:
        raise HTTPException(
            status_code=413,
            detail="El archivo supera el límite permitido de 5 MB."
        )

    if not contenido:
        raise HTTPException(
            status_code=400,
            detail="El archivo está vacío."
        )

    try:
        resultado = analizar_correo(contenido, nombre)

    except ValueError:
        raise HTTPException(
            status_code=400,
            detail="El contenido del archivo no es válido para el análisis."
        )

    except Exception:
        logger.exception("Error interno durante el procesamiento EML.")

        raise HTTPException(
            status_code=500,
            detail="Se produjo un error interno al procesar el correo."
        )

    return resultado
