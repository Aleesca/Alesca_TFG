import * as T from "three";
import { pendientes } from "./turno.mjs";

const ESPESOR = 11.5;
const matriz = new T.Matrix4();
const acotar = (x) => Math.min(1, Math.max(0, x));
// Fase en la que cierra y se retira cada apriete. En los relevos entra uno antes de salir el otro.
const CIERRES = { JA: [1.5, 9.5], JI1: [9, 11.5], JI2: [11, 13] };
const cierre = (nombre, avance) => {
  const [entra, sale] = CIERRES[nombre.replace(/^JA.*/, "JA")];
  return acotar((avance - entra) * 2) - acotar((avance - sale) * 2);
};

function lote(padre, geo, color, n) {
  const m = new T.InstancedMesh(geo, new T.MeshStandardMaterial({ color, roughness: 0.55 }), n);
  m.frustumCulled = false;
  padre.add(m);
  return m;
}

// La escena de estudio usa 0,01 unidades por mm y Z de máquina apunta hacia abajo.
export function celdaTapa(raiz, r, caras) {
  const fresa = raiz.getObjectByName("Fresa");
  const [x0, y0] = r.recorrido.planeado_con_JI1[0];
  const { x: ox, y: junta, z: oz } = fresa.position;
  const situar = (p, [x, y, z]) =>
    p.set(ox + (x - x0) / 100, junta + (r.junta_z_mm - z) / 100, oz + (y - y0) / 100);
  const punto = new T.Vector3();
  const pieza = new T.Group();
  pieza.add(...raiz.children.filter((o) => o !== fresa));
  raiz.add(pieza);

  const reserva = lote(pieza, new T.BoxGeometry(), 0x138787, caras.length / 4);
  const alto = r.fresa.ap_mm / 100;
  for (let j = 0; j < caras.length; j += 4)
    reserva.setMatrixAt(
      j / 4,
      matriz.makeScale(0.008, alto, 0.008).setPosition(caras[j], caras[j + 2] + alto / 2, -caras[j + 1]),
    );

  // Un anillo por pasada de mandrinado, desde el agujero de fundición de 7 mm.
  const anillos = r.diametros_mm.map((d, k) => {
    const radios = [(r.diametros_mm[k - 1] ?? 7) / 200, d / 200];
    const perfil = [
      [radios[0], 0],
      [radios[1], 0],
      [radios[1], 1],
      [radios[0], 1],
      [radios[0], 0],
    ].map((p) => new T.Vector2(...p));
    return lote(pieza, new T.LatheGeometry(perfil, 24), [0xf19a18, 0xf5b85a, 0xf9d79c][k], r.ejes.length);
  });

  const barra = new T.Group();
  const metal = new T.MeshStandardMaterial({ color: 0x59636c, metalness: 0.5, roughness: 0.35 });
  for (const [radio, largo, desde] of [
    [3, 31, 0],
    [16, 55, 31],
  ]) {
    const m = new T.Mesh(new T.CylinderGeometry(radio / 100, radio / 100, largo / 100, 24), metal);
    m.position.y = (desde + largo / 2) / 100;
    barra.add(m);
  }
  raiz.add(barra);

  const aprietes = Object.entries(r.brazos).map(([nombre, b]) => {
    const grupo = new T.Group();
    const color = new T.MeshStandardMaterial({ color: nombre.startsWith("JI") ? 0x365d9b : 0x5f7fae });
    const [x, y] = b.contacto_xy_mm;
    const [z, zFondo] = b.brazo_z_mm;
    const brazo = new T.Mesh(
      new T.BoxGeometry(b.ancho_mm / 100, b.espesor_mm / 100, b.voladizo_mm / 100),
      color,
    );
    situar(brazo.position, [x, (y + b.y_cara_guia_mm) / 2, (z + zFondo) / 2]);
    const zapata = new T.Mesh(
      new T.CylinderGeometry(b.radio_zapata_mm / 100, b.radio_zapata_mm / 100, 0.24, 20),
      color,
    );
    situar(zapata.position, [x, y, b.contacto_z_mm - 12]);
    grupo.add(brazo, zapata);
    raiz.add(grupo);
    return { nombre, grupo, sentido: b.sentido_retirada };
  });

  return {
    // `avance` es el número de fase más su fracción hecha; `pose` sale de la receta y falta en las manuales.
    actualizar(avance, pose, corte_s, taladros) {
      const fase = Math.floor(avance);
      const cambio = [4, 6, 8, 14].includes(fase) ? Math.sin(Math.PI * (avance - fase)) : 0;
      const conFresa = avance > 8.5 && avance < 14.5;
      fresa.visible = conFresa;
      barra.visible = !conFresa;
      const util = conFresa ? fresa : barra;
      situar(util.position, pose?.xyz ?? [0, 0, 0]);
      util.position.y += cambio * 1.5;
      util.rotation.y = pose ? (corte_s * r.fresa.n_rpm * Math.PI) / 30 : 0;
      reserva.count = pendientes(caras, corte_s);
      anillos.forEach((m, k) => {
        r.ejes.forEach((xy, i) => {
          const queda = 1 - acotar(taladros[k][i]);
          situar(punto, [...xy, r.junta_z_mm - r.fresa.ap_mm + ESPESOR]);
          m.setMatrixAt(i, matriz.makeScale(1, (queda * ESPESOR) / 100, 1).setPosition(punto));
        });
        m.instanceMatrix.needsUpdate = true;
      });
      for (const { nombre, grupo, sentido } of aprietes) {
        const suelto = 1 - cierre(nombre, avance);
        grupo.position.set(0, Math.min(1, suelto * 20) * 0.02, (sentido * suelto * r.carrera_mm) / 100);
      }
      pieza.visible = avance < 14;
      pieza.position.y = 1.4 * (acotar(1 - (avance - 1) * 2) + acotar((avance - 13.5) * 2));
      return ((caras.length / 4 - reserva.count) * 0.8 ** 2 * r.fresa.ap_mm) / 1000;
    },
  };
}
