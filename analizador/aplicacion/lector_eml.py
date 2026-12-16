from __future__ import annotations

import hashlib
import ipaddress
import re
from email import policy
from email.generator import BytesGenerator
from email.parser import BytesParser
from email.utils import parsedate_to_datetime
from html.parser import HTMLParser
from io import BytesIO
from urllib.parse import urlsplit, urlunsplit

TAMANO_MAXIMO = 5 * 1024 * 1024
LONGITUD_MAXIMA_CUERPO = 20_000
MAXIMO_ENLACES = 100
MAXIMO_PARTES_MIME = 200
MAXIMO_ADJUNTOS = 50
MAXIMA_PROFUNDIDAD_MIME = 20

PATRON_URL = re.compile(r"(?i)\b(?:https?://|www\.)[^\s<>\"']+")
PATRON_SEGMENTO_LARGO = re.compile(r"^[A-Za-z0-9._~%-]{32,}$")

SUFIJOS_DOMINIOS_PRUEBA = (
    ".test",
    ".example",
    ".invalid",
    ".localhost",
)
DOMINIOS_EJEMPLO_RESERVADOS = {
    "example.com",
    "example.net",
    "example.org",
}


class ExtractorHTML(HTMLParser):
    """Extrae texto visible y destinos href sin ejecutar contenido HTML."""

    def __init__(self) -> None:
        super().__init__(convert_charrefs=True)
        self.textos: list[str] = []
        self.enlaces: list[str] = []
        self.profundidad_ignorada = 0

    def handle_starttag(self, etiqueta: str, atributos: list[tuple[str, str | None]]) -> None:
        etiqueta = etiqueta.lower()

        if etiqueta in {"script", "style"}:
            self.profundidad_ignorada += 1
            return

        if self.profundidad_ignorada == 0 and etiqueta == "a":
            atributos_dict = dict(atributos)
            enlace = atributos_dict.get("href")
            if enlace:
                self.enlaces.append(enlace.strip())

    def handle_endtag(self, etiqueta: str) -> None:
        if etiqueta.lower() in {"script", "style"}:
            self.profundidad_ignorada = max(0, self.profundidad_ignorada - 1)

    def handle_data(self, datos: str) -> None:
        if self.profundidad_ignorada == 0:
            self.textos.append(datos)

    def obtener_texto(self) -> str:
        return " ".join(" ".join(self.textos).split())


def obtener_cabeceras(mensaje, nombre: str) -> list[str]:
    return [str(valor).strip() for valor in mensaje.get_all(nombre, [])]


def normalizar_texto(texto: str) -> str:
    texto = texto.replace("\r\n", "\n").replace("\r", "\n")
    texto = texto.replace("\x00", "")
    texto = re.sub(r"[ \t]+\n", "\n", texto)
    texto = re.sub(r"\n{3,}", "\n\n", texto)
    return texto.strip()


def normalizar_nombre_archivo(nombre: str | None) -> str:
    """Devuelve solo el nombre base, sin rutas POSIX ni Windows."""
    valor = str(nombre or "correo.eml").replace("\\", "/")
    valor = valor.split("/")[-1]
    valor = "".join(caracter for caracter in valor if caracter.isprintable())
    valor = valor.strip().strip(".")
    if not valor or valor in {".", ".."}:
        return "correo.eml"
    return valor[:255]


def decodificar_parte(parte) -> str:
    try:
        contenido = parte.get_content()
        if isinstance(contenido, str):
            return contenido
    except Exception:
        # El contenido puede tener un charset desconocido o una codificación inválida.
        pass

    contenido = parte.get_payload(decode=True)
    if contenido is None:
        contenido = parte.get_payload()

    if isinstance(contenido, str):
        return contenido
    if isinstance(contenido, bytes):
        codificacion = parte.get_content_charset() or "utf-8"
        try:
            return contenido.decode(codificacion, errors="replace")
        except LookupError:
            return contenido.decode("utf-8", errors="replace")
    return ""


def es_adjunto(parte) -> bool:
    return (
        parte.get_content_disposition() == "attachment"
        or parte.get_filename() is not None
        or parte.get_content_type() == "message/rfc822"
    )


def iterar_partes_controlado(parte, profundidad: int = 0):
    """Recorre MIME sin descender dentro de adjuntos message/rfc822."""
    if profundidad > MAXIMA_PROFUNDIDAD_MIME:
        return

    yield parte

    if es_adjunto(parte):
        return

    if parte.is_multipart():
        try:
            subpartes = parte.iter_parts()
        except AttributeError:
            subpartes = parte.get_payload() or []

        for subparte in subpartes:
            yield from iterar_partes_controlado(subparte, profundidad + 1)


def obtener_bytes_adjunto(parte) -> bytes:
    carga = parte.get_payload(decode=True)
    if isinstance(carga, bytes):
        return carga

    payload = parte.get_payload()
    if isinstance(payload, list):
        salida = BytesIO()
        generador = BytesGenerator(salida, policy=policy.default)
        for mensaje_adjunto in payload:
            try:
                generador.flatten(mensaje_adjunto)
            except Exception:
                salida.write(str(mensaje_adjunto).encode("utf-8", errors="replace"))
        return salida.getvalue()

    if isinstance(payload, str):
        return payload.encode("utf-8", errors="replace")

    return b""


def extraer_urls(texto: str, enlaces_html: list[str]) -> list[str]:
    encontrados = []

    for enlace in PATRON_URL.findall(texto):
        encontrados.append(enlace.rstrip(".,;:!?)]}"))

    encontrados.extend(enlaces_html)

    resultado = []
    vistos = set()

    for enlace in encontrados:
        enlace = enlace.strip()
        if enlace and enlace not in vistos:
            vistos.add(enlace)
            resultado.append(enlace)
        if len(resultado) >= MAXIMO_ENLACES:
            break

    return resultado


def _sanitizar_segmentos_ruta(ruta: str) -> str:
    segmentos = ruta.split("/")
    seguros = []
    for segmento in segmentos:
        if PATRON_SEGMENTO_LARGO.fullmatch(segmento):
            seguros.append("[segmento_largo_oculto]")
        else:
            seguros.append(segmento)
    return "/".join(seguros)


def analizar_url(enlace: str) -> dict:
    """Describe una URL sin resolver DNS, conectarse ni conservar query/fragment."""
    original = enlace.strip()
    entrada = original if re.match(r"(?i)^[a-z][a-z0-9+.-]*:", original) else f"http://{original}"

    resultado = {
        "url": "[URL no interpretable]",
        "esquema": "",
        "host": "",
        "host_ascii": "",
        "es_ip": False,
        "ip_privada_o_reservada": False,
        "punycode": False,
        "unicode_en_host": False,
        "dominio_reservado_pruebas": False,
        "usa_credenciales": False,
        "puerto": None,
        "puerto_no_estandar": False,
        "consulta_presente": False,
        "cantidad_parametros_consulta": 0,
        "fragmento_presente": False,
        "esquema_no_http": False,
        "indicadores_estructurales": [],
        "reputacion_consultada": False,
        "dns_consultado": False,
        "url_visitada": False,
    }

    try:
        parsed = urlsplit(entrada)
        esquema = parsed.scheme.lower()
        resultado["esquema"] = esquema
        resultado["esquema_no_http"] = esquema not in {"http", "https"}
        resultado["consulta_presente"] = bool(parsed.query)
        resultado["fragmento_presente"] = bool(parsed.fragment)
        if parsed.query:
            resultado["cantidad_parametros_consulta"] = parsed.query.count("&") + 1

        if esquema not in {"http", "https"}:
            resultado["indicadores_estructurales"].append("esquema_distinto_de_http_https")
            resultado["url"] = f"{esquema}:[contenido_omitido]" if esquema else "[referencia_relativa_omitida]"
            return resultado

        host = parsed.hostname or ""
        if not host:
            resultado["indicadores_estructurales"].append("host_ausente")
            resultado["url"] = "[URL sin host]"
            return resultado

        host_normalizado = host.rstrip(".").lower()
        resultado["host"] = host_normalizado
        resultado["usa_credenciales"] = parsed.username is not None or parsed.password is not None
        resultado["unicode_en_host"] = any(ord(c) > 127 for c in host_normalizado)
        resultado["punycode"] = "xn--" in host_normalizado

        try:
            ip_objeto = ipaddress.ip_address(host_normalizado)
            resultado["es_ip"] = True
            resultado["ip_privada_o_reservada"] = (
                ip_objeto.is_private
                or ip_objeto.is_loopback
                or ip_objeto.is_link_local
                or ip_objeto.is_multicast
                or ip_objeto.is_reserved
                or ip_objeto.is_unspecified
            )
            host_ascii = host_normalizado
        except ValueError:
            try:
                host_ascii = host_normalizado.encode("idna").decode("ascii")
            except UnicodeError:
                host_ascii = "[host_idn_no_valido]"

        resultado["host_ascii"] = host_ascii
        resultado["dominio_reservado_pruebas"] = (
            host_normalizado.endswith(SUFIJOS_DOMINIOS_PRUEBA)
            or host_normalizado in DOMINIOS_EJEMPLO_RESERVADOS
            or any(host_normalizado.endswith("." + dominio) for dominio in DOMINIOS_EJEMPLO_RESERVADOS)
        )

        try:
            puerto = parsed.port
        except ValueError:
            puerto = None
            resultado["indicadores_estructurales"].append("puerto_invalido")

        resultado["puerto"] = puerto
        resultado["puerto_no_estandar"] = puerto is not None and puerto not in {80, 443}

        indicadores = resultado["indicadores_estructurales"]
        if esquema == "http":
            indicadores.append("usa_http_sin_tls")
        if resultado["es_ip"]:
            indicadores.append("host_es_direccion_ip")
        if resultado["ip_privada_o_reservada"]:
            indicadores.append("direccion_ip_privada_o_reservada")
        if resultado["punycode"]:
            indicadores.append("host_contiene_punycode")
        if resultado["unicode_en_host"]:
            indicadores.append("host_contiene_unicode")
        if resultado["usa_credenciales"]:
            indicadores.append("url_contiene_credenciales")
        if resultado["puerto_no_estandar"]:
            indicadores.append("puerto_no_estandar")
        if resultado["dominio_reservado_pruebas"]:
            indicadores.append("dominio_reservado_para_pruebas")
        if resultado["consulta_presente"]:
            indicadores.append("url_contiene_parametros_de_consulta_no_mostrados")

        host_para_url = f"[{host_normalizado}]" if ":" in host_normalizado else host_normalizado
        netloc_seguro = host_para_url
        if puerto is not None:
            netloc_seguro = f"{netloc_seguro}:{puerto}"

        ruta_segura = _sanitizar_segmentos_ruta(parsed.path)
        resultado["url"] = urlunsplit((esquema, netloc_seguro, ruta_segura, "", ""))
        return resultado

    except (ValueError, UnicodeError):
        resultado["indicadores_estructurales"].append("url_malformada")
        return resultado


def analizar_correo(contenido: bytes, nombre_archivo: str = "correo.eml") -> dict:
    """Analiza un EML en memoria; no guarda, ejecuta ni visita contenido."""
    if not isinstance(contenido, bytes):
        raise ValueError("El contenido del correo debe ser binario.")
    if not contenido:
        raise ValueError("El archivo está vacío.")
    if len(contenido) > TAMANO_MAXIMO:
        raise ValueError("El archivo supera el límite de 5 MB.")

    nombre_seguro = normalizar_nombre_archivo(nombre_archivo)
    mensaje = BytesParser(policy=policy.default).parsebytes(contenido)

    remitente = str(mensaje.get("From", "")).strip()
    destinatarios = obtener_cabeceras(mensaje, "To")
    asunto = str(mensaje.get("Subject", "")).strip()
    fecha = str(mensaje.get("Date", "")).strip()

    fecha_iso = None
    if fecha:
        try:
            fecha_iso = parsedate_to_datetime(fecha).isoformat()
        except (TypeError, ValueError, OverflowError):
            pass

    partes_texto: list[str] = []
    partes_html: list[str] = []
    textos_html_para_urls: list[str] = []
    enlaces_html: list[str] = []
    adjuntos: list[dict] = []
    advertencias: list[str] = []
    defectos_vistos: set[str] = set()
    cantidad_partes = 0

    for parte in iterar_partes_controlado(mensaje):
        cantidad_partes += 1
        if cantidad_partes > MAXIMO_PARTES_MIME:
            advertencias.append(f"Se alcanzó el límite de {MAXIMO_PARTES_MIME} partes MIME.")
            break

        for defecto in getattr(parte, "defects", []):
            nombre_defecto = defecto.__class__.__name__
            if nombre_defecto not in defectos_vistos:
                defectos_vistos.add(nombre_defecto)
                advertencias.append(f"Defecto MIME: {nombre_defecto}")

        if es_adjunto(parte):
            if len(adjuntos) >= MAXIMO_ADJUNTOS:
                advertencias.append(f"Se alcanzó el límite de {MAXIMO_ADJUNTOS} adjuntos registrados.")
                continue

            carga = obtener_bytes_adjunto(parte)
            adjuntos.append({
                "nombre": normalizar_nombre_archivo(parte.get_filename() or "adjunto_sin_nombre"),
                "tipo": parte.get_content_type(),
                "tamano_bytes": len(carga),
                "sha256": hashlib.sha256(carga).hexdigest(),
                "procesado": False,
            })
            continue

        if parte.is_multipart():
            continue

        tipo = parte.get_content_type()
        if tipo == "text/plain":
            partes_texto.append(decodificar_parte(parte))
        elif tipo == "text/html":
            html = decodificar_parte(parte)
            extractor = ExtractorHTML()
            try:
                extractor.feed(html)
                extractor.close()
            except Exception:
                advertencias.append("No se pudo interpretar completamente una parte HTML.")
            texto_html = extractor.obtener_texto()
            partes_html.append(texto_html)
            textos_html_para_urls.append(texto_html)
            enlaces_html.extend(extractor.enlaces)

    if partes_texto:
        cuerpo = "\n\n".join(partes_texto)
        tipo_cuerpo = "texto_plano"
    elif partes_html:
        cuerpo = "\n\n".join(partes_html)
        tipo_cuerpo = "html"
    else:
        cuerpo = ""
        tipo_cuerpo = "sin_cuerpo"

    cuerpo = normalizar_texto(cuerpo)
    cuerpo_truncado = len(cuerpo) > LONGITUD_MAXIMA_CUERPO
    if cuerpo_truncado:
        cuerpo = cuerpo[:LONGITUD_MAXIMA_CUERPO]

    texto_para_urls = "\n".join([cuerpo, *textos_html_para_urls])
    urls_originales = extraer_urls(texto_para_urls, enlaces_html)
    analisis_enlaces = [analizar_url(url) for url in urls_originales]
    enlaces_seguros = [elemento["url"] for elemento in analisis_enlaces]

    cabeceras = {
        "return_path": obtener_cabeceras(mensaje, "Return-Path"),
        "reply_to": obtener_cabeceras(mensaje, "Reply-To"),
        "received": obtener_cabeceras(mensaje, "Received")[:10],
        "authentication_results": obtener_cabeceras(mensaje, "Authentication-Results"),
        "received_spf": obtener_cabeceras(mensaje, "Received-SPF"),
        "dkim_signature_presente": bool(obtener_cabeceras(mensaje, "DKIM-Signature")),
        "message_id": str(mensaje.get("Message-ID", "")).strip(),
    }

    if not remitente:
        advertencias.append("No se encontró la cabecera From.")
    if not asunto:
        advertencias.append("No se encontró la cabecera Subject.")
    if not cuerpo:
        advertencias.append("No se encontró un cuerpo de texto.")
    if cuerpo_truncado:
        advertencias.append(f"El cuerpo fue limitado a {LONGITUD_MAXIMA_CUERPO} caracteres.")
    if not cabeceras["authentication_results"]:
        advertencias.append(
            "No se encontró Authentication-Results. Este analizador no verifica SPF, DKIM ni DMARC."
        )
    if cabeceras["authentication_results"] or cabeceras["received_spf"] or cabeceras["dkim_signature_presente"]:
        advertencias.append(
            "Las cabeceras de autenticación se extraen como declaraciones del mensaje; no se verifican criptográficamente."
        )

    # Elimina advertencias repetidas manteniendo el orden.
    advertencias = list(dict.fromkeys(advertencias))

    return {
        "nombre_archivo": nombre_seguro,
        "tamano_bytes": len(contenido),
        "sha256_correo": hashlib.sha256(contenido).hexdigest(),
        "remitente": remitente,
        "destinatarios": destinatarios,
        "asunto": asunto,
        "fecha": fecha,
        "fecha_iso": fecha_iso,
        "cabeceras": cabeceras,
        "tipo_cuerpo": tipo_cuerpo,
        "cuerpo": cuerpo,
        "cuerpo_recortado": cuerpo_truncado,
        "enlaces": enlaces_seguros,
        "analisis_enlaces": analisis_enlaces,
        "adjuntos": adjuntos,
        "cantidad_partes_mime": min(cantidad_partes, MAXIMO_PARTES_MIME),
        "advertencias": advertencias,
    }
