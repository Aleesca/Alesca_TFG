import { formatEs, renderEChartSvg } from "./graficos.ts";

export function diagramaTimelineInicio(): string {
  return `
  <svg viewBox="0 0 980 215" role="img" aria-label="Evolución del proyecto desde la pausa del emplazamiento hasta el cierre interior de la planta" style="width:100%;height:auto;display:block;">
    <rect x="0" y="0" width="980" height="215" fill="#ffffff"/>
    <line x1="60" y1="78" x2="920" y2="78" stroke="#cbd5e1" stroke-width="4" stroke-linecap="round"/>
    <g font-family="system-ui,sans-serif" text-anchor="middle">
      <circle cx="80" cy="78" r="13" fill="#0f4c81"/>
      <text x="80" y="83" fill="#fff" font-size="11" font-weight="700">1</text>
      <text x="80" y="42" fill="#0f172a" font-size="11.5" font-weight="700">Pausa de parcela</text>
      <text x="80" y="112" fill="#475569" font-size="10.5">12.000 m² iniciales</text>
      <text x="80" y="126" fill="#475569" font-size="10.5">insuficientes</text>

      <circle cx="220" cy="78" r="13" fill="#0f4c81"/>
      <text x="220" y="83" fill="#fff" font-size="11" font-weight="700">2</text>
      <text x="220" y="42" fill="#0f172a" font-size="11.5" font-weight="700">Programa y piezas</text>
      <text x="220" y="112" fill="#475569" font-size="10.5">3 familias y modelo</text>
      <text x="220" y="126" fill="#475569" font-size="10.5">estadístico 99,06 %</text>

      <circle cx="360" cy="78" r="13" fill="#0d7a67"/>
      <text x="360" y="83" fill="#fff" font-size="11" font-weight="700">3</text>
      <text x="360" y="42" fill="#0f172a" font-size="11.5" font-weight="700">Ingeniería de proceso</text>
      <text x="360" y="112" fill="#475569" font-size="10.5">Preformas, amarres,</text>
      <text x="360" y="126" fill="#475569" font-size="10.5">plaquitas y rutas</text>

      <circle cx="500" cy="78" r="13" fill="#1e5f8a"/>
      <text x="500" y="83" fill="#fff" font-size="11" font-weight="700">4</text>
      <text x="500" y="42" fill="#0f172a" font-size="11.5" font-weight="700">Simulación dinámica</text>
      <text x="500" y="112" fill="#475569" font-size="10.5">Montecarlo, personal,</text>
      <text x="500" y="126" fill="#475569" font-size="10.5">averías y reservas</text>

      <circle cx="640" cy="78" r="13" fill="#9a5816"/>
      <text x="640" y="83" fill="#fff" font-size="11" font-weight="700">5</text>
      <text x="640" y="42" fill="#0f172a" font-size="11.5" font-weight="700">Equipos y 5 niveles</text>
      <text x="640" y="112" fill="#475569" font-size="10.5">Catálogos reales y</text>
      <text x="640" y="126" fill="#475569" font-size="10.5">−4.863 m² en almacén</text>

      <circle cx="780" cy="78" r="13" fill="#156e3f"/>
      <text x="780" y="83" fill="#fff" font-size="11" font-weight="700">6</text>
      <text x="780" y="42" fill="#0f172a" font-size="11.5" font-weight="700">Cierre interior lineal</text>
      <text x="780" y="112" fill="#475569" font-size="10.5">Nave lineal en I elegida</text>
      <text x="780" y="126" fill="#475569" font-size="10.5">frente a planta en U</text>

      <circle cx="910" cy="78" r="13" fill="#92400e"/>
      <text x="910" y="83" fill="#fff" font-size="11" font-weight="700">7</text>
      <text x="910" y="42" fill="#0f172a" font-size="11.5" font-weight="700">Cribado de parcela</text>
      <text x="910" y="112" fill="#475569" font-size="10.5">Caja 49.408,32 m²</text>
      <text x="910" y="126" fill="#475569" font-size="10.5">y cierre operativo</text>
    </g>
    <rect x="40" y="156" width="900" height="40" rx="8" fill="#f1f5f9" stroke="#cbd5e1"/>
    <text x="490" y="181" text-anchor="middle" font-family="system-ui,sans-serif" font-size="12" fill="#1e293b">
      Principio conductor: diseñar la planta de dentro hacia fuera antes de comprometer una parcela industrial definitiva.
    </text>
  </svg>`;
}

export function graficoVirutaAnual(): string {
  return renderEChartSvg({
    width: 880,
    height: 290,
    ariaLabel:
      "Generación anual nominal de material removido por familia sobre 303.461 entradas anuales",
    option: {
      title: {
        text: "Material arrancado anual por familia desde sólidos vigentes (303.461 entradas/año cada una)",
        subtext:
          "Total nominal vigente: 1.261,28 t/año (hipótesis logística conservadora con preforma previa de culata: 441,02 t → 1.328,95 t/año)",
        left: 18,
        top: 10,
        textStyle: { fontSize: 13.5, fontWeight: "bold", color: "#0f172a" },
        subtextStyle: { fontSize: 11.5, color: "#475569" },
      },
      grid: { left: 265, right: 175, top: 74, bottom: 32 },
      xAxis: {
        type: "value",
        name: "t / año",
        max: 950,
        splitLine: { lineStyle: { color: "#e2e8f0" } },
        axisLabel: {
          color: "#475569",
          fontSize: 11,
          formatter: (v: number) => formatEs(v, 0),
        },
      },
      yAxis: {
        type: "category",
        inverse: true,
        data: [
          "Culata · AlSi7MgCu0.5 T5\n(15,4235 → 14,1932 kg)",
          "Tapa · EN AC-46000-D-F\n(5,7822 → 5,5807 kg)",
          "Cigüeñal · 42CrMo4 +QT\n(30,413 → 27,689 kg)",
        ],
        axisLabel: {
          color: "#0f172a",
          fontSize: 11.5,
          fontWeight: 600,
          lineHeight: 16,
        },
        axisTick: { show: false },
      },
      series: [
        {
          type: "bar",
          barWidth: 26,
          data: [
            {
              value: 373.35,
              itemStyle: { color: "#0d7a67", borderRadius: [0, 5, 5, 0] },
              label: { formatter: "373,35 t/año nominales" },
            },
            {
              value: 61.15,
              itemStyle: { color: "#1e5f8a", borderRadius: [0, 5, 5, 0] },
              label: { formatter: "61,15 t/año nominales" },
            },
            {
              value: 826.78,
              itemStyle: { color: "#9a5816", borderRadius: [0, 5, 5, 0] },
              label: { formatter: "826,78 t/año bruto" },
            },
          ],
          label: {
            show: true,
            position: "right",
            fontSize: 11.5,
            fontWeight: "bold",
            color: "#0f172a",
          },
        },
      ],
    },
  });
}

export function graficoTiemposCulata(): string {
  return renderEChartSvg({
    width: 900,
    height: 315,
    ariaLabel:
      "Desglose de tiempos de corte o proceso activo frente a otros tiempos de ocupación en la culata",
    option: {
      title: {
        text: "Desglose de ciclo por operación en la culata (corte/proceso frente a otros tiempos de ocupación)",
        left: 16,
        top: 10,
        textStyle: { fontSize: 13.5, fontWeight: "bold", color: "#0f172a" },
      },
      legend: {
        top: 36,
        right: 18,
        data: ["Corte o proceso activo (s)", "Otros tiempos de ocupación (s)"],
        textStyle: { color: "#334155", fontSize: 11.5 },
      },
      grid: { left: 260, right: 85, top: 72, bottom: 32 },
      xAxis: {
        type: "value",
        name: "s / pieza",
        max: 680,
        splitLine: { lineStyle: { color: "#e2e8f0" } },
        axisLabel: {
          color: "#475569",
          fontSize: 11,
          formatter: (v: number) => formatEs(v, 0),
        },
      },
      yAxis: {
        type: "category",
        inverse: true,
        data: [
          "1. Planeado inferior (9 centros)",
          "2a. Cierres superiores (parte de 21 c.)",
          "2b. Huellas laterales (índice ±90°)",
          "2c. Catorce caras distribución",
          "3a. Ocho alojamientos de guía Ø6",
          "3b. Ocho cajas de asiento Ø31/Ø35",
          "4–5. Desbarbado + lavado a 15°",
        ],
        axisLabel: { color: "#0f172a", fontSize: 11.5, fontWeight: 600 },
        axisTick: { show: false },
      },
      series: [
        {
          name: "Corte o proceso activo (s)",
          type: "bar",
          stack: "total",
          barWidth: 18,
          itemStyle: { color: "#0d7a67" },
          data: [178.7, 32.7, 74.2, 395.8, 114.1, 117.4, 260.0],
        },
        {
          name: "Otros tiempos de ocupación (s)",
          type: "bar",
          stack: "total",
          barWidth: 18,
          itemStyle: { color: "#99f6e4", borderRadius: [0, 4, 4, 0] },
          data: [232.0, 244.0, 152.0, 192.0, 446.0, 356.0, 220.0],
          label: {
            show: true,
            position: "right",
            color: "#0f172a",
            fontWeight: "bold",
            fontSize: 11,
            formatter: (p: { dataIndex: number }) => {
              const totales = ["410,7 s", "276,7 s", "226,2 s", "587,8 s", "560,1 s", "473,4 s", "480,0 s"];
              return totales[p.dataIndex] ?? "";
            },
          },
        },
      ],
    },
  });
}

export function diagramaFlujoCulata(): string {
  return `
  <svg viewBox="0 0 980 285" role="img" aria-label="Flujo de operaciones y puertas de retención de la culata de aluminio" style="width:100%;height:auto;display:block;">
    <rect x="0" y="0" width="980" height="285" fill="#ffffff"/>
    <defs>
      <marker id="arr-cul" markerWidth="8" markerHeight="8" refX="7" refY="4" orient="auto">
        <path d="M0,0 L8,4 L0,8 Z" fill="#0d7a67"/>
      </marker>
      <marker id="arr-red" markerWidth="8" markerHeight="8" refX="7" refY="4" orient="auto">
        <path d="M0,0 L8,4 L0,8 Z" fill="#b91c1c"/>
      </marker>
      <marker id="arr-amb" markerWidth="8" markerHeight="8" refX="7" refY="4" orient="auto">
        <path d="M0,0 L8,4 L0,8 Z" fill="#b45309"/>
      </marker>
    </defs>
    <g font-family="system-ui,sans-serif" font-size="10.5" text-anchor="middle">
      <rect x="16" y="32" width="114" height="58" rx="8" fill="#e6f6f2" stroke="#0d7a67" stroke-width="1.5"/>
      <text x="73" y="53" font-weight="700" fill="#0f172a">Recepción</text>
      <text x="73" y="69" fill="#334155">Certificado 3.1 y dureza</text>
      <text x="73" y="82" fill="#475569">210 s eq.</text>

      <rect x="150" y="32" width="130" height="58" rx="8" fill="#e6f6f2" stroke="#0d7a67" stroke-width="1.5"/>
      <text x="215" y="53" font-weight="700" fill="#0f172a">Amarre 1 (en bruto)</text>
      <text x="215" y="69" fill="#334155">Plano unión inferior</text>
      <text x="215" y="82" fill="#475569">410,7 s · 9 centros</text>

      <rect x="300" y="32" width="146" height="58" rx="8" fill="#e6f6f2" stroke="#0d7a67" stroke-width="1.5"/>
      <text x="373" y="53" font-weight="700" fill="#0f172a">Amarre 2 (4.º eje)</text>
      <text x="373" y="69" fill="#334155">Cierres, juntas y levas</text>
      <text x="373" y="82" fill="#475569">1.090,7 s · 21 centros</text>

      <rect x="466" y="32" width="144" height="58" rx="8" fill="#e6f6f2" stroke="#0d7a67" stroke-width="1.5"/>
      <text x="538" y="53" font-weight="700" fill="#0f172a">Amarre 3 (invertido)</text>
      <text x="538" y="69" fill="#334155">8 guías y 8 cajas ±8°</text>
      <text x="538" y="82" fill="#475569">1.033,4 s · 20 centros</text>

      <rect x="630" y="32" width="96" height="58" rx="8" fill="#f1f5f9" stroke="#475569" stroke-width="1.5"/>
      <text x="678" y="53" font-weight="700" fill="#0f172a">Desbarbado</text>
      <text x="678" y="69" fill="#334155">Banco manual</text>
      <text x="678" y="82" fill="#475569">280 s · 6 bancos</text>

      <rect x="746" y="32" width="98" height="58" rx="8" fill="#e8f2f9" stroke="#1e5f8a" stroke-width="1.5"/>
      <text x="795" y="53" font-weight="700" fill="#0f172a">Lavado</text>
      <text x="795" y="69" fill="#334155">Acuoso a 15°</text>
      <text x="795" y="82" fill="#475569">200 s (+30 prep.)</text>

      <rect x="864" y="32" width="102" height="58" rx="8" fill="#e7f6ed" stroke="#156e3f" stroke-width="1.5"/>
      <text x="915" y="53" font-weight="700" fill="#0f172a">Control final</text>
      <text x="915" y="69" fill="#334155">Liberación cliente</text>
      <text x="915" y="82" fill="#475569">630 s · 12 puestos</text>

      <line x1="130" y1="61" x2="148" y2="61" stroke="#0d7a67" stroke-width="2" marker-end="url(#arr-cul)"/>
      <line x1="280" y1="61" x2="298" y2="61" stroke="#0d7a67" stroke-width="2" marker-end="url(#arr-cul)"/>
      <line x1="446" y1="61" x2="464" y2="61" stroke="#0d7a67" stroke-width="2" marker-end="url(#arr-cul)"/>
      <line x1="610" y1="61" x2="628" y2="61" stroke="#0d7a67" stroke-width="2" marker-end="url(#arr-cul)"/>
      <line x1="726" y1="61" x2="744" y2="61" stroke="#0d7a67" stroke-width="2" marker-end="url(#arr-cul)"/>
      <line x1="844" y1="61" x2="862" y2="61" stroke="#0d7a67" stroke-width="2" marker-end="url(#arr-cul)"/>

      <!-- Retenciones y segregación -->
      <rect x="16" y="138" width="114" height="46" rx="6" fill="#fee2e2" stroke="#b91c1c"/>
      <text x="73" y="157" font-weight="700" fill="#991b1b">Retención entrada</text>
      <text x="73" y="172" fill="#7f1d1d">Lote sin liberar</text>
      <line x1="73" y1="90" x2="73" y2="135" stroke="#b91c1c" stroke-width="1.5" stroke-dasharray="4 3" marker-end="url(#arr-red)"/>

      <rect x="295" y="138" width="180" height="46" rx="6" fill="#fef3c7" stroke="#b45309"/>
      <text x="385" y="157" font-weight="700" fill="#92400e">Retención en mecanizado</text>
      <text x="385" y="172" fill="#78350f">Desviación previa al lavado</text>
      <line x1="385" y1="90" x2="385" y2="135" stroke="#b45309" stroke-width="1.5" stroke-dasharray="4 3" marker-end="url(#arr-amb)"/>

      <rect x="598" y="138" width="128" height="46" rx="6" fill="#fef3c7" stroke="#b45309"/>
      <text x="662" y="157" font-weight="700" fill="#92400e">Retención desbarbado</text>
      <text x="662" y="172" fill="#78350f">Rebaba o cota pendiente</text>
      <line x1="678" y1="90" x2="678" y2="135" stroke="#b45309" stroke-width="1.5" stroke-dasharray="4 3" marker-end="url(#arr-amb)"/>

      <rect x="738" y="138" width="114" height="46" rx="6" fill="#fef3c7" stroke="#b45309"/>
      <text x="795" y="157" font-weight="700" fill="#92400e">Retención lavado</text>
      <text x="795" y="172" fill="#78350f">Lavado/secado no OK</text>
      <line x1="795" y1="90" x2="795" y2="135" stroke="#b45309" stroke-width="1.5" stroke-dasharray="4 3" marker-end="url(#arr-amb)"/>

      <rect x="862" y="138" width="106" height="46" rx="6" fill="#fef3c7" stroke="#b45309"/>
      <text x="915" y="157" font-weight="700" fill="#92400e">Retención control</text>
      <text x="915" y="172" fill="#78350f">Resultado pendiente</text>
      <line x1="895" y1="90" x2="895" y2="135" stroke="#b45309" stroke-width="1.5" stroke-dasharray="4 3" marker-end="url(#arr-amb)"/>
      <!-- Aceptación documentada vuelve a control -->
      <path d="M968,161 L975,161 L975,61 L969,61" fill="none" stroke="#0d7a67" stroke-width="1.4" marker-end="url(#arr-cul)"/>

      <rect x="832" y="200" width="136" height="42" rx="6" fill="#fee2e2" stroke="#b91c1c"/>
      <text x="900" y="218" font-weight="700" fill="#991b1b">Segregación / rechazo</text>
      <text x="900" y="232" fill="#7f1d1d">Confirmado, sin reparación</text>
      <line x1="935" y1="90" x2="935" y2="197" stroke="#b91c1c" stroke-width="1.5" stroke-dasharray="4 3" marker-end="url(#arr-red)"/>

      <text x="490" y="266" fill="#475569" font-size="11">Traspasos entre bloques de amarre en cunas de 4 piezas. No se adopta ruta de reparación y la simulación no imputa frecuencias a estas retenciones.</text>
    </g>
  </svg>`;
}

export function graficoEscenariosTapa(): string {
  return renderEChartSvg({
    width: 900,
    height: 285,
    ariaLabel:
      "Comparativa de los cuatro escenarios del centro de mecanizado de la tapa de culata",
    option: {
      title: {
        text: "Comparativa de ciclo y parque en el centro de mecanizado de tapa de culata",
        left: 16,
        top: 10,
        textStyle: { fontSize: 13.5, fontWeight: "bold", color: "#0f172a" },
      },
      legend: {
        top: 36,
        right: 18,
        data: ["Atención manual (s)", "Ciclo máquina / cambio automático (s)"],
        textStyle: { color: "#334155", fontSize: 11.5 },
      },
      grid: { left: 265, right: 165, top: 74, bottom: 32 },
      xAxis: {
        type: "value",
        name: "s / tapa",
        max: 500,
        splitLine: { lineStyle: { color: "#e2e8f0" } },
        axisLabel: {
          color: "#475569",
          fontSize: 11,
          formatter: (v: number) => formatEs(v, 0),
        },
      },
      yAxis: {
        type: "category",
        inverse: true,
        data: [
          "Base preliminar manual\n(8 centros · 512 m²)",
          "Línea comercial ATC 4 útiles\n(6 centros · 384 m² · ADOPTADO)",
          "Doble actuador solapado\n(5 centros · 320 m² · reserva)",
          "Automatizado + sonda trasera\n(5 centros · 320 m² · reserva)",
        ],
        axisLabel: {
          color: "#0f172a",
          fontSize: 11.5,
          fontWeight: 600,
          lineHeight: 16,
        },
        axisTick: { show: false },
      },
      series: [
        {
          name: "Atención manual (s)",
          type: "bar",
          stack: "ciclo",
          barWidth: 22,
          data: [
            { value: 324.0, itemStyle: { color: "#1e5f8a" } },
            { value: 144.0, itemStyle: { color: "#156e3f" } },
            { value: 84.0, itemStyle: { color: "#1e5f8a" } },
            { value: 60.0, itemStyle: { color: "#1e5f8a" } },
          ],
        },
        {
          name: "Ciclo máquina / cambio automático (s)",
          type: "bar",
          stack: "ciclo",
          barWidth: 22,
          data: [
            { value: 118.1, itemStyle: { color: "#93c5fd", borderRadius: [0, 4, 4, 0] } },
            { value: 166.1, itemStyle: { color: "#86efac", borderRadius: [0, 4, 4, 0] } },
            { value: 176.1, itemStyle: { color: "#93c5fd", borderRadius: [0, 4, 4, 0] } },
            { value: 188.1, itemStyle: { color: "#93c5fd", borderRadius: [0, 4, 4, 0] } },
          ],
          label: {
            show: true,
            position: "right",
            color: "#0f172a",
            fontWeight: "bold",
            fontSize: 11.5,
            formatter: (p: { dataIndex: number }) => {
              const tags = [
                "442,1 s (324 s man.)",
                "310,1 s · ADOPTADO",
                "260,1 s (84 s man.)",
                "248,1 s (60 s man.)",
              ];
              return tags[p.dataIndex] ?? "";
            },
          },
        },
      ],
    },
  });
}

export function graficoFlechaTapa(): string {
  return renderEChartSvg({
    width: 880,
    height: 245,
    ariaLabel:
      "Reducción de flecha elástica en el amarre de tapa para ambas posiciones de apriete frente a la tolerancia de planitud",
    option: {
      title: {
        text: "Flexión elástica de la carcasa bajo apriete central (7.500 N) frente a tolerancia",
        left: 16,
        top: 10,
        textStyle: { fontSize: 13.5, fontWeight: "bold", color: "#0f172a" },
      },
      grid: { left: 310, right: 155, top: 48, bottom: 28 },
      xAxis: {
        type: "value",
        name: "µm",
        max: 300,
        splitLine: { lineStyle: { color: "#e2e8f0" } },
        axisLabel: {
          color: "#475569",
          fontSize: 11,
          formatter: (v: number) => formatEs(v, 0),
        },
      },
      yAxis: {
        type: "category",
        inverse: true,
        data: [
          "Diseño inicial sin apoyo trasero",
          "Tolerancia admisible de planitud de junta",
          "Rediseño estabilizado · posición apriete 2",
          "Rediseño estabilizado · posición apriete 1",
        ],
        axisLabel: { color: "#0f172a", fontSize: 11.5, fontWeight: 600 },
        axisTick: { show: false },
      },
      series: [
        {
          type: "bar",
          barWidth: 20,
          data: [
            {
              value: 269.2,
              itemStyle: { color: "#dc2626", borderRadius: [0, 4, 4, 0] },
              label: { formatter: "269,2 µm (casi 5× límite)" },
            },
            {
              value: 50.0,
              itemStyle: { color: "#d97706", borderRadius: [0, 4, 4, 0] },
              label: { formatter: "50,0 µm límite" },
            },
            {
              value: 14.69,
              itemStyle: { color: "#0d7a67", borderRadius: [0, 4, 4, 0] },
              label: { formatter: "14,69 µm (< 20 µm)" },
            },
            {
              value: 6.22,
              itemStyle: { color: "#156e3f", borderRadius: [0, 4, 4, 0] },
              label: { formatter: "6,22 µm (−97,7 %)" },
            },
          ],
          label: {
            show: true,
            position: "right",
            fontWeight: "bold",
            fontSize: 11.5,
            color: "#0f172a",
          },
        },
      ],
    },
  });
}

export function diagramaFlujoTapa(): string {
  return `
  <svg viewBox="0 0 960 285" role="img" aria-label="Flujo de fabricación, retornos y puertas de control de la tapa de culata" style="width:100%;height:auto;display:block;">
    <rect x="0" y="0" width="960" height="285" fill="#ffffff"/>
    <defs>
      <marker id="arr-tap" markerWidth="8" markerHeight="8" refX="7" refY="4" orient="auto">
        <path d="M0,0 L8,4 L0,8 Z" fill="#1e5f8a"/>
      </marker>
      <marker id="arr-tap-r" markerWidth="8" markerHeight="8" refX="7" refY="4" orient="auto">
        <path d="M0,0 L8,4 L0,8 Z" fill="#b91c1c"/>
      </marker>
      <marker id="arr-tap-amb" markerWidth="8" markerHeight="8" refX="7" refY="4" orient="auto">
        <path d="M0,0 L8,4 L0,8 Z" fill="#b45309"/>
      </marker>
    </defs>
    <g font-family="system-ui,sans-serif" font-size="10.5" text-anchor="middle">
      <rect x="18" y="34" width="144" height="58" rx="8" fill="#e8f2f9" stroke="#1e5f8a" stroke-width="1.5"/>
      <text x="90" y="55" font-weight="700" fill="#0f172a">Recepción común</text>
      <text x="90" y="71" fill="#334155">Reserva ≥ 1,10 mm</text>
      <text x="90" y="84" fill="#475569">90,6 s · 2 p. eq.</text>

      <rect x="192" y="34" width="176" height="58" rx="8" fill="#e8f2f9" stroke="#1e5f8a" stroke-width="1.5"/>
      <text x="280" y="55" font-weight="700" fill="#0f172a">Centro universal a +8°</text>
      <text x="280" y="71" fill="#334155">7 taladros + junta plana</text>
      <text x="280" y="84" fill="#156e3f" font-weight="700">311,3 s · 6 centros cambio aut.</text>

      <rect x="398" y="34" width="152" height="58" rx="8" fill="#f1f5f9" stroke="#475569" stroke-width="1.5"/>
      <text x="474" y="55" font-weight="700" fill="#0f172a">Desbarbado manual</text>
      <text x="474" y="71" fill="#334155">14 bocas y 4,40 m borde</text>
      <text x="474" y="84" fill="#475569">192,3 s · 4 bancos</text>

      <rect x="580" y="34" width="166" height="58" rx="8" fill="#e6f6f2" stroke="#0d7a67" stroke-width="1.5"/>
      <text x="663" y="55" font-weight="700" fill="#0f172a">Lavado cesta de 4</text>
      <text x="663" y="71" fill="#334155">210 s/cesta · máx. 166,2 s man.</text>
      <text x="663" y="84" fill="#475569">53,1 s eq. · 1 cámara</text>

      <rect x="776" y="34" width="166" height="58" rx="8" fill="#e7f6ed" stroke="#156e3f" stroke-width="1.5"/>
      <text x="859" y="55" font-weight="700" fill="#0f172a">Control y protección</text>
      <text x="859" y="71" fill="#334155">100 % pasa/no pasa · tridim. c/20</text>
      <text x="859" y="84" fill="#475569">135,6 s · 3 puestos</text>

      <line x1="162" y1="63" x2="190" y2="63" stroke="#1e5f8a" stroke-width="2" marker-end="url(#arr-tap)"/>
      <line x1="368" y1="63" x2="396" y2="63" stroke="#1e5f8a" stroke-width="2" marker-end="url(#arr-tap)"/>
      <line x1="550" y1="63" x2="578" y2="63" stroke="#1e5f8a" stroke-width="2" marker-end="url(#arr-tap)"/>
      <line x1="746" y1="63" x2="774" y2="63" stroke="#1e5f8a" stroke-width="2" marker-end="url(#arr-tap)"/>

      <!-- Cuarentena recepción -->
      <rect x="24" y="138" width="132" height="44" rx="6" fill="#fee2e2" stroke="#b91c1c"/>
      <text x="90" y="157" font-weight="700" fill="#991b1b">Cuarentena recepción</text>
      <text x="90" y="171" fill="#7f1d1d">Reserva o prenúcleo fuera</text>
      <line x1="90" y1="92" x2="90" y2="135" stroke="#b91c1c" stroke-width="1.5" stroke-dasharray="4 3" marker-end="url(#arr-tap-r)"/>

      <!-- Reajuste primera pieza (vuelve al centro +8°) -->
      <rect x="200" y="138" width="144" height="44" rx="6" fill="#fef3c7" stroke="#b45309"/>
      <text x="272" y="157" font-weight="700" fill="#92400e">Reajuste primera pieza</text>
      <text x="272" y="171" fill="#78350f">Vuelve al centro a +8°</text>
      <line x1="305" y1="92" x2="305" y2="135" stroke="#b45309" stroke-width="1.5" stroke-dasharray="4 3" marker-end="url(#arr-tap-amb)"/>
      <path d="M235,138 L235,95" fill="none" stroke="#156e3f" stroke-width="1.7" marker-end="url(#arr-tap)"/>

      <!-- Rebaba leve (vuelve a desbarbado) + Daño en junta (rechazo) -->
      <rect x="386" y="138" width="134" height="44" rx="6" fill="#fef3c7" stroke="#b45309"/>
      <text x="453" y="157" font-weight="700" fill="#92400e">Rebaba o defecto leve</text>
      <text x="453" y="171" fill="#78350f">Junta intacta → vuelve</text>
      <line x1="490" y1="92" x2="490" y2="135" stroke="#b45309" stroke-width="1.5" stroke-dasharray="4 3" marker-end="url(#arr-tap-amb)"/>
      <path d="M430,138 L430,95" fill="none" stroke="#156e3f" stroke-width="1.7" marker-end="url(#arr-tap)"/>

      <rect x="386" y="194" width="134" height="38" rx="6" fill="#fee2e2" stroke="#b91c1c"/>
      <text x="453" y="211" font-weight="700" fill="#991b1b">Daño en junta</text>
      <text x="453" y="224" fill="#7f1d1d">Rechazo segregado</text>
      <line x1="532" y1="92" x2="532" y2="213" stroke="#b91c1c" stroke-width="1.5" stroke-dasharray="4 3"/>
      <line x1="532" y1="213" x2="522" y2="213" stroke="#b91c1c" stroke-width="1.5" marker-end="url(#arr-tap-r)"/>

      <!-- Relavado (vuelve a lavado) + Lote fuera de límite (cuarentena) -->
      <rect x="594" y="138" width="136" height="44" rx="6" fill="#fef3c7" stroke="#b45309"/>
      <text x="662" y="157" font-weight="700" fill="#92400e">Humedad o residuo alto</text>
      <text x="662" y="171" fill="#78350f">Relavado en lavadora</text>
      <line x1="686" y1="92" x2="686" y2="135" stroke="#b45309" stroke-width="1.5" stroke-dasharray="4 3" marker-end="url(#arr-tap-amb)"/>
      <path d="M626,138 L626,95" fill="none" stroke="#156e3f" stroke-width="1.7" marker-end="url(#arr-tap)"/>

      <rect x="594" y="194" width="136" height="38" rx="6" fill="#fee2e2" stroke="#b91c1c"/>
      <text x="662" y="211" font-weight="700" fill="#991b1b">Lote fuera de límite</text>
      <text x="662" y="224" fill="#7f1d1d">Cuarentena de lote</text>
      <line x1="738" y1="92" x2="738" y2="213" stroke="#b91c1c" stroke-width="1.5" stroke-dasharray="4 3"/>
      <line x1="738" y1="213" x2="732" y2="213" stroke="#b91c1c" stroke-width="1.5" marker-end="url(#arr-tap-r)"/>

      <!-- Segregación final -->
      <rect x="794" y="138" width="132" height="44" rx="6" fill="#fee2e2" stroke="#b91c1c"/>
      <text x="860" y="157" font-weight="700" fill="#991b1b">Segregación final</text>
      <text x="860" y="171" fill="#7f1d1d">Pieza o lote retenido</text>
      <line x1="859" y1="92" x2="859" y2="135" stroke="#b91c1c" stroke-width="1.5" stroke-dasharray="4 3" marker-end="url(#arr-tap-r)"/>

      <text x="480" y="262" fill="#475569" font-size="11">Laboratorio metrológico: 1.264,4 h/año de máquina de coordenadas + 252,9 h/año de extracción gravimétrica (1.517,3 h/año). La simulación no suma frecuencias de estos retornos.</text>
    </g>
  </svg>`;
}

export function graficoCiclosCiguenal(): string {
  return renderEChartSvg({
    width: 900,
    height: 365,
    ariaLabel:
      "Ocupación equivalente por etapa y carga manual directa en las catorce operaciones del cigüeñal",
    option: {
      title: {
        text: "Ocupación equivalente por etapa en cigüeñal (total: 1.360,09 s · trabajo manual: 434,0 s/pieza)",
        left: 16,
        top: 10,
        textStyle: { fontSize: 13.5, fontWeight: "bold", color: "#0f172a" },
      },
      legend: {
        top: 34,
        right: 18,
        data: ["Atención humana directa (s)", "Otros tiempos de ocupación (s)"],
        textStyle: { color: "#334155", fontSize: 11.5 },
      },
      grid: { left: 265, right: 90, top: 68, bottom: 28 },
      xAxis: {
        type: "value",
        name: "s / pieza",
        max: 250,
        splitLine: { lineStyle: { color: "#e2e8f0" } },
        axisLabel: {
          color: "#475569",
          fontSize: 11,
          formatter: (v: number) => formatEs(v, 0),
        },
      },
      yAxis: {
        type: "category",
        inverse: true,
        data: [
          "1. Recepción y ensayos END (3)",
          "2. Torno de pistas de ref. (2)",
          "3–5. Turn-mill continuo (4)",
          "6. Taladro 4 galerías rectas Ø5 (4)",
          "7. Temple por inducción (2)",
          "8. Horno revenido cesta 36 eq. (3)",
          "9. Rectificado CNC CBN (4)",
          "10. Torno acabado extremos (2)",
          "11. Taladro 10 agujeros brida",
          "12. Desbarbado y lavado presión (3)",
          "13. Equilibrado en dos planos (2)",
          "14. Control final y protección (2)",
        ],
        axisLabel: { color: "#0f172a", fontSize: 11, fontWeight: 600 },
        axisTick: { show: false },
      },
      series: [
        {
          name: "Atención humana directa (s)",
          type: "bar",
          stack: "cig",
          barWidth: 15,
          itemStyle: { color: "#9a5816" },
          data: [110.0, 18.0, 27.0, 15.0, 15.0, 15.0, 18.0, 15.0, 15.0, 75.0, 15.0, 96.0],
        },
        {
          name: "Otros tiempos de ocupación (s)",
          type: "bar",
          stack: "cig",
          barWidth: 15,
          itemStyle: { color: "#fed7aa", borderRadius: [0, 4, 4, 0] },
          data: [14.5, 37.2, 188.8, 86.7, 62.2, 125.6, 173.5, 53.9, 56.7, 75.6, 49.9, 1.5],
          label: {
            show: true,
            position: "right",
            color: "#0f172a",
            fontWeight: "bold",
            fontSize: 10.5,
            formatter: (p: { dataIndex: number }) => {
              const vals = [
                "124,5 s",
                "55,2 s",
                "215,8 s",
                "101,7 s",
                "77,2 s",
                "140,6 s eq.",
                "191,5 s",
                "68,9 s",
                "71,7 s",
                "150,6 s",
                "64,9 s",
                "97,5 s",
              ];
              return vals[p.dataIndex] ?? "";
            },
          },
        },
      ],
    },
  });
}

export function diagramaFlujoCiguenal(): string {
  return `
  <svg viewBox="0 0 980 310" role="img" aria-label="Secuencia de las catorce operaciones del cigüeñal y sus controles de calidad" style="width:100%;height:auto;display:block;">
    <rect x="0" y="0" width="980" height="310" fill="#ffffff"/>
    <defs>
      <marker id="arr-cig" markerWidth="8" markerHeight="8" refX="7" refY="4" orient="auto">
        <path d="M0,0 L8,4 L0,8 Z" fill="#9a5816"/>
      </marker>
      <marker id="arr-cig-r" markerWidth="8" markerHeight="8" refX="7" refY="4" orient="auto">
        <path d="M0,0 L8,4 L0,8 Z" fill="#b91c1c"/>
      </marker>
      <marker id="arr-cig-b" markerWidth="8" markerHeight="8" refX="7" refY="4" orient="auto">
        <path d="M0,0 L8,4 L0,8 Z" fill="#1e5f8a"/>
      </marker>
    </defs>
    <g font-family="system-ui,sans-serif" font-size="10.2" text-anchor="middle">
      <rect x="16" y="22" width="136" height="58" rx="8" fill="#fbf1e4" stroke="#9a5816" stroke-width="1.5"/>
      <text x="84" y="42" font-weight="700" fill="#0f172a">1. Recepción y ensayos</text>
      <text x="84" y="57" fill="#334155">100 % Brinell, mag. y ultras.</text>
      <text x="84" y="71" fill="#475569">124,5 s · 3 puestos</text>

      <rect x="172" y="22" width="142" height="58" rx="8" fill="#fbf1e4" stroke="#9a5816" stroke-width="1.5"/>
      <text x="243" y="42" font-weight="700" fill="#0f172a">2. Torno de pistas</text>
      <text x="243" y="57" fill="#334155">3 pistas Ø64,8 × 20 mm</text>
      <text x="243" y="71" fill="#156e3f" font-weight="700">55,2 s · 2 tornos</text>

      <rect x="334" y="22" width="166" height="58" rx="8" fill="#fbf1e4" stroke="#9a5816" stroke-width="1.5"/>
      <text x="417" y="42" font-weight="700" fill="#0f172a">3–5. Turn-mill continuo</text>
      <text x="417" y="57" fill="#334155">Apoyos, muñequillas y extremos</text>
      <text x="417" y="71" fill="#475569">215,8 s · 4 centros</text>

      <rect x="520" y="22" width="144" height="58" rx="8" fill="#fbf1e4" stroke="#9a5816" stroke-width="1.5"/>
      <text x="592" y="42" font-weight="700" fill="#0f172a">6. Taladro galerías</text>
      <text x="592" y="57" fill="#334155">4 conductos rectos Ø5</text>
      <text x="592" y="71" fill="#475569">101,7 s · paso aire</text>

      <rect x="684" y="22" width="134" height="58" rx="8" fill="#fee2e2" stroke="#b91c1c" stroke-width="1.5"/>
      <text x="751" y="42" font-weight="700" fill="#0f172a">7. Temple inducción</text>
      <text x="751" y="57" fill="#334155">9 pistas + ducha polim.</text>
      <text x="751" y="71" fill="#475569">77,2 s · 2 celdas</text>

      <rect x="838" y="22" width="126" height="58" rx="8" fill="#fef3c7" stroke="#b45309" stroke-width="1.5"/>
      <text x="901" y="42" font-weight="700" fill="#0f172a">8. Horno revenido</text>
      <text x="901" y="57" fill="#334155">36 pz/cesta + 60' aire</text>
      <text x="901" y="71" fill="#475569">140,6 s eq. · 3 hornos</text>

      <line x1="152" y1="51" x2="170" y2="51" stroke="#9a5816" stroke-width="2" marker-end="url(#arr-cig)"/>
      <line x1="314" y1="51" x2="332" y2="51" stroke="#9a5816" stroke-width="2" marker-end="url(#arr-cig)"/>
      <line x1="500" y1="51" x2="518" y2="51" stroke="#9a5816" stroke-width="2" marker-end="url(#arr-cig)"/>
      <line x1="664" y1="51" x2="682" y2="51" stroke="#9a5816" stroke-width="2" marker-end="url(#arr-cig)"/>
      <line x1="818" y1="51" x2="836" y2="51" stroke="#9a5816" stroke-width="2" marker-end="url(#arr-cig)"/>

      <path d="M901,80 L901,106 L84,106 L84,126" fill="none" stroke="#9a5816" stroke-width="2" marker-end="url(#arr-cig)"/>

      <!-- Fila 2 -->
      <rect x="16" y="128" width="150" height="58" rx="8" fill="#e8f2f9" stroke="#1e5f8a" stroke-width="1.5"/>
      <text x="91" y="148" font-weight="700" fill="#0f172a">9. Rectificado CBN</text>
      <text x="91" y="163" fill="#334155">Muela Ø500 R1,5 · Ra≤0,25</text>
      <text x="91" y="177" fill="#475569">191,5 s · 4 rectificadoras</text>

      <!-- Control post-rectificado -->
      <rect x="184" y="128" width="114" height="58" rx="8" fill="#e0f2fe" stroke="#1e5f8a" stroke-width="1.5"/>
      <text x="241" y="148" font-weight="700" fill="#0f172a">Control rectif.</text>
      <text x="241" y="163" fill="#334155">Diámetros y Ra</text>
      <text x="241" y="177" fill="#475569">Puerta liberación</text>

      <!-- 9b condicional + retorno -->
      <rect x="170" y="210" width="144" height="48" rx="7" fill="#f1f5f9" stroke="#1e5f8a" stroke-width="1.5" stroke-dasharray="4 3"/>
      <text x="242" y="229" font-weight="700" fill="#0f172a">9b. Superacabado cond.</text>
      <text x="242" y="242" fill="#334155">Si Ra&gt;0,25 con cotas OK</text>
      <text x="242" y="253" fill="#475569">1 reserva (~35–45 s) → vuelve</text>

      <rect x="16" y="210" width="142" height="48" rx="7" fill="#fee2e2" stroke="#b91c1c"/>
      <text x="87" y="230" font-weight="700" fill="#991b1b">Rechazo geométrico</text>
      <text x="87" y="244" fill="#7f1d1d">Cota fuera (sin superac.)</text>

      <rect x="330" y="128" width="136" height="58" rx="8" fill="#fbf1e4" stroke="#9a5816" stroke-width="1.5"/>
      <text x="398" y="148" font-weight="700" fill="#0f172a">10. Torno extremos</text>
      <text x="398" y="163" fill="#334155">Brida, nariz y rincón vivo</text>
      <text x="398" y="177" fill="#475569">68,9 s · 2 tornos</text>

      <rect x="486" y="128" width="136" height="58" rx="8" fill="#fbf1e4" stroke="#9a5816" stroke-width="1.5"/>
      <text x="554" y="148" font-weight="700" fill="#0f172a">11. 10 taladros brida</text>
      <text x="554" y="163" fill="#334155">Ø10 mm en Ø119 (mismo c.)</text>
      <text x="554" y="177" fill="#475569">71,7 s · compartido</text>

      <rect x="642" y="128" width="154" height="58" rx="8" fill="#e6f6f2" stroke="#0d7a67" stroke-width="1.5"/>
      <text x="719" y="148" font-weight="700" fill="#0f172a">12. Desbarbado/lavado</text>
      <text x="719" y="163" fill="#334155">Alta presión + boroscopio</text>
      <text x="719" y="177" fill="#475569">150,6 s · 3 puestos</text>

      <rect x="816" y="128" width="148" height="58" rx="8" fill="#e7f6ed" stroke="#156e3f" stroke-width="1.5"/>
      <text x="890" y="148" font-weight="700" fill="#0f172a">13–14. Equilibrado/fin</text>
      <text x="890" y="163" fill="#334155">Arcos Ø160 + liberación</text>
      <text x="890" y="177" fill="#475569">64,9 + 97,5 s · 2+2 p.</text>

      <line x1="166" y1="157" x2="182" y2="157" stroke="#1e5f8a" stroke-width="2" marker-end="url(#arr-cig-b)"/>
      <line x1="298" y1="157" x2="328" y2="157" stroke="#9a5816" stroke-width="2" marker-end="url(#arr-cig)"/>
      <!-- Ida a superacabado y retorno al control -->
      <line x1="224" y1="186" x2="224" y2="207" stroke="#1e5f8a" stroke-width="1.5" stroke-dasharray="4 3" marker-end="url(#arr-cig-b)"/>
      <line x1="262" y1="210" x2="262" y2="189" stroke="#1e5f8a" stroke-width="1.7" marker-end="url(#arr-cig-b)"/>
      <!-- Rechazo geométrico desde control rectificado -->
      <path d="M196,186 L196,198 L87,198 L87,207" fill="none" stroke="#b91c1c" stroke-width="1.5" stroke-dasharray="4 3" marker-end="url(#arr-cig-r)"/>

      <line x1="466" y1="157" x2="484" y2="157" stroke="#9a5816" stroke-width="2" marker-end="url(#arr-cig)"/>
      <line x1="622" y1="157" x2="640" y2="157" stroke="#9a5816" stroke-width="2" marker-end="url(#arr-cig)"/>
      <line x1="796" y1="157" x2="814" y2="157" stroke="#9a5816" stroke-width="2" marker-end="url(#arr-cig)"/>

      <text x="490" y="290" fill="#475569" font-size="11">Cunas no abrasivas tras CBN; aceites y taladrinas ferrosos segregados del aluminio. La simulación no imputa frecuencias al superacabado ni a relavados.</text>
    </g>
  </svg>`;
}

export function graficoPerfilesPersonal(): string {
  return renderEChartSvg({
    width: 900,
    height: 265,
    ariaLabel:
      "Comparación de perfiles de personal bajo variabilidad del 30 por ciento en tiempos de proceso",
    option: {
      title: {
        text: "Contraste estocástico de perfiles de personal (variabilidad 30 %, 13 réplicas emparejadas)",
        subtext:
          "En línea comercial los dedicados parten de 94 puestos directos tras automatizar tapa y duplicar el torno de pistas.",
        left: 16,
        top: 10,
        textStyle: { fontSize: 13.5, fontWeight: "bold", color: "#0f172a" },
        subtextStyle: { fontSize: 11.5, color: "#475569" },
      },
      grid: { left: 280, right: 175, top: 72, bottom: 30 },
      xAxis: {
        type: "value",
        name: "s totales",
        min: 39000,
        max: 42000,
        splitLine: { lineStyle: { color: "#e2e8f0" } },
        axisLabel: {
          color: "#475569",
          fontSize: 11,
          formatter: (v: number) => formatEs(v, 0),
        },
      },
      yAxis: {
        type: "category",
        inverse: true,
        data: [
          "Referencia permanente (124)\nEspera humana: 0,0 s/pieza",
          "Dedicados sin compartir (96)\nEspera: +45,7 s cig. / +5,6 s cul.",
          "Polivalencia por familia (89)\nEspera: 0,71 s cul. / <0,001 s cig.",
        ],
        axisLabel: {
          color: "#0f172a",
          fontSize: 11.5,
          fontWeight: 600,
          lineHeight: 16,
        },
        axisTick: { show: false },
      },
      series: [
        {
          type: "bar",
          barWidth: 24,
          data: [
            {
              value: 40187.3,
              itemStyle: { color: "#1e5f8a", borderRadius: [0, 4, 4, 0] },
              label: { formatter: "40.187,3 s (base)" },
            },
            {
              value: 41319.6,
              itemStyle: { color: "#dc2626", borderRadius: [0, 4, 4, 0] },
              label: { formatter: "41.319,6 s (+1.132,3 s)" },
            },
            {
              value: 40411.2,
              itemStyle: { color: "#156e3f", borderRadius: [0, 4, 4, 0] },
              label: { formatter: "40.411,2 s (+223,9 s)" },
            },
          ],
          label: {
            show: true,
            position: "right",
            fontWeight: "bold",
            fontSize: 11.5,
            color: "#0f172a",
          },
        },
      ],
    },
  });
}

export function diagramaCelula49vs50(): string {
  return `
  <svg viewBox="0 0 920 245" role="img" aria-label="Separación de resultados en sensibilidad, reparto local y avería puntual para 49 y 50 centros de culata" style="width:100%;height:auto;display:block;">
    <rect x="0" y="0" width="920" height="245" fill="#ffffff"/>
    <g font-family="system-ui,sans-serif">
      <text x="20" y="26" font-size="13" font-weight="700" fill="#0f172a">Justificación de 50 frente a 49 centros en culata (sensibilidad +10 s, reparto local prolongado y avería de 44,7 min)</text>

      <rect x="20" y="46" width="424" height="182" rx="10" fill="#fef2f2" stroke="#fca5a5"/>
      <text x="38" y="72" font-size="13" font-weight="700" fill="#991b1b">Parque mínimo de 49 centros (9 + 20 + 20)</text>
      <text x="38" y="96" font-size="11.5" fill="#334155">• Margen estático intermedio: solo 1,71 s/entrada (99,85 % uso)</text>
      <text x="38" y="118" font-size="11.5" fill="#991b1b" font-weight="700">• Sensibilidad +10 s/pieza (36.000 ent.): 31.768 / 32.000 salidas</text>
      <text x="48" y="135" font-size="11" fill="#991b1b">(232 salidas menos que el objetivo de la ventana evaluada)</text>
      <text x="38" y="157" font-size="11.5" fill="#334155">• Avería puntual 44,7 min: atraso pico 6–8 pz (ritmo en 1,78–2,10 h)</text>
      <text x="38" y="179" font-size="11.5" fill="#991b1b">• Reparto local en U inicial: diverge (flota local al 99,63 %)</text>
      <text x="38" y="208" font-size="11.5" font-weight="700" fill="#991b1b">Dictamen: demasiado frágil; conservado solo como comparación</text>

      <rect x="468" y="46" width="432" height="182" rx="10" fill="#f0fdf4" stroke="#86efac"/>
      <text x="486" y="72" font-size="13" font-weight="700" fill="#156e3f">Parque adoptado de 50 centros (9 + 21 + 20)</text>
      <text x="486" y="96" font-size="11.5" fill="#334155">• Margen estático intermedio: 58,58 s/entrada (95,09 % uso)</text>
      <text x="486" y="118" font-size="11.5" fill="#156e3f" font-weight="700">• Sensibilidad +10 s/pieza (flujo intermedio): 32.000 / 32.000 exactas</text>
      <text x="486" y="140" font-size="11.5" fill="#334155">• Reparto local prolongado (36.000 ent.): 31.999 en I / 32.001 en U</text>
      <text x="486" y="162" font-size="11.5" fill="#334155">• Avería 44,7 min: pico ≤ 4 pz (ritmo 0,83–1,15 h; saldo 2 pz en I)</text>
      <text x="486" y="184" font-size="11.5" fill="#156e3f">• Soporte ergonómico de 2 piezas (≤ 1 m) abastecido en cunas de 4</text>
      <text x="486" y="208" font-size="11.5" font-weight="700" fill="#156e3f">Dictamen: configuración de referencia adoptada (+1 centro, +64 m²)</text>
    </g>
  </svg>`;
}

export function graficoManutencionIU(): string {
  return renderEChartSvg({
    width: 920,
    height: 310,
    ariaLabel:
      "Comparación simétrica de utilización de flotas de manutención en configuración base y flota mínima entre nave lineal en I y nave en U",
    option: {
      title: {
        text: "Utilización de flotas internas (ventana 7.920) con 60 min de enfriamiento forzado: base frente a flota mínima",
        subtext:
          "Con 13 pares totales: nave lineal I (2 Al + 4 Fe + 1 térm.) entrega 7.919/7.920 culatas con 0,54 h-máq. bloqueo; nave U (3+3+1) entrega 7.896/7.920 cigüeñales (−24 pz) y bloquea 27,45 h-máq.",
        left: 16,
        top: 10,
        textStyle: { fontSize: 13.5, fontWeight: "bold", color: "#0f172a" },
        subtextStyle: { fontSize: 11.2, color: "#475569" },
      },
      legend: {
        top: 52,
        right: 18,
        data: ["Nave lineal en I (elegida)", "Nave en U (contingencia)"],
        textStyle: { color: "#334155", fontSize: 11.5 },
      },
      grid: { left: 255, right: 85, top: 88, bottom: 30 },
      xAxis: {
        type: "value",
        name: "% ocupación",
        max: 110,
        splitLine: { lineStyle: { color: "#e2e8f0" } },
        axisLabel: {
          color: "#475569",
          fontSize: 11,
          formatter: (v: number) => formatEs(v, 0),
        },
      },
      yAxis: {
        type: "category",
        inverse: true,
        data: [
          "Flota aluminio · base (3 pares)",
          "Flota acero · base (4 pares)",
          "Vehículo térmico · base (1 par)",
          "Flota aluminio · mín. (2 I vs 3 U)",
          "Flota acero · mín. (4 I vs 3 U)",
        ],
        axisLabel: { color: "#0f172a", fontSize: 11.5, fontWeight: 600 },
        axisTick: { show: false },
      },
      series: [
        {
          name: "Nave lineal en I (elegida)",
          type: "bar",
          barWidth: 12,
          itemStyle: { color: "#156e3f", borderRadius: [0, 3, 3, 0] },
          data: [64.31, 76.91, 12.74, 96.48, 76.91],
          label: {
            show: true,
            position: "right",
            fontSize: 10.5,
            formatter: (p: { value: unknown }) => `${formatEs(Number(p.value), 2)} %`,
          },
        },
        {
          name: "Nave en U (contingencia)",
          type: "bar",
          barWidth: 12,
          itemStyle: { color: "#dc2626", borderRadius: [0, 3, 3, 0] },
          data: [71.27, 74.43, 7.42, 71.27, 99.07],
          label: {
            show: true,
            position: "right",
            fontSize: 10.5,
            formatter: (p: { value: unknown }) => `${formatEs(Number(p.value), 2)} %`,
          },
        },
      ],
    },
  });
}

export function graficoCompactacionSuperficies(): string {
  return renderEChartSvg({
    width: 900,
    height: 265,
    ariaLabel:
      "Reducción de superficie edificada y de almacenes al compactar con estanterías de cinco niveles y equipos comerciales",
    option: {
      title: {
        text: "Compactación de planta y almacenes: de 3/2 niveles (pasillo 4,20 m) a 5 niveles (3,60 m)",
        left: 16,
        top: 10,
        textStyle: { fontSize: 13.5, fontWeight: "bold", color: "#0f172a" },
      },
      legend: {
        top: 34,
        right: 18,
        data: ["Superficie de almacenes (m²)", "Resto planta baja edificada (m²)"],
        textStyle: { color: "#334155", fontSize: 11.5 },
      },
      grid: { left: 260, right: 165, top: 72, bottom: 30 },
      xAxis: {
        type: "value",
        name: "m² planta baja",
        max: 33000,
        splitLine: { lineStyle: { color: "#e2e8f0" } },
        axisLabel: {
          color: "#475569",
          fontSize: 11,
          formatter: (v: number) => formatEs(v, 0),
        },
      },
      yAxis: {
        type: "category",
        inverse: true,
        data: [
          "Nave preliminar inicial\n(3/2 niveles, pasillo 4,20 m)",
          "Nave lineal en I compactada\n(ELEGIDA · 204,6 × 116,2 m)",
          "Nave en U compactada\n(CONTINGENCIA · 193,0 × 125,2 m)",
        ],
        axisLabel: {
          color: "#0f172a",
          fontSize: 11.5,
          fontWeight: 600,
          lineHeight: 16,
        },
        axisTick: { show: false },
      },
      series: [
        {
          name: "Superficie de almacenes (m²)",
          type: "bar",
          stack: "m2",
          barWidth: 22,
          itemStyle: { color: "#0f4c81" },
          data: [10023.18, 5160.2, 5160.2],
        },
        {
          name: "Resto planta baja edificada (m²)",
          type: "bar",
          stack: "m2",
          barWidth: 22,
          itemStyle: { color: "#cbd5e1", borderRadius: [0, 4, 4, 0] },
          data: [19226.82, 18614.32, 19003.4],
          label: {
            show: true,
            position: "right",
            fontWeight: "bold",
            fontSize: 11,
            color: "#0f172a",
            formatter: (p: { dataIndex: number }) => {
              const tags = [
                "29.250,00 m² (10.023,18 alm.)",
                "23.774,52 m² (−5.475,48 m²)",
                "24.163,60 m² (+389,08 m² vs I)",
              ];
              return tags[p.dataIndex] ?? "";
            },
          },
        },
      ],
    },
  });
}

export function graficoSuperficiesParcela(): string {
  return renderEChartSvg({
    width: 920,
    height: 305,
    ariaLabel:
      "Comparación de superficies necesarias frente a las parcelas históricas de Teruel y Zaragoza",
    option: {
      title: {
        text: "Comparación de superficies: por qué PLATEA y PLAZA no alojan los exteriores completos",
        subtext:
          "Sumando nave (23.774,52 m²), aparcamiento (8.340 m²) y espera (160 m²) ya se alcanzan 32.274,52 m² antes de patios de 32 m, vial y retranqueos.",
        left: 16,
        top: 10,
        textStyle: { fontSize: 13.5, fontWeight: "bold", color: "#0f172a" },
        subtextStyle: { fontSize: 11.2, color: "#475569" },
      },
      grid: { left: 265, right: 215, top: 68, bottom: 28 },
      xAxis: {
        type: "value",
        name: "m² de parcela",
        max: 58000,
        splitLine: { lineStyle: { color: "#e2e8f0" } },
        axisLabel: {
          color: "#475569",
          fontSize: 11,
          formatter: (v: number) => formatEs(v, 0),
        },
      },
      yAxis: {
        type: "category",
        inverse: true,
        data: [
          "Nave preliminar inicial (2 fam.)",
          "Nave lineal en I (solo edificio)",
          "Parcela PLAZA (Zaragoza)",
          "Parcela PLATEA (Teruel)",
          "Caja orientativa U (contingencia)",
          "Caja orientativa lineal I (base)",
          "Sensibilidad lineal (patios 35 m)",
        ],
        axisLabel: { color: "#0f172a", fontSize: 11.2, fontWeight: 600 },
        axisTick: { show: false },
      },
      series: [
        {
          type: "bar",
          barWidth: 19,
          data: [
            {
              value: 12000,
              itemStyle: { color: "#94a3b8", borderRadius: [0, 4, 4, 0] },
              label: { formatter: "12.000,00 m² (insuficiente)" },
            },
            {
              value: 23774.52,
              itemStyle: { color: "#0f4c81", borderRadius: [0, 4, 4, 0] },
              label: { formatter: "23.774,52 m² (solo nave)" },
            },
            {
              value: 33773,
              itemStyle: { color: "#f87171", borderRadius: [0, 4, 4, 0] },
              label: { formatter: "33.773,00 m² (1.498,48 m² libres sin patios)" },
            },
            {
              value: 35200.36,
              itemStyle: { color: "#dc2626", borderRadius: [0, 4, 4, 0] },
              label: { formatter: "35.200,36 m² (2.925,84 m² libres sin patios)" },
            },
            {
              value: 44151.2,
              itemStyle: { color: "#d97706", borderRadius: [0, 4, 4, 0] },
              label: { formatter: "44.151,20 m² (parcela compacta)" },
            },
            {
              value: 49408.32,
              itemStyle: { color: "#156e3f", borderRadius: [0, 4, 4, 0] },
              label: { formatter: "49.408,32 m² (cribado base)" },
            },
            {
              value: 52792.32,
              itemStyle: { color: "#0d7a67", borderRadius: [0, 4, 4, 0] },
              label: { formatter: "52.792,32 m² (334 plazas / 35 m)" },
            },
          ],
          label: {
            show: true,
            position: "right",
            fontWeight: "bold",
            fontSize: 11,
            color: "#0f172a",
          },
        },
      ],
    },
  });
}
