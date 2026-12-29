import * as T from "three";
import { BRAZO, dobleBrazo } from "./ejes.mjs";
import { puesto, situacion } from "./poses.mjs";
import { pendientes } from "./turno.mjs";

const ESPESOR = 11.5;
const matriz = new T.Matrix4();
const acotar = (x) => Math.min(1, Math.max(0, x));
// Mando que cierra cada apriete, el mismo que en la vista del puesto.
const mando = (nombre) => nombre.replace(/^JA.*/, "JA");
const MODELO = "lagun-l2000";
// A esta distancia del útil, la tapa que llevan las manos queda fuera del encuadre.
const FUERA = 6;

function lote(padre, geo, color, n) {
  const m = new T.InstancedMesh(geo, new T.MeshStandardMaterial({ color, roughness: 0.55 }), n);
  m.frustumCulled = false;
  padre.add(m);
  return m;
}

// La escena de estudio usa 0,01 unidades por mm y Z de máquina apunta hacia abajo.
export function celdaTapa(raiz, modelo, fichas, caras) {
  const r = modelo.tapa;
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

  // Del modelo de la máquina, en mm con Z hacia arriba, a la escena de estudio.
  const [cx, cy, cz] = fichas["amarre-tapa"].cero_mm;
  const deModelo = new T.Matrix4().set(
    ...[0.01, 0, 0, ox - (cx + x0) / 100],
    ...[0, 0, 0.01, junta + (r.junta_z_mm - cz) / 100],
    ...[0, -0.01, 0, oz + (cy - y0) / 100],
    ...[0, 0, 0, 1],
  );
  const aModelo = deModelo.clone().invert();
  pieza.matrixAutoUpdate = false;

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
  const repuesto = barra.clone();
  const brazo = new T.Mesh(new T.BoxGeometry((2 * BRAZO.radio) / 100, 0.3, 0.7), metal);
  raiz.add(barra, repuesto, brazo);
  const utiles = { fresa, mandrinado: barra };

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
    /** Dibuja el instante `t` del historial del puesto. Devuelve el volumen quitado y el punto de la receta. */
    actualizar(historial, t, actual) {
      const s = situacion(modelo, fichas[MODELO], historial, t, actual);
      const { pose, corte_s, taladros, altura, herramienta } = s.ciclo;
      const { sale, entra, cambio } = herramienta;
      const cambiando = cambio > 0 && cambio < 1;
      for (const u of [fresa, barra, repuesto, brazo]) {
        u.visible = false;
        u.rotation.y = 0;
      }
      const util = utiles[cambio >= 1 ? entra : sale];
      situar(punto, pose?.xyz ?? [0, 0, 0]);
      punto.y += (1 - altura) * 1.5;
      util.visible = true;
      util.position.copy(punto);
      util.rotation.y = pose ? (corte_s * r.fresa.n_rpm * Math.PI) / 30 : 0;
      if (cambiando) {
        const { giro, vuelta, baja } = dobleBrazo(cambio);
        const radio = BRAZO.radio / 100;
        const enBrazo = (o, grados) => {
          const a = (grados * Math.PI) / 180;
          o.position.set(punto.x - radio + radio * Math.cos(a), punto.y - baja / 100, punto.z - radio * Math.sin(a));
          o.visible = true;
        };
        enBrazo(util, vuelta);
        enBrazo(entra === sale ? repuesto : utiles[entra], vuelta + 180);
        brazo.position.set(punto.x - radio, punto.y + (110 - baja) / 100, punto.z);
        brazo.rotation.y = (giro * Math.PI) / 180;
        brazo.visible = true;
      }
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
        const suelto = 1 - (s[mando(nombre)] ?? 0);
        grupo.position.set(0, Math.min(1, suelto * 20) * 0.02, (sentido * suelto * r.carrera_mm) / 100);
      }
      const amarre = puesto(fichas, MODELO, ["TAP-01"], s).partes.find((p) => p.modelo === "amarre-tapa");
      const lugar = amarre.nodos[fichas["amarre-tapa"].piezas[0].nodo];
      pieza.visible = Boolean(lugar);
      if (lugar) {
        pieza.matrix.fromArray(lugar).premultiply(deModelo).multiply(aModelo);
        pieza.matrixWorldNeedsUpdate = true;
        const { x, y, z } = punto.set(ox, junta, oz).applyMatrix4(pieza.matrix);
        pieza.visible = Math.hypot(x - ox, y - junta, z - oz) < FUERA;
      }
      return {
        pose,
        corte_s,
        v: ((caras.length / 4 - reserva.count) * 0.8 ** 2 * r.fresa.ap_mm) / 1000,
      };
    },
  };
}
