import hashlib
import json
import os
import unittest
import urllib.error
import urllib.request


BASE_URL = os.environ.get(
    "API_BASE_URL",
    "http://127.0.0.1:8000"
)

CORREO_PRUEBA = (
    b"From: pruebas@example.test\r\n"
    b"To: usuario@example.test\r\n"
    b"Subject: Correo de prueba\r\n"
    b"Content-Type: text/plain; charset=utf-8\r\n"
    b"\r\n"
    b"Este es un correo sintetico para pruebas de integracion.\r\n"
)


class PruebasAPIIntegracion(unittest.TestCase):

    @classmethod
    def setUpClass(cls):
        try:
            with urllib.request.urlopen(
                BASE_URL + "/salud",
                timeout=5
            ) as respuesta:
                if respuesta.status != 200:
                    raise RuntimeError(
                        "La API no devolvio HTTP 200."
                    )
        except Exception as error:
            raise RuntimeError(
                "La API no esta disponible en "
                f"{BASE_URL}. Inicia el servicio antes de ejecutar "
                "las pruebas de integracion."
            ) from error

    def crear_multipart(self, contenido, nombre):
        boundary = "----AnalizadorPruebasBoundary"

        cuerpo = (
            f"--{boundary}\r\n"
            f'Content-Disposition: form-data; name="archivo"; '
            f'filename="{nombre}"\r\n'
            "Content-Type: message/rfc822\r\n"
            "\r\n"
        ).encode("utf-8")

        cuerpo += contenido
        cuerpo += f"\r\n--{boundary}--\r\n".encode("ascii")

        return boundary, cuerpo

    def enviar_archivo(self, contenido, nombre):
        boundary, cuerpo = self.crear_multipart(
            contenido,
            nombre
        )

        solicitud = urllib.request.Request(
            BASE_URL + "/analizar-correo",
            data=cuerpo,
            headers={
                "Content-Type":
                    f"multipart/form-data; boundary={boundary}"
            },
            method="POST"
        )

        try:
            with urllib.request.urlopen(
                solicitud,
                timeout=20
            ) as respuesta:
                return respuesta.status, respuesta.read()

        except urllib.error.HTTPError as error:
            return error.code, error.read()

    def test_01_estado_del_servicio(self):
        with urllib.request.urlopen(
            BASE_URL + "/salud",
            timeout=5
        ) as respuesta:
            datos = json.loads(respuesta.read())

        self.assertEqual(respuesta.status, 200)
        self.assertEqual(datos["estado"], "correcto")
        self.assertEqual(datos["version"], "0.2.0")

    def test_02_acepta_correo_valido(self):
        estado, contenido = self.enviar_archivo(
            CORREO_PRUEBA,
            "correo-prueba.eml"
        )

        datos = json.loads(contenido)

        self.assertEqual(estado, 200)
        self.assertEqual(
            datos["nombre_archivo"],
            "correo-prueba.eml"
        )
        self.assertEqual(
            datos["sha256_correo"],
            hashlib.sha256(CORREO_PRUEBA).hexdigest()
        )
        self.assertEqual(
            datos["asunto"],
            "Correo de prueba"
        )

    def test_03_rechaza_extension_incorrecta(self):
        estado, contenido = self.enviar_archivo(
            b"contenido de prueba",
            "archivo.txt"
        )

        self.assertEqual(estado, 400)

        datos = json.loads(contenido)
        self.assertIn("detail", datos)

    def test_04_rechaza_archivo_vacio(self):
        estado, contenido = self.enviar_archivo(
            b"",
            "vacio.eml"
        )

        self.assertEqual(estado, 400)

        datos = json.loads(contenido)
        self.assertIn("detail", datos)

    def test_05_rechaza_archivo_superior_a_5_mb(self):
        contenido_grande = b"A" * (5 * 1024 * 1024 + 1)

        estado, contenido = self.enviar_archivo(
            contenido_grande,
            "grande.eml"
        )

        self.assertEqual(estado, 413)

        datos = json.loads(contenido)
        self.assertIn("detail", datos)


if __name__ == "__main__":
    unittest.main(verbosity=2)
