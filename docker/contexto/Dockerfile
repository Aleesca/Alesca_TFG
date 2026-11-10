FROM python:3.14-slim
WORKDIR /app
COPY scripts/buscar_contexto.py /app/scripts/buscar_contexto.py
COPY scripts/almacen_datos.py /app/scripts/almacen_datos.py
USER 65534:65534
ENTRYPOINT ["python", "/app/scripts/buscar_contexto.py", "--base", "/datos/datos.sqlite"]
