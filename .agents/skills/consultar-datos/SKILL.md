---
name: consultar-datos
description: Usar cuando una tarea requiera buscar, consultar o justificar información relavante en los .json
---

Para localizar datos de `data/` y `results/`, usa `scripts/buscar_contexto.py`; su alcance y límites están en `docs/busqueda-contexto.md`. No abras ni vuelques los JSON directamente al contexto del agente. Usa la búsqueda y `--leer RUTA --pointer PUNTERO` para recuperar contexto, condiciones y fuentes desde SQLite. Después de actualizar, `--solo-base` consulta sin abrir originales; es una instantánea sin comprobar vigencia. Los cálculos Python pueden seguir procesando los originales internamente.

Para justificar evidencias, recupera el registro y sus condiciones con `--leer RUTA --pointer PUNTERO`. Si supera el límite, concreta el puntero. Las vistas especializadas de emplazamiento de `scripts/consultar_json.py` tienen un contrato distinto, descrito en `specs/SPEC-003-consulta-selectiva-json.md`; no mezcles sus argumentos con los de SQLite.
