import { PaqueteDataSchema, type PaqueteData } from "../lib/schemas.ts";
import {
  diagramaFlujoCiguenal,
  graficoCiclosCiguenal,
} from "../lib/graficos-catalogo.ts";

export const PAQUETE_04: PaqueteData = PaqueteDataSchema.parse({
  slug: "/04-ciguenal-procesos-amarres-herramientas",
  pageTitle: "Paquete 04 · Cigüeñal de acero forjado",
  kicker: "Paquete 04 · Cigüeñal en acero 42CrMo4 bonificado",
  h1: "Cigüeñal: forja sin taladros de centrado, galerías rectas y catorce operaciones",
  leadHtml:
    "Cómo se resolvieron la lubricación interior sin conductos curvos, la flexión y el par excéntrico, el perfilado de muela CBN, la inducción localizada, el equilibrado y las 14 operaciones de la ruta.",
  cadKey: "ciguenal-3d",
  cadCaption:
    "Modelo 3D de referencia del cigüeñal de cuatro cilindros en acero forjado",
  toc: [
    { id: "preforma-ciguenal", label: "Forjado bonificado y pistas sin centros" },
    { id: "decisiones-ciguenal", label: "Cuatro retos geométricos y mecánicos" },
    { id: "ruta-ciguenal", label: "Las 14 operaciones, herramientas y plaquitas" },
    { id: "flujo-calidad-ciguenal", label: "Flujo de calidad y parque comercial" },
    { id: "archivos-fase", label: "Scripts, modelos y archivos" },
  ],
  kpis: [
    {
      label: "Envolvente acabada",
      value: "726,7 × 152 × 160 mm",
      sub: "Carrera 88,0 mm (4 muñequillas excéntricas a 44 mm)",
    },
    {
      label: "Masa forja / acabada",
      value: "30,41 → 27,69 kg",
      sub: "Arranque nominal de 2,72 kg (~9,0 %)",
    },
    {
      label: "Volteo máximo requerido",
      value: "Ø160 / Ø248 mm",
      sub: "Eje principal vs. eje excéntrico de muñequillas",
    },
    {
      label: "Galerías aprobadas",
      value: "4 taladros rectos Ø5",
      sub: "Sin tapones; ligamento mínimo 7,79 mm",
    },
    {
      label: "Tratamiento térmico",
      value: "≥ 53 HRC · 0,7–1,5 mm",
      sub: "Inducción en 9 muñones + revenido 150–180 °C (60 min)",
    },
    {
      label: "Limpieza y equilibrado",
      value: "≤ 5 mg (≤ 1,5 mg gal.)",
      sub: "Límite por pieza (≤ 1,5 mg en galerías); desequilibrio ≤ 15,0 g·mm/plano",
    },
  ],
  sections: [
    {
      id: "preforma-ciguenal",
      heading:
        "Forjado bonificado, presupuesto de reservas y renuncia a centros en extremos",
      paragraphsHtml: [
        "El cigüeñal parte de una forja en estampa en acero aleado <strong>42CrMo4 (1.7225)</strong> entregada en condición bonificada (templada y revenida en origen), con envolvente acabada de <strong>726,70 × 152,00 × 160,00 mm</strong> y cuatro muñequillas excéntricas a 44 mm (carrera cinemática resultante de 88,0 mm). Sus 176 caras quedan clasificadas sin omisión: 60 mecanizadas, 24 de conductos interiores y 92 conservadas en bruto de forja (incluidos los 17 collares de unión Ø71 mm con reserva radial nula).",
      ],
      bullets: [
        {
          strong: "Presupuesto de reservas:",
          textHtml:
            "2,50 mm radiales en apoyos y muñequillas (dejan 1,40 mm de desbaste previo y 0,40 mm para distorsión + rectificado), 2,00 mm en brida y nariz, 3,00 mm axiales en extremos y <strong>0,50 mm axiales en hombros</strong> (el punto más estrecho, con apenas <strong>0,05 mm de margen</strong> libre).",
        },
        {
          strong: "Por qué se prescinde de taladros de centrado en extremos:",
          textHtml:
            "el material axial siempre eliminable antes de acabar cada cara extrema es de 2,75 mm. Un centro pequeño no soporta una forja de 30,4 kg y uno profundo dejaría huella en la pieza final; por ello se sustituyen por <strong>tres pistas cilíndricas Ø64,8 × 20 mm</strong> mecanizadas en secuencia en el primer torno.",
        },
      ],
    },
    {
      id: "decisiones-ciguenal",
      heading: "Cuatro problemas críticos resueltos mediante ingeniería 3D y mecánica",
      table: {
        headers: [
          "Problema técnico",
          "Hallazgo digital y mecánico",
          "Solución adoptada en el proyecto",
        ],
        rows: [
          [
            "1. Galerías internas curvas Ø5 mm",
            "Los codos curvos R12–15 mm del sólido original no tienen capacidad de serie en 42CrMo4 +QT; taladros ciegos o diagonales chocan con contrapesos hasta 8.401,5 mm³.",
            "Concesión aprobada de 4 taladros rectos pasantes Ø5 mm sin tapones reubicando 180° cuatro bocas (0,0 mm³ de colisión, ligamento mínimo 7,79 mm, +6,53 g netos). Queda pendiente validar lubricación y fatiga del motor.",
          ],
          [
            "2. Rigidez en torneado y par excéntrico",
            "Sin apoyo central la flecha alcanza 10,24 µm (el doble del límite de redondez de 5 µm). Al fresar muñequillas a 44 mm de excentricidad el par alcanza 177,59 N·m, exigiendo 43,8–73,1 kN solo por fricción.",
            "Creación de 3 pistas Ø64,8 × 20 mm sin taladros de centrado en extremos, uso obligatorio de luneta central (baja flecha a 1,30 µm en torneado y 0,35 µm en rectificado) y arrastre mecánico positivo o doble agarre sincronizado (pendiente de dimensionar) en el eje excéntrico.",
          ],
          [
            "3. Corredores CBN, esquinas R1,5 y rincón de nariz",
            "Una muela CBN de esquina viva muerde 5 mm³ en los acuerdos R1,5; el soporte de herramienta en el rincón vivo de la nariz colisionaba 1.508 mm³ contra el bruto.",
            "Perfilado de esquinas de la muela Ø500 mm a R1,5 mm (0 mm³ de choque en 360° en estado semiacabado) y desbaste previo del anillo de 1 mm en el hombro de la nariz antes de acabar con radio de placa 0,20 mm.",
          ],
          [
            "4. Equilibrado sin invadir galerías ni muñones",
            "Los 17 collares de unión (Ø71 mm) tienen reserva radial nula y se conservan en estado de forja; el equilibrado no puede perforar zonas de engrase.",
            "Autorización de taladrado radial Ø8–12 mm exclusivamente sobre los 8 arcos exteriores Ø160 mm de los contrapesos (ligamento ≥ 8 mm a galerías y ≥ 3 mm a caras laterales).",
          ],
        ],
      },
    },
    {
      id: "ruta-ciguenal",
      heading: "Secuencia de las catorce operaciones, herramientas y plaquitas",
      paragraphsHtml: [
        "La ruta completa suma <strong>1.360,09 segundos</strong> de ocupación equivalente por pieza (<strong>6.260,09 s</strong> de suma secuencial convencional sin esperas de horno ni enfriamiento) y requiere <strong>434,0 segundos de intervención humana directa</strong> por cigüeñal.",
      ],
      table: {
        headers: [
          "N.º",
          "Operación y máquina",
          "Amarre y referencias",
          "Herramienta, plaquitas y condiciones",
          "Ocupación / manual / parque",
        ],
        numericCols: [0],
        rows: [
          [
            "1",
            "Recepción y ensayos no destructivos",
            "Cuna por colada y lote (cert. 3.1).",
            "Dureza HBW al 100 %, reservas, partículas magnéticas, ultrasonidos y probeta por colada.",
            "124,5 s · 110 s man. · 3 puestos",
          ],
          [
            "2",
            "Torneado de 3 pistas de referencia",
            "Garras sobre bruto Ø69 mm, reubicando en la pista central recién hecha.",
            "Plaquitas ISO P (hipótesis vc = 180 m/min, ap = 2,1 mm, fn = 0,25 mm/rev) hasta Ø64,8 × 20 mm.",
            "55,2 s · 18 s man. · 2 tornos",
          ],
          [
            "3",
            "Torneado de 5 apoyos y acuerdos",
            "Pistas extremas con luneta obligatoria en pista central.",
            "Desbaste y semiacabado a Ø64,8 mm, dejando 0,40 mm radiales de pista y 0,50 mm en hombros.",
            "60,0 s + prep. · 15 s man. · 4 turn-mill",
          ],
          [
            "4",
            "Fresado exterior de 4 muñequillas",
            "Apoyos en extremos + arrastre mecánico positivo o doble agarre sincronizado (pendiente de dimensionar); índice 0° y 180°.",
            "Fresa de disco por corredor de 34 mm (ap = 2,1 mm, fz = 0,18 mm) hasta Ø60,8 mm.",
            "100,0 s · 0 s man. · mismo turn-mill",
          ],
          [
            "5",
            "Semiacabado de brida, nariz y cono",
            "Mismo amarre continuo sobre apoyos.",
            "Torneado a 0,30 mm de acabado y despeje previo del anillo de 1 mm en hombro de nariz.",
            "54,0 s · 12 s man. · mismo turn-mill",
          ],
          [
            "6",
            "Taladrado de 4 galerías rectas Ø5",
            "Sobre pistas Ø64,8 mm, tope axial y fase de muñequilla.",
            "Fresado breve de asiento (12 s) + broca integral CoroDrill 865 Ø5 mm (hipótesis ISO P vc = 80 m/min, 0,22 mm/rev tomada de caso GGG80; vida en 42CrMo4 +QT y fresado previo en plano inclinado pendientes de validar).",
            "101,7 s · 15 s man. · 4 centros comp.",
          ],
          [
            "7",
            "Temple por inducción localizada",
            "Útil propio con muñones libres en caliente.",
            "Inductores dedicados con guarda de 1,5–2,5 mm a los acuerdos R1,5 y ducha polimérica.",
            "77,2 s · 15 s man. · 2 celdas",
          ],
          [
            "8",
            "Revenido térmico y enfriamiento",
            "Cestas protegidas de 36 cigüeñales.",
            "150–180 °C (60 min meseta, 5.040 s/cesta) + 60 min de enfriamiento forzado en aire (≥ 53 HRC).",
            "140,6 s eq. · 15 s man. · 3 hornos",
          ],
          [
            "9",
            "Rectificado CNC con muela CBN",
            "Arrastre + luneta obligatoria sobre apoyo.",
            "Muela CBN Ø500 mm (R1,5). Secuencia: desbaste apoyos → desbaste muñequillas → acabado muñequillas → acabado apoyos.",
            "191,5 s · 18 s man. · 4 rectificadoras (+ 1 superacabado cond.)",
          ],
          [
            "10",
            "Acabado de extremos, brida y nariz",
            "Pinzas protegidas sobre apoyos rectificados Ø64,000 mm.",
            "Refrentado a 726,70 mm (retirando 3 mm/extremo) y placa de radio 0,20 mm en rincón vivo.",
            "68,9 s · 15 s man. · 2 tornos",
          ],
          [
            "11",
            "Taladrado de 10 agujeros Ø10 en brida",
            "Apoyos rectificados + cara extrema de brida ya refrentada.",
            "Broca Nachi AQRVDS Ø10 mm (2.500 rpm, 840 mm/min, soluble) en círculo Ø119 mm.",
            "71,7 s · 15 s man. · mismo centro de op. 6",
          ],
          [
            "12",
            "Desbarbado y lavado de alta presión",
            "Cunas protegidas sin contacto metálico en muñones.",
            "Desbarbado de 8 bocas de galería y 20 de brida + lavado por boquillas dirigidas y boroscopio 100 %.",
            "150,6 s · 75 s man. · 3 puestos",
          ],
          [
            "13",
            "Equilibrado dinámico en dos planos",
            "Rodillos protegidos en apoyos y lectura de fase.",
            "Medición bifásica (≤ 15,0 g·mm/plano) + taladrado radial Ø8–12 mm en arcos Ø160 mm + re-lavado; si persiste > 15,0 g·mm/plano o invade zona prohibida queda retenido junto al puesto.",
            "64,9 s · 15 s man. · 2 equilibradoras",
          ],
          [
            "14",
            "Control final, marcaje y protección",
            "Cunas no abrasivas con trazabilidad de lote.",
            "Comprobación manual de los 10 taladros de brida (30 s), aceite anticorrosivo y capuchones; limpieza ≤ 5 mg por pieza (≤ 1,5 mg en galerías).",
            "97,5 s · 96 s man. · 2 puestos",
          ],
        ],
      },
      figures: [
        {
          svgHtml: graficoCiclosCiguenal(),
          caption:
            "Distribución de ocupación equivalente por etapa (atención humana directa frente a ciclo automático y preparación amortizada) sobre el cigüeñal (gráfico vectorial generado con ECharts).",
        },
      ],
    },
    {
      id: "flujo-calidad-ciguenal",
      heading: "Flujo de fabricación, puertas de calidad y parque comercial",
      paragraphsHtml: [
        "La transición del primer borrador de línea (30 unidades) a la configuración comercial vigente amplía el torneado inicial de pistas de <strong>1 a 2 tornos paralelos</strong> (bajando su saturación del 97,1 % al 48,5 % y reduciendo el cuello ante averías), situando el parque de acero en <strong>31 unidades base más 1 máquina condicional de superacabado</strong> (si la rugosidad supera 0,25 µm manteniendo el diámetro en cota).",
      ],
      figures: [
        {
          svgHtml: diagramaFlujoCiguenal(),
          caption:
            "Secuencia completa de fabricación del cigüeñal desde la recepción de la forja hasta la liberación final.",
        },
      ],
    },
  ],
  archivos: [
    {
      title: "Inspección topológica completa de las 176 caras del cigüeñal",
      cat: "cad3d",
      ruta: "scripts/inspeccionar_ciguenal_fusion.py",
      desc: "Lee y verifica todas las caras del modelo original (apoyos, muñequillas, brida, nariz, hombros y acuerdos) sin alterar el sólido.",
    },
    {
      title: "Registro estructurado de la inspección exterior del cigüeñal",
      cat: "calculo",
      ruta: "scripts/registrar_inspeccion_ciguenal.py",
      desc: "Incorpora los datos de adyacencias y envolventes exteriores del cigüeñal al almacén canónico.",
    },
    {
      title: "Medición 3D de las cuatro redes originales de galerías de aceite",
      cat: "cad3d",
      ruta: "scripts/medir_galerias_ciguenal_fusion.py",
      desc: "Mide radios de curvatura (R12–15 mm), longitudes y sondas de pared de las galerías curvas originales.",
    },
    {
      title: "Registro de trayectorias originales de galerías",
      cat: "calculo",
      ruta: "scripts/registrar_galerias_ciguenal.py",
      desc: "Guarda las coordenadas de entrada/salida y longitudes medidas de las redes de lubricación originales.",
    },
    {
      title: "Evaluación 3D de la concesión de cuatro galerías rectas sin tapones",
      cat: "cad3d",
      ruta: "scripts/evaluar_concesion_galerias_ciguenal_fusion.py",
      desc: "Demuestra las colisiones de taladros ciegos/diagonales y valida 0,0 mm³ de choque en los cuatro taladros rectos pasantes.",
    },
    {
      title: "Registro oficial de la concesión geométrica de galerías",
      cat: "calculo",
      ruta: "scripts/registrar_concesion_galerias_ciguenal.py",
      desc: "Consolida ligamentos mínimos, balance de masa (+6,53 g) y coordenadas de las bocas reubicadas 180°.",
    },
    {
      title: "Evaluación 3D de reservas axiales de 0,5 mm en hombros",
      cat: "cad3d",
      ruta: "scripts/evaluar_reservas_hombros_fusion.py",
      desc: "Comprueba en 184 puntos la adición de anillos axiales de 0,5 mm en apoyos, muñequillas y brida interior y verifica contención del acabado.",
    },
    {
      title: "Registro de reservas axiales de preforma",
      cat: "calculo",
      ruta: "scripts/registrar_reservas_hombros.py",
      desc: "Publica en el almacén las verificaciones booleanas de la preforma nominal definitiva de 30,413 kg.",
    },
    {
      title: "Muestreo 3D de reserva normal en cono y hombro de nariz",
      cat: "cad3d",
      ruta: "scripts/medir_reserva_nariz_fusion.py",
      desc: "Muestra 56 puntos en el cono (1,414 mm normales) y detecta la zona interior sin reserva axial útil junto al cilindro de nariz.",
    },
    {
      title: "Registro de mediciones en nariz del cigüeñal",
      cat: "calculo",
      ruta: "scripts/registrar_reserva_nariz.py",
      desc: "Guarda las muestras de espesor normal en cono y hombro de nariz.",
    },
    {
      title: "Prueba de acceso del inserto en el rincón vivo de la nariz",
      cat: "cad3d",
      ruta: "scripts/evaluar_rincon_nariz_fusion.py",
      desc: "Simula en 3D la colisión del portaherramientas antes y después de retirar un anillo previo de 1 mm.",
    },
    {
      title: "Registro del acceso en rincón vivo de nariz",
      cat: "calculo",
      ruta: "scripts/registrar_rincon_nariz.py",
      desc: "Registra los volúmenes de interferencia antes y después del despeje previo.",
    },
    {
      title: "Comprobación 3D de apoyos extremos sobre preforma bruta",
      cat: "cad3d",
      ruta: "scripts/evaluar_apoyos_ciguenal_fusion.py",
      desc: "Verifica el contacto anular ideal de las garras iniciales sobre los apoyos brutos Ø69 mm.",
    },
    {
      title: "Registro de apoyos iniciales de preforma",
      cat: "calculo",
      ruta: "scripts/registrar_apoyos_ciguenal.py",
      desc: "Almacena áreas de contacto y ausencia de colisiones en el primer amarre.",
    },
    {
      title: "Prueba de pista central para apoyo de luneta",
      cat: "cad3d",
      ruta: "scripts/evaluar_apoyo_central_fusion.py",
      desc: "Evalúa la retirada cilíndrica intermedia en el apoyo central y el espacio de luneta sin invadir hombros.",
    },
    {
      title: "Registro de pista central de apoyo",
      cat: "calculo",
      ruta: "scripts/registrar_apoyo_central.py",
      desc: "Publica las comprobaciones geométricas del apoyo central.",
    },
    {
      title: "Secuencia completa de creación de las tres pistas Ø64,8 mm",
      cat: "cad3d",
      ruta: "scripts/evaluar_secuencia_pistas_fusion.py",
      desc: "Valida paso a paso los tres cambios de agarre para mecanizar las pistas extremas y central sin centros en extremos.",
    },
    {
      title: "Registro de la secuencia de pistas de referencia",
      cat: "calculo",
      ruta: "scripts/registrar_secuencia_pistas.py",
      desc: "Documenta la secuencia de transferencia entre pistas y conservación del sólido acabado.",
    },
    {
      title: "Comprobación geométrica de los diez taladros de brida",
      cat: "cad3d",
      ruta: "scripts/evaluar_taladros_brida_fusion.py",
      desc: "Evalúa el paso de los diez taladros pasantes Ø10 mm en el círculo Ø119 mm frente a preforma y acabado.",
    },
    {
      title: "Registro de accesos de taladros de brida",
      cat: "calculo",
      ruta: "scripts/registrar_taladros_brida.py",
      desc: "Guarda volúmenes cortados y posiciones angulares de los diez taladros.",
    },
    {
      title: "Prueba de holgura de broca y portabrocas en brida",
      cat: "cad3d",
      ruta: "scripts/evaluar_broca_brida_fusion.py",
      desc: "Comprueba que la broca Ø10 mm y su soporte Ø20 × 30 mm no colisionan en ninguna de las diez posiciones tras refrentar.",
    },
    {
      title: "Registro de holgura de portabrocas en brida",
      cat: "calculo",
      ruta: "scripts/registrar_broca_brida.py",
      desc: "Almacena la verificación de avance axial de 19,771 mm sin interferencias.",
    },
    {
      title: "Verificación 3D de corredores CBN, perfiles R1,5 y volteos",
      cat: "cad3d",
      ruta: "scripts/evaluar_zonas_dificiles_ciguenal_fusion.py",
      desc: "Verifica 0 mm³ de colisión de la muela Ø500 mm perfilada, corredores entre contrapesos y diámetros libres de giro Ø160 / Ø248 mm.",
    },
    {
      title: "Registro de comprobaciones de zonas difíciles",
      cat: "calculo",
      ruta: "scripts/registrar_zonas_dificiles_ciguenal.py",
      desc: "Guarda en SQLite los volúmenes y márgenes medidos en corredores y rincón de nariz.",
    },
    {
      title: "Presupuesto completo de reservas de forja del cigüeñal",
      cat: "calculo",
      ruta: "scripts/calcular_reservas_ciguenal.py",
      desc: "Desglosa variación de entrada, localización, distorsión post-inducción, saneado y acabado por zona (revelando el margen de 0,05 mm en hombros).",
    },
    {
      title: "Cálculos mecánicos sin FEM de par, fricción y flecha elástica",
      cat: "calculo",
      ruta: "scripts/calcular_mecanica_ciguenal.py",
      desc: "Demuestra la necesidad de arrastre positivo en muñequillas (177,59 N·m) y de luneta central (flecha baja de 10,24 a 1,30 µm).",
    },
    {
      title: "Tiempo de ciclo en los diez taladros de brida",
      cat: "calculo",
      ruta: "scripts/calcular_taladrado_brida_ciguenal.py",
      desc: "Calcula los 14,1 s de corte neto y 46,1 s incrementales con broca de metal duro Nachi Ø10 mm.",
    },
    {
      title: "Especificación térmica de temple por inducción y revenido",
      cat: "calculo",
      ruta: "scripts/registrar_induccion_ciguenal.py",
      desc: "Define dureza superficial ≥ 53 HRC, capa residual 0,7–1,5 mm a 450 HV, guarda 1,5–2,5 mm a acuerdos y revenido a 150–180 °C.",
    },
    {
      title: "Criterios de tolerancias para apoyos y muñequillas",
      cat: "calculo",
      ruta: "scripts/registrar_requisitos_ciguenal.py",
      desc: "Registra diámetros (±0,0125 mm), redondez 0,005 mm, conicidad 0,010 mm, excentricidad ±0,02 mm, fase ±0,05°, Ra ≤ 0,25 µm y bandas de guarda.",
    },
    {
      title: "Criterios geométricos para los diez taladros de brida",
      cat: "calculo",
      ruta: "scripts/registrar_requisitos_brida_ciguenal.py",
      desc: "Fija Ø10 ± 0,075 mm, posición diametral 0,20 mm, Ra ≤ 3,2 µm y sus cuotas de incertidumbre.",
    },
    {
      title: "Cobertura exhaustiva de 176 caras y requisitos extendidos",
      cat: "cad3d",
      ruta: "scripts/registrar_cobertura_requisitos_ciguenal.py",
      desc: "Asigna las 176 caras del cigüeñal a tratamientos, verifica reserva en los 17 acuerdos R1,5 y fija equilibrado (≤ 15 g·mm) y limpieza (≤ 5 mg).",
    },
    {
      title: "Cálculo integral de ruta, parque y carga manual del cigüeñal",
      cat: "calculo",
      ruta: "scripts/calcular_ruta_ciguenal.py",
      desc: "Calcula los tiempos de ciclo, ocupación equivalente (1.360,09 s/pieza), trabajo humano (434 s/pieza), unidades por estación y sensibilidad.",
    },
    {
      title: "Preforma inicial del cigüeñal sin anillos axiales",
      cat: "cad3d",
      ruta: "data/cad/estudio/preforma-ciguenal-estudio.step",
      desc: "Modelo de partida antes de incorporar los 18 anillos de reserva axial en hombros y cara interior de brida.",
    },
    {
      title: "Preforma nominal vigente de cigüeñal (30,413 kg)",
      cat: "cad3d",
      ruta: "data/cad/estudio/preforma-ciguenal-reservas-axiales.step",
      desc: "Forjado de estudio completo con reservas radiales, en nariz y 0,5 mm axiales en hombros.",
    },
  ],
  anterior: {
    href: "/03-tapa-culata-procesos-amarres-herramientas",
    label: "03 · Tapa de culata inyectada",
  },
  siguiente: {
    href: "/05-simulacion-capacidad-personal-manutencion",
    label: "05 · Simulación de planta y flujos",
  },
});
