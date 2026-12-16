import hashlib
import unittest

from analizador.aplicacion.lector_eml import (
    TAMANO_MAXIMO,
    analizar_correo,
    analizar_url,
    normalizar_nombre_archivo,
)


class PruebasLectorEML(unittest.TestCase):
    def test_correo_texto_plano(self):
        correo = (
            b"From: soporte@example.test\r\n"
            b"To: usuario@example.test\r\n"
            b"Subject: Mensaje de prueba\r\n"
            b"Date: Mon, 14 Dec 2026 10:00:00 -0500\r\n"
            b"Content-Type: text/plain; charset=utf-8\r\n"
            b"\r\n"
            b"Este es un correo de prueba.\r\n"
            b"Visita https://example.test/verificacion\r\n"
        )
        resultado = analizar_correo(correo, "prueba.eml")
        self.assertEqual(resultado["remitente"], "soporte@example.test")
        self.assertEqual(resultado["asunto"], "Mensaje de prueba")
        self.assertEqual(resultado["tipo_cuerpo"], "texto_plano")
        self.assertEqual(resultado["sha256_correo"], hashlib.sha256(correo).hexdigest())
        self.assertIn("https://example.test/verificacion", resultado["enlaces"])
        self.assertTrue(resultado["analisis_enlaces"][0]["dominio_reservado_pruebas"])

    def test_correo_html_y_adjunto(self):
        correo = b"""From: remitente@example.test
Subject: Correo multipart
MIME-Version: 1.0
Content-Type: multipart/mixed; boundary="limite"

--limite
Content-Type: text/plain; charset=utf-8

Version de texto del mensaje.

--limite
Content-Type: text/html; charset=utf-8

<html><body>
<p>Mensaje HTML.</p>
<a href="https://example.test/confirmar">Confirmar</a>
</body></html>

--limite
Content-Type: text/plain; name="muestra.txt"
Content-Disposition: attachment; filename="muestra.txt"
Content-Transfer-Encoding: base64

SG9sYQ==

--limite--
"""
        resultado = analizar_correo(correo)
        self.assertEqual(resultado["tipo_cuerpo"], "texto_plano")
        self.assertIn("https://example.test/confirmar", resultado["enlaces"])
        self.assertEqual(len(resultado["adjuntos"]), 1)
        self.assertEqual(resultado["adjuntos"][0]["nombre"], "muestra.txt")
        self.assertFalse(resultado["adjuntos"][0]["procesado"])
        self.assertEqual(resultado["adjuntos"][0]["sha256"], hashlib.sha256(b"Hola").hexdigest())

    def test_correo_adjuntado_no_contamina_cuerpo_principal(self):
        correo = b"""From: remitente@example.test
Subject: Mensaje con correo adjunto
MIME-Version: 1.0
Content-Type: multipart/mixed; boundary="externo"

--externo
Content-Type: text/plain; charset=utf-8

Este es el cuerpo principal.

--externo
Content-Type: message/rfc822
Content-Disposition: attachment; filename="correo-adjunto.eml"

From: atacante@example.test
Subject: CONTENIDO INTERNO DEL ADJUNTO
Content-Type: text/plain; charset=utf-8

Este texto pertenece al correo adjunto.

--externo--
"""
        resultado = analizar_correo(correo)
        self.assertIn("Este es el cuerpo principal.", resultado["cuerpo"])
        self.assertNotIn("CONTENIDO INTERNO DEL ADJUNTO", resultado["cuerpo"])
        self.assertEqual(len(resultado["adjuntos"]), 1)
        self.assertEqual(resultado["adjuntos"][0]["nombre"], "correo-adjunto.eml")
        self.assertFalse(resultado["adjuntos"][0]["procesado"])

    def test_url_oculta_query_y_fragmento(self):
        resultado = analizar_url("https://example.test/login?token=secreto123#sesion")
        self.assertNotIn("secreto123", resultado["url"])
        self.assertNotIn("token=", resultado["url"])
        self.assertTrue(resultado["consulta_presente"])
        self.assertTrue(resultado["fragmento_presente"])
        self.assertTrue(resultado["dominio_reservado_pruebas"])

    def test_url_direccion_ip_y_http(self):
        resultado = analizar_url("http://192.0.2.10/acceso")
        self.assertTrue(resultado["es_ip"])
        self.assertTrue(resultado["indicadores_estructurales"])
        self.assertIn("usa_http_sin_tls", resultado["indicadores_estructurales"])

    def test_url_con_credenciales(self):
        resultado = analizar_url("https://usuario:clave@example.test/login")
        self.assertTrue(resultado["usa_credenciales"])
        self.assertNotIn("usuario", resultado["url"])
        self.assertNotIn("clave", resultado["url"])

    def test_nombre_archivo_windows(self):
        self.assertEqual(normalizar_nombre_archivo(r"C:\\Users\\usuario\\correo.eml"), "correo.eml")

    def test_archivo_vacio(self):
        with self.assertRaises(ValueError):
            analizar_correo(b"")

    def test_archivo_demasiado_grande(self):
        with self.assertRaises(ValueError):
            analizar_correo(b"A" * (TAMANO_MAXIMO + 1))


if __name__ == "__main__":
    unittest.main()
