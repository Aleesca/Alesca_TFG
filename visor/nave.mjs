import * as T from "three";
import { clave } from "./turno.mjs";

export const colores = {
  libre: 0x8191a0,
  fases: 0x008578,
  manual: 0x2274c9,
  esperas_personal: 0xf2ae35,
  bloqueos: 0xed673b,
  incidentes: 0xb33961,
};
export const estado = (e) => (!e ? "libre" : e.tipo === "fases" && e.persona != null ? "manual" : e.tipo);

const caja = new T.BoxGeometry(),
  tono = new T.Color(),
  matriz = new T.Matrix4();
const giro = new T.Matrix4();
function girar(base, [x, y, z], angulo) {
  return matriz
    .copy(base)
    .multiply(giro.makeTranslation(x, y, z))
    .multiply(giro.makeRotationX(angulo))
    .multiply(giro.makeTranslation(-x, -y, -z));
}

// Una llamada de dibujo por parte móvil y modelo, también para todo el personal.
function serie(grupo, modelo, cantidad) {
  return modelo.children.map(({ geometry, material, userData }) => {
    const m = new T.InstancedMesh(geometry, material, cantidad);
    m.name = userData.parte;
    m.frustumCulled = false;
    m.castShadow =
      m.name === "base" && !material.transparent && !["operario", "agv", "carga"].includes(modelo.name);
    grupo.add(m);
    return m;
  });
}
function desplazar(lotes, i, base, gesto) {
  for (const m of lotes) {
    m.setMatrixAt(i, m.name === "brazo" ? gesto : base);
    m.count = i + 1;
    m.instanceMatrix.needsUpdate = true;
  }
}
export function equipo(bloque) {
  return bloque
    .replace(/^TAP-01-.*/, "TAP-01")
    .replace(/^CUL-(BRUTO|CIERRES|A)-.*/, "CUL-$1")
    .replace(/^REC-AL-.*/, "REC-AL");
}

function animar(p, e, fase, t) {
  const { tipo, apertura, centro } = p.datos;
  const f = e ? (t - e.inicio_s) / (e.fin_s - e.inicio_s) : 0;
  const carga = fase.startsWith("carga"),
    descarga = fase.includes("descarga");
  const acceso = carga ? 1 - f : descarga ? f : 0;
  const corte = /^(mandrinado|planeado|mecanizado|proceso_de_estacion)/.test(fase);
  const horno = tipo === "oven";
  for (const m of p.partes) {
    const a = matriz.copy(p.base);
    if (m.name === "faro" || m.name === "boca") {
      m.setColorAt(
        p.i,
        tono.setHex(m.name === "faro" ? colores[estado(e)] : fase.startsWith("subida") ? 0xff7928 : 0x493933),
      );
      m.instanceColor.needsUpdate = true;
      continue;
    }
    if (m.name === "izq" || m.name === "der")
      a.elements[12] += (m.name === "izq" ? -1 : 1) * acceso * apertura * p.escala;
    if (m.name === "cabezal" && corte) {
      a.elements[12] += Math.sin(f * Math.PI * 2) * 0.38 * p.escala;
      if (tipo !== "induction") a.elements[13] -= 0.2 * p.escala;
    }
    if (m.name === "pieza") {
      if (!e || e.tipo === "esperas_personal" || fase.startsWith("ATC_a_8")) a.makeScale(0, 0, 0);
      else if (horno) a.elements[14] -= 3.8 * (1 - acceso) * p.escala;
      else if (corte && ["turnmill", "cbn", "induction", "balancer"].includes(tipo))
        girar(p.base, centro, f * 12 * Math.PI);
    }
    m.setMatrixAt(p.i, a);
    m.instanceMatrix.needsUpdate = true;
  }
}

export function nave(grupo, { plano, unidades, flota, ruta }, modelos, caminos, contenedor) {
  const plantilla = (id) => modelos.getObjectByName(id);
  const pisos = ["baja", "oficina2", "oficina3"].map(plantilla);
  grupo.add(...pisos, plantilla("almacen"));
  for (const p of grupo.children)
    p.traverse((o) => {
      if (o.isMesh) {
        o.castShadow = !o.material.transparent;
        o.receiveShadow = true;
      }
    });
  const origen = (x, y) => new T.Vector3(x - plano.largo_m / 2, 0, plano.ancho_m / 2 - y);
  const vias = new Map(
    Object.entries(caminos).map(([k, xy]) => {
      const camino = new T.CurvePath();
      for (let i = 1; i < xy.length; i++)
        camino.add(new T.LineCurve3(origen(...xy[i - 1]), origen(...xy[i])));
      return [k, camino];
    }),
  );
  const rotulos = [],
    posiciones = [],
    tipos = new Map();
  const paleta = {
    prod: 0xc9d2d4,
    aisle: 0x718493,
    wip: 0xf9cd7e,
    warehouse: 0xa7bebf,
    quarantine: 0xe7a6a5,
    reserve: 0xe3e6e5,
  };
  const suelo = new T.InstancedMesh(caja, new T.MeshStandardMaterial(), plano.elementos.length * 3);
  suelo.receiveShadow = true;
  suelo.count = 0;
  const baldosas = new T.InstancedMesh(caja, new T.MeshStandardMaterial(), unidades.length);
  baldosas.receiveShadow = true;
  const marca = new T.Mesh(caja, new T.MeshBasicMaterial({ color: 0xffae25 }));
  grupo.add(suelo, baldosas, marca);
  function losa(x, z, w, h, color, y = -0.16) {
    suelo.setMatrixAt(suelo.count, matriz.makeScale(w, 0.3, h).setPosition(x, y, z));
    suelo.setColorAt(suelo.count++, tono.setHex(color));
  }
  for (const b of plano.elementos) {
    const { x_m: x, y_m: y, ancho_m: w, alto_m: h } = b;
    const p = origen(x + w / 2, y + h / 2);
    losa(p.x, p.z, w - 0.04, h - 0.04, paleta[b.categoria] ?? 0xcad3da);
    if (b.categoria === "aisle")
      for (const sign of [-1, 1]) {
        const horizontal = w > h;
        losa(
          p.x + (horizontal ? 0 : sign * (w / 2 - 0.2)),
          p.z + (horizontal ? sign * (h / 2 - 0.2) : 0),
          horizontal ? w : 0.09,
          horizontal ? 0.09 : h,
          0xffcf57,
          -0.15,
        );
      }
    const ids = unidades.flatMap((u, j) => (u.bloque === b.id ? [j] : []));
    if (ids.length || b.categoria === "warehouse" || b.id === "SUP-08-PB") {
      const label = document.createElement("span");
      label.textContent = b.id === "SUP-08-PB" ? "SUP-08 · Oficinas" : b.id;
      contenedor.append(label);
      rotulos.push({ p: p.clone().setY(b.id === "SUP-08-PB" ? 11 : 4), label, ancho: w });
    }
    if (!ids.length) continue;
    const id = equipo(b.id),
      modelo = plantilla(id);
    if (!tipos.has(id)) {
      const n = unidades.filter((u) => equipo(u.bloque) === id).length;
      tipos.set(id, {
        partes: serie(grupo, modelo, n),
        tam: new T.Box3().setFromObject(modelo).getSize(new T.Vector3()),
        n: 0,
      });
    }
    const tipo = tipos.get(id);
    const nx = Math.max(1, Math.min(ids.length, Math.round(Math.sqrt((ids.length * w) / h))));
    const dx = w / nx,
      dz = h / Math.ceil(ids.length / nx);
    const escala = Math.min(1, (dx - 0.25) / tipo.tam.x, (dz - 0.9) / tipo.tam.z);
    ids.forEach((j, k) => {
      const a = p.x - w / 2 + dx * (0.5 + (k % nx)),
        z = p.z + h / 2 - dz * (0.5 + Math.floor(k / nx)) - 0.4;
      const base = new T.Matrix4().makeScale(escala, escala, escala).setPosition(a, 0, z);
      const i = tipo.n++;
      for (const m of tipo.partes) m.setMatrixAt(i, base);
      posiciones[j] = {
        base,
        escala,
        i,
        datos: modelo.userData,
        partes: tipo.partes.filter((m) => m.name !== "base"),
        a,
        z,
        dx,
        dz,
        frente: (tipo.tam.z * escala) / 2,
      };
      baldosas.setMatrixAt(j, matriz.makeScale(dx - 0.32, 0.045, dz - 0.32).setPosition(a, 0.018, z + 0.4));
    });
  }
  const operario = plantilla("operario");
  const personas = serie(grupo, operario, unidades.length);
  const n = Object.values(flota).reduce((a, b) => a + b);
  const coches = serie(grupo, plantilla("agv"), n),
    cargas = serie(grupo, plantilla("carga"), n);
  const moviles = [...personas, ...coches, ...cargas];
  const base = new T.Matrix4(),
    punto = new T.Vector3();
  return {
    rotulos,
    baldosas,
    posiciones,
    pisos,
    actualizar(ocupadas, viajes, t, seleccion) {
      let presentes = 0,
        v = 0,
        c = 0;
      for (const m of moviles) m.count = 0;
      unidades.forEach((u, j) => {
        const e = ocupadas.get(clave(u)),
          p = posiciones[j];
        const fase = e?.tipo === "fases" && e.fase ? ruta[e.operacion].fases[e.fase - 1].nombre : "";
        animar(p, e, fase, t);
        baldosas.setColorAt(j, tono.setHex(colores[estado(e)]));
        if (e?.persona != null) {
          base
            .makeRotationY(Math.PI)
            .setPosition(p.a + (p.datos.tipo === "cnc" ? 2.36 : 0), 0.05, p.z + p.frente + 0.38);
          const brazo = girar(base, operario.userData.hombro, -0.9 + 0.3 * Math.cos(4 * (t - e.inicio_s)));
          desplazar(personas, presentes++, base, brazo);
        }
        if (j === seleccion) {
          marca.scale.set(p.dx - 0.06, 0.02, p.dz - 0.06);
          marca.position.set(p.a, 0.006, p.z + 0.4);
        }
      });
      baldosas.instanceColor.needsUpdate = true;
      for (const e of viajes) {
        const via = vias.get(e.origen + "/" + e.destino);
        if (!via || t >= e.retorno_s) continue;
        const vuelta = t >= e.entrega_s;
        const f = vuelta
          ? (e.retorno_s - t) / (e.retorno_s - e.entrega_s)
          : Math.max(0, (t - e.recogida_s) / (e.entrega_s - e.recogida_s));
        const d = via.getTangent(f);
        via.getPoint(f, punto);
        base.makeRotationY(Math.atan2(-d.z, d.x) + (vuelta ? Math.PI : 0)).setPosition(punto);
        desplazar(coches, v++, base);
        if (!vuelta && t >= e.recogida_s) {
          base.elements[13] += 0.57;
          desplazar(cargas, c++, base);
        }
      }
      return presentes;
    },
  };
}
