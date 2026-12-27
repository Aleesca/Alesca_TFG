# Capacidad y distribución en planta para el mecanizado de componentes de motor

Trabajo de Fin de Grado sobre capacidad y distribución en planta para el
mecanizado de componentes de motor. El estudio plantea evaluar el sistema
mediante simulación de eventos discretos.

La [memoria](TFG_Memoria/README.md) es el documento que se presenta. Aquí están
también los datos, los cálculos en Python y los resultados que la apoyan.

El caso es una planta hipotética para un motor genérico. El estudio de mecanizado
y control de calidad abarca culata, tapa de culata y cigüeñal. El bloque queda fuera.
El [alcance](docs/criterio-modelado-evaluacion.md#alcance-del-estudio) distingue el estudio completo del
dimensionado de la fase de emplazamiento, que excluye el montaje y ensayo del
motor completo.

El TFG adopta Tarancón (Cuenca) como emplazamiento de la planta. La
[decisión de emplazamiento](docs/definicion-emplazamiento.md#estado-de-la-decisión)
recoge los motivos de la elección académica y las comprobaciones pendientes.
El diseño detallado de procesos, la simulación y la evaluación económica
siguen abiertos según el [criterio de modelado](docs/criterio-modelado-evaluacion.md).

Para trabajar en fabricación, la [ficha de piezas](docs/definicion-tecnica-piezas.md)
define culata, tapa y cigüeñal; el [diseño](docs/diseno-fabricacion-estudio.md)
reúne preformas, suministro, amarres y aceptación; las
[rutas](docs/rutas-fabricacion.md) reúnen operaciones, controles y tiempos.
La [distribución](docs/distribucion-planta.md) contiene relaciones, cajas de
ensayo y recuento de puestos. Cada documento enlaza las mediciones y cálculos
que respaldan sus decisiones.

El [dimensionado de plantilla](docs/dimensionado-plantilla.md) distingue carga
manual, dotación simultánea y nómina. Reúne la cobertura conservadora y los
contrastes determinista y estocástico de perfiles candidatos.
El marco de partida del estudio económico está en
[costes de fabricación](docs/costes-fabricacion.md).

## Dónde está cada cosa

| Carpeta | Contenido |
| --- | --- |
| [TFG_Memoria/](TFG_Memoria/README.md) | Memoria en LaTeX, bibliografía y figuras. |
| [data/](data/README.md) | Índice de materiales y resultados agrupados por ámbito. |
| [data/almacen/](docs/almacen-datos.md) | Copia portable de la base SQLite (`datos.sqlite.gz`) con todos los registros estructurados. |
| [data/emplazamiento/](data/emplazamiento/README.md) | Geometría, fuentes y salidas gráficas de parcelas, criterios y cálculos de emplazamiento. |
| [data/fabricacion/](data/fabricacion/README.md) | Fuentes documentales de piezas, procesos, herramientas y útiles. |
| `data/definicion-piezas/resultados/` | Mallas, vistas y salidas generadas para la definición y comprobación de las piezas. |
| `data/distribucion-planta/` | Fuentes (`fuentes/`) y esquemas generados (`resultados/`) de distribución y organización espacial. |
| [data/cad/](data/cad/README.md) | Modelos STEP y F3D, herramientas de estudio y límites de uso. |
| [scripts/](scripts/README.md) y [src/](src/) | Cálculos del estudio, gestión del almacén SQLite, módulo de ponderación AHP y motor de simulación en C++. |
| [docker/contexto/](docker/contexto/README.md) | Receta opcional para consultar SQLite en un contenedor de solo lectura. |
| [tests/](tests/README.md) | Pruebas del código, del almacén de datos y de reproducción, organizadas por ámbito. |
| [docs/](docs/README.md) y [specs/](specs/ESPECIFICACION.md) | Alcance, decisiones técnicas, gobierno de datos y contratos de los cálculos. |

Cada asunto tiene un registro dueño; los demás documentos lo enlazan.
Las consultas puntuales se retiran cuando su información útil ya está
integrada. Se conservan las entradas y los resultados utilizados; los PDF de
las fuentes se archivan en el [almacén externo](docs/gestion-fuentes.md) y las
salidas regenerables quedan fuera de Git. Los límites
ajenos al alcance no generan nuevos encargos por sí solos.

## Preparar el entorno

Necesitas [uv](https://docs.astral.sh/uv/getting-started/installation/) 0.12.23 o
posterior. La versión de Python está en [.python-version](.python-version);
las dependencias, en [pyproject.toml](pyproject.toml) y [uv.lock](uv.lock).

Desde la raíz, en PowerShell:

```powershell
uv python install
.\scripts\uv.ps1 sync --locked --group geometria
```

En Linux o macOS con Bash:

```bash
uv python install
bash scripts/uv.sh sync --locked --group geometria
```

Usa estos lanzadores para ejecutar Python y conserva `--locked` al sincronizar
o ejecutar. Por defecto, uv utiliza `.venv` en el proyecto, ignorado por Git;
`UV_PROJECT_ENVIRONMENT` permite cambiar esa ubicación. Para añadir una
dependencia, usa `uv add` (o `uv add --group` para un grupo): actualiza
`pyproject.toml` y `uv.lock`. El proyecto ya está inicializado, por lo que no
es necesario ejecutar `uv init` de nuevo.

La caché de uv es independiente del entorno y se comparte entre proyectos.
Consulta su ubicación con `uv cache dir`; `uv cache prune` retira entradas
que ya no se necesitan y `uv cache clean` vacía la caché completa, por lo que
otros proyectos podrían tener que descargar paquetes de nuevo.

El grupo `geometria` incluye Shapely y Matplotlib para los encajes y sus pruebas.
Para los scripts que importan OCP, añade `--extra cad` a `run --locked`.
Los scripts de captura `*_fusion.py` se ejecutan dentro de Autodesk Fusion y
requieren acceso al documento y a la revisión que mide cada captura.
El proyecto no se instala como paquete.

## Ejecutar los cálculos

Balance de emplazamientos con quince criterios:

```powershell
.\scripts\uv.ps1 run --locked python scripts/emplazamiento/evaluar_comparacion_emplazamientos.py
```

Encajes conceptuales de las alternativas:

```powershell
.\scripts\uv.ps1 run --locked --group geometria python scripts/emplazamiento/calcular_encajes_finalistas.py
```

Estos comandos actualizan los registros estructurados en el [almacén SQLite](docs/almacen-datos.md)
y generan las figuras y exportaciones auxiliares en `data/emplazamiento/resultados/`. El
[README de emplazamiento](data/emplazamiento/README.md#reproducción) explica las
entradas, las salidas y los demás cálculos. El evaluador antiguo de diez
indicadores se conserva como auxiliar; sus salidas no representan la comparación actual.

Los encajes son conceptuales. Los cálculos y las pruebas no acreditan por sí
solos la viabilidad industrial ni el cumplimiento integral. Los supuestos y
las comprobaciones pendientes están en la
[definición del estudio](docs/definicion-emplazamiento.md).

## Comprobar el código y los datos

```powershell
.\scripts\uv.ps1 run --locked --extra cad --group geometria pytest -q
.\scripts\uv.ps1 run --locked python scripts/infra/gestionar_datos.py verificar
.\scripts\uv.ps1 run --locked --extra cad --group geometria python scripts/infra/comprobar_resultados.py
.\scripts\uv.ps1 run --locked ruff check .
.\scripts\uv.ps1 run --locked ruff format --check .
.\scripts\uv.ps1 run --locked clang-format --dry-run --Werror (git ls-files '*.cpp' '*.hpp')
```

El hook [`pre-commit`](.githooks/pre-commit) da formato al Python y al C++ preparados para cada
commit; se activa con `git config core.hooksPath .githooks`. Para dar formato a mano al C++,
cambia `--dry-run --Werror` por `-i`. El estilo está en [`.clang-format`](.clang-format).

En Bash, sustituye `.\scripts\uv.ps1` por `bash scripts/uv.sh` y conserva los
argumentos de todos los comandos anteriores. En el de `clang-format`, escribe
`$(git ls-files '*.cpp' '*.hpp')`.

Las exclusiones de Ruff están en `pyproject.toml`. `comprobar_resultados.py` recalcula los
[resultados guardados](tests/README.md#cómo-ejecutar) que tardan pocos segundos y avisa si
el código ya no los reproduce. [GitHub Actions](.github/workflows/ci.yml) ejecuta estas
mismas comprobaciones en Linux en cada pull request.

Tras cambiar el proceso o una entrada, actualiza todos los registros, también los de las
simulaciones largas, con [`regenerar.py`](scripts/infra/regenerar.py). Solo repite los cálculos
afectados y, si se interrumpe, sigue donde estaba; `--listar` dice cuáles faltan y por qué. La
primera vez en un equipo los ejecuta todos.

```powershell
.\scripts\uv.ps1 run --locked --extra cad --group geometria python scripts/infra/regenerar.py
```

Para inventariar las docstrings de `src/` y `scripts/`, ejecuta
`.\scripts\uv.ps1 run --locked python scripts/infra/auditar_documentacion.py`.
El auditor indica las definiciones sin docstring, salvo las anidadas dentro de
funciones, y devuelve código 1 si detecta ausencias. La vigencia de la
documentación se comprueba contrastándola con el comportamiento del código
y sus pruebas.

Para compilar la memoria necesitas LaTeX y `latexmk`. El comando está en las
[instrucciones de compilación](TFG_Memoria/README.md#compilación).

La [guía de consulta mediante SQLite](docs/busqueda-contexto.md) explica cómo
buscar en `data/` y leer un fragmento de un documento por su identificador
`.json`. Para comparar criterios y profundizar en sus evidencias, usa las
[vistas de emplazamiento](specs/SPEC-003-consulta-selectiva-json.md).
Los criterios sobre las entradas están en
[datos del caso](docs/criterio-modelado-evaluacion.md#orientación-general).

Para incorporar nuevas fuentes PDF fuera de Git y sincronizarlas con los
cuadernos temáticos de NotebookLM, usa el
[gestor de fuentes externas](docs/gestion-fuentes.md). Los PDF de origen que
estaban versionados ya se trasladaron a las carpetas temáticas del almacén
externo.

Las [reglas de trabajo](AGENTS.md) y las [skills del proyecto](.agents/skills/)
recogen cómo trabajar aquí. Para pedir un cambio, indica el archivo o concepto
y el resultado: no hace falta encargar releer todo el gobierno, las specs y los planes.
