import { PaqueteDataSchema, type PaqueteData } from "../lib/schemas.ts";
import { diagramaTimelineInicio } from "../lib/graficos-catalogo.ts";

export const PAQUETE_00: PaqueteData = PaqueteDataSchema.parse({
  slug: "/",
  pageTitle: "Operaciones del proyecto · Índice ejecutivo",
  kicker: "Presentación integral de ingeniería de operaciones",
  h1: "Del abandono de la parcela preliminar al diseño completo de la planta de mecanizado",
  leadHtml:
    "Síntesis estructurada y verificada de todo lo desarrollado en piezas, procesos, amarres, herramientas, simulación, selección comercial de equipos y distribución en planta para culata, tapa de culata y cigüeñal.",
  cadKey: "hero-cad",
  cadCaption: "Componentes mecanizados del estudio: tapa de culata, culata y cigüeñal",
  toc: [],
  kpis: [
    {
      label: "Demanda anual neta",
      value: "300.000",
      sub: "piezas buenas/año por cada una de las 3 familias",
    },
    {
      label: "Entradas presupuestadas",
      value: "303.461",
      sub: "preformas/año por familia (910.383 en total)",
    },
    {
      label: "Apertura anual de planta",
      value: "5.640 h",
      sub: "235 jornadas de 24 h a 3 turnos (cierre 1–21 agosto)",
    },
    {
      label: "Parque comercial base",
      value: "125 + 1",
      sub: "puestos principales + 1 máquina condicional de superacabado",
    },
    {
      label: "Nave lineal de referencia",
      value: "23.774,52 m²",
      sub: "204,6 × 116,2 m en planta baja (25.214,52 m² construidos)",
    },
    {
      label: "Flota logística interna",
      value: "14 pares",
      sub: "8 pares en nave principal + 6 pares locales en culatas",
    },
  ],
  sections: [
    {
      id: "punto-partida",
      heading: "Por qué se abandonó temporalmente la selección de parcela",
      paragraphsHtml: [
        "En la fase inicial del Trabajo de Fin de Grado se compararon parcelas industriales en Teruel, Zaragoza y Pontevedra partiendo de una envolvente preliminar de <strong>12.000 m²</strong> pensada solo para dos componentes (culata y cigüeñal). Al intentar comprobar el encaje real del proyecto surgieron cinco huecos que impedían elegir terreno con rigor:",
      ],
      bullets: [
        {
          strong: "Faltaba la tercera familia de fabricación:",
          textHtml:
            "se incorporó la <strong>tapa de culata</strong> como pieza independiente mecanizada en planta, elevando el programa anual de 600.000 a <strong>900.000 piezas buenas al año</strong>.",
        },
        {
          strong: "Faltaba definir la fabricación real:",
          textHtml:
            "no existían preformas sólidas con sobrematerial, secuencias de amarre verificadas, herramientas ni tiempos de ciclo respaldados por catálogo.",
        },
        {
          strong: "El espacio preliminar era insuficiente:",
          textHtml:
            "al sumar máquinas reales, tratamientos, lavado, almacenes de entrada y salida, pasillos y bloque social, la superficie neta superó ampliamente los 12.000 m².",
        },
        {
          strong: "No había validación dinámica:",
          textHtml:
            "un recuento estático de máquinas no demuestra si la planta soporta variabilidad de ciclos, averías, formación de lotes o congestión de carretillas.",
        },
        {
          strong: "Faltaban consumos, alturas libres y maniobras exteriores:",
          textHtml:
            "para admitir o descartar una parcela había que deducir antes las demandas reales de suelo, altura bajo cercha, muelles, potencia térmica y evacuación de residuos.",
        },
      ],
      callout: {
        tone: "ok",
        lead: "Decisión metodológica:",
        textHtml:
          "se dejó en suspenso la adjudicación de emplazamiento y se ejecutó de principio a fin todo el bloque de <strong>ingeniería de operaciones</strong> para volver después al terreno con requisitos verificados.",
      },
      figures: [
        {
          svgHtml: diagramaTimelineInicio(),
          caption:
            "Secuencia completa del trabajo desarrollado en el bloque de operaciones desde la reapertura de la selección de parcela.",
        },
      ],
    },
    {
      id: "paquetes",
      heading: "Estructura de presentación en siete paquetes",
      paragraphsHtml: [
        "Toda la documentación técnica, cálculos, modelos 3D, simulaciones y planos del repositorio se ha organizado en siete paquetes temáticos pensados para exponer el proyecto paso a paso, con lenguaje industrial real y trazabilidad completa de archivos.",
      ],
      cardLinks: [
        {
          title: "01 · Programa y estrategia productiva",
          href: "/01-programa-y-estrategia-produccion",
          summary:
            "Por qué se pausó el emplazamiento, frontera entre proveedor y planta, calendario base, rendimiento estadístico del 99,06 % y balance de las tres familias.",
        },
        {
          title: "02 · Culata de aluminio",
          href: "/02-culata-procesos-amarres-herramientas",
          summary:
            "Geometría de guías y cajas de asiento, preforma con reserva lateral ceñida, tres amarres progresivos, análisis de rigidez, herramientas y ruta completa.",
        },
        {
          title: "03 · Tapa de culata inyectada",
          href: "/03-tapa-culata-procesos-amarres-herramientas",
          summary:
            "Sobrematerial asimétrico en fundición inyectada, rediseño estabilizado de sujeción con contrapuntos traseros, mandrinado, planeado y ahorro con cambio automático.",
        },
        {
          title: "04 · Cigüeñal de acero forjado",
          href: "/04-ciguenal-procesos-amarres-herramientas",
          summary:
            "Pistas de referencia en lugar de taladros de centrado, concesión de cuatro galerías rectas pasantes, inducción, revenido, rectificado CBN, equilibrado y 14 operaciones.",
        },
        {
          title: "05 · Simulación de planta y flujos",
          href: "/05-simulacion-capacidad-personal-manutencion",
          summary:
            "Modelos determinista y Montecarlo, comparación de perfiles de personal, célula dedicada de 50 centros de culata, doble torno de pistas y contraste lineal frente a planta en U.",
        },
        {
          title: "06 · Equipos comerciales y planos",
          href: "/06-equipos-comerciales-y-distribucion-planta",
          summary:
            "Cribado de máquinas de catálogo, compactación de almacenes a cinco niveles con retráctil, edificio social de tres plantas, planos interactivos a escala y decisión final.",
        },
        {
          title: "07 · Impacto en parcela y hoja de ruta",
          href: "/07-impacto-emplazamiento-y-hoja-de-ruta",
          summary:
            "Por qué las parcelas históricas de Teruel y Zaragoza no alojan los exteriores completos, caja orientativa de cribado de 49.408,32 m² y pasos finales del TFG.",
        },
      ],
    },
    {
      id: "madurez",
      heading: "Mapa de madurez y alcance del bloque de operaciones",
      paragraphsHtml: [
        "En todo momento se distingue entre lo que está cerrado mediante cálculo y geometría digital dentro del proyecto, lo que sigue pendiente para el cierre operativo y lo que corresponde a una implantación industrial real fuera del TFG.",
      ],
      table: {
        headers: [
          "Ámbito del proyecto",
          "Estado vigente",
          "Qué queda demostrado",
          "Qué permanece abierto o fuera de alcance",
        ],
        rows: [
          [
            "Programa, calendario y calidad nominal",
            '<span class="badge ok">Cerrado en estudio</span>',
            "300.000 piezas buenas/año por familia, 303.461 entradas con riesgo conjunto ≤ 5 %, apertura de 5.640 h/año.",
            "Contrastes experimentales reales de rechazo y retrabajo en taller.",
          ],
          [
            "Definición de piezas, preformas, amarres y rutas",
            '<span class="badge ok">Cerrado a nivel nominal</span>',
            "Cobertura íntegra de caras en las 3 piezas, concesión de galerías rectas, amarre estabilizado de tapa, herramientas, plaquitas y tiempos.",
            "Cualificación física de fundición/forja, programas NC completos en CAM y pruebas reales de corte/lavado.",
          ],
          [
            "Simulación de capacidad, reservas y manutención",
            '<span class="badge ok">Cerrado en régimen evaluado</span>',
            "50 centros dedicados de culata, 2 tornos de preparación de cigüeñal, 60 min y 3 cestas de enfriamiento, 14 pares vehículo-conductor.",
            "Integración de logística exterior, relevos de turno e interferencias dinámicas de tráfico en pasillo.",
          ],
          [
            "Distribución interior y equipos comerciales",
            '<span class="badge ok">Cerrado en interior</span>',
            "Nave lineal en I de 204,6 × 116,2 m (23.774,52 m² planta baja), almacenes a 5 niveles con pasillo de 3,60 m y flota retráctil cribada.",
            "Licitación con proveedores, retícula de pilares, protección contra incendios de detalle y central común de fluidos.",
          ],
          [
            "Plantilla operativa, parcela definitiva y costes",
            '<span class="badge warn">En curso / Pendiente</span>',
            "94 puestos directos base calculados en simulación determinista; caja orientativa de cribado de 288,6 × 171,2 m (49.408,32 m², con 278 plazas provisionales).",
            "Desglose de controles humanos de culata, mantenimiento e indirectos en nómina, validación del aparcamiento y elección final de finca verificando contorno edificable y maniobras.",
          ],
          [
            "Validación en laboratorio y montaje del motor",
            '<span class="badge info">Fuera de alcance del TFG</span>',
            "La frontera termina al expedir piezas limpias, protegidas y liberadas; el bloque motor y el ensamblaje quedan excluidos.",
            "Fase industrial posterior ajena al alcance académico del proyecto.",
          ],
        ],
      },
    },
  ],
  siguiente: {
    href: "/01-programa-y-estrategia-produccion",
    label: "01 · Programa y estrategia de producción",
  },
});
