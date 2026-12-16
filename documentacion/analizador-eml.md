# Procesador de correo EML

## Para qué sirve

`lector_eml.py` convierte un archivo EML en una estructura JSON de evidencias que puede ser procesada por la API y enviada a n8n.

## Qué extrae

- Nombre y tamaño del archivo.
- SHA-256 del EML original.
- Remitente, destinatarios, asunto y fecha.
- Cabeceras técnicas seleccionadas.
- Tipo y cuerpo del mensaje.
- Indicador de truncamiento cuando se aplica el límite del cuerpo.
- Número de partes MIME procesadas.
- Enlaces extraídos y características estructurales.
- Metadatos de adjuntos y sus hashes.
- Advertencias por información ausente o defectos detectados.

## Cómo se utiliza

La API recibe los bytes del archivo y llama a `analizar_correo(contenido, nombre)`. El lector no necesita guardar el correo en disco para extraer la información.

## URL: análisis estructural, no reputación

El análisis de enlaces identifica propiedades como esquema, host, dirección IP, puerto, Punycode, Unicode, dominio reservado de prueba y presencia de credenciales o parámetros. La implementación no debe visitar URLs, resolver DNS ni consultar servicios de reputación. Un indicador estructural no demuestra por sí solo que un enlace sea malicioso.

Los parámetros de consulta, fragmentos y otros segmentos potencialmente sensibles deben redactarse en las salidas destinadas a usuario o a IA. No copies tokens de URL a logs ni capturas.

## Adjuntos

Se registran nombre, tipo, tamaño y SHA-256. `procesado: false` significa que el contenido no se ejecuta ni se analiza como programa. Un hash identifica el contenido, pero no demuestra que sea benigno o malicioso.

## Cabeceras de autenticación

`Authentication-Results`, `Received-SPF` y la presencia de `DKIM-Signature` se extraen como datos del mensaje. El proyecto no hace validación criptográfica de DKIM ni verifica SPF/DMARC consultando el dominio emisor. Las cabeceras presentes dentro de un EML pueden no ser confiables.

## Recrear y probar

Las dependencias de procesamiento MIME proceden principalmente de la biblioteca estándar de Python. Ejecuta las pruebas del paquete con la versión de Python fijada por el proyecto; consulta [Pruebas](pruebas.md).
