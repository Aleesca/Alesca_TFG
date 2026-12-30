// Refleja una escena de Three.js fuera del navegador. Cada llamada devuelve solo lo que ha cambiado desde la anterior.
// Un nodo con `userData.modelo` no lleva malla: la aplicación carga ese modelo de su archivo y aquí solo viaja su pose,
// o la de cada parte si es una persona.
import * as T from "three";

type Material = T.MeshStandardMaterial & { isMeshBasicMaterial?: boolean };
type Malla = T.InstancedMesh<T.BufferGeometry, Material>;
export interface Altas {
  modelos: { primero: number; rutas: string[][]; modelo: string; visita?: string }[];
  geometrias: { id: number; puntos: Float32Array; normales?: Float32Array; colores?: Float32Array; canales: number; indices: Uint32Array }[];
  mallas: { id: number; geometria: number; primero: number; rutas: string[][]; nube: Float32Array | null; tenida: boolean }[];
}
interface Registro {
  id: number; primero: number; n: number; nube: boolean;
  matrices: Float32Array; visibles: Uint8Array;
  version?: number; visible?: boolean; count?: number; tinte?: number; tintes?: Float32Array;
  aspecto?: string; tramo?: string;
}

// Con más instancias que estas, la malla viaja como una nube de puntos fija y solo cambia cuántos se ven.
const NUBE = 5000;
const IDENTIDAD = new T.Matrix4();
const m = new T.Matrix4();

function aspecto({ color, metalness, roughness, opacity, transparent, vertexColors, isMeshBasicMaterial: plano }: Material) {
  return {
    color: color.toArray(),
    metal: metalness ?? 0,
    rugosidad: roughness ?? 1,
    opacidad: transparent ? opacity : 1,
    transparente: transparent,
    plano: Boolean(plano),
    porVertice: Boolean(vertexColors),
  };
}
function iguales(a: ArrayLike<number>, b: ArrayLike<number>, desde: number) {
  for (let k = desde; k < desde + 16; k++) if (a[k] !== b[k]) return false;
  return true;
}
const rutaDe = (o: T.Object3D) => {
  const ruta = [];
  for (; o.parent; o = o.parent) if (o.name) ruta.unshift(o.name);
  return ruta;
};

/** `raices` da nombre a cada grupo de la escena. Una raíz oculta no se recorre. */
export function espejo(raices: Record<string, T.Object3D>) {
  const geometrias = new Map<T.BufferGeometry, number>(),
    mallas = new Map<T.Object3D, Registro>();
  let siguiente = 0,
    siguienteMalla = 0;

  function altaModelo(o: T.Object3D & { count?: number }, raiz: string, nuevas: Altas) {
    const n = o.count ?? 1;
    const x = { id: -1, primero: siguiente, n, nube: false, matrices: new Float32Array(16 * n), visibles: new Uint8Array(n) };
    siguiente += n;
    mallas.set(o, x);
    const rutas: string[][] = Array.from({ length: n }, (_, i) => [raiz, ...o.userData.ruta(i)]);
    const visita = rutas[0][2] === "Camiones" ? rutas[0][3] : undefined;
    nuevas.modelos.push({ primero: x.primero, rutas, modelo: o.userData.modelo, visita });
    return x;
  }
  function alta(o: Malla, raiz: string, nuevas: Altas) {
    if (o.userData.modelo) return altaModelo(o, raiz, nuevas);
    let geometria = geometrias.get(o.geometry);
    if (geometria === undefined) {
      geometrias.set(o.geometry, (geometria = geometrias.size));
      const { position, normal, color } = o.geometry.attributes;
      const n = position.count;
      const leer = (a: T.BufferAttribute | T.InterleavedBufferAttribute, k: number) => {
        if (!a) return a;
        const valores = new Float32Array(k * n);
        for (let i = 0; i < valores.length; i++) valores[i] = a.getComponent(Math.trunc(i / k), i % k);
        return valores;
      };
      nuevas.geometrias.push({
        id: geometria,
        puntos: leer(position, 3),
        normales: leer(normal, 3),
        colores: leer(color, color?.itemSize),
        canales: color?.itemSize ?? 0,
        indices: o.geometry.index ? Uint32Array.from(o.geometry.index.array) : Uint32Array.from({ length: n }, (_, i) => i),
      });
    }
    const capacidad = o.isInstancedMesh ? o.instanceMatrix.count : 1;
    const nube = capacidad > NUBE;
    const n = nube ? 1 : capacidad;
    const x = { id: siguienteMalla++, primero: siguiente, n, nube,
      matrices: new Float32Array(16 * n), visibles: new Uint8Array(n) };
    siguiente += x.n;
    mallas.set(o, x);
    nuevas.mallas.push({
      id: x.id,
      geometria,
      primero: x.primero,
      rutas: Array.from({ length: x.n }, (_, i) => [raiz, ...(o.userData.ruta?.(i) ?? [...rutaDe(o), "Malla " + (x.id + 1)])]),
      nube: nube ? new Float32Array(o.instanceMatrix.array) : null,
      tenida: Boolean(o.instanceColor),
    });
    return x;
  }

  return function cambios() {
    const nuevas: Altas = { geometrias: [], mallas: [], modelos: [] };
    const ids: number[] = [],
      matrices: number[] = [],
      ocultas: number[] = [],
      tintes: number[][] = [],
      aspectos: (ReturnType<typeof aspecto> & { id: number })[] = [],
      tramos: number[][] = [],
      cuentas: number[][] = [],
      claves = new Map<Material, string>();
    function revisar(o: Malla, raiz: string, visible: boolean) {
      let x = mallas.get(o);
      // Lo que nunca se ha visto, como el volumen que recibe el puntero, no llega a la escena.
      if (!x && !visible) return;
      x ??= alta(o, raiz, nuevas);
      const version = o.instanceMatrix?.version;
      const quieta = o.matrixWorld.equals(IDENTIDAD);
      if (!(quieta && x.version === version && x.count === o.count && x.visible === visible && version !== undefined)) {
        const instancias = o.isInstancedMesh && !x.nube;
        for (let i = 0; i < x.n; i++) {
          let se_ve = visible && (!instancias || i < o.count);
          if (se_ve) {
            if (instancias) {
              if (quieta && x.visibles[i] && iguales(o.instanceMatrix.array, x.matrices, 16 * i)) continue;
              m.fromArray(o.instanceMatrix.array, 16 * i);
              if (!quieta) m.premultiply(o.matrixWorld);
            } else m.copy(o.matrixWorld);
            // Lo aplastado tampoco: Omniverse no admite una matriz sin inversa.
            se_ve = m.determinant() !== 0;
          }
          if (!se_ve) {
            if (x.visibles[i]) ocultas.push(x.primero + i);
            x.visibles[i] = 0;
            continue;
          }
          let igual = x.visibles[i] === 1;
          for (let k = 0; k < 16; k++) {
            const v = Math.fround(m.elements[k]);
            igual &&= x.matrices[16 * i + k] === v;
            x.matrices[16 * i + k] = v;
          }
          if (igual) continue;
          x.visibles[i] = 1;
          ids.push(x.primero + i);
          for (let k = 0; k < 16; k++) matrices.push(x.matrices[16 * i + k]);
        }
        x.version = quieta ? version : undefined;
        x.visible = visible;
      }
      if (o.userData.modelo) return;
      if (x.nube && x.count !== o.count) cuentas.push([x.id, o.count]);
      x.count = o.count;
      if (o.instanceColor && x.tinte !== o.instanceColor.version) {
        x.tinte = o.instanceColor.version;
        x.tintes ??= new Float32Array(3 * x.n);
        const { array } = o.instanceColor;
        for (let i = 0; i < x.n; i++) {
          const c = array.subarray(3 * i, 3 * i + 3);
          const j = 3 * i;
          if (c[0] === x.tintes[j] && c[1] === x.tintes[j + 1] && c[2] === x.tintes[j + 2]) continue;
          x.tintes.set(c, 3 * i);
          tintes.push([x.primero + i, ...c]);
        }
      }
      const clave = claves.getOrInsertComputed(o.material, (material) => JSON.stringify(aspecto(material)));
      if (clave !== x.aspecto) {
        x.aspecto = clave;
        aspectos.push({ id: x.id, ...aspecto(o.material) });
      }
      const { start, count } = o.geometry.drawRange;
      const tramo = count === Infinity ? "" : start + "/" + count;
      if (tramo && tramo !== x.tramo) {
        x.tramo = tramo;
        tramos.push([x.id, start, count]);
      }
    }
    function recorrer(o: T.Object3D, raiz: string, visible: boolean) {
      const se_ve = visible && o.visible;
      const malla = o as Malla;
      if (o.userData.modelo || (malla.isMesh && !malla.material.map)) revisar(malla, raiz, se_ve);
      for (const h of o.children) recorrer(h, raiz, se_ve);
    }
    for (const [nombre, raiz] of Object.entries(raices)) {
      if (!raiz.visible) continue;
      raiz.updateMatrixWorld();
      recorrer(raiz, nombre, true);
    }
    return {
      nuevas,
      raices: Object.fromEntries(Object.entries(raices).map(([k, r]) => [k, r.visible])),
      ids: Uint32Array.from(ids),
      matrices: Float32Array.from(matrices),
      ocultas: Uint32Array.from(ocultas),
      tintes,
      aspectos,
      tramos,
      cuentas,
    };
  };
}
