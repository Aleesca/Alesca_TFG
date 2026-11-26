import { PaqueteDataSchema, type PaqueteData } from "../lib/schemas.ts";
import {
  diagramaFlujoTapa,
  graficoEscenariosTapa,
  graficoFlechaTapa,
} from "../lib/graficos-catalogo.ts";

export const PAQUETE_03: PaqueteData = PaqueteDataSchema.parse({
  slug: "/03-tapa-culata-procesos-amarres-herramientas",
  pageTitle: "Paquete 03 · Tapa de culata inyectada",
  kicker: "Paquete 03 · Tapa de culata en aluminio inyectado",
  h1: "Tapa de culata: sobrematerial asimétrico, amarre estabilizado y cambio automático",
  leadHtml:
    "Cómo la auditoría mecánica en 3D detectó flexiones y colisiones invisibles en el utillaje inicial y cómo la automatización del cambiador ahorró dos centros de mecanizado completos.",
  cadKey: "tapa-3d",
  cadCaption:
    "Modelo 3D de entrega de la tapa de culata con plano de junta a 8° y siete taladros",
  toc: [
    { id: "definicion-tapa", label: "Geometría inyectada y sobrematerial" },
    { id: "auditoria-amarre", label: "Auditoría mecánica y rediseño estabilizado" },
    { id: "herramientas-tapa", label: "Mandrinado, planeado y plaquitas" },
    { id: "escenarios-tapa", label: "Evolución del centro con cambio automático" },
    { id: "ruta-tapa", label: "Desbarbado, lavado en cestas y calidad" },
    { id: "archivos-fase", label: "Scripts, modelos y archivos" },
  ],
  kpis: [
    {
      label: "Caras verificadas",
      value: "143 caras",
      sub: "9 de junta a 8°, 7 taladros pasantes, 127 inyectadas",
    },
    {
      label: "Masa entrada / entrega",
      value: "5,78 → 5,58 kg",
      sub: "Arranque nominal de 0,2015 kg (3,49 %)",
    },
    {
      label: "Sobrematerial en junta",
      value: "1,50 mm nominales",
      sub: "Rango geométrico 1,10–2,60 mm (+1,10/−0,40 mm sobre 11,50 mm)",
    },
    {
      label: "Flecha antes / después",
      value: "269,2 → 6,2–14,7 µm",
      sub: "6,22 µm (pos. 1) y 14,69 µm (pos. 2) con 2 contrapuntos Ø12 mm",
    },
    {
      label: "Ciclo comercial centro",
      value: "310,07 s / pieza",
      sub: "6 centros con cambiador automático (vs. 8 manuales)",
    },
    {
      label: "Limpieza y rugosidad",
      value: "≤ 3,0 mg / tapa",
      sub: "Ra ≤ 1,6 µm en junta · Ra ≤ 3,2 µm en los 7 taladros",
    },
  ],
  sections: [
    {
      id: "definicion-tapa",
      heading: "Geometría inyectada y presupuesto de sobrematerial",
      paragraphsHtml: [
        "La tapa se incorporó al proyecto al ampliar el alcance a las tres piezas del conjunto superior del motor. Entra en aluminio inyectado a alta presión (<strong>EN 1706 AC-46000-D-F</strong>, densidad 2.750 kg/m³) y solo mecaniza dieciséis superficies sobre un total de 143 caras: el plano inclinado a 8° de junta con la culata (nueve caras coplanarias) y siete taladros pasantes de fijación de Ø7 a Ø10 H11. Las 127 superficies restantes conservan el acabado bruto de fundición inyectada.",
      ],
      callout: {
        tone: "ok",
        lead: "Presupuesto y puerta de recepción bajo UNE-EN ISO 8062-3:2023:",
        textHtml:
          "se adopta una pasada <strong>nominal de planeado de 1,50 mm</strong> con tolerancia asimétrica <strong>+1,10 / −0,40 mm</strong> sobre 11,50 mm brutos (reserva geométrica real de <strong>1,10 a 2,60 mm</strong> frente a los 10,00 mm acabados). En recepción se exige <strong>reserva medida − incertidumbre ≥ 1,10 mm</strong> y <strong>prenúcleo ≤ Ø7,50 mm</strong> pieza a pieza; la conservación de la piel densa en el extremo superior de 2,60 mm queda pendiente de comprobación en proveedor.",
      },
    },
    {
      id: "auditoria-amarre",
      heading: "Auditoría mecánica y rediseño estabilizado del amarre a +8°",
      paragraphsHtml: [
        "La pieza se sujeta sobre una cuna inclinada +8° que deja verticales los siete taladros y horizontal el plano de junta. Al someter el amarre inicial a un modelo mecánico completo con 53 secciones transversales en OpenCASCADE y análisis de equilibrio en seis grados de libertad, se detectaron dos defectos físicos graves que obligaron a rediseñar el utillaje antes de cualquier liberación a producción.",
      ],
      table: {
        headers: [
          "Aspecto auditado en 3D y 53 secciones",
          "Diseño inicial de amarre",
          "Rediseño estabilizado obligatorio",
        ],
        rows: [
          [
            "Apriete de mandrinado sobre junta",
            "Segunda zapata situada en una zona estrecha (Ø18,6 mm de margen).",
            "Reubicada para ampliar la separación mínima entre taladros y zapatas a 29,07 mm (3,07 mm libres frente a envolvente de cabezal Ø40 mm).",
          ],
          [
            "Recorrido circular de planeado alrededor del apriete central",
            "Arco de exclusión a radio 90 mm: colisionaba en 12 ángulos (0,072 cm³) porque las plaquitas alcanzan 86,44 mm + 6 mm de zapata.",
            "Arco ampliado a radio 100 mm con 7,56 mm libres y 0,584 mm de separación del cuerpo metálico frente a la cara bruta.",
          ],
          [
            "Posición axial de zapatas laterales de orientación",
            "Una zapata lateral invadía 3,26 mm bajo el plano de corte, colisionando 1,001 cm³ con la fresa.",
            "Ambas zapatas desplazadas axialmente dejando ≥ 9,86 mm de holgura y 0,000 cm³ de colisión.",
          ],
          [
            "Flexión de carcasa bajo apriete central de 7.500 N",
            "Sin apoyo trasero en el vano de 522 mm: flexión elástica de 243,0–269,2 µm (casi 5× la tolerancia de planitud de 50 µm).",
            "Incorporación de dos contrapuntos traseros autoblocantes Ø12 mm: la flecha cae a 6,22–14,69 µm (< 20 µm).",
          ],
          [
            "Traslado del apriete central y fuerza de corte",
            "Soltar el primer apriete antes de cerrar el segundo abría los apoyos; la fuerza tangencial de 1.116 N descargaba un tope sin rozamiento.",
            "Secuencia obligatoria solapada (los dos aprietes activos durante la transferencia) y apoyo en fricción (factor de seguridad 2,02–3,36).",
          ],
        ],
      },
      figures: [
        {
          svgHtml: graficoFlechaTapa(),
          caption:
            "Caída de la flecha elástica máxima bajo apriete de 7.500 N en ambas posiciones de sujeción gracias a los dos contrapuntos traseros autoblocantes (gráfico vectorial generado con ECharts).",
        },
      ],
    },
    {
      id: "herramientas-tapa",
      heading: "Herramientas, plaquitas y operaciones de salida",
      table: {
        headers: [
          "Operación",
          "Herramienta y plaquitas",
          "Parámetros y alcance",
          "Cotas y calidad obtenida",
        ],
        rows: [
          [
            "Mandrinado en 3 pasadas (7 taladros Ø7 → Ø10 mm)",
            "Cabezal CoroBore 824 XS (<code>C3-R824XS06-016</code>), barras <code>CXS-06-06 030TC05</code> y <code>CXS-06-08 030TC05</code>, plaquita <code>TCEX 05 01 01L-F 1125</code>.",
            "vc = 200 m/min, fn = 0,05 mm/rev; pasadas radiales 0,50 / 0,80 / 0,20 mm en 12,5 mm de avance (45,52 s de corte). Flecha de barra en acabado: 2,06 µm.",
            "Ø10 H11 (+0,090 / 0,000 mm), posición Ø0,20 mm, Ra ≤ 3,2 µm. Pendiente ensayo de filo de aportación en aluminio con calidad 1125.",
          ],
          [
            "Planeado único de 1,5 mm (9 caras coplanarias)",
            "Fresa CoroMill 245 Ø160 mm (<code>R245-160Q40-12H</code>) con 16 plaquitas <code>R245-12 T3 E-AL H10</code> (contraste CoroMill 200 con 10 plaquitas <code>RCKT 13 04 00-WM H10F</code>).",
            "1.620 rpm, vc = 814,6 m/min, avance 6.260 mm/min, recorrido real 3.282,58 mm en 31,46 s cubriendo el 100 % de los 46.674 puntos de junta.",
            "Planitud global ≤ 0,05 mm, espesor de brida 10,00 ± 0,10 mm, rugosidad Ra ≤ 1,6 µm.",
          ],
          [
            "Desbarbado, lavado en lotes de 4 y control final",
            "Banco con rascado de 14 bocas y 4.399,73 mm de borde; lavadora acuosa tipo NOYEN Compact 800 (4 tapas de canto a 15°); banco de control con calibres y comparadores.",
            "Desbarbado 192,3 s; lavado 210 s por cesta de 4 (53,10 s eq. de lavadora, espera máx. de lote 166,2 s en escenario manual, 93,4 % uso); control final y protección 135,6 s.",
            "Aristas [−0,20; 0,0] mm según ISO 13715; residuo gravimétrico ≤ 3,0 mg/tapa; partículas metálicas < 100 µm.",
          ],
        ],
      },
    },
    {
      id: "escenarios-tapa",
      heading: "Comparación de escenarios: paso a cambio automático de cuatro conjuntos",
      paragraphsHtml: [
        "Al sustituir los cambios y reglajes manuales de barra y cabezal en cada pieza por un <strong>cambiador automático de herramientas con cuatro conjuntos preajustados</strong>, la intervención manual baja de 324 s a 144 s por tapa, el ciclo de 442,1 s a <strong>310,1 s</strong> y el parque necesario se reduce de <strong>8 a 6 centros de mecanizado</strong> (ahorro directo de <strong>128 m²</strong> y tres puestos humanos simultáneos).",
      ],
      figures: [
        {
          svgHtml: graficoEscenariosTapa(),
          caption:
            "Reducción de ciclo y ocupación en planta al incorporar cambiador automático de cuatro conjuntos preajustados en el centro de tapa (gráfico vectorial generado con ECharts).",
        },
      ],
    },
    {
      id: "ruta-tapa",
      heading: "Flujo completo, lavado en cestas y puertas de control",
      paragraphsHtml: [
        "La lavadora acuosa opera en cestas de cuatro tapas inclinadas 15° (<strong>53,10 s equivalentes por tapa</strong> frente a <strong>56,872 s</strong> de límite de cadencia), lo que introduce una espera máxima de formación de lote de <strong>166,2 s</strong> en el escenario preliminar manual y sitúa la unidad al <strong>93,4 %</strong> de carga condicionada (+7,1 % de margen), convirtiéndola en el punto más sensible de la línea de tapas (pendiente validar ciclo real en el comparador comercial). Además, el laboratorio metrológico compartido asume auditorías cada 20 piezas y extracciones de limpieza cada 300 tapas que suman <strong>1.517,3 horas anuales</strong> de equipo.",
      ],
      figures: [
        {
          svgHtml: diagramaFlujoTapa(),
          caption: "Cadena completa de fabricación y control de la tapa de culata.",
        },
      ],
    },
  ],
  archivos: [
    {
      title: "Cobertura de 143 caras, barrido 2D de junta y ligamentos",
      cat: "cad3d",
      ruta: "scripts/registrar_cobertura_requisitos_tapa.py",
      desc: "Verifica en OpenCASCADE las 143 caras sin omisiones, comprueba cobertura del 100 % del planeado sobre 46.674 puntos de junta y mide ligamentos de taladros (5,0–7,0 mm).",
    },
    {
      title: "Presupuesto de reservas en fundición inyectada",
      cat: "calculo",
      ruta: "scripts/calcular_reservas_tapa.py",
      desc: "Calcula volúmenes, masas, centro de gravedad y la especificación asimétrica +1,10 / −0,40 mm bajo UNE-EN ISO 8062-3:2023.",
    },
    {
      title: "Equilibrio estático de precarga en amarre de tapa",
      cat: "calculo",
      ruta: "scripts/calcular_amarres_tapa_culata.py",
      desc: "Calcula reacciones sobre los apoyos primarios y presiones de contacto (< 80 MPa) al trasladar el apriete central.",
    },
    {
      title: "Auditoría mecánica integral y rediseño estabilizado",
      cat: "calculo",
      ruta: "scripts/calcular_mecanica_tapa.py",
      desc: "Calcula fuerzas de corte, flecha de barra mandrinadora, equilibrio en seis grados de libertad con rozamiento, colisiones BRep de zapatas y flexión en 53 secciones con contrapuntos.",
    },
    {
      title: "Trayectorias completas de mandrinado y planeado",
      cat: "calculo",
      ruta: "scripts/calcular_ciclo_tapa.py",
      desc: "Calcula las coordenadas reales de avance y rápido en la cuna inclinada +8° (3.282,58 mm de planeado) evitando el estudio erróneo por volumen/caudal.",
    },
    {
      title: "Balance de capacidad y comparación de cuatro escenarios de centro",
      cat: "calculo",
      ruta: "scripts/calcular_balance_tapa.py",
      desc: "Evalúa los cuatro niveles de automatización del centro de tapa (de 8 a 5 centros), ocupación de lavado y carga en laboratorio.",
    },
    {
      title: "Validador digital y límites pendientes de la tapa",
      cat: "calculo",
      ruta: "scripts/validar_fabricacion_tapa.py",
      desc: "Consolida las comprobaciones geométricas 3D sobre los sólidos de herramienta y registra los límites pendientes para CAM y taller.",
    },
    {
      title: "Modelo CAD de preforma de tapa con sobrematerial",
      cat: "cad3d",
      ruta: "data/cad/estudio/preforma-tapa-culata-estudio.step",
      desc: "Bruto inyectado de estudio con +1,5 mm sobre las nueve caras de junta y taladros previos Ø7 mm.",
    },
    {
      title: "Modelo 3D de conjunto de mandrinado de tapa",
      cat: "cad3d",
      ruta: "data/cad/herramientas/tapa-mandrinado.stp",
      desc: "Sólido comercial exportado para verificar colisiones en 63 poses discretas alrededor de los aprietes.",
    },
    {
      title: "Modelo 3D de fresa de planeado de tapa",
      cat: "cad3d",
      ruta: "data/cad/herramientas/tapa-planeado.stp",
      desc: "Cuerpo de fresa Ø160 mm con 16 plaquitas utilizado para validar el arco de exclusión R100 y la altura axial libre.",
    },
    {
      title: "Condiciones legales de exportación de herramientas virtuales",
      cat: "doc",
      ruta: "data/cad/herramientas/aviso-sandvik.txt",
      desc: "Aviso de uso que acompaña a las geometrías comerciales exportadas para verificación espacial.",
    },
  ],
  anterior: {
    href: "/02-culata-procesos-amarres-herramientas",
    label: "02 · Culata de aluminio",
  },
  siguiente: {
    href: "/04-ciguenal-procesos-amarres-herramientas",
    label: "04 · Cigüeñal forjado",
  },
});
