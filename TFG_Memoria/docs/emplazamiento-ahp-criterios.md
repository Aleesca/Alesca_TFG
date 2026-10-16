# Matriz de criterios e indicadores de emplazamiento

## Ponderación vigente

Las [intenciones de selección](../../docs/intenciones-emplazamiento.md) indican
utilizar las valoraciones ya aportadas por el autor como base de ponderación.
Se utiliza ponderación directa, sin solicitar ni fabricar los diecinueve juicios
pareados de la preparación AHP. La correspondencia se explica en la memoria,
`sections/emplazamiento/metodo.tex`, y se calcula con
`scripts/calcular_ponderaciones_emplazamiento.py`. Los repartos iguales de factores
mixtos son hipótesis analíticas del agente. Las restricciones ambientales se
mantienen en A-01/A-07 y no forman una ventaja compensatoria. Los pesos globales
están en `results/emplazamiento/ponderaciones-directas.json`; su suma es uno.
No se elimina ningún indicador por falta de datos. La comparación con las
entradas disponibles está en `results/emplazamiento/comparacion-directa.json`:
pesos calculados, notas y selección todavía inconclusas. El libro conserva
vacíos los juicios antiguos y la opción AHP sigue disponible para reproducir
los antecedentes. Las anclas y los estados de revisión no se dan por resueltos
al calcular los pesos.

## Estado tras la recogida de datos del 2026-10-13

La campaña de adquisición
precisa las carencias de cada indicador y conserva sus definiciones y anclas.
Los anuncios aportan geometría y áreas construidas parciales; no resuelven
la reserva útil, continuidad, cobertura de perfiles, formación o seguridad
patrimonial. La tarifa pública de agua es una entrada de cálculo condicionada
a póliza y consumo; no completa el coste del escenario.

REC-09 sigue pendiente porque no se han cuantificado las configuraciones de
proceso, pérdidas, necesidades, redes y desglose económico comparable. La
continuación confirma los cuerpos finales, delimita operaciones, calcula
calendarios nominales municipales y acepta pausas escalonadas con relevos;
permanecen condiciones locales, grados/tratamientos y dotación por resolver. No se presenta
el paquete como revisado ni se activan los 19 juicios de REC-10. Las anclas
económicas continúan candidatas: no se ajustan retrospectivamente al precio
parcial del suelo o a la renta. El
[inventario por clave](../../data/emplazamiento/recogida-datos-emplazamiento-lagunas.csv)
incluye E-01 derivado, las nueve mediciones directas y sus dependencias.

## Condición y relación con el caso

**Revisión de entrada, 2026-10-13:** se conservan seis familias y diez
indicadores para espacios físicos concretos. BASE comprende solo culata y
cigüeñal, con 300.000 piezas/año de cada familia. Compra y alquiler son
variantes contractuales del mismo inmueble. Las anclas siguientes permanecen
candidatas, especialmente E-01: aún no existe desglose económico completo que
permita justificarlas para esta frontera. ND no autoriza retirar indicadores.
En A-02 se exige geometría básica y suficiencia para el extremo superior
pertinente; en A-03 a A-06 faltan rangos del caso y capacidades atribuibles.
El libro registra por separado necesidades y capacidades, con unidad, fecha
y procedencia. Una capacidad inferior al mínimo supone incumplimiento; una
capacidad entre extremos conserva inconclusión. Ninguna superficie publicada
del parque acredita por sí sola encaje del inmueble.

La preparación AHP del 2026-10-13 preveía revisar fichas, predimensionado,
matriz y escalas antes de recoger juicios. La ponderación directa vigente
reemplaza esa dependencia; revisión y cobertura conservan sus lagunas.
La selección
regional recibida comprende Castilla y León, Aragón y Galicia; las fichas de
parques y los reemplazos investigados están en el
[informe territorial](emplazamiento-ahp-regiones.md).

**Estado, 2026-10-08:** propuesta de entrada para revisión. Las escalas de este
documento son convenciones candidatas del caso académico, no umbrales legales
ni estadísticas del sector. No se han obtenido preferencias, calculado pesos
o clasificado parques. La cobertura todavía no permite confirmar seis
alternativas comparables ni cerrar los mínimos de servicios del caso.

Los [escenarios preliminares](emplazamiento-ahp-caso-datos.md) mantienen
independientes volumen, calendario y superficie interior exploratoria. Potencia,
agua, plantilla, flujos logísticos y parcela necesaria siguen pendientes.
Las asignaciones geométricas no se utilizan como prueba de encaje. El
[marco español](emplazamiento-ahp-marco-espana.md) identifica la documentación
necesaria y sus dependencias territoriales.

## Clasificación de los quince factores

La clasificación conserva todos los factores prioritarios del inventario del
usuario. Un factor puede originar un requisito de admisibilidad y una ventaja
posterior, pero la ventaja solo se compara entre alternativas admisibles.
Los indicadores son candidatos: se activarán únicamente cuando exista evidencia
verificable y capacidad de diferenciar alternativas. La falta de datos no
justifica puntuar calidad documental en lugar de la prestación que interesa.

| Factor | Tratamiento propuesto | Destino y regla contra duplicidades |
|---|---|---|
| 1. Demanda y mercado | Contexto y escenarios de clientes. | No puntuar población, matriculaciones ni cercanía a fábricas como ventas. Los tiempos de los flujos explícitos se contabilizan en L-01; el coste, en E-01. |
| 2. Suelo/nave | Admisibilidad: encaje y uso; comparación de coste y expansión. | A-02 comprueba encaje; E-01 incluye adquisición/adecuación; I-01 mide únicamente reserva adicional utilizable y contigua. |
| 3. Proveedores y continuidad | Contexto de entradas y candidato puntuable M-01. | Contar proveedores distintos que acrediten la familia y condición de entrada requerida. No contar empresas de un clúster sin correspondencia de producto ni repetir distancia o precio. |
| 4. Conectividad logística | Admisibilidad del acceso; candidatos L-01 y L-02. | L-01 compara tiempo de rutas de una red común; L-02 servicio intermodal utilizable. Transporte y manipulación monetarios pertenecen solo a E-01. |
| 5. Regulación/medioambiente | Admisibilidad y contexto de tramitación. | A-01 y A-07; carga económica y plazo documentados en E-01/E-02, sin un premio independiente por menor exigencia legal. |
| 6. Fiscalidad | Componente económico. | IBI, IAE, ICIO y tasas se incorporan una vez a E-01, con régimen, bases, exenciones, fecha y periodicidad. |
| 7. Tejido industrial/competencia | Contexto; evidencia para proveedores y personas. | No premiar densidad industrial como indicador adicional ni penalizar automáticamente concentración. Las capacidades concretas alimentan M-01/P-01. |
| 8. Clima | Contexto, costes y continuidad. | Climatización en E-01; interrupciones documentadas en I-02. Una misma incidencia no se vuelve a puntuar en O-01. |
| 9. Agua | Admisibilidad, coste y continuidad. | A-04 comprueba suficiencia/calidad; precio y tratamientos en E-01; interrupciones en I-02. Sin prospecciones ni captación presupuesta. |
| 10. Residuos/efluentes | Admisibilidad y componente económico. | A-05 separa aceptación de residuos y efluentes; recogida, transporte y tratamiento en E-01. Cercanía no demuestra servicio. |
| 11. Coste laboral | Componente económico por perfil/turno. | E-01 incluye coste empresarial pertinente. No utilizar salario medio regional como plantilla del caso. |
| 12. Talento/formación | Candidatos P-01/P-02 y contexto. | Distinguir cobertura de perfiles de acceso a formación pertinente. Centros cercanos no equivalen a trabajadores disponibles. |
| 13. Incentivos | Escenario económico. | Base sin ayudas no concedidas; sensibilidad mediante importe elegible respaldado. No asignar un peso independiente a una ayuda ya descontada en E-01. |
| 14. Energía/infraestructuras | Admisibilidad, coste y continuidad. | A-03 usa potencia de demanda y condiciones de conexión; costes en E-01 e interrupciones en I-02. No sumar capacidades cartográficas de nudos. |
| 15. Seguridad/continuidad | Admisibilidad general, contexto y candidato O-01. | O-01 aborda seguridad patrimonial del parque; continuidad externa en I-02. Incendios reciben exclusivamente el detalle mínimo acordado. |

## Admisibilidad documental

Cada comprobación conserva estado **cumple**, **incumple** o **inconcluso**,
con fuente, fecha, ámbito y motivo. «Cumple» se limitará al requisito documental
del caso académico: no certifica una inversión. El estado conjunto es incumple
si existe un incumplimiento respaldado; inconcluso si falta algún requisito
crítico; cumple solo cuando todos estén comprobados. Ninguna puntuación
compensa un incumplimiento y un dato desconocido no acredita cumplimiento.

| ID | Comprobación | Evidencia necesaria y laguna actual |
|---|---|---|
| A-01 | Compatibilidad urbanística y ambiental del uso. | Instrumento vigente y condiciones atribuibles al ámbito, junto con clasificación documental del proyecto. Las descripciones comerciales no bastan. |
| A-02 | Encaje físico y disponibilidad. | Oferta actual atribuible, geometría, ocupación y edificabilidad; necesidades interiores y exteriores del caso y encaje preliminar trazable. AG-01 a AG-03 no cierran este requisito. |
| A-03 | Electricidad suficiente. | Demanda del caso y evidencia del punto, gestor, potencia y condiciones de conexión. Ambos términos siguen sin cerrar. |
| A-04 | Agua suficiente y apropiada. | Balance, calidad requerida y condiciones del suministrador. Existencia de red no equivale a suficiencia. |
| A-05 | Destino de residuos y efluentes. | Flujos del caso, gestores/destinos y aceptación documental de materiales, cantidades y vertidos. Se conservan separados. |
| A-06 | Acceso de mercancías. | Acceso final y restricciones para vehículos/frecuencias del caso, sin deducir aptitud de una carretera próxima. |
| A-07 | Condicionantes territoriales y seguridad general. | Cobertura cartográfica, planeamiento y condiciones publicadas; incendios solo con el detalle mínimo acordado, sin geotecnia. |

## Jerarquía candidata y definiciones

Las seis familias reproducen la agrupación prevista. M y O tienen un solo
indicador candidato: su peso local es 1 por estructura. En la ponderación
directa, el peso de familia es la suma de los pesos globales de sus indicadores
y los pesos locales son sus proporciones. Si fuera necesario revisar la
jerarquía, se revisará la entrada de criterios y se expondrá el efecto;
no se atribuirá un valor ficticio al parque para conservar la jerarquía.

| ID | Familia e indicador | Definición, unidad y sentido favorable | Fuente y condición para medir |
|---|---|---|---|
| M-01 | Mercado y suministro: alternativas de suministro compatibles. | Número de proveedores distintos, verificables y con condiciones compatibles para la familia de entrada más dependiente; mayor es mejor. | Fabricantes/proveedores originales y fichas de suministro. La red, los materiales y el estado de entrada deben fijarse previamente; disponibilidad por confirmar no se cuenta como proveedor. |
| L-01 | Logística: tiempo de la red. | Media de minutos por trayecto, ponderada por número de viajes anuales de una red idéntica de clientes/proveedores; menor es mejor. | Rutas y restricciones trazables, origen/destino y frecuencias explícitos. Base España y sensibilidad europea. No monetizar ese tiempo otra vez dentro de este indicador. |
| L-02 | Logística: servicio intermodal efectivo. | Nivel observable del servicio apto para los flujos previstos; mayor es mejor. | Gestor/operador y servicio en operación; incluir transporte hasta terminal y manipulación en E-01. Proximidad o un anuncio futuro no acreditan servicio. |
| E-01 | Implantación y economía: coste comparable. | Coste total territorial del escenario en millones de euros constantes de 2026: inicial más recurrente anual por horizonte; menor es mejor. | Desglose por conceptos, cantidades, tarifas y fecha. Base 10 años sin descuento; sensibilidad 5/15. Un dato histórico necesita conversión explícita; un componente desconocido no se supone cero. |
| E-02 | Implantación y economía: puesta a disposición. | Meses desde un mismo hito hasta disponer del terreno/nave y conexiones necesarias; menor es mejor. | Calendario de propietario/gestores y procedimientos documentados. Se compara plazo como prestación; no incluir una penalización monetaria del mismo retraso en E-01. |
| I-01 | Infraestructuras y medioambiente: reserva de ampliación. | Superficie adicional contigua utilizable dividida por superficie de parcela del escenario; mayor es mejor. | Plano, condiciones de uso, disponibilidad y superficie necesaria del caso. Se mide reserva adicional, sin reutilizar la superficie base de A-02. |
| I-02 | Infraestructuras y medioambiente: interrupciones externas. | Horas/año de interrupción de acceso o servicios relevantes en un periodo y ámbito comunes, contando una vez episodios simultáneos; menor es mejor. | Historial documentado de gestores/operadores, periodo y cobertura; no convertir ausencia de estadísticas en cero interrupciones. No sumar duraciones duplicadas de un mismo episodio. |
| P-01 | Personas: cobertura de perfiles. | Fracción de perfiles/turnos cuya necesidad del caso puede cubrirse con evidencia territorial pertinente; mayor es mejor. | Necesidades cuantificadas y fuentes con población, territorio y fecha equivalentes. Un título o un centro formativo no demuestra disponibilidad de contratación. |
| P-02 | Personas: acceso a formación pertinente. | Media de minutos desde el parque a centros que impartan programas pertinentes, ponderada por necesidades de formación explícitas; menor es mejor. | Oferta educativa oficial, localización y rutas con la misma regla en los seis parques. Se limita a acceso formativo, separado de P-01. |
| O-01 | Entorno operativo: seguridad patrimonial. | Nivel documentado de control de acceso y vigilancia del parque; mayor es mejor. | Gestor del parque y condiciones de servicio, con cobertura/horario. No mide incendios ni repite riesgos climáticos o cortes de suministro. |

La escala económica compara el mismo alcance de costes en todos los parques;
no es admisible completar conceptos de una alternativa y omitirlos de otra.
Los costes comunes que se excluyan por no diferenciar ubicaciones se deben
identificar y justificar antes de calcular, conservando los costes territoriales
que sí cambian. La cobertura de personas se debe definir por perfiles y turnos,
sin elegir retrospectivamente denominadores favorables.

## Reglas de periodo y denominador preparadas en la reanudación

Estas propuestas concretan qué datos pediría la medición vigente; no fijan
valores territoriales ni cambian la definición de los indicadores.

| Indicador | Propuesta de aplicación | Condición que impide calcular ahora |
|---|---|---|
| E-02 | T0 común: fecha de fijación del mismo paquete BASE y comienzo supuesto de los procedimientos de adquisición/conexión. T1 por espacio: concurrencia de posesión exigible y servicios necesarios disponibles en puntos/umbrales definidos. Las tramitaciones paralelas no se suman. | Faltan necesidades y cronogramas documentados de propietario/suministradores. Conservar la frontera de terreno/nave y conexiones del indicador; no sustituirla silenciosamente por apertura productiva ni incluir una penalización monetaria del mismo retraso. |
| I-02 | Ventana candidata 2021–2025, cinco años completos, solo si hay registros íntegros comparables en los seis espacios; en otro caso, intersección común explícita o ND. Horas únicas de episodios divididas por años de exposición. | Faltan bitácoras, puntos/servicios, umbrales y periodos de cobertura. No se presume necesidad de cada servicio durante 24/7 todo el año. Hay que identificar su calendario necesario y pertinencia de cada episodio; simultaneidad se cuenta una vez. |
| P-01 | Aplicación literal: denominador de pares distintos perfil×turno requeridos; numerador de pares cuya necesidad completa puede cubrirse con evidencia territorial comparable. | No hay perfiles y cantidades por turno, frontera de captación ni evidencia de disponibilidad. Una falta de fuente sigue ND; no se pesa por plantilla, lo que cambiaría la definición vigente. |
| P-02 | Minutos al programa oficial pertinente ponderados por plazas/personas que el caso necesita por programa en un mismo ciclo formativo. | Faltan programas y necesidades cuantificadas, oferta vigente y regla común de rutas/horarios. No omitir una necesidad sin oferta ni ponderar por matrícula regional. |

Periodo de I-02, hito común y necesidades deben revisarse antes de aplicarlos;
la evidencia territorial no permite aún esa aplicación. Las propuestas no
aprueban un cambio de alcance ni un indicador nuevo. No requieren escoger
denominadores a partir de los parques con datos más favorables.

## Anclas candidatas para revisión

Todas las puntuaciones pertenecen al intervalo 0–100. En indicadores numéricos
se interpola linealmente entre anclas y se satura en los extremos; en los
cualitativos solo se admiten los niveles descritos. Las anclas son elecciones
de preferencia del caso, aún pendientes de revisión, y permanecen independientes
del mínimo o máximo de los parques presentes. No se presentan como estándares
industriales, límites legales ni hallazgos empíricos.

| Indicador | Anclas candidatas: valor → puntuación | Justificación de la propuesta y límite |
|---|---|---|
| M-01 | 1 → 0; 2 → 50; 3 → 100. | Distingue fuente única, alternativa y redundancia adicional. La escala no acredita independencia industrial real ni asegura suministro. Ningún proveedor verificado: 0 → 0, sin confundirlo con ND. |
| L-01 | 60 min → 100; 240 min → 50; 480 min → 0. | Referencias fijas de trayecto corto, media jornada y jornada extensa. Son preferencias de servicio propuestas; requieren flujos comunes y revisión antes de aplicarlas. |
| L-02 | Ausencia documentada de servicio apto en operación → 0; terminal operativa con servicio apto y acceso documentados → 50; servicio apto, operativo y condiciones/frecuencia documentadas para la red → 100. | Diferencia prestación efectiva y disponibilidad de servicio de la mera existencia física. ND no se asigna al primer nivel. |
| E-01 | 50 M€ → 100; 100 M€ → 50; 200 M€ → 0. | Referencias económicas exploratorias amplias para el mismo escenario y año monetario; no constituyen presupuesto ni precios investigados. Deben revisarse al comprobar el orden de magnitud del desglose, antes de recoger pesos. |
| E-02 | 0 meses → 100; 12 meses → 50; 24 meses → 0. | Discrimina disponibilidad inmediata y espera de uno/dos años desde un hito común. El 0 requiere evidencia de disponibilidad, no ausencia de datos de plazos. |
| I-01 | 0 → 0; 0,25 → 50; 0,50 → 100. | Reserva del 0 %, 25 % y 50 % respecto a la parcela necesaria del escenario. No obliga a ampliar ni permite contar superficie no utilizable. |
| I-02 | 0 h/año → 100; 8 h/año → 50; 24 h/año → 0. | Referencias propuestas de continuidad anual; exigen mismo periodo de observación y cobertura. Una historia sin interrupciones debe estar documentada. |
| P-01 | 0 → 0; 0,50 → 50; 1 → 100. | Puntuación proporcional a cobertura comprobada de la misma lista de perfiles/turnos. Si el denominador o la oferta no se conocen, el resultado es ND. |
| P-02 | 0 min → 100; 30 min → 50; 60 min → 0. | Referencias fijas de accesibilidad a formación, con rutas comparables. El indicador no sustituye disponibilidad de personal. |
| O-01 | Ausencia documentada de control/vigilancia → 0; control de acceso o vigilancia con cobertura definida → 50; control de acceso y vigilancia continua documentados → 100. | Evalúa servicios patrimoniales concretos; no usa rumores, percepción regional o ausencia de noticias sobre incidentes. ND permanece desconocido. |

## Datos desconocidos y revisión previa a preferencias

Un valor desconocido se conserva vacío con estado inconcluso y motivo, fuente
que falta y alcance afectado. No se convierte en cero, no se sustituye por una
media regional y no se redistribuyen automáticamente los pesos de los
indicadores que falten. Las ayudas no concedidas permanecen fuera del coste
base. Los escenarios y datos artificiales de comprobación deben identificarse
y mantenerse separados de hechos observados en parques.

La revisión tiene que resolver: escenarios de entrada y red logística;
indicadores realmente respaldados y diferenciadores; denominadores de cobertura;
orden de magnitud de las anclas económicas; y suficiencia de alternativas.
La preparación AHP implicaba quince comparaciones entre familias y cuatro
entre parejas de indicadores. En la aplicación vigente no se solicitan esas
respuestas: se usan los pesos directos y se mantiene la revisión de datos y
escalas pendiente donde falta evidencia.

Las anclas numéricas y cualitativas son propuestas explícitas de esta
matriz. Siguen pendientes de revisión.
