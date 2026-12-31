// Personaje que lleva cada persona, con la ropa de su trabajo. Los prepara `personajes.py` y los mueve Omniverse.
import * as T from "three";
import { PARTES, type Cuerpo } from "./personas.mjs";

export interface Personaje { modelo: string; cuerpo: Cuerpo }

const PLANTA = ["m101", "f170", "m102", "m104", "m105"];
const VESTUARIO = {
  mecanizado: PLANTA,
  control: PLANTA,
  proceso: PLANTA,
  laboratorio: PLANTA,
  mantenimiento: PLANTA,
  logistica: ["m107", "f101", "m108"],
  oficina: ["f014", "m015", "f016", "m025", "f020", "m008"],
};
// Ropa de cada equipo del motor. Quien no está en la lista lleva la de mecanizado.
const DE_EQUIPO: Record<string, keyof typeof VESTUARIO> = {
  recepcion_comun: "control", CIG_OP10_120_130_140: "control", lavado_culata: "proceso", CIG_OP70_80: "proceso",
};
export type Ropa = keyof typeof VESTUARIO;
/** Personaje de la figura `i` con esa ropa, siempre el mismo. */
export function personaje(ropa: Ropa, i: number): Personaje {
  const id = VESTUARIO[ropa][i % VESTUARIO[ropa].length];
  return { modelo: `Personas/${ropa}_${id}`, cuerpo: id.startsWith("f") ? "mujer" : "hombre" };
}
/** Personaje de cada persona de la plantilla. La conserva todo el turno, aunque cambie de tarea. */
export function reparto(dotacion: Record<string, number>) {
  const usados: Record<string, number> = {};
  return new Map(
    Object.entries(dotacion).flatMap(([equipo, n]) =>
      Array.from({ length: n }, (_, i) => {
        const ropa = DE_EQUIPO[equipo] ?? "mecanizado";
        usados[ropa] = (usados[ropa] ?? -1) + 1;
        return [equipo + "/" + i, personaje(ropa, usados[ropa])] as const;
      }),
    ),
  );
}

const VACIA = new T.BufferGeometry();
const MARGEN_M = 3; // lo que abulta una persona, con su sombra
/**
 * Figura con una instancia por parte del cuerpo, sin malla. Devuelve la función que la coloca o la esconde.
 * Con `campo`, quien está fuera de él se queda en su último sitio si tampoco se ve allí.
 */
export function figura(grupo: T.Object3D, { modelo }: Personaje, ruta: string[]) {
  const partes = new T.InstancedMesh(VACIA, undefined, PARTES.length);
  partes.userData = { modelo, ruta: (i: number) => [...ruta, PARTES[i]] };
  partes.visible = false;
  grupo.add(partes);
  const sitio = new T.Vector3();
  return (huesos: T.Matrix4[] | null, campo?: { ve(centro: T.Vector3, radio: number): boolean } | null) => {
    const { array } = partes.instanceMatrix;
    if (huesos && campo && !campo.ve(sitio.setFromMatrixPosition(huesos[0]), MARGEN_M) &&
      !(partes.visible && campo.ve(sitio.fromArray(array, 12), MARGEN_M))) return;
    partes.visible = Boolean(huesos);
    huesos?.forEach((m, i) => partes.setMatrixAt(i, m));
    partes.instanceMatrix.needsUpdate = true;
  };
}
