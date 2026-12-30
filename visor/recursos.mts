import { readFileSync } from "node:fs";
import type { Planos } from "./nave.mjs";
import type { Recinto } from "./carretillas.mjs";

export const RECURSOS = new URL("../build/plantasim/recursos/", import.meta.url);
export const bytes = (nombre: string) => readFileSync(new URL(nombre, RECURSOS));
export interface Archivos {
  "maquinas.json": Planos["fichas"];
  "implantacion.json": Planos["implantacion"];
  "pasillos.json": Planos["caminos"];
  "a_pie.json": Planos["a_pie"];
  "logistica.json": Recinto;
}
export const json = <K extends keyof Archivos>(nombre: K): Archivos[K] => JSON.parse(bytes(nombre).toString());
