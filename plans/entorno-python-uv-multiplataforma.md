# Plan de implementación: entorno Python con uv en Windows y CachyOS

**Estado:** plan guardado; pendiente de una orden explícita de implementación.

## Objetivo y alcance

Preparar ahora en Windows la gestión de dependencias y el entorno virtual del
TFG exclusivamente con uv. El entorno se ubicará en
`C:\Python\Entornos_Virtuales\Alesca_TFG`, fuera del proyecto. El repositorio
contendrá la configuración y un único `uv.lock` válido para Windows y Linux.

Se preparará el lanzador y la documentación para CachyOS, pero la instalación y
la validación en ese equipo se harán cuando vuelva a estar disponible. Este
trabajo prepara la infraestructura: no inicia el desarrollo del modelo ni crea
`SPEC-001`.

## Estado de partida y decisiones

- El repositorio declara Python `>=3.14` y fija `3.14` en `.python-version`.
  Tiene un `pyproject.toml` con metadatos de paquete y un comando
  `alesca-tfg`, aunque `src/` solo contiene `.gitkeep`. No hay `uv.lock` ni
  dependencias de ejecución declaradas; `requirements.txt` está vacío.
- La versión comprobada de uv en Windows es `0.11.32`. Se actualizará a
  `0.12.23`. El usuario confirmó que ambos equipos disponen de Python
  `3.14.7` y eligió una copia de esa misma versión gestionada por uv, para
  independizar el proyecto de las actualizaciones del intérprete del sistema.
- Se fija `3.14.7` en `.python-version` y se conserva
  `requires-python = ">=3.14"`. El catálogo de uv `0.12.23` ofrece esa
  versión para Windows y Linux.
- El proyecto no se instalará todavía como paquete. Se añadirá
  `[tool.uv] package = false`, manteniendo los metadatos existentes para su
  futura activación. Por tanto, el comando `alesca-tfg` declarado en el
  manifiesto aún no será ejecutable.
- pytest y Ruff se incorporarán al grupo `dev` mediante uv. No se elegirán
  todavía bibliotecas del modelo; las versiones resueltas quedarán en el
  lockfile. `requirements.txt`, vacío y sin función vigente, se retirará.
- La ruta de Windows se reserva a la copia principal de este proyecto. No se
  reutilizará el mismo entorno para otro proyecto o checkout.

## Cambios previstos

1. Actualizar uv en Windows mediante `uv self update 0.12.23` e instalar su
   Python `3.14.7` con `uv python install 3.14.7`.
2. Ajustar incrementalmente `pyproject.toml`: declarar
   `package = false`, `python-preference = "only-managed"` y
   `required-version = ">=0.12.23"` bajo `[tool.uv]`. Fijar `3.14.7` en
   `.python-version`.
3. Crear `scripts/uv.ps1` y `scripts/uv.sh`. Ambos localizarán la raíz del
   repositorio a partir de su propia ubicación, fijarán
   `UV_PROJECT_ENVIRONMENT` y trasladarán los argumentos y el código de salida
   a uv. PowerShell usará exactamente la ruta de Windows acordada y restaurará
   la ubicación y la variable originales al terminar. Bash usará
   `${XDG_DATA_HOME:-$HOME/.local/share}/uv/venvs/Alesca_TFG`; esta ruta se
   documentará como propuesta local para CachyOS, sin presentarla como
   verificada allí. Los lanzadores no cambiarán variables globales del usuario.
4. Añadir pytest y Ruff con el lanzador, generar y versionar `uv.lock`, y
   sincronizar el entorno externo de Windows. La carpeta destino existe y
   estaba vacía al preparar este plan. Antes de usarla, inspeccionar su estado
   actual y conservar cualquier contenido preexistente.
5. Añadir exclusiones Git para entornos, bytecode, cachés de pytest y Ruff y
   artefactos de construcción. Garantizar finales de línea LF para el script
   Bash. Retirar el `requirements.txt` vacío.
6. Documentar en `README.md` la instalación, sincronización, adición de
   dependencias y ejecución mediante los lanzadores. Añadir a `AGENTS.md` una
   instrucción operativa breve para que las operaciones de dependencias de
   este proyecto sigan el mismo flujo. Describir los pasos pendientes de
   CachyOS sin afirmar que ya se han probado.

La interfaz prevista desde PowerShell será:

```powershell
.\scripts\uv.ps1 sync --locked
.\scripts\uv.ps1 add nombre-paquete
.\scripts\uv.ps1 run --locked python programa.py
.\scripts\uv.ps1 run --locked pytest
.\scripts\uv.ps1 run --locked ruff check .
```

En CachyOS se utilizará `bash scripts/uv.sh` con los mismos argumentos. El
lockfile recogerá las dependencias de ambas plataformas; cada equipo instalará
en su entorno local las distribuciones que le correspondan.

## Verificación y aceptación

- La ejecución desde el lanzador de Windows usa Python `3.14.7` gestionado
  por uv; `sys.prefix` apunta a
  `C:\Python\Entornos_Virtuales\Alesca_TFG` y difiere de `sys.base_prefix`.
- pytest y Ruff pueden ejecutarse desde ese entorno y muestran sus versiones.
  No se informará de pruebas del modelo superadas, pues todavía no existen.
- `uv lock --check` y dos sincronizaciones consecutivas con `--locked`
  concluyen sin alterar `pyproject.toml` ni `uv.lock`.
- Las invocaciones documentadas no crean `.venv` dentro del proyecto. El
  lanzador PowerShell funciona desde otra carpeta, conserva argumentos con
  espacios y el código de salida, y restaura el estado previo de la sesión.
- Comprobar la sintaxis de ambos lanzadores; para Bash se puede usar el Git
  Bash ya disponible en Windows. Esa comprobación no sustituye la ejecución
  real pendiente en CachyOS.
- El diff final contiene la configuración, los lanzadores y la documentación
  prevista; el entorno y sus binarios permanecen fuera del repositorio.

## Seguimiento y fuentes

Tras una orden de implementación se abrirá
`plans/ejecucion/entorno-python-uv-multiplataforma.md`. El registro recogerá la
orden, el SHA-256 inicial de este plan, las incidencias, las verificaciones y
la comparación final del hash. El plan permanecerá íntegramente en lectura
durante la ejecución.

Referencias de la propuesta: [entornos de proyecto y lockfile de uv](https://docs.astral.sh/uv/concepts/projects/layout/),
[configuración de la ruta del entorno](https://docs.astral.sh/uv/concepts/projects/config/#project-environment-path),
[backend y empaquetado](https://docs.astral.sh/uv/concepts/projects/config/#project-packaging),
[versión de uv 0.12.23](https://github.com/astral-sh/uv/releases/tag/0.12.23) y
[catálogo de Python de esa versión](https://github.com/astral-sh/uv/blob/0.12.23/crates/uv-python/download-metadata.json).
