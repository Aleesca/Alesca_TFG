import { z } from "zod";

export const NavItemSchema = z.object({
  href: z.string().min(1),
  label: z.string().min(1),
  subtitle: z.string().min(1),
});

export const TocItemSchema = z.object({
  id: z.string().min(1),
  label: z.string().min(1),
});

export const KpiSchema = z.object({
  label: z.string().min(1),
  value: z.string().min(1),
  sub: z.string().min(1),
});

export const CalloutSchema = z.object({
  tone: z.enum(["info", "ok", "warn", "bad"]),
  lead: z.string().min(1),
  textHtml: z.string().min(1),
});

export const TablaSchema = z.object({
  headers: z.array(z.string().min(1)).min(2),
  rows: z.array(z.array(z.string())).min(1),
  numericCols: z.array(z.number().int().nonnegative()).optional(),
});

export const ArchivoSchema = z.object({
  title: z.string().min(1),
  cat: z.enum(["calculo", "cad3d", "simulacion", "plano", "doc"]),
  ruta: z.string().min(1),
  desc: z.string().min(1),
});

export const TarjetaEnlaceSchema = z.object({
  title: z.string().min(1),
  href: z.string().min(1),
  summary: z.string().min(1),
});

export const GraficoSpecSchema = z.object({
  svgHtml: z.string().includes("<svg"),
  caption: z.string().min(1),
});

export const BulletItemSchema = z.object({
  strong: z.string().optional(),
  textHtml: z.string().min(1),
});

export const SeccionSchema = z.object({
  id: z.string().min(1),
  heading: z.string().min(1),
  paragraphsHtml: z.array(z.string().min(1)).optional(),
  bullets: z.array(BulletItemSchema).optional(),
  callout: CalloutSchema.optional(),
  table: TablaSchema.optional(),
  cardLinks: z.array(TarjetaEnlaceSchema).optional(),
  figures: z.array(GraficoSpecSchema).optional(),
  afterParagraphsHtml: z.array(z.string().min(1)).optional(),
  showPlantViewer: z.boolean().optional(),
});

export const CadKeySchema = z.enum([
  "hero-cad",
  "culata-3d",
  "ciguenal-3d",
  "tapa-3d",
]);

export const PaqueteDataSchema = z.object({
  slug: z.string().startsWith("/"),
  pageTitle: z.string().min(1),
  kicker: z.string().min(1),
  h1: z.string().min(1),
  leadHtml: z.string().min(1),
  cadKey: CadKeySchema.optional(),
  cadCaption: z.string().optional(),
  toc: z.array(TocItemSchema),
  kpis: z.array(KpiSchema).min(1),
  sections: z.array(SeccionSchema).min(1),
  archivos: z.array(ArchivoSchema).optional(),
  archivosTocLabel: z.string().optional(),
  anterior: z.object({ href: z.string(), label: z.string() }).optional(),
  siguiente: z.object({ href: z.string(), label: z.string() }).optional(),
});

export type NavItem = z.infer<typeof NavItemSchema>;
export type TocItem = z.infer<typeof TocItemSchema>;
export type Kpi = z.infer<typeof KpiSchema>;
export type Callout = z.infer<typeof CalloutSchema>;
export type Tabla = z.infer<typeof TablaSchema>;
export type Archivo = z.infer<typeof ArchivoSchema>;
export type TarjetaEnlace = z.infer<typeof TarjetaEnlaceSchema>;
export type GraficoSpec = z.infer<typeof GraficoSpecSchema>;
export type Seccion = z.infer<typeof SeccionSchema>;
export type CadKey = z.infer<typeof CadKeySchema>;
export type PaqueteData = z.infer<typeof PaqueteDataSchema>;
