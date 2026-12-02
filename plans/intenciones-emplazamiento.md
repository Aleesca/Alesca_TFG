# Intenciones para la elección de emplazamiento con U-45-COM

Quiero llevar a cabo internamente la nueva selección de emplazamiento a partir
del proceso de fabricación, la distribución interior y la operación ya cerrados
en `U-45-COM` (`300.000` piezas buenas/año por familia y `303.461` entradas con
`η = 0,9906`). Partimos sin candidaturas activas (descartados ya los
antecedentes insuficientes, incluida la agrupación de cinco parcelas de Ircio
de `20.600 m²`) para localizar **cuatro alternativas nuevas**, documentarlas
con la Sede Electrónica del Catastro y Google Earth, compararlas bajo los
quince criterios ratificados y establecer puntuaciones sólidas sin las
horquillas amplias de la fase previa sin producción definida.

El alcance de estas intenciones es llegar internamente a la elección motivada
de parcela en datos, cálculos y documentación operativa. Quedan fuera la
redacción o reestructuración de `TFG_Memoria/` (reservada a una fase
posterior), el proyecto constructivo de nave, los costes y plazos de obra y el
proyecto de instalaciones de detalle.

## 1. Búsqueda y cribado de cuatro alternativas nuevas

La nueva búsqueda compara **cuatro fincas nuevas** de cabida bruta semejante en
parques y municipios distintos (máximo una parcela por parque/municipio), tras
retirar del conjunto candidato las cuatro parcelas de la primera búsqueda
(`Tarancón I-12`, `Noblejas I-12-1`, `Noblejas I-14-3` y `Noblejas I-14-1`) y
descartar `Parc Sagunt II IN-1`. Para cada oferta se contrasta el desembolso
del suelo que se adquiriría y se desglosa la superficie en cuatro capas
disjuntas (`S_bruta = S_caja + S_resguardo + S_ampliable contigua + S_exceso`).
El criterio de superficie se aplica solo al cribado previo y no modifica los 33
juicios ni las 15 rúbricas AHP:

- **Banda orientativa de cabida bruta:** `50.000 – 70.000 m²` en parcelas
  regulares (piso funcional `46.652,80 m²` más retranqueos y ampliación
  contigua moderada de `~30–60 m`), admitiendo hasta `75.000 m²` únicamente si
  existe merma geométrica acreditada que mantenga la superficie útil contigua
  dentro de la misma escala, con dispersión del cuarteto `S_max / S_min ≤ 1,40`
  (límite máximo `1,50`).
- **Puerta de entrada obligatoria (7 controles):** (1) RC única y GML INSPIRE
  con cabida contrastada; (2) ancho útil `≥ 195–205 m` y contención verificada
  de `241,0 × 183,2 m` y `244,0 × 191,2 m` aplicando ya el retranqueo real de
  la ordenanza; (3) enlace operativo viable del frente Oeste (camiones) y Sur
  (personal) al vial público real; (4) urbanización consolidada con vial
  pavimentado existente en Catastro y Google Earth; (5) planeamiento/ordenanza
  primaria que acredite uso industrial compatible (`A-01`), ocupación,
  edificabilidad, altura y retranqueos; (6) oferta pública individual vigente
  (`≥ 2023`, sin IVA ni obra) con `€/m²` y desembolso total; y (7) diversidad
  territorial con señal documental oficial de redes (`A-03` a `A-05`).

- **Entrega incremental por candidatura:** quiero ir cerrando y validando las
  cuatro alternativas una a una (cada parcela verificada con sus siete
  controles antes de pasar a la siguiente), evitando búsquedas abiertas en
  bloque que no cierren resultados verificables. Como primeras pistas a
  comprobar dentro de la banda compacta figuran suelo urbanizado junto a la
  A-2 en **Épila** y parcelas de **SEPIDES en PEPA Avilés**, sujetas a los
  mismos siete controles sin compromiso previo.

Quiero localizar **cuatro alternativas nuevas** que satisfagan simultáneamente
los requisitos reales de parcela impuestos por `U-45-COM` en la
[ficha de requisitos de parcela](../specs/especificacion-parcela.md#requisitos-de-parcela-impuestos-por-la-referencia-interior-u-45-comercial):

- Caja de nave de `193,0 × 125,2 m` (`24.163,60 m²` PB / `25.603,60 m²`
  construidos con `SUP-08` en tres plantas) y altura libre bajo cercha de
  `10,00–10,50 m` (`5N/5N · 3,60 m`).
- Rectángulo exterior de cribado condicionado de **`241,0 × 183,2 m = 44.151,20
  m²`** (`46.652,80 m²` en sensibilidad), integrando playa común Oeste de
  `32 m`, dos plazas de espera de `20 × 4 m`, vial perimetral PCI (`RD
  164/2025`, `>= 95,46 m` de fachada accesible) y aparcamiento operativo al Sur
  (`228–264` plazas; banda de `274` plazas con `9` PMR), priorizando parcelas
  individuales con margen contiguo edificable para ampliación futura (o
  agrupaciones solo si acreditan disponibilidad conjunta, continuidad física y
  régimen urbanístico compatible).
- Comprobación documental de admisión `A-01` a `A-07` conforme a
  [SPEC-001](../specs/SPEC-001-evaluacion-emplazamientos-ahp.md#comprobaciones-y-alcance-de-la-decisión):
  uso industrial principal compatible con mecanizado, temple por inducción,
  rectificado CBN y lavado industrial; contorno útil con retranqueos,
  ocupación, edificabilidad y alturas; evidencias de electricidad (`288 kW`
  parciales catalogados para hornos `OP-80`), agua, saneamiento/vertidos y
  retirada segregada de virutas de aluminio, acero y lodos CBN (`1.328,95
  t/año` de remoción bruta de sólidos); y acceso de semirremolque desde la red
  viaria.

[Ficha de parcela U-45-COM](../specs/especificacion-parcela.md#requisitos-de-parcela-impuestos-por-la-referencia-interior-u-45-comercial) ·
[Acometidas y corrientes](../docs/inventario-equipos-comerciales.md#acometidas-y-corrientes-residuales)

## 2. Comprobación parcelaria en Catastro y Google Earth

Para las **cuatro alternativas nuevas** quiero recopilar la base gráfica y
registral trazable:

- Identificación de referencia catastral, superficie catastral frente a cabida
  comercial de la oferta, ficha urbanística o plano oficial acotado y descarga
  del contorno GML oficial en `data/emplazamiento/geometria/`.
- Capturas limpias del visor de la Sede Electrónica del Catastro y vistas
  satelitales de Google Earth en `data/emplazamiento/capturas/`, comprobando
  visualmente accesos de vehículos pesados, entorno colindante, rasante y
  posibles afecciones.

Quiero encargar esta exploración visual a **Gemini 4 Hydrogen** usando el
**navegador integrado** (computer use), y que **las consultas de las parcelas
seleccionadas queden abiertas en el navegador integrado del hilo principal**
para poder inspeccionarlas directamente.

## 3. Búsqueda web de los quince criterios y puntuaciones sólidas

Quiero encargar a **Gemini 4 Hydrogen** (priorizando fuentes oficiales de
España y la Unión Europea) la búsqueda web verificada de evidencias para los
quince criterios de
[SPEC-001](../specs/SPEC-001-evaluacion-emplazamientos-ahp.md#quince-criterios-y-economía)
en las **cuatro nuevas alternativas**, con especial atención a cerrar con datos
trazables los aspectos que anteriormente generaban horquillas amplias:

- **Restricciones medioambientales:** planeamiento aplicable, ordenanzas
  municipales de emisiones, ruido y vertidos y colindancia con espacios
  naturales protegidos, contrastados ya frente a las corrientes reales del
  proceso definido.
- **Competencia y gestión de residuos:** acreditación de las cuatro familias de
  capacidad industrial y de las cuatro familias LER (`12 01 01/03`
  diferenciando reciclado `R4` de `R13`, `12 01 09*`/`12 03 01*`,
  `15 01 10*`/`15 02 02*` y `12 01 14*`/`12 01 15`) a `<= 90 min` por carretera
  en ambos sentidos.
- **Facilidad gubernamental:** comprobación de las cuatro funciones publicadas
  en cada comunidad y municipio (interlocución, acompañamiento, coordinación
  administrativa y orientación financiera).
- **Acceso a instalaciones y servicios `A-03` a `A-05`:** electricidad, agua,
  saneamiento/depuración y telecomunicaciones documentados a escala de parque y
  de finca.
- **Precio del suelo:** priorizar ofertas públicas individuales vigentes sin
  IVA ni obra frente a muestras provinciales orientativas, registrando además
  el desembolso total de cada alternativa.
- **Resto de criterios sobre base homogénea:** demanda local (`<= 90 min`),
  acceso a distribuidores (`5` categorías `<= 90 min`), integración logística
  (Ourense, Aretxabaleta, Valladolid y sensibilidad Steyr), carga impositiva
  (IBI + IAE), humedad ERA5 (`1991–2020`), coste de agua (`10.000 m³/año`,
  calibre `25 mm`), coste de mano de obra (convenio provincial del metal,
  Oficial 1.ª), mano de obra cualificada (CNAE 10–33 y FP a `<= 60 min`,
  contrastado con los `101` trabajadores/turno de `U-45-COM` en
  [cobertura por turno](../docs/dimensionado-plantilla.md#cobertura-real-por-turno-sobre-u-45-comercial))
  y seguridad provincial (Interior y padrón 2025).

Las puntuaciones se cerrarán solo con evidencia documental verificable; si en
algún indicador falta realmente fuente pública, se conserva su intervalo
analítico sin imputar puntos medios ni inventar datos.

## 4. Comparación multicriterio y decisiones importantes

Una vez reunidas las cuatro nuevas parcelas con sus evidencias:

- Registrar las cuatro alternativas en SQLite, generar los encajes geométricos
  y el contraste de maniobras con la caja vigente `U-45-COM` y recalcular
  indicadores, balance ponderado
  (`scripts/evaluar_comparacion_emplazamientos.py`) y sensibilidad AHP
  (`scripts/calcular_sensibilidad_ahp.py`).
- Tomar las **decisiones importantes** mediante contraste conjunto entre
  **Gemini 4 Neon High** y **Grok 4.7 xhigh**:
  1. Selección de las cuatro candidaturas tras el cribado inicial y dictamen de
     admisión `A-01` a `A-07` (`cumple`, `inconcluso` o `incumple`).
  2. Auditoría y cierre sólido de las puntuaciones de los quince criterios,
     manteniendo los 33 juicios AHP ratificados salvo consulta expresa al
     usuario antes de modificar cualquier preferencia o rúbrica.
  3. Valoración comparada final y elección motivada de emplazamiento,
     registrando límites y condiciones pendientes en
     [estado de la decisión](../docs/definicion-emplazamiento.md#estado-de-la-decisión).

## 5. Reparto de agentes y condiciones de ejecución

| Bloque | Modelo asignado | Medio y alcance |
| --- | --- | --- |
| Búsqueda web de criterios, fuentes y parcelas en Sede del Catastro / Google Earth | **Gemini 4 Hydrogen** (`antigravity / gemini-4-hydrogen`, `thought_level: high`) | Búsqueda web verificada (prioridad fuentes España/UE) y comprobación parcelaria en navegador integrado dejando abiertas las pestañas consultadas |
| Decisiones clave, auditoría de notas y elección | **Gemini 4 Neon High** (`antigravity / gemini-4-neon`, `thought_level: high`) y **Grok 4.7 xhigh** (`grok / grok-4.7`, `reasoningEffort: xhigh`) | Contraste técnico-decisional sobre admisibilidad, cierre de horquillas y elección final |

Antes de adoptar decisiones operativas que alteren rúbricas o exijan buscar
fuentes adicionales para ratificar un criterio, se consultará al usuario. Al
completarse el estudio y trasladarse los resultados a los documentos dueños,
este archivo de intenciones se retirará conforme al flujo del repositorio.
