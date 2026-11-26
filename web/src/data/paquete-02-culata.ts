import { PaqueteDataSchema, type PaqueteData } from "../lib/schemas.ts";
import {
  diagramaFlujoCulata,
  graficoTiemposCulata,
} from "../lib/graficos-catalogo.ts";

export const PAQUETE_02: PaqueteData = PaqueteDataSchema.parse({
  slug: "/02-culata-procesos-amarres-herramientas",
  pageTitle: "Paquete 02 · Culata de aluminio",
  kicker: "Paquete 02 · Culata de aluminio fundido",
  h1: "Culata: geometría revisada, preforma ceñida, tres amarres y herramientas",
  leadHtml:
    "Cómo se transformó una geometría con salientes incompatibles en una preforma optimizada y una ruta completa de mecanizado, desbarbado, lavado y control en 50 centros dedicados.",
  cadKey: "culata-3d",
  cadCaption: "Modelo 3D de estudio de la culata de aluminio con cuatro cámaras y ocho ejes",
  toc: [
    { id: "geometria-culata", label: "Geometría y evolución del diseño" },
    { id: "preforma-suministro", label: "Preforma y plan de suministro" },
    { id: "amarres-culata", label: "Secuencia de amarres y rigidez" },
    { id: "herramientas-culata", label: "Herramientas, plaquitas y descartes" },
    { id: "ruta-culata", label: "Ruta completa y control de calidad" },
    { id: "archivos-fase", label: "Scripts, modelos y archivos" },
  ],
  kpis: [
    {
      label: "Envolvente acabada",
      value: "566,9 × 270 × 80,6 mm",
      sub: "4 cámaras con paso de 114,00 mm y ejes a 8°",
    },
    {
      label: "Masa entrada / salida",
      value: "15,42 → 14,19 kg",
      sub: "Arranque nominal de 1,23 kg (7,98 %)",
    },
    {
      label: "Caras verificadas",
      value: "817 caras",
      sub: "67 mecanizadas completas, 2 parciales, 748 en bruto",
    },
    {
      label: "Centros dedicados",
      value: "50 unidades",
      sub: "9 en plano inferior + 21 en caras/apoyos + 20 en guías/cajas",
    },
    {
      label: "Lavado individual",
      value: "200 s (+30 s prep.)",
      sub: "5 cámaras acuosas a 15° (80,88 % uso con preparación amortizada)",
    },
    {
      label: "Limpieza máxima",
      value: "≤ 5,0 mg / culata",
      sub: "Partículas metálicas < 100 µm y no metálicas < 200 µm",
    },
  ],
  sections: [
    {
      id: "geometria-culata",
      heading: "Geometría revisada y hallazgos críticos sobre el modelo 3D",
      paragraphsHtml: [
        "La culata parte de un bloque colado en <strong>AlSi7MgCu0.5 T5</strong> por gravedad (densidad nominal 2.660 kg/m³) con cuatro cámaras alineadas a paso de <strong>114,00 mm</strong> y ocho ejes de válvula inclinados <strong>±8°</strong> respecto a la vertical. Se evaluó también como alternativa normalizada europea la aleación en coquilla T6 (<strong>EN AC-45500-K-T6</strong>), aunque se mantuvo la decisión inicial T5 a la espera de acuerdo metalúrgico con fundidor.",
      ],
      callout: {
        tone: "warn",
        lead: "Hallazgo clave al inspeccionar el sólido original:",
        textHtml:
          "los ocho salientes intermedios de Ø12 mm tenían su normal geométrica apuntando hacia el exterior del material y los conductos Ø3,5 mm coincidían exactamente con el vástago de válvula. No eran alojamientos para insertar guías: fue necesario modelar de cero los ocho alojamientos Ø6 mm y las ocho cajas Ø31 / Ø35 mm en la revisión de estudio.",
      },
      bullets: [
        {
          strong: "Cobertura topológica completa (817 caras):",
          textHtml:
            "67 caras se mecanizan por completo, 2 planos laterales reciben mecanizado ceñido a las huellas de junta y discos de apoyo, y 748 caras permanecen en estado bruto de fundición.",
        },
        {
          strong: "Geometría del asiento de válvulas:",
          textHtml:
            "llano anular continuo de <strong>0,400 mm</strong> (superando el mínimo exigido de 0,350 mm), acuerdo radial exterior de 0,08 mm e interior de 0,02 mm, espesor radial de guía de 3,0 mm, ligamento mínimo entre cajas de <strong>16,153 mm</strong> y distancia mínima al plano inferior de <strong>4,551 mm</strong>.",
        },
      ],
    },
    {
      id: "preforma-suministro",
      heading: "Preforma definitiva y logística de suministro",
      paragraphsHtml: [
        "En las caras laterales de escape y admisión, cubrir toda la fachada con 2 mm obligaba a fresados largos con interferencia de porta-herramientas o a una electroerosión inviable de 78 horas. Se rediseñó la preforma nominal para aplicar esos <strong>2,0 mm normales únicamente sobre la huella de cada junta</strong> (con un anillo nominal de sellado de 5 mm alrededor de cada boca) y sobre los <strong>dos discos Ø16 mm de apoyo lateral</strong>, dejando las cavidades exteriores en bruto.",
      ],
      bullets: [
        {
          strong: "Sobremateriales nominales:",
          textHtml:
            "3,0 mm en plano inferior y cierres superiores; 2,0 mm en huellas laterales; prenúcleos Ø3,0 mm en guías; 0,50 mm radiales en cajas (0,10 mm de margen libre tras descontar desviaciones de colada, descentrado, localización, saneado y acabado); y 1,0 mm radial en las catorce superficies parciales de distribución.",
        },
        {
          strong: "Abastecimiento diario:",
          textHtml:
            "1.291,3 preformas/jornada repartidas en <strong>5 entregas diarias</strong> de 21 a 22 bastidores (12 culatas por bastidor, 185,08 kg netos). Se mantienen 108 bastidores liberados de reserva de seguridad más 108 de ciclo.",
        },
        {
          strong: "Recepción obligatoria:",
          textHtml:
            "certificado de inspección 3.1, comprobación geométrica y de dureza (65–100 HBW) al 100 %, líquidos penetrantes, examen interno y una pieza sacrificada por lote para tracción (objetivos de diseño: límite elástico ≥ 160 MPa, resistencia ≥ 200 MPa, alargamiento ≥ 1 %).",
        },
      ],
    },
    {
      id: "amarres-culata",
      heading: "Secuencia de tres amarres y lecciones sobre rigidez y FEM",
      table: {
        headers: [
          "Amarre secuencial",
          "Qué superficie se mecaniza",
          "Cómo se localiza y sujeta",
          "Precargas e inspección de cambio",
        ],
        rows: [
          [
            "1. Amarre sobre bruto",
            "Plano de unión inferior con el bloque.",
            "Apoyo e inmovilización sobre zonas exteriores en bruto de caras superiores y laterales, dejando totalmente despejado el plano inferior.",
            "Precargas 2.500 N en vertical, 3.000 N lateral, 2.000 N axial. Verificar planitud ≤ 0,05 mm (0,02/100 mm) y rugosidad Ra ≤ 0,8 µm antes de invertir.",
          ],
          [
            "2. Amarre sobre plano inferior",
            "Caras de cierre superior, huellas de juntas laterales de escape y admisión, discos de apoyo lateral y 14 caras parciales de distribución.",
            "Apoyo primario sobre el plano inferior ya mecanizado (tres puntos), dos topes laterales en el lado opuesto y un tope longitudinal en un extremo, con mesa indexadora de cuarto eje (0° y ±90°).",
            "Terminar y verificar el primer lateral antes de usarlo como referencia del segundo. Planitud de cierres 0,03 mm, perfil distribución 0,03 mm y laterales ±0,10 mm / Ra ≤ 1,6 µm.",
          ],
          [
            "3. Amarre invertido sobre cierres",
            "Ocho alojamientos de guía de válvula (Ø6 mm) y ocho cajas de asiento (Ø31 mm escape / Ø35 mm admisión) inclinados ±8°.",
            "Apoyo invertido sobre huellas terminadas en las caras de cierre superiores, localización lateral y axial ya mecanizadas, con acceso libre por la parte de cámaras.",
            "Mismo amarre para guía y caja en cada eje. Verificar Ø6,000–6,010 mm, Ø31,000–31,020 / Ø35,000–35,020 mm, coaxialidad 0,030 mm, fondo ±0,03 mm y Ra ≤ 0,8 µm.",
          ],
        ],
      },
      afterParagraphsHtml: [
        "Se investigó además un segundo concepto de utillaje y se exportaron mallas tetraédricas de 4 mm (2,30 millones de nodos) y 10 mm (1,91 millones de nodos) para intentar resolver la deformación elástica completa en CalculiX. El estudio mecánico por secciones demostró que las fuerzas de corte abrían contactos en cierres, laterales y guías por encima de la cuota del 20 %, y el cálculo sólido iterativo no alcanzó convergencia de deformación bajo corte. En consecuencia, se descartó dicho utillaje alternativo y se cerró el estudio nominal de culata sobre los tres bloques de amarre y 50 centros dedicados sin exigir un modelo FEM completo en esta fase.",
      ],
    },
    {
      id: "herramientas-culata",
      heading: "Selección de herramientas, plaquitas y alternativas descartadas",
      table: {
        headers: [
          "Operación",
          "Herramienta y plaquitas adoptadas",
          "Condiciones de estudio",
          "Alternativas descartadas y motivo",
        ],
        rows: [
          [
            "Planeado inferior",
            "Fresa integral CoroMill Dura Ø25 H10F con mango Weldon Ø25 en cono BT40 (salida 65 mm).",
            "Desbaste a 12.000 rpm y avance 10.600 mm/min; acabado a 4.030 mm/min. Ciclo: 178,7 s corte / 410,7 s total.",
            "Cabezales mayores no tenían salida de cuello o accesibilidad en bruto sin invadir zonas de amarre.",
          ],
          [
            "Caras de cierre superiores",
            "Fresas de planear CoroMill 245 Ø125 mm y Ø76 mm con plaquitas <code>R245-12 T3 E-AL H10</code>; fresa Ø10 mm (3 labios) para despeje local.",
            "2.030 / 3.420 rpm y 5.880 / 6.590 mm/min; despeje a vc = 200 m/min, fz = 0,03 mm. Ciclo: 32,7 s corte / 276,7 s total.",
            "—",
          ],
          [
            "Huellas laterales de escape y admisión",
            "Plato funcional de escuadrar Ø63 mm de 5 filos (radio de punta ≤ 0,8 mm, cuello Ø32 mm, portafresa Ø50 mm; CoroMill 390 como comparador).",
            "3.000 rpm, fz = 0,10 mm, vf = 1.500 mm/min; 2 pasadas por lado de hasta 1,2 mm con indexado ±90°. Ciclo: 74,2 s corte / 226,2 s total.",
            "Descartadas electroerosión lateral (78 h/pieza), fresa esférica, cepillado y disco fino tras comprobar que ceñir la preforma a la junta permite el plato Ø63 mm.",
          ],
          [
            "Catorce caras parciales de distribución",
            "Fresa esférica funcional Ø5 mm de 2 labios en pinza exterior Ø12 mm.",
            "vc = 100 m/min, fz = 0,02 mm/diente, interpolación en 3 pasadas. Ciclo: 395,8 s corte / 587,8 s total.",
            "—",
          ],
          [
            "Ocho alojamientos de guía",
            "Broca funcional Ø5,8 mm (mango Ø6, corte 20 mm) + escariador especial Ø6,005 mm de 4 labios en pinza de precisión Ø12 mm.",
            "Broca a vc = 80 m/min, fn = 0,10 mm/rev; escariador a vc = 30 m/min, fn = 0,05 mm/rev (salto ≤ 0,001 mm). Ciclo: 114,1 s corte / 560,1 s total.",
            "No se aprovechan los tramos Ø3,5 mm del CAD original porque su espesor de pared exige taladrar prenúcleos Ø3 mm hasta Ø6 mm.",
          ],
          [
            "Ocho cajas de asiento y llano anular",
            "Apertura helicoidal coaxial con fresa funcional Ø20 mm (radio de punta 0,2 mm) hasta Ø30,8 / Ø34,8 mm + dos perfiladores monobloque propios de metal duro micrograno (Ø31 y Ø35 mm) en pinza Ø14 mm.",
            "Perfilado a 120 m/min y 0,02 mm/rev creando pared, fondo y acuerdos radiales de 0,08 mm exterior / 0,02 mm interior con llano de 0,400 mm. Ciclo: 117,4 s corte / 473,4 s total.",
            "Descartado mandrinado comercial CoroBore 825 / BR20 porque el radio mínimo de su plaquita comercial impide reproducir los acuerdos de 0,08 / 0,02 mm y el llano de ≥ 0,350 mm.",
          ],
          [
            "Desbarbado y lavado individual",
            "Banco manual: rascador de filo pulido, fresa rotativa Ø3 mm (3.000 rpm) y cepillo de nylon sin abrasivo desprendible. Lavado: cámara acuosa 700 × 400 × 250 mm con cuna a 15° y colector a guías.",
            "Desbarbado: 120 s proceso / 280 s total. Lavado: 40 + 5 + 20 + 15 + 60 = 140 s automáticos + 60 s carga/descarga = 200 s.",
            "Lavadora compacta EcoCflex 3L descartada en etapa inicial por cota de cámara (500 mm < 566,9 mm de la culata).",
          ],
        ],
      },
      figures: [
        {
          svgHtml: graficoTiemposCulata(),
          caption:
            "Desglose entre corte o proceso activo y otros tiempos de ocupación (palpado, cambios de herramienta, manipulación y controles) en cada etapa de la culata (gráfico vectorial generado con ECharts).",
        },
      ],
    },
    {
      id: "ruta-culata",
      heading: "Ruta completa de fabricación y controles de calidad",
      paragraphsHtml: [
        "La residencia total secuencial de la culata (sin colas ni transporte) suma <strong>3.854,87 s</strong>. Sobre una apertura efectiva de 4.794 h/año, la célula dedicada de mecanizado requiere <strong>50 centros verticales con indexador de cuarto eje</strong> (9 para plano inferior al 89,03 % de carga, 21 para caras laterales/cierres/levas al 95,09 % y 20 para guías y cajas al 96,13 %), acompañados de 6 bancos de desbarbado, 5 cámaras individuales de lavado y 12 puestos equivalentes de control final y protección.",
      ],
      figures: [
        {
          svgHtml: diagramaFlujoCulata(),
          caption:
            "Secuencia completa de fabricación de culatas y puertas de contención de no conformes.",
        },
      ],
    },
  ],
  archivos: [
    {
      title: "Cobertura integral de las 817 caras y requisitos de culata",
      cat: "cad3d",
      ruta: "scripts/registrar_cobertura_requisitos_cylinder_head.py",
      desc: "Verifica en OpenCASCADE la partición sin solapes ni omisiones de las 817 caras, ligamentos entre cajas (16,15 mm) y al plano inferior (4,55 mm), y registra criterios de aceptación.",
    },
    {
      title: "Sección radial acotada de cajas y acuerdos de asiento",
      cat: "plano",
      ruta: "scripts/representar_radios_culata.py",
      desc: "Genera la vista SVG vectorial con el llano anular de 0,400 mm y las transiciones tóricas de 0,08 y 0,02 mm en escape y admisión.",
    },
    {
      title: "Derivación de reservas y controles de recepción de preformas",
      cat: "calculo",
      ruta: "scripts/verificar_suministro_preformas.py",
      desc: "Calcula reservas mínimas a recepción con banda de guarda y frecuencia logística de 5 entregas diarias en bastidores de 12 culatas.",
    },
    {
      title: "Cálculos base de balances másicos y estudio de fabricación",
      cat: "calculo",
      ruta: "scripts/calcular_estudio_fabricacion.py",
      desc: "Consolida los balances geométricos, presupuestos de reserva y coherencia de mediciones digitales de culata.",
    },
    {
      title: "Equilibrio estático de amarres de culata",
      cat: "calculo",
      ruta: "scripts/calcular_amarres_estudio.py",
      desc: "Evalúa el equilibrio unilateral de los seis contactos de localización y sujeción verificados sobre la culata.",
    },
    {
      title: "Rigidez de secciones y dictamen sobre el segundo utillaje",
      cat: "calculo",
      ruta: "scripts/calcular_rigidez_amarres.py",
      desc: "Calcula flechas y apertura de contactos con las cuotas del 20 % de tolerancia, concluyendo la no adopción del segundo diseño conceptual.",
    },
    {
      title: "Modelo elástico acoplado de conjunto de amarres",
      cat: "calculo",
      ruta: "scripts/mecanica_conjunto_amarres.py",
      desc: "Modelo de viga por secciones acoplado para contrastar deformaciones bajo cargas de precarga y corte.",
    },
    {
      title: "Alabeo torsional y contacto elástico local en secciones",
      cat: "calculo",
      ruta: "scripts/mecanica_secciones_amarres.py",
      desc: "Estima alabeo de secciones transversales y rigidez de contacto elástico local en unidades coherentes N-mm-MPa.",
    },
    {
      title: "Exportación de mallas tetraédricas para elementos finitos",
      cat: "cad3d",
      ruta: "data/definicion-piezas/resultados/mallas/export-calculix/_run_export.py",
      desc: "Script de exportación de mallas desde el entorno CAD para su posterior auditoría de calidad geométrica.",
    },
    {
      title: "Auditoría de mallas de 4 mm y 10 mm para CalculiX",
      cat: "calculo",
      ruta: "scripts/preparar_mallas_calculix.py",
      desc: "Comprueba continuidad, conectividades y jacobianos positivos en las mallas exportadas antes de preparar el modelo sólido.",
    },
    {
      title: "Preparación de cargas de corte sobre malla de culata",
      cat: "calculo",
      ruta: "scripts/preparar_corte_util_cul_02.py",
      desc: "Define dos repartos conservativos de fuerza de corte sobre las paredes mecanizadas del modelo mallado.",
    },
    {
      title: "Ejecución del ensayo de precarga en CalculiX",
      cat: "calculo",
      ruta: "scripts/calcular_deformacion_util_cul_02.py",
      desc: "Prepara los ficheros de entrada y lanza el solver de elementos finitos para la precarga del utillaje ensayado.",
    },
    {
      title: "Validador de equilibrio y compresión en precarga FEM",
      cat: "calculo",
      ruta: "scripts/validar_precarga_util_cul_02.py",
      desc: "Audita desplazamientos, reacciones de equilibrio y límite de compresión sobre los resultados de precarga.",
    },
    {
      title: "Resumen de intentos de resolución en CalculiX",
      cat: "calculo",
      ruta: "scripts/resumir_deformacion_util_cul_02.py",
      desc: "Recopila los intentos del solver iterativo y registra formalmente que no hubo convergencia elástica completa acreditada.",
    },
    {
      title: "Fuerza tangencial de referencia en planeado",
      cat: "calculo",
      ruta: "scripts/calcular_referencia_fuerza_planeado.py",
      desc: "Convierte lecturas de potencia y par del catálogo de fresado en fuerza tangencial conservadora.",
    },
    {
      title: "Cálculo de tiempos de corte helicoidal y perfilado en cajas",
      cat: "calculo",
      ruta: "scripts/calcular_tiempos_cajas.py",
      desc: "Estima los tiempos de apertura Ø20 mm y perfilado final de los ocho alojamientos de asiento.",
    },
    {
      title: "Cálculo de ocupación específica de lavado",
      cat: "calculo",
      ruta: "scripts/calcular_ocupacion_lavado.py",
      desc: "Separa la ocupación física de la cámara acuosa (140 s automáticos + 60 s carga/descarga) del tiempo de residencia.",
    },
    {
      title: "Consolidación de tiempos de la ruta completa de culata",
      cat: "calculo",
      ruta: "scripts/calcular_ruta_completa.py",
      desc: "Agrega tiempos de corte, aproximaciones, cambios de herramienta, manipulaciones y controles en los diez pasos de ruta.",
    },
    {
      title: "Propagación de cotas geométricas justificadas",
      cat: "calculo",
      ruta: "scripts/acotar_distancia_geometrica.py",
      desc: "Cálculo auxiliar para acotar distancias geométricas entre superficies verificadas.",
    },
    {
      title: "Modelo CAD de culata objetivo con cajas y acuerdos",
      cat: "cad3d",
      ruta: "data/cad/estudio/culata-radios-estudio.step",
      desc: "Sólido final objetivo con las 817 caras, alojamientos de guía Ø6 mm y cajas con acuerdos radiales de 0,08 y 0,02 mm.",
    },
    {
      title: "Documento editable Fusion de la culata objetivo",
      cat: "cad3d",
      ruta: "data/cad/estudio/culata-radios-estudio.f3d",
      desc: "Archivo nativo editable correspondiente al sólido final de entrega de la culata.",
    },
    {
      title: "Preforma nominal vigente de culata",
      cat: "cad3d",
      ruta: "data/cad/estudio/preforma-culata-juntas.step",
      desc: "Sólido bruto con reservas ceñidas a las huellas de junta lateral y discos de apoyo.",
    },
    {
      title: "Modelo CAD de junta de admisión conjugada",
      cat: "cad3d",
      ruta: "data/cad/estudio/junta-admision-estudio.step",
      desc: "Geometría nominal de la junta lateral de admisión empleada para acotar el anillo de sellado de 5 mm.",
    },
    {
      title: "Antecedente de preforma con laterales completos",
      cat: "cad3d",
      ruta: "data/cad/estudio/preforma-culata-estudio.step",
      desc: "Preforma previa con 2 mm en toda la cara lateral, conservada como antecedente geométrico.",
    },
    {
      title: "Archivo nativo Fusion de preforma previa",
      cat: "cad3d",
      ruta: "data/cad/estudio/preforma-culata-estudio.f3d",
      desc: "Modelo editable del antecedente de preforma de culata.",
    },
    {
      title: "Antecedente inicial de entrega de culata",
      cat: "cad3d",
      ruta: "data/cad/entrega/culata-entrega.step",
      desc: "Primera revisión de entrega sin los acuerdos radiales de fondo en las cajas de asiento.",
    },
    {
      title: "Archivo nativo Fusion de entrega inicial",
      cat: "cad3d",
      ruta: "data/cad/entrega/culata-entrega.f3d",
      desc: "Documento editable sobre el que se construyeron las revisiones de estudio de culata.",
    },
    {
      title: "Perfilador propio para cajas de escape",
      cat: "cad3d",
      ruta: "data/cad/herramientas/perfilador-cajas-31.step",
      desc: "Geometría funcional de herramienta monobloque de metal duro para acabar las cuatro cajas de escape de Ø31 mm.",
    },
    {
      title: "Perfilador propio para cajas de admisión",
      cat: "cad3d",
      ruta: "data/cad/herramientas/perfilador-cajas-35.step",
      desc: "Geometría funcional de herramienta monobloque para acabar las cuatro cajas de admisión de Ø35 mm.",
    },
    {
      title: "Plano comercial de alargadera térmica",
      cat: "plano",
      ruta: "data/cad/herramientas/haimer/77-160-06.dwg",
      desc: "Plano oficial HAIMER Mini Shrink utilizado para comprobar holguras en el intento previo de fresado lateral.",
    },
    {
      title: "Electrodos descartados para laterales de culata (4 modelos)",
      cat: "cad3d",
      ruta: "data/cad/herramientas/edm-laterales/electrodo-lateral-masY-principal.step",
      desc: "Electrodos de electroerosión lateral (principal y oblicuo en ambos lados) archivados tras descartarse por tiempo de ciclo de 78 h frente al plato Ø63 mm.",
    },
    {
      title: "Electrodo oblicuo lado positivo",
      cat: "cad3d",
      ruta: "data/cad/herramientas/edm-laterales/electrodo-lateral-masY-superior-oblicuo.step",
      desc: "Segundo electrodo de ensayo en el lado positivo, descartado junto al proceso de electroerosión lateral.",
    },
    {
      title: "Electrodo principal lado negativo",
      cat: "cad3d",
      ruta: "data/cad/herramientas/edm-laterales/electrodo-lateral-menosY-principal.step",
      desc: "Electrodo de ensayo para la huella lateral negativa en la fase exploratoria descartada.",
    },
    {
      title: "Electrodo oblicuo lado negativo",
      cat: "cad3d",
      ruta: "data/cad/herramientas/edm-laterales/electrodo-lateral-menosY-superior-oblicuo.step",
      desc: "Electrodo oblicuo de ensayo del lado negativo en la fase exploratoria descartada.",
    },
    {
      title: "Diseño de estudio de preformas, amarres y aceptación",
      cat: "doc",
      ruta: "docs/diseno-fabricacion-estudio.md",
      desc: "Documento maestro con todas las reservas de fundición, criterios de amarre, rigidez y plan de recepción.",
    },
    {
      title: "Rutas detalladas de fabricación",
      cat: "doc",
      ruta: "docs/rutas-fabricacion.md",
      desc: "Secuencias de mecanizado, herramientas, tiempos de ciclo, controles de parada y puertas de liberación.",
    },
  ],
  anterior: {
    href: "/01-programa-y-estrategia-produccion",
    label: "01 · Programa y estrategia productiva",
  },
  siguiente: {
    href: "/03-tapa-culata-procesos-amarres-herramientas",
    label: "03 · Tapa de culata inyectada",
  },
});
