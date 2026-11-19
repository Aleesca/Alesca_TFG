# Alesca TFG

Trabajo de Fin de Grado sobre capacidad y distribución en planta para el
mecanizado y montaje de motores. El estudio plantea evaluar el sistema mediante
simulación de eventos discretos.

La [memoria](TFG_Memoria/README.md) es el documento que se presenta. Aquí están
también los datos, los cálculos en Python y los resultados que la apoyan.

El caso es una planta hipotética para un motor genérico. El mecanizado y el
control de calidad se limitan a la culata y el cigüeñal; el bloque queda fuera.
El [alcance](docs/criterio-inicial-modelado-evaluacion.md#alcance-del-estudio) distingue el estudio completo del
dimensionado de la fase de emplazamiento, que excluye el montaje y ensayo del
motor completo.

La elección del emplazamiento sigue reabierta. El
estado de la selección (`data/emplazamiento/seleccion.json`) y el
[balance de la memoria](TFG_Memoria/sections/emplazamiento/balance_decision.tex)
recogen las alternativas y las comprobaciones pendientes. El diseño detallado
de procesos, la simulación y la evaluación económica siguen abiertos según el
[criterio de modelado](docs/criterio-inicial-modelado-evaluacion.md).

Para trabajar en fabricación, la [ficha de piezas](docs/definicion-tecnica-piezas.md)
define culata, tapa y cigüeñal; el [diseño](docs/diseno-fabricacion-estudio.md)
reúne preformas, suministro, amarres y aceptación; las
[rutas](docs/rutas-fabricacion.md) reúnen operaciones, controles y tiempos.
La [distribución](docs/distribucion-planta.md) contiene relaciones, cajas de
ensayo y recuento de puestos. Cada documento enlaza las mediciones y cálculos
que respaldan sus decisiones.

El [dimensionado de plantilla](docs/dimensionado-plantilla.md) distingue carga
manual, dotación simultánea y nómina; reúne los cálculos disponibles, la
cobertura conservadora ejecutable (`H-RES-01`) y los contrastes determinista y
estocástico de perfiles candidatos (`124`, `96` y `89` frente a personal
ilimitado). No adopta una plantilla industrial ni una nómina.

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
| [scripts/](scripts/) y [src/](src/) | Cálculos del estudio, gestión del almacén SQLite y evaluador heredado de emplazamientos. |
| [docker/contexto/](docs/busqueda-contexto.md#contenedor-opcional) | Receta opcional de contenedor aislado en solo lectura para consultas sobre la base SQLite. |
| [tests/](tests/) | Pruebas del código, del almacén de datos y de reproducción. |
| [docs/](docs/) y [specs/](specs/ESPECIFICACION.md) | Alcance, decisiones técnicas, gobierno de datos y contratos de los cálculos. |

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
o ejecutar. Mantienen el entorno fuera del repositorio, en las rutas definidas
en los scripts. Esas rutas se reservan a la copia principal: no compartas el
entorno entre proyectos o checkouts.

El grupo `geometria` incluye Shapely y Matplotlib para los encajes y sus pruebas.
La dependencia opcional `cad` solo hace falta para los scripts que usan OCP.
El proyecto no se instala como paquete.

## Ejecutar los cálculos

Balance de emplazamientos con quince criterios:

```powershell
.\scripts\uv.ps1 run --locked python scripts/evaluar_comparacion_emplazamientos.py
```

Encajes conceptuales de las alternativas, incluido el detalle de Magaz:

```powershell
.\scripts\uv.ps1 run --locked --group geometria python scripts/calcular_encajes_finalistas.py
```

Estos comandos actualizan los registros estructurados en el [almacén SQLite](docs/almacen-datos.md)
y generan las figuras y exportaciones auxiliares en `data/emplazamiento/resultados/`. El
[README de emplazamiento](data/emplazamiento/README.md#reproducción) explica las
entradas, las salidas y los demás cálculos. El evaluador antiguo de diez
indicadores y `calcular_encaje_magaz.py`, basado en tres parcelas, se conservan
como auxiliares; sus salidas no representan la comparación actual.

Los encajes son conceptuales. Los cálculos y las pruebas no acreditan por sí
solos la viabilidad industrial ni el cumplimiento integral. Los supuestos y
las comprobaciones pendientes están en la
[definición del estudio](docs/definicion-emplazamiento.md).

## Comprobar el código y los datos

```powershell
.\scripts\uv.ps1 run --locked --group geometria pytest
.\scripts\uv.ps1 run --locked python scripts/gestionar_datos.py verificar
.\scripts\uv.ps1 run --locked ruff check .
.\scripts\uv.ps1 run --locked ruff format --check .
```

En Bash, sustituye `.\scripts\uv.ps1` por `bash scripts/uv.sh` y conserva los
argumentos de todos los comandos anteriores.

Las exclusiones de Ruff están en `pyproject.toml`.

Para compilar la memoria necesitas LaTeX y `latexmk`. El comando está en las
[instrucciones de compilación](TFG_Memoria/README.md#compilación).

Para consultar datos sin abrir documentos completos, usa la
[consulta mediante SQLite](docs/busqueda-contexto.md), que abarca los ámbitos de
`data/`:

```powershell
.\scripts\uv.ps1 run --locked python scripts/buscar_contexto.py "CUL-01.1" --limite 5
.\scripts\uv.ps1 run --locked python scripts/buscar_contexto.py --leer data/fabricacion/resultados/recuento-puestos.json --pointer /puestos/0
```

Sus documentos se leen y escriben en el
[almacén canónico](docs/almacen-datos.md), con base activa fuera de Google Drive
y una copia cerrada portable en Git (`data/almacen/datos.sqlite.gz`). Las antiguas rutas `.json` son
identificadores lógicos; los archivos físicos han sido retirados.
Para las vistas especializadas de emplazamiento se conserva la
[consulta selectiva de JSON](specs/SPEC-003-consulta-selectiva-json.md). Su
evaluación (`data/consulta-json/resultados/evaluacion.json`, identificador en SQLite) compara las consultas breves
y completas. Los criterios sobre las entradas están en
[datos del caso](docs/criterio-inicial-modelado-evaluacion.md#orientación-general).

Para incorporar nuevas fuentes PDF fuera de Git y sincronizarlas con los
cuadernos temáticos de NotebookLM, usa el
[gestor de fuentes externas](docs/gestion-fuentes.md). Los PDF de origen que
estaban versionados ya se trasladaron a las carpetas temáticas del almacén
externo.

Las [reglas de trabajo](AGENTS.md) y las [skills del proyecto](.agents/skills/)
recogen cómo trabajar aquí. Para pedir un cambio, indica el archivo o concepto
y el resultado: no hace falta encargar releer todo el gobierno, las specs y los planes.
