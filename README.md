# Alesca TFG

Repositorio del Trabajo de Fin de Grado sobre el diseño y la optimización de
la capacidad y la distribución en planta para el mecanizado y montaje de motores
mediante simulación de eventos discretos.

## Puntos de entrada

- [`AGENTS.md`](AGENTS.md): reglas de trabajo y consulta del contexto por ámbito.
- [Plan de organización](plans/organizacion-tfg-planta-motorizacion.md): hitos,
  propuestas y decisiones pendientes del trabajo técnico.
- [`specs/ESPECIFICACION.md`](specs/ESPECIFICACION.md): catálogo y reglas de las
  especificaciones funcionales.
- [`TFG_Memoria/README.md`](TFG_Memoria/README.md): organización y flujo de
  trabajo de la memoria LaTeX.
- [`plans/`](plans/): planes de implantación y evolución del proyecto.
- [`references/propuestas-pendientes/`](references/propuestas-pendientes/README.md):
  cinco fuentes de contexto conservadas como propuestas originales.
- [`.agents/skills/`](.agents/skills/): flujos reutilizables adaptados al
  gobierno, la documentación y las herramientas del TFG.

## Organización del trabajo

La secuencia de trabajo se recoge en el
[plan de planta de motorización](plans/organizacion-tfg-planta-motorizacion.md).
El avance depende de la evidencia de aceptación de seis hitos: alineación y
confirmación del usuario, trazador mínimo completo, caso base completo,
alternativas integradas, robustez y contraste, y cierre reproducible.
Completar la preparación o confirmar el primer hito no inicia el trabajo técnico:
este requiere una orden explícita del usuario.

Cada tarea distingue planificación e implementación conforme a la
[invariante global](AGENTS.md#invariante-global-separación-de-planificación-e-implementación).
La orden de implementar cierra el plan presentado, en archivo o chat, y permite
empezar sin otra confirmación. El plan queda íntegramente en lectura; los avances,
incidencias y verificaciones de las implementaciones en el repositorio se
registran en `plans/ejecucion/<nombre-del-plan>.md`. Para un archivo, se compara
al cerrar su SHA-256 con el registrado al inicio; para un acuerdo en chat, se
identifica el mensaje autorizado. Un hallazgo que exija cambiar el acuerdo detiene toda la
ejecución. Solo el usuario puede reabrir explícitamente la planificación, cuya
revisión requiere después una nueva orden de implementar.

El seguimiento de la publicación y actualización de releases se completa en
GitHub y el chat, conforme al
[gobierno raíz](AGENTS.md#registro-de-ejecución-y-cierre).

| Directorio | Responsabilidad |
|---|---|
| `plans/` | Planificación, propuestas y decisiones del usuario; los planes cerrados se conservan íntegros. |
| `plans/ejecucion/` | Orden autorizada, estado, incidencias y verificaciones de las implementaciones en el repositorio; enlaces a evidencias propietarias. |
| `docs/` | Decisiones metodológicas confirmadas por el usuario, con su evidencia. |
| `references/propuestas-pendientes/` | Documentos originales de contexto, sin autoridad normativa. |
| `specs/` | Contratos de capacidades funcionales estables y su evolución. |
| `data/` | Entradas, procedencia y estado de datos y supuestos. |
| `src/` | Lógica comprobable necesaria para reproducir los resultados. |
| `tests/` | Verificaciones de los modelos y sus comportamientos. |
| `notebooks/` | Exploración; la lógica necesaria para reproducir resultados pasa a `src/`. |
| `results/` | Resultados vinculados a datos, configuración y ejecución reproducible. |
| `TFG_Memoria/` | Narración académica sustentada por evidencia y registros editoriales. |
| `.agents/skills/` | Instrucciones especializadas para las tareas recurrentes del proyecto. |

## Entorno Python con uv

El proyecto fija Python `3.14.7` en `.python-version` y guarda las dependencias
de desarrollo en `pyproject.toml` y `uv.lock`. Se requiere uv `0.12.23` o
posterior. Instálalo siguiendo la [guía oficial de uv](https://docs.astral.sh/uv/getting-started/installation/)
y actualízalo a la versión prevista; luego instala la copia gestionada de
Python y sincroniza el entorno del proyecto.

En Windows, ejecuta una vez:

```powershell
uv self update 0.12.23
uv python install 3.14.7
.\scripts\uv.ps1 sync --locked
```

El lanzador de Windows guarda el entorno fuera del repositorio. La instalación
y ejecución en CachyOS también se han validado; sus resultados constan en el
[registro de ejecución](plans/ejecucion/entorno-python-uv-multiplataforma.md).
Para preparar el entorno en CachyOS con el instalador oficial, ejecuta:

```bash
curl --proto '=https' --tlsv1.2 -LsSf https://astral.sh/uv/0.12.23/install.sh | env UV_INSTALL_DIR="$HOME/.local/bin" UV_NO_MODIFY_PATH=1 sh
uv --version
uv python install 3.14.7
bash scripts/uv.sh sync --locked
```

La carpeta `~/.local/bin` debe estar en `PATH` antes que la instalación de uv
del sistema; el comando de instalación no modifica los perfiles de la terminal.
Comprueba que `uv --version` muestra `0.12.23` o posterior antes de continuar.
Si utilizas uv instalado mediante pacman, actualízalo con ese gestor;
`uv self update` corresponde a instalaciones mediante el
[instalador oficial](https://docs.astral.sh/uv/getting-started/installation/#upgrading-uv).

El lanzador Bash guarda el entorno en
`${XDG_DATA_HOME:-$HOME/.local/share}/uv/venvs/Alesca_TFG`, ruta ya validada en
CachyOS. Ambos lanzadores sitúan uv en la raíz del repositorio y mantienen sus
entornos fuera del árbol de trabajo. Cada ruta externa se reserva a la copia
principal de este proyecto; no se debe compartir entre proyectos o checkouts.

Añade dependencias de ejecución o desarrollo con el lanzador correspondiente:

```powershell
.\scripts\uv.ps1 add nombre-paquete
.\scripts\uv.ps1 add --dev nombre-paquete
```

```bash
bash scripts/uv.sh add nombre-paquete
bash scripts/uv.sh add --dev nombre-paquete
```

Después, sincroniza con `sync --locked` y ejecuta programas, pytest o Ruff con
`run --locked`:

```powershell
.\scripts\uv.ps1 run --locked python programa.py
.\scripts\uv.ps1 run --locked pytest
.\scripts\uv.ps1 run --locked ruff check .
```

En CachyOS, usa `bash scripts/uv.sh` con los mismos argumentos. pytest y Ruff
son herramientas de desarrollo; todavía no hay pruebas del modelo. El comando
`alesca-tfg` figura en los metadatos, pero no es ejecutable mientras el proyecto
no se instale como paquete.

La cadena propuesta abarca caso, emplazamiento, producto, demanda, procesos,
capacidad, distribución en planta, manutención, simulación y evaluación económica.
El alcance concreto, los métodos y sus umbrales siguen pospuestos hasta el hito
que los necesite; entonces se resolverán en el
[plan propietario](plans/organizacion-tfg-planta-motorizacion.md). Los cuatro
documentos del paquete inicial y la declaración de intenciones posterior están
disponibles, pero no sustituyen las decisiones vigentes del repositorio.
