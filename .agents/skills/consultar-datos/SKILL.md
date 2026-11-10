---
name: consultar-datos
description: Usar cuando una tarea requiera buscar, consultar o justificar información relavante en los .json
---

Para localizar información en JSON de fabricación y resultados de definición de piezas, use `scripts/buscar_contexto.py`; su alcance y límites están en `docs/busqueda-contexto.md`. Comprueba en los originales el contexto y las condiciones de los hallazgos.

Si el encargo pide justificar o comprobar evidencias, usa `--detalle` directamente para evitar una consulta breve seguida de otra completa. Usa `leer ARCHIVO --pointer /ruta` para ampliar un fragmento concreto. El script abre el JSON padre; la conversación recibe la respuesta. `inventario` muestra recuentos y referencias no resueltas; su detalle se pide expresamente.
