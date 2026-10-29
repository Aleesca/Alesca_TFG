# Organización y flujo de trabajo de la memoria

## Propósito

`TFG_Memoria/` contiene la memoria académica del TFG como un sistema documental
modular. La división permite redactar y revisar de forma incremental sin perder
la relación entre el problema industrial, el modelo de simulación, el diseño
experimental, los resultados y las conclusiones.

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
│   ├── diagramas/          # Fuentes de figuras existentes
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
| 3. Metodología | `03_emplazamiento.tex`, `sections/emplazamiento/*.tex` y módulos de `03_sistema_productivo.tex` a `05_diseno_experimental.tex` | Emplazamiento con método, criterios, aplicación, alternativas y decisión; caracterización del sistema, modelo y protocolo experimental. |
| 4. Resultados y discusión | `06_resultados.tex` y `07_discusion.tex` | Evidencia obtenida e interpretación de sus límites. |
| 5. Conclusiones | `08_conclusiones.tex` | Respuesta a los objetivos y trabajo futuro. |
| Anejos | `appendices/*.tex` | Datos, reproducción, layouts, código del modelo y evidencia extensa. |

`main.tex` fija el orden de lectura y activa la bibliografía con `refs.bib`.
Los anejos permanecen inactivos hasta que tengan contenido revisado. El anejo
`d_codigo_modelo.tex` será obligatorio en la entrega final e incluirá los
archivos fuente que produzcan el modelo y sus resultados.

## Unidad y ciclo de redacción

La unidad normal de trabajo es una subsección. Antes de redactarla se determina
su propósito narrativo, las decisiones del autor, la evidencia disponible, las
fuentes necesarias, los recursos visuales y su relación con los apartados
vecinos.

El procedimiento detallado está en
[`docs/metodologia_redaccion.md`](docs/metodologia_redaccion.md).

La [voz gramatical](docs/criterios_redaccion_y_decisiones.md#voz-gramatical-y-persona-de-la-memoria)
y los demás criterios de estilo se definen en los criterios de redacción.

La secuencia del estado del arte está en el capítulo y en los
[criterios editoriales](docs/criterios_redaccion_y_decisiones.md).

## Gestión editorial

| Documento | Responsabilidad |
|---|---|
| `indice_detallado_memoria.md` | Orden del PDF y función de cada apartado. |
| `metodologia_redaccion.md` | Ciclo incremental de escritura y revisión. |
| `criterios_redaccion_y_decisiones.md` | Criterios de redacción y decisiones aún abiertas. |
| `requisitos_reglamento.md` | Requisitos formales confirmados y por verificar. |
| `plan_fuentes.md` | Criterio bibliográfico y necesidades de los apartados que faltan. |
| `citas_pendientes_redaccion.md` | Afirmaciones que aún requieren respaldo. |
| `plan_figuras_diagramas.md` | Criterios de figuras y de las gráficas de resultados. |
| `emplazamiento-ahp-caso-datos.md` | STEP, masas y materiales de culata y cigüeñal. |

## Figuras

Las nuevas figuras siguen el
[flujo ligero propietario](docs/criterios_redaccion_y_decisiones.md#flujo-ligero-para-nuevas-figuras),
que regula la preparación por lote, la integración por etiqueta y la revisión
en el PDF. Las fuentes de los diagramas existentes están en
`Figuras/diagramas/`.

## Incorporar contenido nuevo

Durante la planificación se resuelven la función narrativa, la ubicación y los
entregables de los pasos siguientes; tras la orden de implementar, se aplica
solo lo acordado. Una necesidad de cambiarlo se trata como desvío del plan.

1. localizar su función en el índice detallado;
2. decidir si amplía una subsección o necesita una responsabilidad nueva;
3. contrastar afirmaciones con implementación, evidencia o bibliografía;
4. redactar en el módulo temático correspondiente;
5. resolver o comunicar las citas y referencias todavía pendientes;
6. compilar y revisar el resultado visual y argumental.

No se creará un archivo por cada cambio menor. Un módulo nuevo requiere una
responsabilidad propia o un ciclo de revisión independiente.

## Compilación

Desde esta carpeta:

```bash
latexmk -pdf -interaction=nonstopmode -halt-on-error main.tex
```

Los archivos auxiliares y el PDF se generan localmente y no se versionan. La
receta de `.vscode/settings.json` ejecuta el mismo flujo.
