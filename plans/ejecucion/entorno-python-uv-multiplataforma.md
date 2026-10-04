# Ejecución: entorno Python con uv en Windows y CachyOS

## Autorización y estado

- **Plan cerrado:** [entorno-python-uv-multiplataforma.md](../entorno-python-uv-multiplataforma.md).
- **Orden autorizada:** mensaje del usuario en este chat del 2026-10-04:
  «implemente [entorno-python-uv-multiplataforma.md](plans/entorno-python-uv-multiplataforma.md)».
- **SHA-256 al inicio:** `0a7e80145a5a855c67a98b29f7e61824470e4e7b449fe516fbe00736f6b2ffb1`.
- **Estado de ejecución:** completada el 2026-10-04.

El plan permanece íntegramente en lectura. Esta ejecución prepara el entorno
Python del repositorio y no inicia el desarrollo funcional del TFG ni crea
`SPEC-001`.

## Estado de partida e incidencias

- Git mostraba como único cambio previo el plan autorizado, sin seguimiento; se
  conserva y no se edita.
- `C:\Python\Entornos_Virtuales\Alesca_TFG` ya existía y estaba vacío al
  inspeccionarlo. Su contenido se conservará si cambia antes de usarlo.
- `uv` estaba en `0.11.32`; el sistema detecta Python `3.14.7`, pero aún debe
  instalarse una copia gestionada por uv según el plan.
- Git Bash está instalado en `C:\Program Files\Git\bin\bash.exe`, aunque no
  está en `PATH`.
- La primera comprobación del lanzador detectó que una variable inicialmente
  ausente quedaba presente y vacía al restaurarse. Se corrigió la limpieza y se
  repitió la comprobación con la variable definida y ausente; ambas pasan.
- No se han identificado hallazgos que cambien alcance, estrategia, secuencia,
  dependencias, entregables o aceptación.

## Cambios aplicados

- uv se actualizó de `0.11.32` a `0.12.23` y se instaló Python `3.14.7`
  gestionado por uv.
- Se fijó `.python-version`, se configuró `[tool.uv]` para no empaquetar el
  proyecto y usar solo Python gestionado, y se declararon pytest y Ruff en el
  grupo `dev`. El archivo `uv.lock` registra la resolución compartida.
- Se añadieron los lanzadores PowerShell y Bash con las rutas externas
  acordadas. El entorno de Windows quedó sincronizado en
  `C:\Python\Entornos_Virtuales\Alesca_TFG`.
- Se añadieron exclusiones de entornos, cachés y artefactos a `.gitignore`; se
  retiró el `requirements.txt` vacío.
- Se documentaron instalación, sincronización, cambios de dependencias y
  ejecución en `README.md`, y se añadió la instrucción operativa a `AGENTS.md`.

## Verificaciones

- El parser de PowerShell no reporta errores. Git Bash acepta `scripts/uv.sh`
  con `-n`; el archivo conserva finales LF.
- `uv lock --check` finaliza correctamente. Dos sincronizaciones consecutivas
  con `--locked` finalizan correctamente y dejan `pyproject.toml` y `uv.lock`
  sin cambios.
- El lanzador usa Python gestionado `3.14.7`; `sys.prefix` es
  `C:\Python\Entornos_Virtuales\Alesca_TFG` y difiere de `sys.base_prefix`.
  pytest muestra `9.1.1` y Ruff `0.16.10`.
- El lanzador PowerShell funciona desde `%TEMP%`, conserva un argumento con
  espacios, devuelve el código `23` de uv y restaura ubicación y variable de
  entorno cuando esta se encontraba definida o ausente.
- No se creó `.venv` en el repositorio. `git diff --check` no detecta errores.
- CachyOS no estaba disponible para instalación o ejecución; la sintaxis Bash
  se verificó con el Git Bash de Windows. README mantiene esa validación como
  pendiente, conforme al alcance acordado.
- El SHA-256 del plan al cierre es
  `0a7e80145a5a855c67a98b29f7e61824470e4e7b449fe516fbe00736f6b2ffb1`, idéntico
  al inicial. El archivo del plan permanece intacto.

La preparación acordada queda completa. La validación real en CachyOS sigue
pendiente hasta que ese equipo esté disponible.

## Ajuste posterior al cierre

Tras el comentario del usuario del 2026-10-04, se retiró de `README.md` la ruta
absoluta de Windows; la guía ahora indica que ese entorno queda fuera del
repositorio. Se conserva la ruta genérica de datos de usuario propuesta para
CachyOS porque el plan exige documentarla como pendiente de validación. La ruta
fija de Windows sigue en `scripts/uv.ps1`. `git diff --check` pasa y el SHA-256
del plan sigue idéntico al inicial.
