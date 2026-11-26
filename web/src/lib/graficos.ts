import * as echarts from "echarts";
import type { EChartsCoreOption } from "echarts";

export function formatEs(n: number, decimals = 0): string {
  const fixed = n.toFixed(decimals);
  const parts = fixed.split(".");
  const intPart = parts[0] ?? "0";
  const sign = intPart.startsWith("-") ? "-" : "";
  const digits = sign ? intPart.slice(1) : intPart;
  const withThousands = digits.replace(/\B(?=(\d{3})+(?!\d))/g, ".");
  if (!parts[1]) return `${sign}${withThousands}`;
  return `${sign}${withThousands},${parts[1]}`;
}

function ensureSvgMetadata(
  svgRaw: string,
  width: number,
  height: number,
  ariaLabel: string,
): string {
  const escapedAria = ariaLabel
    .replaceAll("&", "&amp;")
    .replaceAll('"', "&quot;")
    .replaceAll("<", "&lt;")
    .replaceAll(">", "&gt;");

  let svg = svgRaw.trim();
  if (!svg.startsWith("<svg")) {
    throw new Error("ECharts SSR no devolvió una cadena <svg> válida.");
  }

  const endOfOpenTag = svg.indexOf(">");
  let openTag = svg.slice(0, endOfOpenTag);
  const rest = svg.slice(endOfOpenTag);

  if (!/viewBox=/i.test(openTag)) {
    openTag += ` viewBox="0 0 ${width} ${height}"`;
  }
  if (!/role=/i.test(openTag)) {
    openTag += ' role="img"';
  }
  if (!/aria-label=/i.test(openTag)) {
    openTag += ` aria-label="${escapedAria}"`;
  }
  openTag = openTag.replace(/style="[^"]*"/i, "").trimEnd();
  openTag += ' style="width:100%;height:auto;display:block;"';

  svg = openTag + rest;
  return svg;
}

export function renderEChartSvg(params: {
  width: number;
  height: number;
  ariaLabel: string;
  option: EChartsCoreOption;
}): string {
  const { width, height, ariaLabel, option } = params;
  const chart = echarts.init(null, null, {
    renderer: "svg",
    ssr: true,
    width,
    height,
  });

  chart.setOption({
    animation: false,
    backgroundColor: "#ffffff",
    textStyle: {
      fontFamily:
        "system-ui, -apple-system, Segoe UI, Roboto, Helvetica Neue, Arial, sans-serif",
      color: "#0f172a",
    },
    ...option,
  });

  const svg = chart.renderToSVGString();
  chart.dispose();
  return ensureSvgMetadata(svg, width, height, ariaLabel);
}
