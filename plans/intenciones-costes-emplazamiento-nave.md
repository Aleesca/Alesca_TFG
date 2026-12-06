# Intenciones para estimar el coste de emplazamiento y nave

Quiero cuantificar el primer sub-bloque de **Fábrica** del estudio de
[costes de fabricación](../docs/costes-fabricacion.md): **emplazamiento y nave**
para el escenario único vigente `V300000` (`300.000` piezas buenas/año por
familia). El trabajo se hará directamente en `main`, sin abrir una PR, y sin
editar `TFG_Memoria/`.

Quiero dejar fuera de este entregable la maquinaria de proceso, las estanterías
y medios de manutención interna, y el mantenimiento externo, repuestos y
consumibles (que se abordarán en pasos posteriores de Fábrica), así como los
bloques de Laboral, Energía y Proceso.

Quiero partir de las decisiones cerradas en sus documentos dueños sin reabrirlas:

- **Suelo:** parcela `I-12` de Tarancón (Cuenca, Senda de los Pastores, RC
  `2748501WK0224N`, `79.281 m²` catastrales y publicados, suelo sin nave) con la
  oferta individual ya registrada de `4.520.000 €` (`57,01 €/m²`) en la
  [definición del emplazamiento](../docs/definicion-emplazamiento.md#estado-de-la-decisión)
  y en `data/emplazamiento/precios-suelo.json`.
- **Nave y bloque social:** configuración interior vigente `U-45` comercial
  (`193,0 × 125,2 m`, `24.163,60 m²` en planta baja y `25.603,60 m²` construidos
  con `SUP-08` en tres plantas: `960,00 m²` PB + `720,00 m²` P2 + `720,00 m²`
  P3), altura libre bajo cercha de `10,00–10,50 m` y fachada de muelles al
  Oeste, según la
  [distribución en planta](../docs/distribucion-planta.md#envolvente-de-la-nave-vigente-u-45-com).
- **Urbanización interior y exteriores:** usos exteriores de la implantación
  Tipo A de la
  [ficha de requisitos de parcela](../specs/especificacion-parcela.md#requisitos-de-parcela-impuestos-por-la-referencia-interior-u-45-comercial)
  (`44.151,20 m²` en base / `46.652,80 m²` en sensibilidad: playa común de
  muelles, esperas, vial perimetral PCI y aparcamiento en superficie). La
  reserva contigua de ampliación (`6.562 m²`) queda como suelo disponible dentro
  de la parcela comprada y no se edifica en `V300000`.

Quiero delegar la búsqueda de referencias públicas en Codex `gpt-6-luna` con
razonamiento `medium` y el plugin de Exa, dando prioridad a Tarancón, la
provincia de Cuenca, Castilla-La Mancha y España. Si se incorporan documentos
PDF públicos que respalden cifras adoptadas, quiero seguir el procedimiento del
[gestor de fuentes](../docs/gestion-fuentes.md).

Quiero trabajar bajo el régimen de **compra de parcela y construcción de nave a
medida**, aprovechando la oferta ya registrada de `I-12` y buscando referencias
públicas orientativas para:

- la construcción de la nave industrial de gran luz y `10,00–10,50 m` libres,
  distinguiendo si procede la zona industrial en planta baja del bloque social y
  de oficinas `SUP-08` en tres plantas (`2.400,00 m²` construidos);
- la urbanización interior básica de parcela (pavimentación pesada de patios y
  viales PCI, muelles de carga, aparcamiento y cerramiento/accesos), dejando
  explicitado qué queda cubierto y qué corresponde a acometidas o proyectos de
  detalle sin dato en `I-12`;
- los gastos técnicos o licencias habituales asociados a obra industrial solo si
  disponen de referencia normativa o pública trazable;
- referencias de mercado de naves industriales en Tarancón o Cuenca únicamente
  como contraste contextual, sin sustituir el enfoque de construcción a medida.

Quiero anualizar la inversión mediante **amortización lineal normativa**
conforme a la tabla oficial de la Ley 27/2014 del Impuesto sobre Sociedades
(verificando la normativa vigente para las vidas útiles y coeficientes
aplicables a edificación industrial y obra civil/instalaciones), **sin coste
financiero** (sin tasa de descuento ni WACC). El **suelo** debe registrarse por
separado como inversión inicial (CAPEX) no amortizable, dejando explícito que no
genera cuota anual de amortización.

Quiero calcular los resultados a nivel de **total planta** (inversión `€` y
coste anual de amortización `€/año`, señalando también la referencia unitaria
agregada solo si aporta claridad sin mezclar familias), y **dejar el reparto de
los activos compartidos entre culata, tapa de culata y cigüeñal para la fase del
eje operativo y de proceso**, sin introducir todavía claves de imputación por
superficie ni repartos a partes iguales.

Quiero clasificar cada magnitud según los tres niveles de trazabilidad del marco
de costes, documentando municipio, superficie de referencia, régimen, fuente,
diferencias, ajustes reproducibles, intervalo o valor adoptado y límites. Quiero
guardar las fuentes, hipótesis y cálculos reproducibles en el almacén de datos
del proyecto y actualizar [costes de fabricación](../docs/costes-fabricacion.md)
con los resultados del sub-bloque de emplazamiento y nave y con la división del
bloque de Fábrica en el orden de desarrollo posterior. Las estimaciones deben
ser reproducibles y orientativas, no un proyecto de ejecución ni un presupuesto
cerrado de obra; si falta evidencia para alguna partida, quiero que quede
declarada la limitación en lugar de completarla sin respaldo.

Cuando el trabajo esté incorporado, quiero retirar este archivo de `plans/`.
