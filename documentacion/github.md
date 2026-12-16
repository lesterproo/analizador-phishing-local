# Publicación en GitHub

## Objetivo

Publicar el código y la documentación necesarios para comprender y reconstruir el proyecto, sin publicar datos locales, secretos, correos reales ni estado privado de n8n.

## Archivos públicos esperados

- Código Python y pruebas.
- Dockerfile, compose.yaml y requirements.txt.
- README y documentación Markdown.
- Muestras EML sintéticas.
- Workflow JSON saneado y exportado desde la instalación real.
- Capturas revisadas.

## Archivos que no deben publicarse

- `.env` o archivos con secretos.
- Backups `.tar.gz` de n8n o del proyecto.
- Volumen `n8n_data`, base SQLite, directorio `.n8n` o credenciales cifradas.
- Exportaciones de ejecuciones con datos de correos.
- Correos reales, adjuntos privados y resultados que permitan identificar personas.
- URLs de Test URL con firmas temporales.
- Claves, contraseñas y tokens.

## Revisión de Git

Desde la raíz del proyecto:

```bash
git status --short
git diff --check
```

Inspecciona los archivos que se van a añadir. No uses `git add .` hasta revisar el contenido del directorio.

Ejemplo de preparación controlada:

```bash
git add README.md .gitignore .dockerignore compose.yaml analizador automatizacion documentacion ejemplos_de_correo

git diff --cached --stat
git diff --cached
```

Si existe cualquier dato privado, retíralo antes del commit. Verifica que `automatizacion/workflow.json` es una exportación saneada del workflow real.

## Crear el repositorio y publicar

Opción mediante Git local:

```bash
git init
git branch -M main
git add <archivos-revisados>
git diff --cached --check
git commit -m "Publica versión inicial del analizador de phishing local"
git remote add origin <URL_DEL_REPOSITORIO>
git push -u origin main
```

Si el repositorio ya existe, no vuelvas a ejecutar `git init` ni agregues un remoto duplicado. Comprueba primero:

```bash
git remote -v
git status --short
```

## Visibilidad

Un repositorio público facilita mostrar el portafolio, pero solo debe hacerse después de revisar todos los archivos e historial. Si un secreto se ha cometido alguna vez, eliminarlo del último commit no basta: hay que revocarlo y limpiar el historial.

## Release

Etiqueta `v1.0.0` únicamente cuando:

- la API y las pruebas están verificadas;
- el workflow real se ha exportado, saneado e importado en una instancia limpia;
- el despliegue se ha comprobado después de reiniciar;
- el README y las guías describen el comportamiento real;
- no quedan secretos ni datos personales en el árbol ni en el historial.
