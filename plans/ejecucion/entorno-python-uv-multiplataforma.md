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

## Ejecución de lo pendiente en CachyOS — 2026-10-04

### Autorización y estado

- **Plan propietario cerrado:** [entorno-python-uv-multiplataforma.md](../entorno-python-uv-multiplataforma.md).
- **Orden autorizada:** mensaje del usuario «completar lo pendiente» en el chat
  de revisión del plan, el 2026-10-04. Autoriza la secuencia presentada en el
  mensaje inmediatamente anterior: actualizar uv por una vía adecuada a su
  instalación, instalar Python gestionado, sincronizar el entorno externo,
  verificarlo y actualizar seguimiento y README.
- **SHA-256 del plan al inicio:** `0a7e80145a5a855c67a98b29f7e61824470e4e7b449fe516fbe00736f6b2ffb1`.
- **Estado de esta ejecución:** completada el 2026-10-04.

### Estado de partida y elecciones de ejecución

- El equipo disponible ejecuta CachyOS. El único cambio previo en Git es la
  eliminación de `Errores_redaccion_EA.md`, que se conserva.
- `/usr/bin/uv` pertenece al paquete de pacman `uv 0.12.22-1.1`; la base local
  de paquetes consultada ofrece `0.12.22`, inferior al mínimo del proyecto.
  `uv self update` no corresponde a esa instalación. Se usará el instalador
  oficial de Astral para disponer de `0.12.23` en `~/.local/bin`, que ya tiene
  prioridad en `PATH`, con `UV_NO_MODIFY_PATH=1`. Es una elección local para
  ejecutar la actualización autorizada.
- Python `3.14.7` está disponible como intérprete del sistema; falta su copia
  gestionada por uv.
- No existen el entorno `${XDG_DATA_HOME:-$HOME/.local/share}/uv/venvs/Alesca_TFG`
  ni `.venv` en el repositorio. Antes de sincronizar se volverá a comprobar el
  destino para conservar cualquier contenido que aparezca.
- El plan propietario permanece íntegramente en lectura. El manifiesto y el
  lockfile existentes son la referencia para esta instalación.

Fuentes de la elección de instalación: [actualización de uv](https://docs.astral.sh/uv/getting-started/installation/#upgrading-uv),
[instalador sin modificar perfiles](https://docs.astral.sh/uv/reference/installer/#disabling-shell-modifications)
y [versión oficial 0.12.23](https://github.com/astral-sh/uv/releases/tag/0.12.23).

### Cambios aplicados y verificaciones

- Se instaló uv `0.12.23` mediante el instalador oficial en `~/.local/bin`.
  Las nuevas invocaciones resuelven esa versión. Los hashes de `.bashrc`,
  `.profile` y `.zshrc` no cambiaron durante la instalación.
- `uv python install 3.14.7` instaló la copia gestionada del intérprete. El
  destino externo seguía ausente antes de sincronizar; `bash scripts/uv.sh
  sync --locked` creó y preparó el entorno sin contenido previo que conservar.
- El Python ejecutado por el lanzador es `3.14.7`, con `sys.prefix` en
  `/home/alesca/.local/share/uv/venvs/Alesca_TFG` y `sys.base_prefix` en
  `/home/alesca/.local/share/uv/python/cpython-3.14.7-linux-x86_64-gnu`.
  Las comprobaciones de versión, ubicación externa y separación del intérprete
  base pasan. No se creó `.venv` en el repositorio.
- pytest muestra `9.1.1` y Ruff `0.16.10` desde el entorno. Solo se verificó la
  ejecución de las herramientas; no existen pruebas del modelo.
- `bash scripts/uv.sh lock --check` y dos sincronizaciones consecutivas con
  `--locked` pasan. Tras cada sincronización, los hashes de `pyproject.toml`,
  `uv.lock`, `.python-version` y el plan coinciden con los del inicio.
- El lanzador Bash pasa la comprobación de sintaxis y funciona desde `/tmp`:
  sitúa el comando en la raíz del repositorio, selecciona el entorno acordado,
  conserva un argumento con espacios y devuelve el código `23` del programa.
  La ubicación y la variable del proceso llamante se conservan tanto con la
  variable previamente definida como ausente.
- La advertencia de uv sobre el comando `alesca-tfg` corresponde a la decisión
  prevista `package = false`; el comando permanece sin instalarse.
- README recoge la instalación y validación realizadas, el método de
  instalación de usuario utilizado y la distinción respecto a uv de pacman.

### Cierre

- El diff completo se revisó y `git diff --check` pasa. Los cambios de esta
  ejecución en el repositorio se limitan a README y este registro; la
  eliminación previa de `Errores_redaccion_EA.md` permanece sin intervenir.
- `scripts/uv.sh` conserva finales LF. El entorno y sus binarios permanecen
  fuera del árbol de trabajo.
- El SHA-256 del plan al cierre es
  `0a7e80145a5a855c67a98b29f7e61824470e4e7b449fe516fbe00736f6b2ffb1`, idéntico
  al del inicio. `pyproject.toml`, `uv.lock` y `.python-version` también
  conservan sus hashes iniciales.
- La instalación y validación pendientes de CachyOS quedan completadas. No
  quedan incidencias abiertas ni trabajo pendiente dentro de esta ejecución.
