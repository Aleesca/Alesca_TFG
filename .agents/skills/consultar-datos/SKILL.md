---
name: consultar-datos
description: Usar cuando una tarea requiera buscar, consultar o justificar información relavante en los .json
---

Para localizar datos de `data/` y `results/`, usa `scripts/buscar_contexto.py`; su alcance y límites están en `docs/busqueda-contexto.md`. No abras ni vuelques los JSON directamente al contexto del agente. Usa la búsqueda y `--leer RUTA --pointer PUNTERO` para recuperar contexto, condiciones y fuentes desde SQLite. Después de actualizar, `--solo-base` consulta sin abrir originales; es una instantánea sin comprobar vigencia. Los cálculos Python pueden seguir procesando los originales internamente.

Si el encargo pide justificar o comprobar evidencias, usa `--detalle` directamente para evitar una consulta breve seguida de otra completa. Usa `leer ARCHIVO --pointer /ruta` para ampliar un fragmento concreto. El script abre el JSON padre; la conversación recibe la respuesta. `inventario` muestra recuentos y referencias no resueltas; su detalle se pide expresamente.

El párrafo anterior corresponde a las vistas especializadas de `scripts/consultar_json.py` para emplazamiento. La consulta general mediante SQLite usa `--leer` y no tiene `--detalle` ni `inventario`.
