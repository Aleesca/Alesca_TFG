---
name: consultar-datos
description: Usar cuando una tarea requiera buscar, consultar o justificar información relavante en los .json
---

Los datos de los ámbitos de `data/` están en el almacén canónico SQLite, fuera de Drive; su recuperación y escritura se describen en `docs/almacen-datos.md`. Las rutas con extensión `.json` son identificadores lógicos, no archivos. No los recrees ni intentes abrirlos directamente. Los cálculos deben usar `scripts/infra/almacen_datos.py` para leer y escribir.

Para consultar, usa `scripts/infra/buscar_contexto.py`; su alcance y límites están en `docs/busqueda-contexto.md`. Usa la búsqueda y `--leer IDENTIFICADOR --pointer PUNTERO` para recuperar contexto, condiciones y fuentes. No vuelques el almacén ni los bytes originales al contexto del agente. No hace falta actualizar una caché desde JSON; `gestionar_datos.py verificar` contrasta integridad y huellas.

Para justificar evidencias, recupera el registro y sus condiciones con `--leer RUTA --pointer PUNTERO`. Si supera el límite, concreta el puntero. Las vistas especializadas de emplazamiento de `scripts/infra/consultar_json.py` tienen un contrato distinto, descrito en `specs/SPEC-003-consulta-selectiva-json.md`; no mezcles sus argumentos con los de SQLite.
