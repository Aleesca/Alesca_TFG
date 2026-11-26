import { PaqueteDataSchema, type PaqueteData } from "../lib/schemas.ts";
import {
  diagramaCelula49vs50,
  graficoManutencionIU,
  graficoPerfilesPersonal,
} from "../lib/graficos-catalogo.ts";

export const PAQUETE_05: PaqueteData = PaqueteDataSchema.parse({
  slug: "/05-simulacion-capacidad-personal-manutencion",
  pageTitle: "Paquete 05 · Simulación de planta y flujos",
  kicker: "Paquete 05 · Simulación de eventos discretos",
  h1: "Simulación dinámica: variabilidad, personal, buffers, averías y flota de manutención",
  leadHtml:
    "Cómo los modelos deterministas y Montecarlo en Python justificaron el quincuagésimo centro de culata, el segundo torno de cigüeñal, las tres plazas de enfriamiento forzado y la ventaja logística de la nave lineal.",
  toc: [
    { id: "metodologia-sim", label: "Enfoque determinista y Montecarlo" },
    { id: "perfiles-personal", label: "Plantilla, perfiles y servicios" },
    { id: "celula-culata", label: "Célula de culata: 49 vs. 50 centros" },
    { id: "doble-torno", label: "Continuidad global y segundo torno" },
    {
      id: "manutencion-iu",
      label: "Manutención finita y enfriamiento (I vs. U)",
    },
    { id: "archivos-fase", label: "Scripts y datos de simulación" },
  ],
  kpis: [
    {
      label: "Ventana estocástica",
      value: "540 / familia",
      sub: "Vaciado determinista en 38.643,84 s; 13 réplicas",
    },
    {
      label: "Precisión (perfiles)",
      value: "IC95 ≤ 5 % (13 répl.)",
      sub: "Semiamplitud relativa ≤ 5 % en contraste de personal; campaña base (10 répl.) superó 5 %",
    },
    {
      label: "Puestos directos base",
      value: "94 puestos",
      sub: "Evolución comercial desde 96 (vs. 124 de presencia total)",
    },
    {
      label: "Célula de culatas",
      value: "50 centros",
      sub: "Margen 58,58 s/ent. (vs. 1,71 s con 49) + 6 pares locales",
    },
    {
      label: "Enfriamiento forzado",
      value: "60 min · 3 plazas",
      sub: "108 cigüeñales en playa; 0,00 h de bloqueo por destino",
    },
    {
      label: "Flota total en línea",
      value: "14 pares",
      sub: "8 pares en nave principal + 6 pares internos de culatas",
    },
  ],
  sections: [
    {
      id: "metodologia-sim",
      heading:
        "De las hojas estáticas a la simulación dinámica de eventos discretos",
      paragraphsHtml: [
        "Calcular el número de máquinas dividiendo horas anuales entre tiempo de ciclo solo entrega una cota mínima estática. Para comprobar si la planta cumple la cadencia bajo variabilidad aleatoria, formación de cestas, averías, colas de operarios y vehículos con capacidad limitada, se construyó en Python una cadena completa de simuladores con colas de eventos y semillas controladas.",
      ],
      table: {
        headers: [
          "Experimento ejecutado",
          "Escenario y horizonte",
          "Resultado clave verificado",
          "Decisión que fundamenta",
        ],
        rows: [
          [
            "Simulación determinista base",
            "540 entradas/familia cada 56,872 s, arranque en vacío y vaciado.",
            "Vaciado exacto en 38.643,84 s. Estancia media: 4.269,9 s (culata), 1.346,4 s (tapa), 9.144,0 s (cigüeñal). Material en curso medio: 59,7 / 18,8 / 127,8 piezas.",
            "Verifica conservación exacta de piezas, cestas de 4/36 y contadores de reglaje por grupo.",
          ],
          [
            "Campaña estocástica Montecarlo",
            "Variabilidad lognormal del 10 % y 30 % en tiempos de proceso + avería explícita de 44,7 min en culata.",
            "Con 10 réplicas base al 30 %, la estancia sube hasta 4.469 / 1.541 / 10.418 s (el cigüeñal obtuvo semiamplitud de 595,864 s, > 5 %). En el contraste posterior de perfiles (13 réplicas sí se acotó la semiamplitud del IC95 ≤ 5 %, con 4,68 % en cigüeñal; el ensayo de fallo con perfiles se corrió con 1 réplica).",
            "Mide la sensibilidad del material en curso y diferencia el criterio de precisión entre campañas.",
          ],
          [
            "Contraste de perfiles de personal",
            "13 réplicas emparejadas comparando ilimitado, presencia permanente (124), dedicados (96) y polivalencia (89).",
            "Con 96 dedicados al 30 % el vaciado se alarga +1.132,3 s y aparecen +45,7 s/pieza de espera en cigüeñal; con 89 polivalentes baja a +223,9 s y 0,71 s en culata.",
            "Demuestra contención en grupos con menos operarios que máquinas; la plantilla comercial parte de 94 puestos directos sin cerrar aún nómina.",
          ],
          [
            "Célula dedicada de culatas y cunas locales",
            "Sensibilidad +10 s en bloque intermedio, reparto local prolongado (36.000 entradas) y avería de 44,7 min.",
            "Con 49 centros en sensibilidad +10 s baja a 31.768/32.000 salidas (232 menos que el objetivo) y sufre 6–8 piezas de atraso en avería. Con 50 centros (9+21+20) logra 32.000/32.000 en sensibilidad intermedia, 31.999 en I / 32.001 en U en reparto local prolongado sin bloqueo, y atraso pico ≤ 4 piezas (saldo 2 piezas al cierre en I).",
            "Cierra la célula de culatas en 50 centros dedicados con 6 pares de manutención local.",
          ],
          [
            "Duplicación del torno de pistas",
            "Ensayo aislado sin recorridos, antecedente histórico con recorridos y contraste comercial con 2 tornos (parada de 44,7 min).",
            "En ensayo aislado sin traslados, 1 torno acumula 50 piezas de déficit y tarda 30,53 h (109.921 s) en absorción estricta, frente a 3 piezas con 2 tornos. Con recorridos y capacidad finita el histórico único marcaba 49 piezas y 101,62 h, mientras el conjunto comercial con 2 tornos baja a 8 piezas en I / 4 en U.",
            "Incorpora el segundo torno paralelo de preparación en la línea base comercial.",
          ],
          [
            "Manutención comercial finita (I frente a U)",
            "9.000 entradas (ventana 7.920), flota finita, reservas físicas de espera, retorno vacío e hipótesis de enfriamiento forzado de 60 min.",
            "3 plazas de cesta (108 piezas) dan 0,00 h de espera por destino frente a 3,5–5,6 h con 2 plazas. Con flota mínima (13 pares), la nave lineal I (96,48 % aluminio, 76,91 % acero) entrega 7.919/7.920 culatas con 0,54 h-máq. de bloqueo; la nave U (99,07 % acero) entrega 7.896/7.920 cigüeñales (−24 piezas) y 27,45 h-máq. de bloqueo.",
            "Cierra la dotación de 14 pares y decanta la decisión hacia la nave lineal en I (enfriamiento pendiente de validar con cesta ofertada).",
          ],
        ],
      },
    },
    {
      id: "perfiles-personal",
      heading: "Plantilla directa, variabilidad y ensayos de servicios",
      paragraphsHtml: [
        "Se descompusieron las 29 operaciones en fases ordenadas para liberar al operario durante el corte automático desatendido, manteniendo una separación estricta entre carga anual conocida, dotación simultánea por turno y nómina total pendiente (que requiere definir relevos y el desglose humano de los 1.500 s reservados en controles de culata).",
      ],
      figures: [
        {
          svgHtml: graficoPerfilesPersonal(),
          caption:
            "Impacto estadístico de limitar operarios dedicados frente a permitir polivalencia por familia (desplazamientos físicos pendientes; gráfico vectorial generado con ECharts).",
        },
      ],
      afterParagraphsHtml: [
        "En servicios auxiliares se comprobó mediante ensayos dedicados que dos averías simultáneas de 44,7 min exigen al menos dos técnicos de mantenimiento para evitar esperas, y que las descargas en bloque de las cestas de 36 cigüeñales desde el horno generan ráfagas puntuales en pasillo que explican picos muy superiores a la carga media teórica.",
      ],
    },
    {
      id: "celula-culata",
      heading:
        "Célula dedicada de culatas: por qué 50 centros y reparto local en cunas",
      paragraphsHtml: [
        "Como el traslado a lo largo de la nave de 14–15 kg por pieza superaba los límites ergonómicos de manipulación manual de cargas (> 10 m y > 6.000 kg/turno), se diseñó un circuito mixto: pequeños soportes ergonómicos de 2 piezas junto a cada máquina (≤ 1 m de desplazamiento del operario) abastecidos por vehículos multiparada en el pasillo mediante cunas de 4 culatas.",
      ],
      figures: [
        {
          svgHtml: diagramaCelula49vs50(),
          caption:
            "Justificación cuantitativa de añadir el quincuagésimo centro dedicado al bloque intermedio de culatas.",
        },
      ],
    },
    {
      id: "doble-torno",
      heading: "Continuidad global y justificación del segundo torno de preparación",
      paragraphsHtml: [
        "Una parada de 44,7 minutos reveló dónde golpeaba más fuerte la falta de holgura: en el ensayo aislado sin recorridos de nave, el torno único de preparación de pistas acumuló un déficit de <strong>50 piezas</strong> y necesitó <strong>30,53 horas (109.921 s)</strong> para la absorción estricta del atraso (y con recorridos y capacidad finita en el encaje preliminar previo, 49 piezas y <strong>101,62 horas</strong> de absorción estricta). Al duplicar ese puesto a <strong>dos tornos paralelos</strong>, el déficit cayó a 3 piezas en el ensayo aislado y a <strong>8 piezas en la nave lineal comercial (4 en la nave en U)</strong>, volviendo a cadencia en ambos escenarios tras desplazar el límite estático de acero al bloque de torneado-fresado principal.",
      ],
    },
    {
      id: "manutencion-iu",
      heading:
        "Manutención con flota finita, enfriamiento forzado y comparación lineal frente a U",
      paragraphsHtml: [
        "Un cálculo físico de orden de magnitud sobre los cigüeñales desde 180 °C tras el revenido hasta ≤ 40 °C previos al rectificado de precisión mostró que en aire en calma tardarían ~108–162 min (4–5 cestas ocupadas), mientras que una playa interior con ventilación forzada permite adoptar como <strong>hipótesis de estudio</strong> un enfriamiento de <strong>60 minutos (3.600 s)</strong> ocupando un máximo de <strong>3 cestas (108 piezas)</strong>, pendiente de verificación térmica con la cesta comercial ofertada. La simulación demostró que reducir esa playa a 2 plazas provocaba de 3,5 a 5,6 h de bloqueo en el flujo.",
      ],
      figures: [
        {
          svgHtml: graficoManutencionIU(),
          caption:
            "Desempeño comparado de las flotas internas en configuración base y flota mínima en nave lineal en I frente a U (gráfico vectorial generado con ECharts).",
        },
      ],
    },
  ],
  archivos: [
    {
      title: "Recuento nominal de puestos y cargas por estación",
      cat: "calculo",
      ruta: "scripts/calcular_recuento_puestos.py",
      desc: "Calcula cargas equivalentes, márgenes estáticos y cotas nominales/condicionadas para todas las operaciones.",
    },
    {
      title: "Vista unificada de entradas y tiempos de fabricación",
      cat: "calculo",
      ruta: "scripts/vista_entradas_fabricacion.py",
      desc: "Muestra de forma homogénea ciclos físicos, cargas equivalentes, preparaciones y esperas de lote de las tres familias.",
    },
    {
      title: "Vista comparativa de balance y utilización de puestos",
      cat: "calculo",
      ruta: "scripts/vista_balance_fabricacion.py",
      desc: "Contrasta la utilización estática y los márgenes de cada estación frente al parque condicionado.",
    },
    {
      title: "Motor de simulación determinista de las tres rutas",
      cat: "simulacion",
      ruta: "scripts/simulacion_determinista/simulacion_determinista.py",
      desc: "Simula evento a evento la entrada, proceso, preparación por lote, cestas y vaciado de culata, tapa y cigüeñal.",
    },
    {
      title: "Paquete e inicialización del simulador estocástico",
      cat: "simulacion",
      ruta: "scripts/simulacion_estocastica/__init__.py",
      desc: "Expone la arquitectura modular de simulación discreta estocástica construida sobre el motor determinista.",
    },
    {
      title: "Punto de entrada por línea de comandos de simulación",
      cat: "simulacion",
      ruta: "scripts/simulacion_estocastica/__main__.py",
      desc: "Ejecuta el prototipo controlado de verificación de contención y colas.",
    },
    {
      title: "Motor de eventos discretos con fallos y personal",
      cat: "simulacion",
      ruta: "scripts/simulacion_estocastica/motor.py",
      desc: "Gestiona colas con prioridad, interrupción y reanudación tras avería, variabilidad aleatoria y contención de operarios.",
    },
    {
      title: "Generador reproducible de muestras aleatorias",
      cat: "simulacion",
      ruta: "scripts/simulacion_estocastica/muestreo.py",
      desc: "Implementa muestreo lognormal y control estricto de semillas con NumPy.",
    },
    {
      title: "Definición de escenarios estocásticos de referencia",
      cat: "simulacion",
      ruta: "scripts/simulacion_estocastica/escenarios.py",
      desc: "Configura el escenario base determinista, variabilidad al 10 % y 30 % y fallo puntual en centro de culata.",
    },
    {
      title: "Ejecutor de réplicas con semilla común",
      cat: "simulacion",
      ruta: "scripts/simulacion_estocastica/experimentos.py",
      desc: "Coordina réplicas Montecarlo emparejadas y la línea sintética de verificación de contención.",
    },
    {
      title: "Agregador estadístico de réplicas y recuperación",
      cat: "simulacion",
      ruta: "scripts/simulacion_estocastica/resultados.py",
      desc: "Calcula medias, desviaciones, intervalos de confianza al 95 % y métricas de absorción de atraso y retorno de ritmo.",
    },
    {
      title: "Campaña Montecarlo de referencia y perfiles",
      cat: "simulacion",
      ruta: "scripts/simulacion_estocastica/campana.py",
      desc: "Lanza la campaña de referencia y el contraste secuencial hasta cerrar el criterio del 5 % de semiamplitud.",
    },
    {
      title: "Motor de atención humana y ensayos de servicios",
      cat: "simulacion",
      ruta: "scripts/simulacion_estocastica/personal.py",
      desc: "Verifica contención en el prototipo sintético y ejecuta los ensayos de mantenimiento simultáneo y ráfagas de transporte.",
    },
    {
      title: "Simulador determinista de personal por fases ordenadas",
      cat: "simulacion",
      ruta: "scripts/simulacion_estocastica/personal_planta.py",
      desc: "Asigna grupos dedicados o polivalentes por fase de atención sobre las rutas reales y las cestas físicas.",
    },
    {
      title: "Cálculo de cotas parciales de carga humana y contrato",
      cat: "calculo",
      ruta: "scripts/dimensionar_plantilla.py",
      desc: "Calcula cargas anuales de trabajo humano conocido, equivalencias teóricas de nómina y deja explícitos los bloques pendientes.",
    },
    {
      title: "Generador de cobertura conservadora permanente",
      cat: "calculo",
      ruta: "scripts/dimensionar_cobertura.py",
      desc: "Construye una dotación ejecutable de reserva continua por puesto como cota superior de referencia.",
    },
    {
      title: "Catálogo estructurado de fases de atención manual",
      cat: "calculo",
      ruta: "scripts/catalogar_fases_atencion.py",
      desc: "Descompone las 29 operaciones y 24 grupos de preparación separando máquina parada, atención solapable y automático desatendido.",
    },
    {
      title: "Contraste determinista de perfiles de atención",
      cat: "simulacion",
      ruta: "scripts/contrastar_fases_atencion.py",
      desc: "Compara cobertura permanente (124), grupos dedicados (96), reducción de un operario (95) y polivalencia por familia (89).",
    },
    {
      title: "Contraste estocástico completo de perfiles de plantilla",
      cat: "simulacion",
      ruta: "scripts/contrastar_personal_estocastico.py",
      desc: "Ejecuta 13 réplicas comunes por perfil y publica las diferencias estadísticas de estancia y espera humana.",
    },
    {
      title: "Simulación entre esperas del flujo de culatas",
      cat: "simulacion",
      ruta: "scripts/contrastar_flujo_culata.py",
      desc: "Evalúa cunas finitas entre los tres bloques de culata comparando 49 frente a 50 centros hasta 36.000 entradas.",
    },
    {
      title: "Simulador detallado de reparto local en cunas de culata",
      cat: "simulacion",
      ruta: "scripts/simular_reparto_local_culata.py",
      desc: "Modela rutas multiparada en el pasillo, soportes locales de 2 piezas en cada máquina, rescates de vacías y utilización real en ambas naves.",
    },
    {
      title: "Contraste de parada puntual en el bloque intermedio de culatas",
      cat: "simulacion",
      ruta: "scripts/contrastar_parada_cul_a.py",
      desc: "Compara el atraso y tiempo de recuperación de 49 frente a 50 centros tras una parada de 44,7 min.",
    },
    {
      title: "Contraste de continuidad global de las tres rutas",
      cat: "simulacion",
      ruta: "scripts/contrastar_continuidad_fabricacion.py",
      desc: "Introduce distancias de viaje de la nave lineal y compara averías críticas en culata, tapa y cigüeñal.",
    },
    {
      title: "Sensibilidad de uno frente a dos tornos de pistas",
      cat: "simulacion",
      ruta: "scripts/contrastar_tornos_op20.py",
      desc: "Demuestra cómo un segundo torno reduce el déficit máximo por avería de 50 a 3 piezas y evita 109.921 s de arrastre.",
    },
    {
      title: "Motor de simulación de manutención por cargas completas",
      cat: "simulacion",
      ruta: "scripts/motor_manutencion.py",
      desc: "Simula transporte interno por bandejas (4), bastidores (12) y cestas (36) con reservas finitas de destino y retorno vacío.",
    },
    {
      title: "Contraste de flota y reservas físicas en nave lineal inicial",
      cat: "simulacion",
      ruta: "scripts/contrastar_manutencion_fabricacion.py",
      desc: "Dimensiona plazas de espera y sensibilidad térmica de enfriamiento y descubre la saturación de tres vehículos de acero.",
    },
    {
      title: "Contraste simétrico comercial de manutención (lineal I frente a U)",
      cat: "simulacion",
      ruta: "scripts/contrastar_manutencion_comercial_iu.py",
      desc: "Compara en igualdad de condiciones las dos naves comerciales compactadas con 60 min de enfriamiento forzado y cinco averías equivalentes.",
    },
    {
      title: "Criterio de modelado y resultados de simulación",
      cat: "doc",
      ruta: "docs/criterio-modelado-evaluacion.md",
      desc: "Documenta todas las hipótesis, límites y métricas de las campañas determinista, estocástica y de manutención.",
    },
    {
      title: "Informe de dimensionado de plantilla de simulación",
      cat: "doc",
      ruta: "docs/dimensionado-plantilla.md",
      desc: "Distingue carga conocida, cobertura simultánea, nómina pendiente y análisis de colas humanas.",
    },
  ],
  anterior: {
    href: "/04-ciguenal-procesos-amarres-herramientas",
    label: "04 · Cigüeñal forjado",
  },
  siguiente: {
    href: "/06-equipos-comerciales-y-distribucion-planta",
    label: "06 · Equipos comerciales y planos",
  },
});
