# Seguridad y privacidad

## Principio de diseño

El proyecto es un laboratorio local. Los servicios deben permanecer enlazados a `127.0.0.1` y no deben exponerse a la LAN o a Internet como parte de esta configuración.

## Datos que nunca deben publicarse

- Correos reales (`.eml`) y sus adjuntos.
- Nombres, direcciones, asuntos o cuerpos de mensajes reales.
- Tokens, contraseñas, claves API y archivos `.env`.
- Base de datos de n8n, volumen `n8n_data` y backups.
- Claves de cifrado de n8n.
- URLs Test/Production que incluyan firmas o tokens.
- Salidas de ejecución que contengan datos de correos.
- Capturas con rutas personales o identificadores privados innecesarios.

## Tratamiento del correo

El correo es entrada no confiable. No se abre ningún enlace, no se descarga su destino y no se ejecuta ningún adjunto. El lector procesa bytes y metadatos. El informe debe evitar reflejar HTML activo del mensaje original.

## URLs

El análisis estructural no es una consulta de reputación. No se hace DNS, HTTP GET ni navegación. Los parámetros, fragmentos y segmentos sensibles deben ocultarse cuando se generen evidencias para el modelo o el informe.

## Autenticación de correo

Las cabeceras SPF, DKIM y DMARC se consideran declaraciones extraídas del mensaje. No se realizan verificaciones criptográficas ni consultas DNS independientes.

## Retención de n8n

Antes de publicar, comprueba que el workflow no almacena datos de ejecuciones exitosas, fallidas o manuales si no es estrictamente necesario. La configuración debe revisarse en la instalación real; esta guía no sustituye una inspección de los ajustes de n8n.

## Git y revisión previa

Antes de cada commit:

```bash
git status --short
git diff --cached --stat
git diff --cached
```

Busca posibles secretos y archivos privados. Herramientas como Gitleaks pueden ayudar, pero sus resultados también deben revisarse manualmente. Nunca subas un secreto pensando que luego bastará con borrarlo: Git conserva el historial.

## `.gitignore`

El `.gitignore` del repositorio debe excluir, como mínimo, `.env`, archivos de respaldo, bases de datos, volúmenes locales, cachés, logs, directorios privados y carpetas del editor. No ignores todos los `.eml` indiscriminadamente si el proyecto necesita incluir muestras sintéticas; separa claramente los ejemplos públicos de los correos privados.
