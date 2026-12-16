# Instalación y despliegue

## Para qué sirve esta guía

Permite recrear el entorno de ejecución en un Linux compatible con Docker. La configuración actual se desarrolló en Fedora y utiliza n8n con red de host, mientras que la API Python se ejecuta en un contenedor con su puerto publicado solo en loopback.

## Requisitos

- Linux con Docker Engine y Docker Compose.
- Ollama instalado en el host.
- Modelo local disponible como `qwen3-4b:latest`.
- Git para clonar el repositorio.
- Puertos locales 5678, 8000 y 11434 disponibles.

La máquina de desarrollo documentada utilizó 8 GB de RAM. El rendimiento de Qwen depende de la RAM disponible, del tamaño del contexto y de otros procesos activos.

## 1. Obtener el proyecto

```bash
git clone <URL_DEL_REPOSITORIO>
cd analizador-phishing-local
```

Sustituye el marcador por la URL del repositorio publicado. No incluyas tokens en la URL.

## 2. Preparar el volumen de n8n

El `compose.yaml` del proyecto declara el volumen `n8n_data` como externo. En una instalación nueva, créalo antes del primer arranque:

```bash
docker volume create n8n_data
```

En una migración de una instalación existente, no crees ni reemplaces el volumen sin comprobar primero qué volumen contiene los datos que deben conservarse.

## 3. Preparar Ollama

Inicia el servicio del host:

```bash
sudo systemctl start ollama
ollama list
curl -fsS http://127.0.0.1:11434/api/tags
```

Comprueba que aparece `qwen3-4b:latest`. El repositorio no distribuye los pesos del modelo. Si el modelo se creó localmente a partir de un GGUF y un Modelfile, documenta ese procedimiento por separado y respeta la licencia del modelo original.

## 4. Validar Compose y construir la API

```bash
docker compose config --quiet
docker compose build analizador
```

La imagen base de Python está fijada por digest en el Dockerfile. Si se actualiza, registra y prueba el nuevo digest de forma deliberada.

## 5. Crear los servicios

```bash
docker compose up -d

docker compose ps
```

La API debe aparecer como `healthy`. n8n debe estar ejecutándose.

## 6. Comprobar los servicios

```bash
curl -fsS http://127.0.0.1:8000/salud
curl -I http://127.0.0.1:5678
curl -fsS http://127.0.0.1:11434/api/tags
```

La API devuelve una respuesta JSON con estado correcto y versión `0.2.0`.

## 7. Importar el workflow

En la interfaz local de n8n, importa `automatizacion/workflow.json`. Revisa los nodos HTTP Request: la API y Ollama deben apuntar a las direcciones locales configuradas. No publiques un workflow exportado con datos de ejecución o valores privados.

Si el archivo JSON todavía no se ha incorporado al repositorio, exporta el workflow desde n8n, inspecciónalo y colócalo en `automatizacion/workflow.json` antes de considerar completa la reproducción.

## Inicio y apagado

Inicio:

```bash
sudo systemctl start docker
sudo systemctl start ollama
cd ~/proyectos/analizador-phishing-local
docker compose up -d
```

Apagado:

```bash
cd ~/proyectos/analizador-phishing-local
docker compose stop
sudo systemctl stop ollama
```

No utilices `docker compose down -v` como método normal de apagado. No elimines el volumen externo `n8n_data`.

## Restauración de n8n

La base de datos/volumen de n8n puede contener workflows, credenciales cifradas y datos de instalación. Una restauración requiere también la clave de cifrado original de n8n si se van a recuperar credenciales. Mantén las copias de respaldo privadas, con permisos restrictivos y fuera de Git.

No publiques archivos `.tar.gz` de respaldos, directorios `.n8n`, bases de datos ni claves de cifrado.
