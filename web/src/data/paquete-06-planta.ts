import { PaqueteDataSchema, type PaqueteData } from "../lib/schemas.ts";
import { graficoCompactacionSuperficies } from "../lib/graficos-catalogo.ts";

export const PAQUETE_06: PaqueteData = PaqueteDataSchema.parse({
  slug: "/06-equipos-comerciales-y-distribucion-planta",
  pageTitle: "Paquete 06 · Equipos comerciales y distribución en planta",
  kicker: "Paquete 06 · Equipos, almacenes y planos a escala",
  h1: "Equipos comerciales, almacenes en cinco niveles y planos de planta",
  leadHtml:
    "Cómo se tradujeron las necesidades de proceso en maquinaria real de catálogo, se redujo casi a la mitad la superficie de almacén y se eligió la distribución lineal en I frente a la planta en U.",
  toc: [
    { id: "equipos-comerciales", label: "Inventario comercial de 125 + 1 puestos" },
    { id: "almacenes-retractiles", label: "Compactación a 5 niveles y carretillas" },
    { id: "organizacion-social", label: "Distribución, normativa y bloque social" },
    { id: "planos-escala", label: "Planos interactivos a escala" },
    { id: "decision-iu", label: "Decisión final: nave lineal en I frente a U" },
    { id: "archivos-fase", label: "Scripts, planos y archivos" },
  ],
  kpis: [
    {
      label: "Parque comercial base",
      value: "125 + 1",
      sub: "94 puestos aluminio + 31 acero + 1 superacabado cond.",
    },
    {
      label: "Almacenes compactados",
      value: "5.160,20 m²",
      sub: "5 niveles con pasillo 3,60 m (−48,5 % vs. 10.023 m²)",
    },
    {
      label: "Altura libre en nave",
      value: "10,0–10,5 m",
      sub: "Unifica almacenes de entrada y terminado bajo cercha",
    },
    {
      label: "Nave lineal en I elegida",
      value: "204,6 × 116,2 m",
      sub: "23.774,52 m² planta baja / 25.214,52 m² construidos",
    },
    {
      label: "Ahorro logístico lineal",
      value: "−2.953 km/año",
      sub: "40.048 km/año de ida frente a 43.001 km/año en U",
    },
    {
      label: "Edificio social y oficinas",
      value: "2.400 m² constr.",
      sub: "3 plantas (960 + 720 + 720 m²), sector independiente",
    },
  ],
  sections: [
    {
      id: "equipos-comerciales",
      heading: "Selección preliminar de equipos comerciales (125 + 1 puestos)",
      paragraphsHtml: [
        "Con las rutas y simulaciones cerradas, se consultaron catálogos reales aplicando un criterio claro: cuando una exigencia geométrica o de capacidad cae entre dos tallas de fabricante, se selecciona el <strong>escalón comercial inmediato superior</strong> para mantener margen técnico sin forzar datos teóricos ni adjudicar todavía contratos de compra.",
      ],
      table: {
        headers: [
          "Operación / función",
          "Uds.",
          "Equipos comerciales comparados y cotas clave",
          "Motivo o dato que gobierna la implantación",
        ],
        numericCols: [1],
        rows: [
          [
            "Mecanizado de culatas",
            "50",
            "Haas VF-4SS como comparador vertical (1.270 × 508 × 635 mm, 12.000 rpm, 30+1 herramientas).",
            "Módulo espacial 8 × 8 m con indexador, extracción y mantenimiento.",
          ],
          [
            "Lavado individual de culatas",
            "5",
            "MecWash Maxi 600 (3,83 × 2,02 m) y MWX600 (4,25 × 2,78 m, cámara 600 × 600 × 800–2.000 mm, 200 kg). EcoCflex 3L descartada.",
            "Cubre la longitud de 566,9 mm con cuna a 15°; pendiente plano de periféricos y agua.",
          ],
          [
            "Mecanizado de tapas de culata",
            "6",
            "Centro universal de 28 kW y 18.000 rpm con cambiador automático de 4 conjuntos preajustados.",
            "Cuna a +8°, barras y fresa de 160 mm con amarre estabilizado obligatorio.",
          ],
          [
            "Lavado de tapas (lote de 4)",
            "1",
            "Lavadora acuosa de cesta 800 × 800 × 600 mm (comparador NOYEN Compact 800, 3,80 × 2,60 m).",
            "Uso del 93,4 % (53,10 s equivalentes frente al límite de cadencia de 56,872 s/pieza); ciclo real del comparador comercial pendiente.",
          ],
          [
            "Torneado de pistas de cigüeñal",
            "2",
            "Haas ST-30L (5,39 × 2,50 m, bancada 1.587 mm, 227 kg con contrapunto) / CMZ TA Z1100.",
            "8,39 × 6,50 m (54,53 m²/ud. con bandas); la longitud de 726,7 mm exige contrapunto o luneta.",
          ],
          [
            "Torneado-fresado continuo",
            "4",
            "Komatsu NTC GPM320 (volteo Ø320 mm, 2 husillos, fresa Ø330 mm, 6,80 × 4,68 m, 60 t) / WFL M35-M40.",
            "GPM240 descartado por volteo (240 < 248 mm libres excéntricos); 9,80 × 8,68 m con bandas.",
          ],
          [
            "Taladrado de galerías y brida",
            "4",
            "Mollart DrillSprint (750 mm prof., 3,0 × 1,5 m) / Widma FLEX OH-900 (hasta Ø210 × 900 mm).",
            "Acceso inclinado de 4 galerías y 10 taladros de brida.",
          ],
          [
            "Temple por inducción",
            "2",
            "Celdas de inducción con generador, enfriador, ducha polimérica y extracción (gama EMA Indutec).",
            "Separada 34,56 m del rectificado de aceite CBN en la nave lineal.",
          ],
          [
            "Hornos de revenido (cesta 36)",
            "3",
            "Nabertherm W 2200 (cámara 1,00 × 2,25 × 1,00 m, carga máx. 1.500 kg, 96 kW calefacción/ud.).",
            "288 kW térmicos parciales de referencia; 405 kg de margen para cesta y carro.",
          ],
          [
            "Rectificado CBN (+ superacabado)",
            "4 (+1)",
            "Plataforma JUNKER JUCRANK para cigüeñales + superacabado condicional si Ra > 0,25 µm.",
            "Filtración dedicada de aceite entero CBN y extracción de neblinas.",
          ],
          [
            "Extremos, lavado galerías y equilibrado",
            "2 / 3 / 2",
            "Torno de acabado; lavado dirigido de alta presión (tipo LPW); equilibradora CEMB ZBK200-TA.",
            "Objetivo ≤ 1,5 mg en galerías y ≤ 15 g·mm/plano en arcos Ø160 mm.",
          ],
          [
            "Bancos manuales y recepción",
            "37",
            "7 recepción aluminio, 3 recepción forjas, 6 desbarbado culata, 4 tapa, 12 control culata, 3 tapa, 2 cigüeñal.",
            "Ayudas mecánicas obligatorias en cigüeñales, cestas, bandejas y prevención en culatas (14–15 kg).",
          ],
          [
            "Laboratorio y fluidos/viruta",
            "Aux.",
            "CMM ZEISS CONTURA; cabinas extracción Pall/Leica PCCL/PCCXL; centrífuga KNOLL CA 100 (80 l/min).",
            "Circuitos de extracción y redes de taladrina/aceite segregados entre aluminio y acero.",
          ],
        ],
      },
    },
    {
      id: "almacenes-retractiles",
      heading:
        "Compactación de almacenes a cinco niveles y cribado de carretillas",
      paragraphsHtml: [
        "En el primer esquema de nave de 29.250 m², los almacenes a tres y dos niveles con pasillo ancho (4,20 m) consumían por sí solos <strong>10.023,18 m²</strong>. Aprovechando la altura estándar europea de nave industrial bajo cercha (<strong>10,0 a 10,5 m libres</strong>), se elevaron ambos almacenes a <strong>cinco niveles selectivos</strong> y se estrechó el pasillo al escalón verificado de <strong>3,60 m</strong> para carretilla retráctil.",
      ],
      table: {
        headers: [
          "Concepto evaluado",
          "Solución compactada adoptada",
          "Criterio técnico y cribado de mercado",
        ],
        rows: [
          [
            "Estanterías selectivas (entrada y terminado)",
            "5 niveles de altura en ambos almacenes con pasillo de trabajo de 3,60 m bajo 10,0–10,5 m libres bajo cercha.",
            "Mecalux selectiva palé a palé: 3.956,04 m² terminado (4.860 huecos máx.) + 1.204,16 m² entrada (1.280 huecos). Ahorra 4.862,98 m² frente a 3/2 niveles a 4,2 m.",
          ],
          [
            "Cribado de carretilla retráctil a 7,20 m",
            "Toyota BT Reflex RRE200H como comparador de referencia verificada (sin adjudicar marca).",
            "A cota 7.500 mm (escalón superior al apoyo de 7.200 mm) y centro 600 mm publica 1.880 kg reales (> 1.000 kg de unidad) con 1.100 mm entre brazos (> 1.000 mm de base) y pasillo VDI calculado de 2,89–3,02 m → adoptado 3,60 m.",
          ],
          [
            "Otras marcas contrastadas y movimientos en suelo",
            "Jungheinrich, Crown ESR, Linde, STILL FM-X, HELI y EP revisados en ficha; transpaleta eléctrica Yale MP20XUX (2.000 kg).",
            "Descartadas de referencia por no publicar curva residual frente a altura o tener paso entre brazos < 1.000 mm en chasis estándar. Queda pendiente verificar plano del bastidor propio en suelo.",
          ],
        ],
      },
      figures: [
        {
          svgHtml: graficoCompactacionSuperficies(),
          caption:
            "Evolución cuantificada de la huella en planta baja al compactar almacenes a cinco niveles y adoptar equipos comerciales (gráfico vectorial generado con ECharts).",
        },
      ],
    },
    {
      id: "organizacion-social",
      heading:
        "Principios de organización, normativa y bloque social en tres plantas",
      bullets: [
        {
          strong: "Flujo unidireccional y almacenes en fachada:",
          textHtml:
            "entrada y producto terminado se adosan directamente a sus playas de muelles sin interponer pasillos troncales ni cruzar flujos limpios con virutas o residuos.",
        },
        {
          strong: "Segregación aluminio–acero y seguridad:",
          textHtml:
            "separación física de 5,0 m entre áreas ligeras y ferrosas; barandillas continuas entre pasillos peatonales (1,5 m) y tráfico de carretillas conforme al RD 486/1997; sectorización independiente contra incendios del bloque social (RD 164/2025 y CTE DB-SI).",
        },
        {
          strong: "Edificio social y oficinas (2.400 m² construidos):",
          textHtml:
            "cuerpo en la esquina sureste en tres plantas (960 m² en planta baja con vestuarios y duchas separados por sexo, botiquín de 20 m², recepción, comedor de 84 plazas y cocina; 720 m² en segunda planta de ingeniería abierta y RRHH con 22 puestos; 720 m² en tercera planta de dirección y administración con 19 puestos).",
        },
      ],
    },
    {
      id: "planos-escala",
      heading: "Planos interactivos a escala de la planta y el bloque social",
      paragraphsHtml: [
        "Pasa el cursor o haz clic sobre cualquier recinto o cruce en los planos para inspeccionar su función exacta y dimensiones en metros (con control de zoom para exposiciones).",
      ],
      showPlantViewer: true,
    },
    {
      id: "decision-iu",
      heading:
        "Por qué se cierra la distribución lineal en I como configuración de referencia",
      table: {
        headers: [
          "Criterio comparativo",
          "Nave lineal en I (ELEGIDA)",
          "Nave en U (CONTINGENCIA)",
          "Ventaja demostrada",
        ],
        rows: [
          [
            "Dimensiones y huella edificada",
            "204,6 × 116,2 m (23.774,52 m² planta baja / 25.214,52 m² construidos)",
            "193,0 × 125,2 m (24.163,60 m² planta baja / 25.603,60 m² construidos)",
            "Nave lineal ahorra 389,08 m² construidos",
          ],
          [
            "Distancia anual cuantificada",
            "40.047,95 km/año ida (80.096 km i+v)",
            "43.000,97 km/año ida (+7,37 %)",
            "Nave lineal ahorra 2.953,02 km/año de ida",
          ],
          [
            "Separación inducción ↔ aceite CBN",
            "34,56 m con pasillo y células intermedias",
            "6,00 m frente a frente",
            "Ventaja clara térmica y de seguridad en lineal",
          ],
          [
            "Cruces puntuales inevitablemente señalizados",
            "6 cruces en planta",
            "8 cruces (incluye cruce de patios en frente único)",
            "Menor conflictividad peatón-vehículo en lineal",
          ],
          [
            "Frentes de muelles exteriores",
            "Desacoplados: recepción Oeste (42 m) y expedición Este (12 m)",
            "Frente común Oeste (12 + 12 m con 5 m separador)",
            "Flujo unidireccional limpio en lineal",
          ],
          [
            "Comportamiento con flota base y mínima (14 vs. 13 pares)",
            "Base: aluminio al 64,31 % y acero al 76,91 %. Mínima (13 p.): aluminio 96,48 %, acero 76,91 %, 7.919/7.920 culatas y 0,54 h-máq. bloqueo.",
            "Base: aluminio al 71,27 % y acero al 74,43 %. Mínima (13 p.): acero al 99,07 %, aluminio 71,27 %, pierde 24 cigüeñales (7.896/7.920) y 27,45 h-máq. bloqueo.",
            "Mayor robustez y margen en nave lineal en I",
          ],
          [
            "Caja orientativa de cribado exterior (278 plazas prov.)",
            "288,6 × 171,2 m = 49.408,32 m²",
            "241,0 × 183,2 m = 44.151,20 m²",
            "Nave en U ocupa 5.257,12 m² menos si la parcela es estrecha",
          ],
        ],
      },
      callout: {
        tone: "ok",
        lead: "Decisión vigente de distribución interior:",
        textHtml:
          "queda cerrada la <strong>planta lineal en I compactada (204,6 × 116,2 m)</strong> como referencia para buscar parcela definitiva y cerrar plantilla y servicios. La variante en <strong>U compactada</strong> permanece documentada como contingencia si finalmente solo se dispusiera de una parcela de 44.151–49.408 m² o de frente único pesado, mitigando la proximidad entre inducción y rectificado.",
      },
    },
  ],
  archivos: [
    {
      title: "Generador de disposiciones selectivas de almacén",
      cat: "calculo",
      ruta: "scripts/calcular_almacenamiento_preliminar.py",
      desc: "Calcula huellas de estanterías por niveles (3, 4 y 5), pasillos de 4,2 y 3,6 m y posiciones totales requeridas.",
    },
    {
      title: "Reserva de almacenamiento de producto terminado al cierre",
      cat: "calculo",
      ruta: "scripts/calcular_reserva_cierre.py",
      desc: "Compara existencias finales de producto terminado bajo distintas políticas de envío durante el cierre de agosto.",
    },
    {
      title: "Encaje espacial preliminar en I y en U (3/2 niveles)",
      cat: "calculo",
      ruta: "scripts/calcular_encaje_espacial_iu.py",
      desc: "Construye la primera implantación paramétrica completa (29.250 m²), calcula distancias Manhattan de 52 pares y el reparto de 50 centros de culata.",
    },
    {
      title: "Redibujo comercial compactado en paridad (lineal I frente a U)",
      cat: "calculo",
      ruta: "scripts/calcular_encaje_comercial.py",
      desc: "Compacta ambas naves con el parque comercial (125 + 1), almacenes a 5 niveles con pasillo de 3,60 m y verifica invariancia en culatas.",
    },
    {
      title: "Constructor del grafo ortogonal multipuerto de pasillos",
      cat: "calculo",
      ruta: "scripts/_encaje_iu_grafo.py",
      desc: "Calcula rutas exactas borde a borde sin atajos por pasillos vehiculares y genera la matriz origen-destino anual.",
    },
    {
      title: "Renderizador vectorial SVG e interactivo de planos de planta",
      cat: "plano",
      ruta: "scripts/_encaje_iu_html.py",
      desc: "Dibuja a escala los planos en I y en U con cruces, pasillos peatonales y zonas funcionales.",
    },
    {
      title: "Nomenclatura funcional en español para los planos",
      cat: "plano",
      ruta: "scripts/etiquetas_planos_planta.py",
      desc: "Asocia cada bloque geométrico y cada cruce a su denominación real en fábrica sin códigos internos.",
    },
    {
      title: "Generador de vistas esquemáticas del bloque social",
      cat: "plano",
      ruta: "scripts/planos_bloque_social.py",
      desc: "Renderiza proporcionalmente por superficies las tres plantas de vestuarios, comedor, cocina, ingeniería y administración.",
    },
    {
      title: "Plano HTML interactivo comercial (referencia origen)",
      cat: "plano",
      ruta: "data/distribucion-planta/resultados/encaje-comercial.html",
      desc: "Documento visual fuente del que se embeben directamente los planos SVG saneados en este paquete.",
    },
    {
      title: "Plano HTML del antecedente paramétrico sin compactar",
      cat: "plano",
      ruta: "data/distribucion-planta/resultados/esquema-general.html",
      desc: "Antecedente histórico de 29.250 m² conservado como referencia previa a la compactación comercial.",
    },
    {
      title: "Curva técnica archivada de carretilla contrapesada previa",
      cat: "plano",
      ruta: "data/fabricacion/fuentes/produccion/.efg-capacity-chart.png",
      desc: "Gráfica de capacidad del antecedente contrapesado (7,0 m máx.) superado por la retráctil en cinco niveles.",
    },
    {
      title: "Inventario preliminar de equipos comerciales",
      cat: "doc",
      ruta: "docs/inventario-equipos-comerciales.md",
      desc: "Reúne todas las máquinas, lavadoras, hornos, metrología, estanterías, carretillas, consumos parciales y límites pendientes.",
    },
    {
      title: "Propuesta completa de distribución en planta",
      cat: "doc",
      ruta: "docs/distribucion-planta.md",
      desc: "Documenta la evolución de superficies, normas de seguridad/protección contra incendios, cruces, flujos intralogísticos y decisión final de nave lineal.",
    },
  ],
  anterior: {
    href: "/05-simulacion-capacidad-personal-manutencion",
    label: "05 · Simulación de planta y flujos",
  },
  siguiente: {
    href: "/07-impacto-emplazamiento-y-hoja-de-ruta",
    label: "07 · Impacto en parcela y cierre",
  },
});
