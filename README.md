# Analizador de Phishing Local

**Herramienta local de análisis de correos electrónicos sospechosos mediante Python, FastAPI, n8n, Ollama y Qwen3-4B.**

Este proyecto permite recibir correos electrónicos en formato `.eml`, extraer evidencias técnicas, identificar indicadores relacionados con phishing y generar informes mediante un flujo automatizado con inteligencia artificial ejecutada localmente.

Desarrollado como proyecto práctico de ciberseguridad defensiva, integra procesamiento de correo, desarrollo de API, automatización y modelos de lenguaje locales.

---

## Demostración

Las siguientes capturas muestran la interfaz, el flujo de automatización y los resultados obtenidos con correos electrónicos sintéticos.

### Formulario de análisis

Interfaz utilizada para recibir correos electrónicos en formato `.eml`.

![Formulario de análisis](documentacion/capturas/formulario_inicio.png)

### Flujo de automatización con n8n

Flujo que coordina el procesamiento del correo, la consulta al modelo local, la validación de la respuesta y la generación del informe.

![Workflow de n8n](documentacion/capturas/workflow.png)

### Resultados del análisis

**Correo legítimo simulado**

![Resultado de correo legítimo](documentacion/capturas/resultado_correo_legitimo.png)

**Correo sospechoso simulado**

![Resultado de correo sospechoso](documentacion/capturas/resultado_sospechoso.png)

**Correo de phishing simulado**

![Resultado de correo phishing](documentacion/capturas/resultado_correo_phishing.png)

---

## Características principales

- Recepción de correos electrónicos mediante un formulario de n8n.
- Procesamiento de archivos `.eml` con Python y la biblioteca estándar `email`.
- Extracción de remitente, destinatarios, asunto, fecha, cabeceras y contenido.
- Extracción y análisis estructural de enlaces sin visitarlos.
- Cálculo de hashes SHA-256 del correo y de sus adjuntos.
- Extracción de metadatos de archivos adjuntos sin ejecutarlos.
- Análisis asistido por Qwen3-4B mediante Ollama.
- Validación de la estructura de respuesta del modelo.
- Clasificación en `PHISHING`, `SOSPECHOSO` y `SIN_INDICIOS`.
- Generación de informes HTML con indicadores, explicaciones, acciones recomendadas y limitaciones.
- Gestión de errores en los pasos esenciales del flujo.
- API REST local desarrollada con FastAPI.

## Arquitectura

El proyecto integra tres componentes principales: procesamiento técnico con Python, coordinación mediante n8n e interpretación asistida por inteligencia artificial local.

```text
                         USUARIO
                            |
                            v
                    FORMULARIO N8N
                    127.0.0.1:5678
                            |
                            v
                     ARCHIVO .EML
                            |
                            v
                   API FASTAPI + PYTHON
                    127.0.0.1:8000
                            |
                            v
                  PROCESAMIENTO MIME
                            |
                            v
                EXTRACCIÓN DE EVIDENCIAS
                            |
                            v
                   PREPARACIÓN EN N8N
                            |
                            v
                         OLLAMA
                    127.0.0.1:11434
                            |
                            v
                       QWEN3-4B
                            |
                            v
                VALIDACIÓN DEL RESULTADO
                            |
                            v
                 GENERACIÓN DEL INFORME
                            |
                            v
                     RESULTADO HTML
```

### Responsabilidades de los componentes

| Componente | Responsabilidad |
|---|---|
| Python | Procesamiento MIME y extracción de evidencias. |
| FastAPI | Exposición del servicio mediante HTTP. |
| Docker | Contenerización del analizador. |
| Docker Compose | Gestión de los servicios. |
| n8n | Coordinación de pasos y presentación del resultado. |
| Ollama | Ejecución local del modelo. |
| Qwen3-4B | Interpretación asistida de las evidencias. |
| JavaScript | Preparación de datos, validación y generación del informe. |

## Tecnologías utilizadas

| Tecnología | Aplicación |
|---|---|
| Python 3.12 | Procesamiento de correos y lógica de análisis. |
| FastAPI | Desarrollo de API REST. |
| Uvicorn | Servidor ASGI. |
| Docker | Contenerización. |
| Docker Compose | Gestión de servicios. |
| n8n 3.5.5 | Automatización del flujo. |
| Ollama | Ejecución de inteligencia artificial local. |
| Qwen3-4B | Análisis asistido. |
| JavaScript | Lógica de los nodos Code de n8n. |
| Git | Control de versiones. |

## Clasificaciones

El sistema genera una de las siguientes clasificaciones:

- **PHISHING:** existen evidencias que, consideradas en conjunto, son compatibles con un intento de engaño o suplantación.
- **SOSPECHOSO:** se identifican señales que justifican una revisión adicional, pero no son suficientes para sostener una conclusión más firme.
- **SIN_INDICIOS:** no se encontraron indicadores suficientes con la información disponible.

Una clasificación `SIN_INDICIOS` no garantiza que el correo sea legítimo o seguro. Los resultados deben interpretarse considerando las evidencias y las limitaciones del análisis.

## Estructura del repositorio

```text
analizador-phishing-local/
│
├── analizador/
│   ├── aplicacion/
│   │   ├── __init__.py
│   │   ├── api.py
│   │   └── lector_eml.py
│   │
│   ├── pruebas/
│   │   ├── test_api_integracion.py
│   │   └── test_lector_eml.py
│   │
│   ├── __init__.py
│   ├── Dockerfile
│   └── requirements.txt
│
├── automatizacion/
│   └── workflow.json
│
├── documentacion/
│   ├── capturas/
│   ├── README.md
│   ├── analizador-eml.md
│   ├── api.md
│   ├── arquitectura.md
│   ├── capturas.md
│   ├── desarrollo.md
│   ├── estado-publicacion.md
│   ├── github.md
│   ├── instalacion.md
│   ├── limitaciones.md
│   ├── ollama.md
│   ├── pruebas.md
│   ├── seguridad.md
│   ├── uso.md
│   └── workflow-n8n.md
│
├── ejemplos_de_correo/
│   ├── correo-legitimo-simulado.eml
│   ├── phishing-evidente-simulado.eml
│   └── sospechoso-simulado.eml
│
├── .dockerignore
├── .gitignore
├── compose.yaml
├── LICENSE
└── README.md
```

## Requisitos

El despliegue documentado está orientado a Linux y requiere:

- Docker Engine.
- Docker Compose.
- Ollama instalado en el sistema anfitrión.
- Modelo local `qwen3-4b:latest` disponible en Ollama.
- n8n 3.5.5, según la configuración del proyecto.
- Puertos locales disponibles: `5678`, `8000` y `11434`.

El modelo de inteligencia artificial no está incluido en el repositorio. Su instalación y configuración se explican en la documentación.

## Instalación y ejecución

### 1. Clonar el repositorio

```bash
git clone https://github.com/lesterproo/analizador-phishing-local.git
cd analizador-phishing-local
```

### 2. Iniciar Docker y Ollama

```bash
sudo systemctl start docker
sudo systemctl start ollama
```

Comprobar que el modelo está disponible:

```bash
ollama list
```

Debe aparecer `qwen3-4b:latest`.

### 3. Preparar el volumen de n8n

En una instalación nueva:

```bash
docker volume create n8n_data
```

En una instalación que ya utiliza el volumen `n8n_data`, conserva el volumen existente. No lo reemplaces ni elimines durante una actualización.

### 4. Construir e iniciar los servicios

```bash
docker compose up -d --build
```

Comprobar los servicios:

```bash
docker compose ps
```

### 5. Comprobar la API

El endpoint de salud está disponible localmente en:

`http://127.0.0.1:8000/salud`

Para consultar su respuesta:

```bash
curl http://127.0.0.1:8000/salud
```

### 6. Documentación interactiva de FastAPI

FastAPI genera automáticamente una interfaz Swagger UI para explorar y probar los endpoints.

Está disponible únicamente en el equipo donde se ejecuta el proyecto:

`http://127.0.0.1:8000/docs`

No es un sitio web público ni un enlace accesible desde GitHub.

### 7. Acceder a n8n e importar el workflow

La interfaz de n8n está disponible localmente en:

`http://127.0.0.1:5678`

Importa el archivo:

`automatizacion/workflow.json`

Comprueba las conexiones entre los nodos, guarda y activa el workflow. Para el uso normal utiliza la Production URL local del formulario y no la Test URL.

La configuración utiliza direcciones locales para conectar n8n con FastAPI y Ollama. Consulta las guías de instalación y configuración para conocer los detalles.

## API REST

La API expone los siguientes endpoints:

| Método | Endpoint | Función |
|---|---|---|
| GET | `/salud` | Comprobar el estado del servicio. |
| POST | `/analizar-correo` | Recibir y analizar un archivo `.eml`. |

El endpoint de análisis recibe el archivo mediante `multipart/form-data`, utilizando el campo `archivo`.

La API contempla validaciones de entrada, incluyendo extensión, contenido vacío y tamaño máximo de archivo de 5 MiB.

## Pruebas

La batería registrada durante el desarrollo comprende 14 pruebas:

- 9 pruebas del lector de correos.
- 5 pruebas de integración de la API.

Las pruebas de integración necesitan que la API esté disponible localmente en `127.0.0.1:8000`.

Para ejecutarlas utilizando la misma versión de Python de la imagen del proyecto:

```bash
docker run --rm \
  --network host \
  -v "$PWD:/proyecto:ro,z" \
  -w /proyecto \
  --entrypoint python \
  python:3.12.16-slim-bookworm@sha256:44cf1793efa7c7a476bb0f2cff81443f4a072c90c1cb127e2924933daa3e8c64 \
  -m unittest discover \
  -s /proyecto/analizador/pruebas \
  -t /proyecto \
  -v
```

La opción `:z` del montaje tiene en cuenta SELinux en Fedora. `--network host` permite que las pruebas de integración alcancen la API local.

## Seguridad y privacidad

Se han aplicado distintas medidas para reducir la superficie de exposición del analizador:

- API publicada únicamente en `127.0.0.1:8000`.
- Interfaz de n8n configurada para escuchar en `127.0.0.1`.
- Sistema de archivos raíz del contenedor del analizador en modo de solo lectura.
- Ejecución del analizador con usuario sin privilegios.
- Eliminación de capacidades Linux innecesarias.
- Opción `no-new-privileges`.
- Límites de memoria y procesos para el contenedor.
- Validación de los archivos recibidos.
- Uso de hashes SHA-256 para identificar correos y adjuntos.
- Los adjuntos no se ejecutan y los enlaces no se visitan durante el análisis.

La configuración está pensada para un entorno de laboratorio local, no para exponer directamente el servicio a Internet.

Evita utilizar correos reales con información sensible hasta revisar la política de almacenamiento y retención de ejecuciones de n8n. No publiques datos de usuarios, correos privados, credenciales ni respaldos de la instalación.

## Limitaciones conocidas

El proyecto realiza un análisis preliminar y presenta limitaciones importantes:

- No consulta servicios externos de reputación de dominios o direcciones IP.
- No realiza consultas DNS para comprobar la infraestructura de los enlaces.
- No visita URLs ni analiza su contenido remoto.
- No ejecuta archivos adjuntos ni realiza análisis dinámico en sandbox.
- La interpretación depende de un modelo de lenguaje y puede producir errores.
- Las cabeceras de autenticación extraídas del correo son evidencias declaradas en el mensaje; no constituyen por sí solas una verificación criptográfica independiente.
- Los correos MIME complejos o malformados pueden producir información incompleta.

Por estas razones, el sistema no sustituye un gateway de correo, una plataforma SIEM, un SOC ni una investigación forense.

## Documentación adicional

La carpeta `documentacion/` contiene información detallada sobre los componentes:

- [Arquitectura del sistema](documentacion/arquitectura.md)
- [Instalación y despliegue](documentacion/instalacion.md)
- [Procesamiento de archivos EML](documentacion/analizador-eml.md)
- [API REST](documentacion/api.md)
- [Automatización con n8n](documentacion/workflow-n8n.md)
- [Configuración de Ollama](documentacion/ollama.md)
- [Pruebas](documentacion/pruebas.md)
- [Seguridad y privacidad](documentacion/seguridad.md)
- [Limitaciones](documentacion/limitaciones.md)

## Conocimientos aplicados

Este proyecto permitió trabajar con conceptos y habilidades de:

- Linux y administración de servicios.
- Python y procesamiento de datos MIME.
- Desarrollo de API REST.
- Docker y Docker Compose.
- Automatización de procesos con n8n.
- Integración de modelos de lenguaje locales.
- JavaScript y validación de datos.
- Análisis de correos electrónicos y enlaces.
- Hashes criptográficos e identificación de evidencias.
- Validación de entradas y tratamiento de errores.
- Pruebas unitarias y de integración.
- Documentación técnica y control de versiones con Git.

## Licencia

Este proyecto se publica bajo la licencia MIT. Consulta el archivo `LICENSE` para conocer sus condiciones.

---

**Desarrollado como proyecto práctico de aprendizaje y portafolio en ciberseguridad defensiva.**
