import { PaqueteDataSchema, type PaqueteData } from "../lib/schemas.ts";
import { graficoSuperficiesParcela } from "../lib/graficos-catalogo.ts";

export const PAQUETE_07: PaqueteData = PaqueteDataSchema.parse({
  slug: "/07-impacto-emplazamiento-y-hoja-de-ruta",
  pageTitle: "Paquete 07 · Impacto en parcela y hoja de ruta",
  kicker: "Paquete 07 · Retorno al emplazamiento y cierre",
  h1: "Impacto sobre el emplazamiento, cribado de parcela y hoja de ruta",
  leadHtml:
    "Cómo todo el trabajo de operaciones se traduce en una caja orientativa de cribado de 49.408,32 m² (con verificaciones urbanísticas, geométricas y de maniobras), por qué descarta en la práctica las fincas iniciales y qué queda abierto para cerrar el proyecto.",
  toc: [
    { id: "contraste-parcelas", label: "Contraste con las parcelas históricas" },
    { id: "pliego-parcela", label: "Requisitos mínimos de parcela" },
    { id: "acometidas-pendientes", label: "Acometidas y residuos abiertos" },
    { id: "hoja-ruta", label: "Qué está cerrado y próximos pasos" },
    { id: "archivos-fase", label: "Scripts, especificaciones y planes" },
  ],
  kpis: [
    {
      label: "Caja exterior base (lineal)",
      value: "49.408,32 m²",
      sub: "288,6 × 171,2 m (patios 32 m + 278 plazas)",
    },
    {
      label: "Caja sensibilidad (lineal)",
      value: "52.792,32 m²",
      sub: "294,6 × 179,2 m (patios 35 m + 334 plazas)",
    },
    {
      label: "Contingencia compacta (U)",
      value: "44.151,20 m²",
      sub: "241,0 × 183,2 m para parcela de frente único",
    },
    {
      label: "Ocupación / edificabilidad",
      value: "≥ 48,12 % / ≥ 0,51",
      sub: "Sobre caja base (23.774,52 m² en planta baja / 25.214,52 m² construidos)",
    },
    {
      label: "Fachada accesible bomberos",
      value: "≥ 96,24 m",
      sub: "15 % del perímetro de 641,6 m con vial libre de 6 m",
    },
    {
      label: "Aparcamiento en revisión",
      value: "278–334 plazas",
      sub: "8.340–10.020 m² brutos (a conciliar en cierre de turnos)",
    },
  ],
  sections: [
    {
      id: "contraste-parcelas",
      heading:
        "Regreso a la parcela: por qué PLATEA y PLAZA no admiten el programa completo",
      paragraphsHtml: [
        "Al contrastar la planta lineal en I compactada (23.774,52 m²) frente a las dos parcelas que permanecían en revisión desde el inicio del proyecto —la parcela evaluada en la Plataforma Logística de Teruel (<strong>PLATEA</strong>, 35.200,36 m²) y la de la Plataforma Logística de Zaragoza (<strong>PLAZA</strong>, 33.773,00 m²)—, ambas cumplen ahora la ocupación máxima edificada en planta baja y la edificabilidad total. <strong>Sin embargo, ninguna aloja los exteriores necesarios:</strong> al sumar al edificio las 278 plazas de aparcamiento (8.340 m²) y las zonas de espera de camiones (160 m²), solo restan <strong>2.925,84 m²</strong> en PLATEA y <strong>1.498,48 m²</strong> en PLAZA antes de dibujar los dos patios de 32 m, el vial perimetral de bomberos y los retranqueos legales.",
      ],
      figures: [
        {
          svgHtml: graficoSuperficiesParcela(),
          caption:
            "Brecha cuantificada entre las dos fincas evaluadas al inicio del proyecto y las necesidades reales deducidas desde producción (gráfico vectorial generado con ECharts).",
        },
      ],
    },
    {
      id: "pliego-parcela",
      heading: "Requisitos y caja de cribado para la futura parcela",
      table: {
        headers: [
          "Requisito impuesto al terreno",
          "Nave lineal en I (referencia)",
          "Contingencia en U (parcela compacta)",
        ],
        rows: [
          [
            "Huella edificada / superficie construida",
            "204,6 × 116,2 m (23.774,52 m² planta baja / 25.214,52 m² constr.)",
            "193,0 × 125,2 m (24.163,60 m² planta baja / 25.603,60 m² constr.)",
          ],
          [
            "Caja orientativa de cribado base (patios 32 m, 278 plazas prov.)",
            "288,6 × 171,2 m = 49.408,32 m²",
            "241,0 × 183,2 m = 44.151,20 m²",
          ],
          [
            "Caja de sensibilidad (patios 35 m, 334 plazas)",
            "294,6 × 179,2 m = 52.792,32 m²",
            "244,0 × 191,2 m = 46.652,80 m²",
          ],
          [
            "Coeficientes orientativos sobre caja base y verificaciones de admisión",
            "Ocupación ≥ 48,12 % · Edificabilidad ≥ 0,5103 m²/m² (verificando contorno edificable, uso industrial, ordenanzas municipales y trazados)",
            "Ocupación ≥ 54,73 % · Edificabilidad ≥ 0,5799 m²/m²",
          ],
          [
            "Altura libre en nave y edificio social",
            "10,00–10,50 m libres en almacenes + sección 3 plantas de oficinas/servicios",
            "Idéntica altura libre y sección independiente de 3 plantas",
          ],
          [
            "Patios pesados y frente de muelles",
            "Doble patio independiente de 32 m (Oeste 42 m recepción / Este 12 m expedición + enlace Norte); revisar ≥ 16 m si se requieren 3 puertas en salida",
            "Frente único común Oeste de 32 m (12 + 12 m con 5 m de separación; alternancia de maniobras pendiente de verificar en barrido real)",
          ],
          [
            "Protección contra incendios y bomberos",
            "Vial de aproximación (5 m en recta / 7,2 m en curva) y banda de intervención de 6 m libre, 100 kN punzonamiento, ≥ 96,24 m de fachada accesible",
            "Mismas condiciones perimetrales; ≥ 95,46 m de fachada accesible",
          ],
          [
            "Tráfico pesado vs. acceso personal",
            "Acceso sur exclusivo para turismos y peatones hacia el edificio social, totalmente separado de camiones",
            "Idéntica separación peatón-vehículo al sur",
          ],
        ],
      },
    },
    {
      id: "acometidas-pendientes",
      heading: "Acometidas de energía, agua, efluentes y corrientes residuales",
      paragraphsHtml: [
        "Para seleccionar la parcela definitiva quedan pendientes de cerrar con ofertas de fabricantes las simultaneidades y totales de cuatro servicios:",
      ],
      bullets: [
        {
          strong: "Potencia eléctrica conectada:",
          textHtml:
            "además de los husillos de centros de mecanizado, tornos y rectificadoras, los tres hornos de revenido aportan por sí solos <strong>288 kW nominales</strong> de calefacción como subtotal parcial de catálogo, a lo que se suman celdas de inducción, lavadoras, climatización, aire comprimido y cargadores.",
        },
        {
          strong: "Agua de proceso y protección contra incendios:",
          textHtml:
            "volúmenes de cubas de lavado, reposición por arrastre/evaporación y caudal/presión o depósito propio contra incendios conforme al RD 164/2025.",
        },
        {
          strong: "Efluentes industriales:",
          textHtml:
            "caudal y composición tras pretratamiento (taladrinas, baños de lavado acuoso, aguas de temple polimérico) sujetos a autorización de vertido.",
        },
        {
          strong: "Retirada segregada de residuos:",
          textHtml:
            "balance nominal desde sólidos vigentes de <strong>1.261,28 t/año</strong> (373,35 t aluminio de culata + 61,15 t aluminio de tapa + 826,78 t acero bruto removido antes de separar la fracción de rectificado CBN, pendiente de reparto para evitar doble cómputo) —o <strong>1.328,95 t/año</strong> bajo la hipótesis logística conservadora con 441,02 t en culata—, más lodos, fluidos agotados y embalajes dañados.",
        },
      ],
    },
    {
      id: "hoja-ruta",
      heading: "Estado global de cierre y hoja de ruta pendiente",
      table: {
        headers: [
          "Qué queda cerrado a nivel de estudio",
          "Siguiente bloque inmediato (plan abierto)",
          "Pasos finales TFG / Fuera de alcance",
        ],
        rows: [
          [
            "• Programa único 300.000 buenas/año (303.461 entradas) y calendario 5.640 h.<br>• Geometría, preformas, amarres, herramientas y rutas de culata, tapa y cigüeñal.<br>• 50 centros de culata, 2 tornos iniciales, 6 centros con cambio automático de tapa, enfriamiento 60 min / 3 cestas y 14 pares.<br>• Nave lineal en I compactada (23.774,52 m²) y caja orientativa de cribado (49.408,32 m²).",
            "• Desglosar los 1.500 s humanos de control en culata y los reglajes por familia.<br>• Completar carga de laboratorio para culata y cigüeñal.<br>• Cerrar cobertura por turno (directos, conductores de muelles/residuos, mantenimiento e indirectos) y relevos.<br>• Validar bloque social y ajustar plazas definitivas de aparcamiento.",
            "<strong>Finales del TFG:</strong><br>• Seleccionar una parcela que supere la caja de cribado (288,6 × 171,2 m = 49.408,32 m², 278 plazas provisionales) verificando contorno edificable, uso industrial, barridos reales y acometidas.<br>• Integrar logística exterior y turnos en simulación estocástica.<br>• Valoración económica y redacción de la memoria.<br><br><strong>Fuera del TFG:</strong><br>• Pruebas físicas en taller, cualificación de fundición/forja y montaje del motor.",
          ],
        ],
      },
    },
  ],
  archivos: [
    {
      title: "Encajes geométricos preliminares en parcelas candidatas",
      cat: "calculo",
      ruta: "scripts/calcular_encajes_finalistas.py",
      desc: "Dibuja y comprueba polígonos de implantación inicial y zonas de ampliación sobre las parcelas históricas antes de la compactación.",
    },
    {
      title: "Contraste catastral y registral de la parcela de Teruel",
      cat: "calculo",
      ruta: "scripts/contrastar_identidad_platea.py",
      desc: "Contrasta la porción publicada de 35.200,36 m² frente a la unidad catastral completa de 62.380 m².",
    },
    {
      title: "Cálculo cinemático 2D de maniobras de vehículos pesados",
      cat: "calculo",
      ruta: "scripts/calcular_maniobras_preliminares.py",
      desc: "Modela trayectorias barridas de semirremolques convencionales (16,49 m), megacamiones (25,25 m) y dúo-tráileres (31,99 m).",
    },
    {
      title: "Diagnóstico completo de accesos y retroceso a muelles",
      cat: "calculo",
      ruta: "scripts/diagnosticar_maniobras_implantaciones.py",
      desc: "Evalúa retrocesos y giros en los frentes de muelle preliminares dejando constancia de las maniobras insuficientes.",
    },
    {
      title: "Evaluador AHP jerárquico de emplazamientos (15 criterios)",
      cat: "calculo",
      ruta: "scripts/evaluar_comparacion_emplazamientos.py",
      desc: "Evaluación multicriterio previa de parcelas cuya decisión definitiva quedó reabierta por falta de programa productivo.",
    },
    {
      title: "Motor matemático AHP para comparación de alternativas",
      cat: "calculo",
      ruta: "src/emplazamiento_ahp.py",
      desc: "Evalúa alternativas de emplazamiento a partir de matrices jerárquicas y control de incertidumbre.",
    },
    {
      title: "Ponderación jerárquica AHP de criterios con consistencia",
      cat: "calculo",
      ruta: "src/ponderacion_ahp.py",
      desc: "Calcula pesos de los 15 criterios verificando el ratio de consistencia de los 33 juicios.",
    },
    {
      title: "Sincronización y recálculo de pesos AHP",
      cat: "calculo",
      ruta: "scripts/calcular_ahp_criterios.py",
      desc: "Recalcula pesos y sincroniza entradas activas de criterios de emplazamiento.",
    },
    {
      title: "Análisis de sensibilidad de pesos AHP y logística",
      cat: "calculo",
      ruta: "scripts/calcular_sensibilidad_ahp.py",
      desc: "Evalúa la estabilidad de las puntuaciones frente a variaciones en los pesos de criterios.",
    },
    {
      title: "Traslado de prioridades directas del autor sin AHP",
      cat: "calculo",
      ruta: "scripts/calcular_ponderaciones_emplazamiento.py",
      desc: "Compara la ponderación jerárquica con la ponderación directa conservada en los datos iniciales.",
    },
    {
      title: "Indicadores geográficos reproducibles de emplazamiento",
      cat: "calculo",
      ruta: "scripts/calcular_indicadores_emplazamiento.py",
      desc: "Calcula métricas de distancia, clima y red logística de la fase previa.",
    },
    {
      title: "Actualización de indicadores de humedad, seguridad y apoyo",
      cat: "calculo",
      ruta: "scripts/actualizar_indicadores_reunion.py",
      desc: "Aplica rúbricas de humedad, seguridad provincial y apoyo institucional.",
    },
    {
      title: "Actualización de precios de referencia del suelo",
      cat: "calculo",
      ruta: "scripts/actualizar_precios_emplazamiento.py",
      desc: "Incorpora muestras provinciales de precios cuando faltan ofertas individuales de parcela.",
    },
    {
      title: "Consulta selectiva estructurada de datos de emplazamiento",
      cat: "calculo",
      ruta: "scripts/consultar_json.py",
      desc: "Consulta evidencias por criterio y candidatura del estudio de emplazamiento.",
    },
    {
      title: "Módulo auxiliar genérico de asignación discreta con OR-Tools",
      cat: "calculo",
      ruta: "src/asignacion_cpsat.py",
      desc: "Código genérico de optimización combinatoria mediante programación por restricciones conservado en la base común.",
    },
    {
      title: "Pliego completo de requisitos de parcela",
      cat: "doc",
      ruta: "specs/especificacion-parcela.md",
      desc: "Define el cribado exterior completo, alturas libres, bomberos, usos, accesos y suministros para la futura finca.",
    },
    {
      title: "Plan específico de cierre de plantilla, bloque social y aparcamiento",
      cat: "doc",
      ruta: "plans/intenciones-plantilla-sup08-aparcamiento.md",
      desc: "Recoge las intenciones activas para cerrar el método humano, la cobertura por turno y las plazas definitivas de turismos.",
    },
    {
      title: "Definición y estado de la comparación de emplazamientos",
      cat: "doc",
      ruta: "docs/definicion-emplazamiento.md",
      desc: "Resume el estado reabierto de las parcelas candidatas y las comprobaciones urbanísticas y de redes pendientes.",
    },
    {
      title: "Especificación del procedimiento de admisión AHP",
      cat: "doc",
      ruta: "specs/SPEC-001-evaluacion-emplazamientos-ahp.md",
      desc: "Reglas formales de admisibilidad y exclusión de candidaturas en el proceso de emplazamiento.",
    },
    {
      title: "Contrato de consulta selectiva por punteros",
      cat: "doc",
      ruta: "specs/SPEC-003-consulta-selectiva-json.md",
      desc: "Contrato técnico de recuperación selectiva de evidencias desde el almacén.",
    },
  ],
  anterior: {
    href: "/06-equipos-comerciales-y-distribucion-planta",
    label: "06 · Equipos comerciales y planos",
  },
});
