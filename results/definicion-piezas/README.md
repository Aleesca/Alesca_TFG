# Características de los cuerpos finales

Las fichas están en [definicion-tecnica-piezas.md](../../docs/definicion-tecnica-piezas.md). Estos archivos conservan su evidencia, no sustituyen un plano de fabricación liberado.

El [diseño de estudio](../../docs/diseno-fabricacion-estudio.md) añade
`estudio-fabricacion-fusion.json`, con sólidos, contactos, accesos y zonas
de corrección, y `estudio-fabricacion-calculos.json`, con reservas,
equilibrio de contactos, masas y bandas de aceptación. Se reconstruyen
con `fusion_estudio_fabricacion.py` mediante MCP Fusion y después con
`scripts/uv.ps1 run --locked python scripts/calcular_estudio_fabricacion.py`.

- `culata-fusion.json`: cuerpo «Cuerpo1» del componente «Culata», documento «Culata v2», revisión 2.
- `ciguenal-fusion.json`: cuerpo «Cuerpo1», documento «Ciguenal v1», revisión 1.
- `caracteristicas.json`: magnitudes derivadas, caras seleccionadas y huellas.
- `interfaces-fusion.json`: adyacencia de paredes y bocas de los cuatro conjuntos de conductos del cigüeñal; comparación entre ejes de culata y ocho vástagos del ensamblaje, incluidos los cilindros colineales. Amplía la caracterización original sin sustituir sus mediciones.
- `fabricabilidad-fusion.json`: nueva comprobación de todas las caras, límites muestreados de los cilindros de válvula y cribado de conductos: cuatro cilindros directos A rechazados y cuatro propuestas B de tres tramos sobre prolongaciones de ejes. Conserva revisión interna de cuerpo y última revisión de nube.
- `entrega-culata-fusion.json`: adyacencias de las ocho paredes de cámara y censo de las caras Ø11 de distribución en la culata original, leídos mediante el MCP con `readOnly=true`. Conserva el resultado del sondeo puntual y sus huellas históricas.
- `accesos-ciguenal-fusion.json`: sondeo discreto desde el exterior de dos prolongaciones de P-CIG-5-B sobre el cigüeñal original, mediante el MCP con `readOnly=true`; no demuestra contención ni un cierre fabricable. Conserva el resultado y las huellas del sondeo puntual.
- `preformas.json`: referencias condicionadas PF-CUL-01 y PF-CIG-01 por zonas y alternativas P-CIG-5-A/B con sus estados. No contiene sólidos de preforma ni sobremateriales numéricos adoptados. La interpretación está en [preformas-fabricabilidad.md](../../docs/preformas-fabricabilidad.md).
- `revision-entrega-fusion.json`: manifiesto de las copias de entrega guardadas, con archivos Fusion/STEP, huellas y comprobación de equivalencia por reimportación. Las revisiones geométricas posteriores al cribado inicial están en `revision-culata-diseno.json` y `revision-ciguenal-diseno.json`; `preformas.json` conserva el alcance de aquel cribado, no valida las copias nuevas.
- `alcance-culata-entrega.json`: superficies propuestas para mecanizado y censo de contornos y paredes sin función acreditada, excluidos del mecanizado de entrega.

Las mediciones proceden del MCP de Fusion 2706.1.14. `F000` identifica la primera cara del recorrido, con índice cero; estos identificadores solo son válidos para la revisión medida. Cada cara conserva un token y su geometría analítica. El recuento de caras cilíndricas no es un recuento de taladros. Las coordenadas pertenecen a la definición del componente, no al ensamblaje.

Para repetir la lectura, abrir los dos documentos identificados y enviar el contenido de [fusion_definicion_piezas.py](../../scripts/fusion_definicion_piezas.py) al MCP de Fusion como `script`, con `readOnly=true`. No modifica el CAD. Las revisiones nuevas requieren revisar las asociaciones funcionales de las caras antes de derivar.

La derivación local se ejecuta desde la raíz:

```powershell
& scripts/uv.ps1 run --locked python scripts/derivar_definicion_piezas.py
```

Las densidades son referencias preliminares ya aceptadas en el caso, leídas de los registros de masa históricos. Se utilizan los volúmenes medidos sin cambiar aquellos resultados.

Las vistas se obtienen con [fusion_vistas_piezas.py](../../scripts/fusion_vistas_piezas.py), también en el MCP. Aísla visualmente el cuerpo, toma vistas ortográficas y restaura cámara y visibilidad; no guarda documentos. Fusion puede marcar el documento como modificado por los cambios de visibilidad, aunque se restauren. Las capturas no incluyen válvulas, tapa, levas ni colectores.

Las fuentes de la revisión de preformas están en [preformas-fabricabilidad](../../data/emplazamiento/fuentes/preformas-fabricabilidad/). Las observaciones de CoroPlus de las fichas siguen en [definicion-piezas](../../data/emplazamiento/fuentes/definicion-piezas/). Las preformas nominales de estudio están en [data/cad/estudio](../../data/cad/estudio/); no son geometrías de suministro. Los requisitos propuestos y los pendientes de las fichas no son valores aprobados de fabricación.

Para repetir la comprobación de interfaces, enviar [fusion_interfaces_piezas.py](../../scripts/fusion_interfaces_piezas.py) al MCP con `readOnly=true` y ambos documentos abiertos. Comprueba revisión y correspondencia numérica de caras antes de reutilizar los índices, sin editar o guardar CAD. Los umbrales y sondeos son computacionales; no certifican holguras, caudal o capacidad de fabricación.

Para repetir la revisión de preformas, enviar [fusion_preformas_fabricabilidad.py](../../scripts/fusion_preformas_fabricabilidad.py) al MCP con `readOnly=true` y ambos documentos abiertos. La derivación local no crea sólidos ni asigna sobremateriales:

```powershell
& scripts/uv.ps1 run --locked python scripts/derivar_preformas_fabricabilidad.py
```

Los diagramas anotados se generan con [representar_caracteristicas_piezas.py](../../scripts/representar_caracteristicas_piezas.py), mediante uv con --locked. Los SVG conservan las capturas sin alterarlas y añaden rótulos vectoriales; los PNG son su rasterización con sharp del runtime de Codex.

Las copias de entrega se reconstruyen con [fusion_diseno_entrega.py](../../scripts/fusion_diseno_entrega.py), mediante el MCP de Fusion con escritura. El script cura las galerías originales en la copia de cigüeñal, construye las redes nuevas y los alojamientos de culata, comprueba los sólidos y guarda/exporta las copias.

## Resultados conservados y salidas de FEM

`rigidez-amarres.json` y `revision-amarre-ciguenal.json` conservan los cálculos
de amarre; `muestreo-rigidez-cad.json` y `contactos-util-cul-02-step.json`
conservan sus mediciones y la comprobación de los discos sobre el STEP.
Los scripts `fusion_estudio_fabricacion.py`, `fusion_interfaces_piezas.py`,
`fusion_muestreo_rigidez.py` y `fusion_ligamentos_equilibrado.py` también
aportan funciones importadas por constructores o cálculos vigentes.

El resultado de deformación que debe consultarse es
[deformacion-util-cul-02.json](deformacion-util-cul-02.json): el cálculo está
incompleto, no hay corte ni convergencia de deformaciones acreditados y no
se adopta el útil por ese cálculo. Corresponde a CUL-E-01, no a CUL-E-02.
La carpeta `deformacion-util-cul-02/` conserva modelos, cargas descritas en
JSON, resultados y mensajes del solver para interpretar los intentos.
`malla4-10mm/diagnostico-jacobianos.json` documenta que el truncamiento a
campos F20 reproduce el rechazo de los cinco tetraedros examinados; el
formato `.12e` elimina ese rechazo en los puntos de Gauss comprobados.
No prueba positividad continua ni resuelve la culata. Los dos scripts de
diagnóstico de esos cinco elementos agotaron esa consulta.

Las entradas `precarga*.inp`, las geometrías de CalculiX, sus matrices NPZ
y las fuerzas nodales `corte/*.npz` son salidas locales regenerables y se
excluyen de Git. Para preparar de nuevo las dos mallas y sus cargas, desde
la raíz, sin ejecutar el solver:

```powershell
& scripts/uv.ps1 run --locked python scripts/preparar_mallas_calculix.py
foreach ($malla in 'malla4-10mm', 'malla6-4mm') {
    & scripts/uv.ps1 run --locked python scripts/calcular_deformacion_util_cul_02.py --malla $malla
    & scripts/uv.ps1 run --locked python scripts/preparar_corte_util_cul_02.py --malla $malla
}
```

Esto prepara la formulación actual; las variantes históricas de entrada
permanecen en Git. Para resolver una precarga se añade `--resolver` al
comando de `calcular_deformacion_util_cul_02.py`; el ejecutable por defecto
es `~/.local/share/calculix/2.22/ccx_static.exe` y puede indicarse con
`--solver`. `--validar` comprueba la precarga tras resolverla. Preparar las
cargas de corte no calcula sus desplazamientos.

Los cuatro `mallas/export-calculix/*-nodos.csv.gz` y `*-tet10.csv.gz` son
exportaciones costosas de Mechanical y se conservan como entradas, junto
con las caras por estación, el informe de exportación, las auditorías y
`_run_export.py`. No se consideran regenerables solo por disponer de ese
exportador. Las huellas y las rutas de scripts o intermedios retirados en
los JSON identifican la ejecución histórica; no afirman que esos archivos
sigan presentes ni que una regeneración produzca los mismos bytes.
