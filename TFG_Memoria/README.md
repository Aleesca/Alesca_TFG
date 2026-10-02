# Organización y flujo de trabajo de la memoria

## Propósito

`TFG_Memoria/` contiene la memoria académica del TFG como un sistema documental
modular. La división permite redactar y revisar de forma incremental sin perder
la relación entre el problema industrial, el modelo de simulación, el diseño
experimental, los resultados y las conclusiones.

La carpeta no contiene una segunda gobernanza independiente. Sus instrucciones
locales especializan el gobierno del repositorio y coordinan la memoria con la
implementación, los datos, las pruebas y las especificaciones funcionales.

## Vista general

```text
TFG_Memoria/
├── main.tex                 # Metadatos y orden de ensamblado
├── preamble.sty             # Formato, paquetes y macros comunes
├── refs.bib                 # Referencias verificadas compartidas
├── sections/                # Preliminares y cuerpo académico
├── appendices/              # Esqueletos de evidencia de apoyo
├── docs/                    # Planificación y control editorial
├── Figuras/
│   ├── diagramas/          # Fichas y fuentes editables
│   └── resultados/         # Gráficas derivadas de datos
├── AGENTS.md               # Reglas específicas de la memoria
└── .gitignore              # Exclusión de artefactos generados
```

## Arquitectura académica

| Bloque del PDF | Módulos | Función |
|---|---|---|
| Preliminares | `sections/00_*.tex` | Portada, agradecimientos, resumen, índices y glosarios. |
| Antes de la introducción | `00_declaracion_ia_generativa.tex` | Declaración no numerada, dentro de la paginación arábiga del cuerpo. |
| 1. Introducción | `01_introduccion.tex` | Motivación, objetivos, alcance y estructura. |
| 2. Estado del arte | `02_estado_arte.tex` | Fundamentos y antecedentes bibliográficos. |
| 3. Metodología | `03_sistema_productivo.tex` a `05_diseno_experimental.tex` | Sistema real, modelo de simulación y protocolo experimental. |
| 4. Resultados y discusión | `06_resultados.tex` y `07_discusion.tex` | Evidencia obtenida e interpretación de sus límites. |
| 5. Conclusiones | `08_conclusiones.tex` | Respuesta a los objetivos y trabajo futuro. |
| Anejos | `appendices/*.tex` | Datos, reproducción, layouts, código del modelo y evidencia extensa. |

`main.tex` conserva el orden de lectura y activa solo los módulos que tienen
contenido real. Los anejos, la lista de símbolos y la bibliografía permanecen
inactivos mientras estén vacíos. El anejo `d_codigo_modelo.tex` será obligatorio
en la entrega final e incluirá los archivos fuente versionados que produzcan el
modelo y sus resultados.

## Capas de trabajo

1. **Normativa:** registra requisitos formales confirmados y su fuente.
2. **Argumental:** relaciona motivación, objetivos, método, evidencia y cierre.
3. **Documental:** reparte el texto compilable entre módulos con responsabilidad
   reconocible.
4. **Editorial:** conserva decisiones, fuentes, citas, figuras y referencias
   pendientes en registros especializados.
5. **Evidencia:** conecta tablas y gráficas con datos, escenarios y ejecuciones
   reproducibles.
6. **Mantenimiento:** centraliza metadatos, estilo, macros y exclusiones de
   artefactos generados.

## Unidad y ciclo de redacción

La unidad normal de trabajo es una subsección. Antes de redactarla se determina
su propósito narrativo, las decisiones del autor, la evidencia disponible, las
fuentes necesarias, los recursos visuales y su relación con los apartados
vecinos.

El ciclo obligatorio es:

1. recoger la voz y las decisiones del autor;
2. contrastar código, datos, pruebas y especificaciones;
3. localizar y verificar las fuentes externas necesarias;
4. redactar distinguiendo hechos, decisiones, resultados e interpretaciones;
5. actualizar citas, figuras y referencias pendientes;
6. compilar y revisar localmente;
7. releer el bloque completo al cerrar una sección.

Los pasos 1–3 y el diseño de los recursos visuales preparan el acuerdo durante
la planificación. La orden del usuario de implementar lo cierra y permite
comenzar la redacción y verificación sin otra confirmación, conforme a la
[invariante global](../AGENTS.md#invariante-global-separación-de-planificación-e-implementación).
El plan puede ser un archivo o un mensaje acordado en chat; no hace falta crear
un documento para cada retoque. Durante la ejecución se conserva íntegro,
incluidas sus casillas, estados y enlaces, y el seguimiento se registra en
`../plans/ejecucion/<nombre-del-plan>.md`. Allí se identifica la orden autorizada,
se enlazan las evidencias y se compara el SHA-256 del archivo con el inicial al
cerrar, o se identifica el mensaje autorizado si el plan está en chat.

Un hallazgo que exija cambiar el acuerdo detiene toda la implementación y se
registra con su impacto, conservando el trabajo. Solo una instrucción explícita
del usuario reabre la planificación; después de revisar el plan se requiere una
nueva orden para implementar. Los registros editoriales que actúen como plan
cerrado también quedan protegidos íntegramente.

El procedimiento detallado está en
[`docs/metodologia_redaccion.md`](docs/metodologia_redaccion.md).

Las directrices de redacción se consultan en sus destinos propietarios:
la [skill académica](../.agents/skills/redactar-latex-academico/SKILL.md#1-matriz-de-tono-y-registro)
conserva la matriz de tono; la
[guía de redacción](../.agents/skills/redactar-latex-academico/references/guia-redaccion.md#patrones-de-redaccion-del-corpus),
la densidad, los conectores, el ritmo, los giros y los ejemplos; y el
[registro editorial](docs/criterios_redaccion_y_decisiones.md#voz-gramatical-y-persona-de-la-memoria),
la voz gramatical y el mapa completo de distribución.

La secuencia y el seguimiento histórico de los seis apartados del estado del
arte están en el [plan operativo de redacción](../plans/redaccion-estado-del-arte.md).
Los planes históricos se conservan sin migrar; el seguimiento de nuevas
ejecuciones se mantiene fuera del plan cerrado.

## Gestión editorial

| Documento | Responsabilidad |
|---|---|
| `indice_detallado_memoria.md` | Arquitectura prevista y función narrativa de cada apartado. |
| `metodologia_redaccion.md` | Ciclo incremental de escritura y revisión. |
| `criterios_redaccion_y_decisiones.md` | Criterios comunes y decisiones autorales pendientes. |
| `requisitos_reglamento.md` | Requisitos formales confirmados y por verificar. |
| `plan_fuentes.md` | Necesidades bibliográficas por tema. |
| `citas_pendientes_redaccion.md` | Afirmaciones que aún requieren respaldo. |
| `plan_figuras_diagramas.md` | Inventario y trazabilidad de recursos visuales. |
| `referencias_cruzadas_pendientes.md` | Relaciones internas sin etiqueta estable. |
| [Plan operativo del estado del arte](../plans/redaccion-estado-del-arte.md) | Tareas, entregables, criterios y seguimiento histórico del capítulo 2. |
| `../plans/ejecucion/<nombre-del-plan>.md` | Autorización, estado, incidencias y verificaciones de cada ejecución, separados del plan cerrado. |

Los registros especializados evitan mezclar en una lista genérica problemas
que tienen ciclos de resolución diferentes. Se actualizan dentro de lo acordado
siempre que no actúen como plan cerrado; en ese caso el avance se registra fuera.

## Figuras reproducibles

Los diagramas explicativos usarán un identificador estable `FIG-xxx`. Cada
figura tendrá, cuando proceda:

```text
FIG-xxx.md    # Intención, contenido, fuentes y verificación
FIG-xxx.tex   # Fuente TikZ editable, o FIG-xxx.py para una gráfica
FIG-xxx.pdf   # Exportación consumida por la memoria
```

Las gráficas de resultados deben registrar además los datos de entrada, el
comando de generación y la revisión del repositorio de la que proceden.

## Incorporar contenido nuevo

Durante la planificación se resuelven la función narrativa, la ubicación y los
entregables de los pasos siguientes; tras la orden de implementar, se aplica
solo lo acordado. Una necesidad de cambiarlo se trata como desvío del plan.

1. localizar su función en el índice detallado;
2. decidir si amplía una subsección o necesita una responsabilidad nueva;
3. contrastar afirmaciones con implementación, evidencia o bibliografía;
4. registrar las citas, figuras o referencias todavía pendientes;
5. redactar en el módulo temático correspondiente;
6. actualizar los registros afectados;
7. compilar y revisar el resultado visual y argumental.

No se creará un archivo por cada cambio menor. Un módulo nuevo requiere una
responsabilidad propia o un ciclo de revisión independiente.

## Compilación

Desde esta carpeta:

```bash
latexmk -pdf -interaction=nonstopmode -halt-on-error main.tex
```

Los archivos auxiliares y el PDF se generan localmente y no se versionan. La
receta de `.vscode/settings.json` ejecuta el mismo flujo.
