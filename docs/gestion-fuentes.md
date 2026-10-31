# Fuentes PDF externas

Las fuentes nuevas se archivan fuera del repositorio y se pueden incorporar a
los nueve cuadernos de NotebookLM. El [catálogo](../data/fuentes/catalogo.json)
guarda los metadatos, la huella SHA-256, la relación entre revisiones y el ID
remoto. Los PDF que ya estaban versionados se trasladaron a la carpeta de su cuaderno y
se retiraron de Git. Las fuentes ya cargadas en los cuadernos no se incorporan
retrospectivamente al catálogo. La detección de duplicados alcanza las fuentes
registradas en este catálogo.

Las copias de trabajo conocidas usan la carpeta `00_TFG_Fuentes` según el
sistema, del mismo modo que `scripts/uv.ps1` y `scripts/uv.sh` eligen el
entorno de Python:

- Windows: `G:\Mi unidad\00_Mecanica\00_TFG_Fuentes`
- Linux: `$HOME/Documents/00_TFG_Fuentes`
  (`/home/alesca/Documents/00_TFG_Fuentes` con el usuario de estas copias)

Si esa carpeta existe y la copia no tiene `.local/fuentes.json`, el gestor y
`scripts/fuentes_externas.py` la usan. Contiene:

- `entrada/C1 - Emplazamiento, Urbanismo y Ordenanzas/`, etc.: originales
  históricos por temática, ya cargados en NotebookLM, y recepción de fuentes
  nuevas (cada PDF con su JSON). El código y el nombre identifican los nueve
  cuadernos.
- `pdfs/`: originales de las fuentes incorporadas con el gestor, archivados con
  huella y título en el nombre.

Una copia con otra ruta se declara con `iniciar`. La ruta absoluta queda en
`.local/fuentes.json`, excluido de Git, y es la que usa esa copia. Git conserva
el catálogo; la conservación y disponibilidad de los originales dependen del
almacén externo.

No edites ni renombres los archivos de `pdfs/`: las comprobaciones y la
reconciliación de subidas utilizan su contenido y nombre estable. Tampoco
renombres los originales históricos de `entrada/`: NotebookLM los identifica por
ese nombre.

Los registros de `data/` y `results/` siguen citando la ruta que el PDF tenía en
el repositorio. `scripts/fuentes_externas.py` resuelve esa ruta: usa la copia del
repositorio si existe y, si no, la busca por su nombre en `entrada/`. Los
cálculos que hashean fuentes requieren el almacén configurado; sin él avisan en
lugar de leer un archivo inexistente.

## Incorporar una fuente

Desde la raíz del repositorio, en PowerShell:

```powershell
.\scripts\fuentes.ps1 anadir 'C:\Descargas\manual.pdf' --cuaderno C7 --titulo 'Manual de mecanizado' --origen 'URL o procedencia verificable' --revision 'B' --sincronizar
```

El comando copia el original al almacén, registra sus metadatos y lo envía a
NotebookLM. Conserva el archivo de entrada. Si omites `--sincronizar`, queda
pendiente y puedes enviarlo después. `--revision` es opcional; título, cuaderno
y procedencia son obligatorios. El script comprueba extensión y cabecera PDF,
pero no acredita la integridad completa, el OCR ni la interpretación de tablas.

Elige el cuaderno por su tema en el catálogo. La clasificación es explícita:
el script no deduce el contenido del documento a partir del nombre. No hace
falta modificar el catálogo a mano para añadir una fuente.

Para recibir varios documentos, deja cada PDF en su carpeta temática, por
ejemplo `entrada/C7 - Procesos de Mecanizado, Herramientas y Metrología/`, con
un JSON del mismo nombre. Por ejemplo, `manual.pdf` y `manual.json`:

```json
{
  "titulo": "Manual de mecanizado",
  "origen": "URL o procedencia verificable",
  "revision": "B"
}
```

Después ejecuta:

```powershell
.\scripts\fuentes.ps1 recibir --sincronizar
```

Los PDF con metadatos inválidos o en una temática desconocida se notifican como
errores. Los PDF sin JSON se consideran material ya archivado: se cuentan como
`archivados` y no se procesan ni se suben. Los válidos se registran; los que ya
estaban registrados no se duplican. Los archivos de entrada se conservan y se
vuelven a examinar en cada recepción; puedes retirarlos de `entrada/` después de
comprobar su incorporación. El original archivado permanece en `pdfs/`.

No añadas un JSON a un PDF histórico de `entrada/`: ya está cargado en su
cuaderno y volvería a registrarse y subirse como fuente nueva.

No hay un observador permanente ni una tarea programada. La recepción y el
envío ocurren al ejecutar estos comandos; no se sube nada al hacer un commit.

## Revisiones y consultas

Una huella idéntica detecta un duplicado aunque cambie el nombre. Un archivo de
contenido distinto con el mismo título o nombre original se señala como posible
revisión. Para sustituir una fuente, toma su ID completo de `estado` y decláralo:

```powershell
.\scripts\fuentes.ps1 anadir 'C:\Descargas\manual.pdf' --cuaderno C7 --titulo 'Manual de mecanizado' --origen 'URL o procedencia verificable' --revision 'C' --sustituye ID_COMPLETO_ANTERIOR --sincronizar
```

El original y el registro anteriores se conservan. No se borra ninguna fuente
remota. Para consultar excluyendo las revisiones sustituidas del catálogo, usa:

```powershell
.\scripts\fuentes.ps1 consultar C7 '¿Qué condiciones establece el manual para esta operación?'
```

Este comando selecciona las fuentes remotas listas, excluye las revisiones
sustituidas y comprueba que estén presentes las fuentes vigentes registradas.
También incluye las fuentes previas del cuaderno, que no están en el catálogo.
Bloquea la consulta mientras haya fuentes vigentes pendientes de sincronizar.
**La consulta directa en la web de NotebookLM puede incluir las versiones
antiguas**, porque permanecen cargadas. La exclusión se aplica mediante este
comando, no cambia la selección de la interfaz web. Las sustituciones del
catálogo solo relacionan fuentes incorporadas con este gestor.

## Estado y recuperación

```powershell
.\scripts\fuentes.ps1 estado
.\scripts\fuentes.ps1 sincronizar --simular
.\scripts\fuentes.ps1 sincronizar
.\scripts\fuentes.ps1 validar --archivos
```

`sincronizar` procesa únicamente fuentes vigentes que no estén sincronizadas.
`--simular` muestra esa selección sin acceder al servicio ni subir archivos.
`sincronizar --id ID_COMPLETO` permite comprobar una fuente concreta ya enviada.
`validar --archivos` comprueba los originales locales contra sus huellas.

La integración utiliza `nlm` (`notebooklm-mcp-cli`), instalado aparte del entorno
Python del proyecto. El adaptador se ha preparado para el contrato del CLI
0.15.8 instalado al implementar este flujo. Comprueba las credenciales antes de
consultar o subir fuentes. Si han caducado, ejecuta `nlm login`; el inicio de
sesión o una verificación de cuenta corresponden al usuario. Puedes seleccionar
otro perfil con `--perfil NOMBRE` en los comandos que acceden al servicio.

Antes de subir se guarda el estado `enviando`. Una interrupción o respuesta
incompleta deja el envío sin resolver. Al volver a ejecutar `sincronizar`, el
gestor busca la fuente por ID remoto o por el nombre estable del archivo y
reconcilia su estado. No repite automáticamente un envío dudoso. Una fuente
detectada que no está lista permanece en `procesando`.

Si la fuente no aparece tras revisar el cuaderno y confirmar manualmente su
ausencia, puedes habilitar otro intento:

```powershell
.\scripts\fuentes.ps1 reintentar ID_COMPLETO --confirmar-ausencia
.\scripts\fuentes.ps1 sincronizar --id ID_COMPLETO
```

`reintentar` vuelve a comprobar la ausencia en el servicio. Si encuentra la
fuente, exige reconciliarla mediante `sincronizar`. Un estado de error de
procesamiento remoto requiere revisión; no se da por sincronizado. El gestor
no elimina fuentes, no interpreta las respuestas como hechos comprobados y no
garantiza la disponibilidad futura del CLI o del servicio.

## Configurar otra copia e instalar el hook

En Windows y en Linux, con la carpeta conocida ya presente, instala el hook de
esta copia:

```powershell
.\scripts\fuentes.ps1 instalar-hook
```

Para una ruta distinta de la conocida:

```powershell
.\scripts\fuentes.ps1 iniciar --almacen 'RUTA'
.\scripts\fuentes.ps1 instalar-hook
```

El hook `pre-commit` valida el catálogo **del índice de Git**, sin necesitar
acceso al almacén ni a NotebookLM. También impide añadir nuevos archivos PDF
en `data/`. No restringe las figuras o salidas PDF de `TFG_Memoria/` y
`results/`.

La instalación configura `core.hooksPath=.githooks` en esta copia y rechaza
sustituir otro hook o ruta ya configurados. Los hooks son una comprobación local
y se pueden omitir mediante opciones de Git; no constituyen una política del
servidor. Al clonar el repositorio hay que instalarlos de nuevo.

En Linux o macOS sustituye `.\scripts\fuentes.ps1` por
`bash scripts/fuentes.sh`. Ambos lanzadores ejecutan Python mediante el
lanzador `uv` del proyecto con `--locked`. El gestor usa la biblioteca estándar
y no añade dependencias Python.
