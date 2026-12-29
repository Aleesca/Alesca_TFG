// Refleja una escena de Three.js fuera del navegador. Cada llamada devuelve solo lo que ha cambiado desde la anterior.
// Un nodo con `userData.modelo` no lleva malla: la aplicación carga ese modelo de su archivo y aquí solo viaja su pose.
import * as T from "three";

// Con más instancias que estas, la malla viaja como una nube de puntos fija y solo cambia cuántos se ven.
const NUBE = 5000;
const IDENTIDAD = new T.Matrix4();
const m = new T.Matrix4();

function aspecto({ color, metalness, roughness, opacity, transparent, vertexColors, isMeshBasicMaterial: plano }) {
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
const rutaDe = (o) => {
  const ruta = [];
  for (; o.parent; o = o.parent) if (o.name) ruta.unshift(o.name);
  return ruta;
};

/** `raices` da nombre a cada grupo de la escena. Una raíz oculta no se recorre. */
export function espejo(raices) {
  const geometrias = new Map(),
    mallas = new Map();
  let siguiente = 0,
    siguienteMalla = 0;

  function altaModelo(o, raiz, nuevas) {
    const x = { primero: siguiente++, n: 1, nube: false, matrices: new Float32Array(16), visibles: new Uint8Array(1) };
    mallas.set(o, x);
    const ruta = o.userData.ruta();
    const visita = ruta[1] === "Camiones" ? ruta[2] : undefined;
    nuevas.modelos.push({ primero: x.primero, ruta: [raiz, ...ruta], modelo: o.userData.modelo, visita });
    return x;
  }
  function alta(o, raiz, nuevas) {
    if (o.userData.modelo) return altaModelo(o, raiz, nuevas);
    let geometria = geometrias.get(o.geometry);
    if (geometria === undefined) {
      geometrias.set(o.geometry, (geometria = geometrias.size));
      const { position, normal, color } = o.geometry.attributes;
      const n = position.count;
      const leer = (a, k) => a && Float32Array.from({ length: k * n }, (_, i) => a.getComponent(Math.trunc(i / k), i % k));
      nuevas.geometrias.push({
        id: geometria,
        puntos: leer(position, 3),
        normales: leer(normal, 3),
        colores: leer(color, color?.itemSize),
        canales: color?.itemSize ?? 0,
        indices: Uint32Array.from(o.geometry.index?.array ?? { length: n }, (v, i) => v ?? i),
      });
    }
    const capacidad = o.isInstancedMesh ? o.instanceMatrix.count : 1;
    const nube = capacidad > NUBE;
    const x = { id: siguienteMalla++, primero: siguiente, n: nube ? 1 : capacidad, nube };
    x.matrices = new Float32Array(16 * x.n);
    x.visibles = new Uint8Array(x.n);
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
    const nuevas = { geometrias: [], mallas: [], modelos: [] };
    const ids = [],
      matrices = [],
      ocultas = [],
      tintes = [],
      aspectos = [],
      tramos = [],
      cuentas = [];
    function revisar(o, raiz, visible) {
      let x = mallas.get(o);
      // Lo que nunca se ha visto, como el volumen que recibe el puntero, no llega a la escena.
      if (!x && !visible) return;
      x ??= alta(o, raiz, nuevas);
      const { version } = o.instanceMatrix ?? {};
      const quieta = o.matrixWorld.equals(IDENTIDAD);
      if (!(quieta && x.version === version && x.count === o.count && x.visible === visible && version !== undefined)) {
        const instancias = o.isInstancedMesh && !x.nube;
        for (let i = 0; i < x.n; i++) {
          let se_ve = visible && (!instancias || i < o.count);
          if (se_ve) {
            if (instancias) {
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
          matrices.push(...x.matrices.subarray(16 * i, 16 * i + 16));
        }
        Object.assign(x, { version, visible });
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
          if (c.every((v, k) => v === x.tintes[3 * i + k])) continue;
          x.tintes.set(c, 3 * i);
          tintes.push([x.primero + i, ...c]);
        }
      }
      const a = aspecto(o.material);
      const clave = JSON.stringify(a);
      if (clave !== x.aspecto) {
        x.aspecto = clave;
        aspectos.push({ id: x.id, ...a });
      }
      const { start, count } = o.geometry.drawRange;
      const tramo = count === Infinity ? "" : start + "/" + count;
      if (tramo && tramo !== x.tramo) {
        x.tramo = tramo;
        tramos.push([x.id, start, count]);
      }
    }
    function recorrer(o, raiz, visible) {
      const se_ve = visible && o.visible;
      if (o.userData.modelo || (o.isMesh && !o.material.map)) revisar(o, raiz, se_ve);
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
