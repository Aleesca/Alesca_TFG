import { PaqueteDataSchema, type PaqueteData } from "../lib/schemas.ts";
import { graficoVirutaAnual } from "../lib/graficos-catalogo.ts";

export const PAQUETE_01: PaqueteData = PaqueteDataSchema.parse({
  slug: "/01-programa-y-estrategia-produccion",
  pageTitle: "Paquete 01 · Programa y estrategia productiva",
  kicker: "Paquete 01 · Estrategia, calendario y programa",
  h1: "De la pausa del emplazamiento al programa industrial de tres familias",
  leadHtml:
    "Cómo se definió qué fabrica exactamente la planta, cuántas horas abre al año, cuántas piezas en bruto entran para garantizar 900.000 entregas conformes y qué volúmenes de viruta genera cada línea.",
  toc: [
    { id: "estrategia", label: "Giro metodológico y frontera" },
    { id: "calendario", label: "Calendario y demanda nominal" },
    { id: "calidad", label: "Modelo estadístico de rendimiento" },
    { id: "piezas", label: "Comparativa de las tres piezas" },
    { id: "archivos-fase", label: "Scripts y archivos de la fase" },
  ],
  kpis: [
    {
      label: "Familias mecanizadas",
      value: "3",
      sub: "Culata, tapa de culata y cigüeñal (bloque excluido)",
    },
    {
      label: "Producción anual buena",
      value: "900.000",
      sub: "300.000 unidades buenas por cada componente",
    },
    {
      label: "Entradas con reserva",
      value: "303.461 / fam.",
      sub: "910.383 brutos/año (reserva de 613 uds./familia)",
    },
    {
      label: "Rendimiento de diseño",
      value: "99,06 %",
      sub: "Extrapolación binomial acotada a riesgo ≤ 5 %",
    },
    {
      label: "Cadencia efectiva",
      value: "56,87 s / pieza",
      sub: "63,30 entradas/hora efectiva (85 % disponibilidad)",
    },
    {
      label: "Arranque anual nominal",
      value: "1.261,28 t/año",
      sub: "434,50 t aluminio (vigente) + 826,78 t acero bruto; 1.328,95 t logístico previo",
    },
  ],
  sections: [
    {
      id: "estrategia",
      heading: "Giro metodológico y frontera industrial de la planta",
      paragraphsHtml: [
        "Siguiendo las guías internacionales de planificación industrial (<strong>VDI 5200</strong>, <strong>UNIDO</strong> y el marco de diseño de fábricas del <strong>NIST</strong>), se invirtió el orden de trabajo: en lugar de adaptar las líneas a una parcela elegida prematuramente, se diseñó la fábrica <em>de dentro hacia fuera</em> con tres premisas claras:",
      ],
      bullets: [
        {
          strong: "Planta especializada externa:",
          textHtml:
            "mecaniza, trata localmente, lava, controla y expide componentes liberados hacia una planta de ensamblaje externa.",
        },
        {
          strong: "Motor genérico sin marca comercial:",
          textHtml:
            "los sólidos de partida fijan la geometría real de trabajo sin atribuir el producto a un vehículo o fabricante comercial concreto.",
        },
        {
          strong: "Segregación estricta de aluminio y acero:",
          textHtml:
            "las familias de culata y tapa de culata comparten criterios de material ligero pero nunca se mezclan con las virutas, taladrinas o lodos ferrosos del cigüeñal.",
        },
      ],
      table: {
        headers: [
          "Concepto",
          "Dentro de nuestra planta",
          "En proveedor externo o fase posterior",
        ],
        rows: [
          [
            "Culata de aluminio",
            "Recepción, mecanizado integral de planos, huellas laterales, apoyos de levas y alojamientos de guías y asientos; desbarbado, lavado individual y control.",
            "Fundición por gravedad y tratamiento T5 en proveedor; instalación de guías, asientos, válvulas, levas y montaje en planta cliente.",
          ],
          [
            "Tapa de culata inyectada",
            "Recepción, mandrinado de 7 taladros de fijación, planeado de las 9 caras de junta, desbarbado, lavado en cestas de 4 y control final.",
            "Fundición inyectada a alta presión en proveedor; montaje con junta elastomérica sobre la culata fuera de esta planta.",
          ],
          [
            "Cigüeñal de acero",
            "Recepción y ensayos no destructivos, torneado/fresado continuo, taladrado de 4 galerías rectas y 10 taladros de brida, temple por inducción, revenido, rectificado CBN, equilibrado, lavado y control.",
            "Forja en estampa y temple-revenido previo del bruto en proveedor; nitrocarburizado y rolado excluidos de la línea base.",
          ],
          [
            "Resto del motor",
            "No se procesan ni almacenan otros componentes mecánicos.",
            "El bloque motor, bielas, pistones y el banco de ensamblaje y ensayo del motor quedan totalmente fuera del estudio.",
          ],
        ],
      },
    },
    {
      id: "calendario",
      heading: "Calendario base y programa anual de producción",
      paragraphsHtml: [
        "Se retiraron los escenarios tentativos de 240.000 y 360.000 unidades por decisión de proyecto para concentrar toda la ingeniería en un programa único y comparable:",
      ],
      bullets: [
        {
          strong: "Año base de calendario 2025:",
          textHtml:
            "<strong>235 jornadas productivas</strong> de 24 horas (tres turnos diarios de 8 horas), con fines de semana, festivos y cierre estival del 1 al 21 de agosto descontados.",
        },
        {
          strong: "Horas disponibles:",
          textHtml:
            "<strong>5.640 horas/año</strong> de apertura nominal. Aplicando una disponibilidad técnica de máquina del <strong>85 %</strong> para absorber paradas y averías, cada puesto dispone de <strong>4.794 horas efectivas/año</strong>.",
        },
        {
          strong: "Ritmo necesario:",
          textHtml:
            "para producir 300.000 piezas buenas por familia se exige una salida neta cada <strong>67,68 segundos</strong>. Con las entradas presupuestadas por calidad y disponibilidad de máquina, la cadencia efectiva de línea queda fijada en <strong>56,872 segundos por entrada</strong> (<strong>63,30 piezas/hora</strong>).",
        },
      ],
    },
    {
      id: "calidad",
      heading: "Rendimiento de calidad y reserva estadística de entradas",
      paragraphsHtml: [
        "Se contrastaron publicaciones industriales de fundición a baja presión, inyección a alta presión y mecanizado de componentes de motor, comprobando que ninguna ofrecía una media industrial directamente transferible sin mezclar defectos de colada o fronteras de proceso incompatibles.",
      ],
      callout: {
        tone: "warn",
        lead: "Criterio adoptado con autorización del proyecto:",
        textHtml:
          "se toma como hipótesis explícita de diseño el índice de calidad publicado para una línea de culatas de automoción de <strong>Toyota Motor Manufacturing Indonesia (99,06 %; 164 rechazos en 17.441 piezas)</strong>, sin presentarlo como una media universal del sector.",
      },
      afterParagraphsHtml: [
        "En lugar de dividir simplemente por el porcentaje medio (lo que daría 302.848 entradas sin margen estadístico), se aplicó un modelo binomial con un riesgo máximo acumulado del <strong>5 %</strong> (2,5 % en el límite superior unilateral de la tasa de rechazo, con cota de confianza del 97,5 %, y 2,5 % de riesgo de producción repartido entre las tres familias). El resultado añade una reserva de <strong>613 preformas por familia</strong> y fija exactamente <strong>303.461 entradas anuales por pieza</strong> (<strong>910.383 entradas anuales en toda la planta</strong>).",
      ],
    },
    {
      id: "piezas",
      heading: "Resumen técnico de las tres piezas",
      table: {
        headers: ["Magnitud nominal", "Culata", "Tapa de culata", "Cigüeñal"],
        rows: [
          [
            "Material y suministro",
            "AlSi7MgCu0.5 T5 (gravedad)",
            "EN 1706 AC-46000-D-F (inyección)",
            "42CrMo4 / 1.7225 +QT (forjado)",
          ],
          ["Densidad de cálculo", "2.660 kg/m³", "2.750 kg/m³", "7.800 kg/m³"],
          [
            "Envolvente acabada (mm)",
            "566,90 × 270,00 × 80,56",
            "566,90 × 270,00 × 86 (con cuna 8°)",
            "726,70 × 152,00 × 160,00",
          ],
          [
            "Caras topológicas verificadas",
            "817 caras (67 mec. / 2 parc. / 748 bruto)",
            "143 caras (16 mec. / 127 bruto)",
            "176 caras (60 mec. / 24 int. / 92 forja)",
          ],
          [
            "Masa preforma / acabada",
            "15,4235 kg → 14,1932 kg",
            "5,7822 kg → 5,5807 kg",
            "30,413 kg → 27,689 kg (~27,69 kg)",
          ],
          [
            "Arranque unitario / anual",
            "1,2303 kg (373,35 t/año vigentes · 441,02 t proxy previo)",
            "0,2015 kg (61,15 t/año)",
            "2,725 kg (826,78 t/año bruto)",
          ],
        ],
      },
      figures: [
        {
          svgHtml: graficoVirutaAnual(),
          caption:
            "Arranque nominal vigente por familia frente a la hipótesis logística previa de preforma en culata (gráfico vectorial generado con ECharts).",
        },
      ],
    },
  ],
  archivos: [
    {
      title: "Fijación del programa anual de producción",
      cat: "calculo",
      ruta: "scripts/fijar_programa_produccion.py",
      desc: "Congela el objetivo único de 300.000 piezas buenas por familia, retira los escenarios alternativos de 240.000 y 360.000 y propaga los resultados al calendario y operaciones.",
    },
    {
      title: "Modelo estadístico binomial de rechazo y entradas",
      cat: "calculo",
      ruta: "scripts/modelo_rechazo_produccion.py",
      desc: "Extrapolación binomial del recuento de calidad (164 rechazos en 17.441 culatas) con cota superior unilateral al 97,5 % y riesgo conjunto del 5 % hasta fijar 303.461 entradas por familia.",
    },
    {
      title: "Cálculo del calendario anual de apertura",
      cat: "calculo",
      ruta: "scripts/calcular_calendario_emplazamiento.py",
      desc: "Determina los 235 días laborables de apertura en tres turnos de ocho horas para el año base 2025, con parada estival del 1 al 21 de agosto (5.640 horas anuales).",
    },
    {
      title: "Cálculo de la cadencia y ritmo objetivo",
      cat: "calculo",
      ruta: "scripts/calcular_cadencia_objetivo.py",
      desc: "Convierte el volumen anual de producción y las horas de apertura en la cadencia nominal objetivo de 67,68 segundos por pieza buena.",
    },
    {
      title: "Evaluación de escenarios de producción y almacén",
      cat: "calculo",
      ruta: "scripts/calcular_escenarios_produccion.py",
      desc: "Relaciona volumen anual, disponibilidad técnica del 85 %, cadencia efectiva de 56,87 segundos por entrada y necesidades base de almacenamiento.",
    },
    {
      title: "Balance preliminar de bloques productivos",
      cat: "calculo",
      ruta: "scripts/calcular_produccion_preliminar.py",
      desc: "Primer cálculo inverso de capacidad por bloque de proceso y reservas superficiales iniciales tras abandonar el supuesto de 12.000 m².",
    },
    {
      title: "Envolvente preliminar de nave de tres familias",
      cat: "calculo",
      ruta: "scripts/calcular_envolvente_planta_preliminar.py",
      desc: "Suma las reservas conceptuales iniciales por función (almacenes, producción, apoyos y oficinas) demostrando la insuficiencia de la nave preliminar inicial.",
    },
    {
      title: "Medidor geométrico directo sobre modelos STEP",
      cat: "cad3d",
      ruta: "scripts/medir_cad_emplazamiento.py",
      desc: "Importa sólidos individuales en OpenCASCADE normalizados a milímetros para medir envolventes y volúmenes sin modificar los archivos CAD originales.",
    },
    {
      title: "Derivación de magnitudes técnicas de las piezas",
      cat: "cad3d",
      ruta: "scripts/derivar_definicion_piezas.py",
      desc: "Consolida las mediciones geométricas de inspección 3D, comprobando ejes de válvulas, longitudes, volúmenes y masas nominales.",
    },
    {
      title: "Resumen inicial de zonas y preformas de culata",
      cat: "cad3d",
      ruta: "scripts/derivar_preformas_fabricabilidad.py",
      desc: "Estructura las primeras zonas funcionales de la culata y mantiene sin valor los parámetros no acreditados por el proveedor.",
    },
    {
      title: "Generador de diagramas vectoriales de piezas",
      cat: "plano",
      ruta: "scripts/representar_caracteristicas_piezas.py",
      desc: "Compone diagramas SVG acotados a partir de las vistas y lecturas geométricas de las piezas del proyecto.",
    },
    {
      title: "Almacén canónico de datos en SQLite",
      cat: "calculo",
      ruta: "scripts/almacen_datos.py",
      desc: "Persistencia tipada y transaccional en SQLite comprimido que reemplaza a los archivos JSON dispersos y preserva trazabilidad mediante huellas SHA-256.",
    },
    {
      title: "Buscador acotado de registros y evidencias",
      cat: "calculo",
      ruta: "scripts/buscar_contexto.py",
      desc: "Permite consultar valores, unidades y condiciones del estudio sin volcar documentos completos.",
    },
    {
      title: "Administrador e inspector de integridad de datos",
      cat: "calculo",
      ruta: "scripts/gestionar_datos.py",
      desc: "Comprueba integridad relacional, estado de la base activa y verificación cruzada de huellas de entrada y código.",
    },
    {
      title: "Gestor de archivo de fuentes externas PDF",
      cat: "calculo",
      ruta: "scripts/gestionar_fuentes.py",
      desc: "Cataloga y sincroniza fuera de Git los manuales, fichas y normas en PDF utilizadas para justificar decisiones.",
    },
    {
      title: "Utilidades comunes de rutas, huellas y geometría",
      cat: "calculo",
      ruta: "scripts/_comun.py",
      desc: "Biblioteca compartida de rutas del repositorio, normalización numérica, cálculo de huellas y lectura de modelos.",
    },
    {
      title: "Modelo CAD original de la culata",
      cat: "cad3d",
      ruta: "data/cad/Culata.step",
      desc: "Geometría de referencia inicial de la culata empleada para las mediciones de partida y la construcción de revisiones de entrega.",
    },
    {
      title: "Modelo CAD original del cigüeñal",
      cat: "cad3d",
      ruta: "data/cad/Ciguenal.step",
      desc: "Sólido maestro de referencia del cigüeñal conservado como objetivo final de la ruta de fabricación.",
    },
    {
      title: "Modelo CAD original de la tapa de culata",
      cat: "cad3d",
      ruta: "data/cad/CAD - Piezas/Tapa Culata.step",
      desc: "Sólido de entrega que apoya sobre la junta superior de la culata, incorporado al añadir la tercera familia.",
    },
    {
      title: "Índice y gobierno de archivos CAD",
      cat: "doc",
      ruta: "data/cad/README.md",
      desc: "Documenta los pares vigentes de preforma y objetivo final para las tres familias y las limitaciones de cada exportación.",
    },
    {
      title: "Criterio metodológico de modelado y evaluación",
      cat: "doc",
      ruta: "docs/criterio-modelado-evaluacion.md",
      desc: "Fija la orientación general del proyecto, las fronteras del estudio y las reglas de evaluación determinista y estocástica.",
    },
    {
      title: "Rendimiento de fabricación y contraste de rechazo",
      cat: "doc",
      ruta: "docs/rendimiento-produccion.md",
      desc: "Recoge las fuentes de calidad contrastadas, la adopción del 99,06 % y la derivación estadística de las 303.461 entradas.",
    },
    {
      title: "Definición técnica de las tres piezas",
      cat: "doc",
      ruta: "docs/definicion-tecnica-piezas.md",
      desc: "Fichas geométricas, materiales, características funcionales, normativas aplicables y tolerancias completas de las tres familias.",
    },
    {
      title: "Registro inicial de materiales y origen CAD",
      cat: "doc",
      ruta: "TFG_Memoria/docs/emplazamiento-ahp-caso-datos.md",
      desc: "Documenta la selección de aleaciones y tratamientos de partida frente a referencias industriales de fabricantes de automoción.",
    },
  ],
  anterior: { href: "/", label: "Inicio · Resumen ejecutivo" },
  siguiente: {
    href: "/02-culata-procesos-amarres-herramientas",
    label: "02 · Culata de aluminio",
  },
});
