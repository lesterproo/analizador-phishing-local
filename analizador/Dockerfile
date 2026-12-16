FROM python:3.12.16-slim-bookworm@sha256:44cf1793efa7c7a476bb0f2cff81443f4a072c90c1cb127e2924933daa3e8c64

ENV PYTHONDONTWRITEBYTECODE=1
ENV PYTHONUNBUFFERED=1

WORKDIR /app

RUN addgroup --system analizador \
    && adduser --system --ingroup analizador analizador

COPY analizador/requirements.txt /app/requirements.txt

RUN pip install \
    --no-cache-dir \
    --disable-pip-version-check \
    -r /app/requirements.txt

COPY --chown=analizador:analizador \
    analizador/__init__.py /app/analizador/__init__.py

COPY --chown=analizador:analizador \
    analizador/aplicacion/ /app/analizador/aplicacion/

USER analizador

EXPOSE 8000

HEALTHCHECK --interval=30s --timeout=3s --start-period=5s --retries=3 \
    CMD python -c "import urllib.request; urllib.request.urlopen('http://127.0.0.1:8000/salud', timeout=2)" || exit 1

CMD ["uvicorn", "analizador.aplicacion.api:app", "--host", "0.0.0.0", "--port", "8000"]
