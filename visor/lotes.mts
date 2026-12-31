// Mallas instanciadas de los modelos de CAD y de los esquemas, con un nombre por instancia para Omniverse.
import * as T from "three";

type Parte = { geometry: T.BufferGeometry; material: T.Material };
export type Mallas = T.InstancedMesh[];
const matriz = new T.Matrix4();
// Una llamada de dibujo por parte y modelo, también para todo el personal. Una instancia no se ve hasta que se coloca.
export function serie(grupo: T.Object3D, partes: Parte[], cantidad: number) {
  return partes.map(({ geometry, material }) => {
    const m = new T.InstancedMesh(geometry, material, cantidad);
    m.instanceMatrix.array.fill(0);
    m.frustumCulled = false;
    m.castShadow = m.receiveShadow = false;
    grupo.add(m);
    return m;
  });
}
// Nombre de cada instancia en la escena de Omniverse, de lo general a lo particular.
export function nombrar(mallas: Mallas, ruta: (i: number) => string[]) {
  mallas.forEach((m, k) => {
    m.userData.ruta = (i: number) => [...ruta(i), `Malla ${k + 1}`];
  });
}
// De milímetros con Z hacia arriba a metros con Y hacia arriba.
export const METROS = new T.Matrix4().set(0.001, 0, 0, 0, 0, 0, 0.001, 0, 0, -0.001, 0, 0, 0, 0, 0, 1);
export const QUIETA = new T.Matrix4().toArray();
export const NADA = new T.Matrix4().makeScale(0, 0, 0);

// Mallas de un modelo instaladas en todos sus puestos, agrupadas por nodo de Fusion.
export function lote(grupo: T.Object3D, escena: T.Object3D, cantidad: number) {
  const raiz = escena.getObjectByName("maquina")!;
  const paso = new T.Matrix4().makeScale(...new T.Vector3().setScalar(raiz.scale.x * 1000).toArray());
  const nodos = new Map<string, Mallas>(),
    duenos: string[][] = [];
  for (const nodo of raiz.children) {
    const mallas = serie(grupo, (nodo instanceof T.Mesh ? [nodo] : nodo.children) as T.Mesh<T.BufferGeometry, T.Material>[], cantidad);
    for (const m of mallas) {
      m.castShadow = !m.material.transparent;
      m.receiveShadow = true;
    }
    nombrar(mallas, (i) => [...duenos[i], nodo.userData.name]);
    nodos.set(nodo.userData.name, mallas);
  }
  return { nodos, paso, caja: new T.Box3().setFromObject(escena), duenos, n: 0 };
}
export const enPuesto = (base: T.Matrix4, pose: number[]) =>
  new T.Matrix4().fromArray(pose).premultiply(METROS).premultiply(base);
// `suelo` lleva las cotas en mm del modelo a la planta. Sin él o sin pose, el nodo no se ve.
export function colocar(mallas: Mallas, i: number, suelo: T.Matrix4 | null, pose?: number[] | null, paso?: T.Matrix4) {
  if (suelo && pose) matriz.fromArray(pose).premultiply(suelo).multiply(paso!);
  for (const m of mallas) {
    m.setMatrixAt(i, suelo && pose ? matriz : NADA);
    m.instanceMatrix.needsUpdate = true;
  }
}
