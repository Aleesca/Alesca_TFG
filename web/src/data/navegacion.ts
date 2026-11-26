import { z } from "zod";
import { NavItemSchema, type NavItem } from "../lib/schemas.ts";

export const NAVEGACION: NavItem[] = z.array(NavItemSchema).parse([
  { href: "/", label: "Inicio", subtitle: "Resumen ejecutivo" },
  {
    href: "/completo",
    label: "Todo el proyecto",
    subtitle: "Vista unificada continua de todos los paquetes",
  },
  {
    href: "/01-programa-y-estrategia-produccion",
    label: "01 · Programa",
    subtitle: "Estrategia y calidad",
  },
  {
    href: "/02-culata-procesos-amarres-herramientas",
    label: "02 · Culata",
    subtitle: "Aluminio fundido",
  },
  {
    href: "/03-tapa-culata-procesos-amarres-herramientas",
    label: "03 · Tapa",
    subtitle: "Inyección a presión",
  },
  {
    href: "/04-ciguenal-procesos-amarres-herramientas",
    label: "04 · Cigüeñal",
    subtitle: "Acero forjado",
  },
  {
    href: "/05-simulacion-capacidad-personal-manutencion",
    label: "05 · Simulación",
    subtitle: "Capacidad y flujos",
  },
  {
    href: "/06-equipos-comerciales-y-distribucion-planta",
    label: "06 · Planta",
    subtitle: "Equipos y planos",
  },
  {
    href: "/07-impacto-emplazamiento-y-hoja-de-ruta",
    label: "07 · Parcela",
    subtitle: "Requisitos y cierre",
  },
]);
