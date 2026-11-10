import atexit
import faulthandler
import gzip
import hashlib
import json
import os
import socket
import sys
import time
import traceback

STEP_PATH = r"G:\Mi unidad\00_Mecanica\00_TFG\Data\cad\entrega\culata-entrega.step"
EXPECTED_SHA256 = "cd6e6f248249a9cfacb9287cdf86386c09533cfbaabe9b075b5a4d1eb9356aa4"
EXEC_FILE = r"C:\Program Files\ANSYS Inc\ANSYS Student\v261\aisol\bin\winx64\AnsysWBU.exe"
OUT_DIR = r"G:\Mi unidad\00_Mecanica\00_TFG\Data\definicion-piezas\resultados\mallas\export-calculix"

os.makedirs(OUT_DIR, exist_ok=True)
log_path = os.path.join(OUT_DIR, "_run_export.log")
log_file = open(log_path, "w", encoding="utf-8", buffering=1)
sys.stdout = log_file
sys.stderr = log_file
faulthandler.enable(file=log_file)

raw_report_path = os.path.join(OUT_DIR, "_raw_ironpython_report.json")
informe_path = os.path.join(OUT_DIR, "informe-exportacion.json")

@atexit.register
def _on_exit():
    print(f"[{time.strftime('%H:%M:%S')}] Process PID={os.getpid()} exiting.", flush=True)
    try:
        log_file.flush()
    except Exception:
        pass

def write_raw_status(data):
    with open(raw_report_path, "w", encoding="utf-8") as f:
        json.dump(data, f, indent=2)

# Remove stale informe-exportacion.json if any before starting fresh run
if os.path.exists(informe_path):
    try:
        os.remove(informe_path)
    except Exception:
        pass

# 1. Verify SHA-256 of STEP file before launching Mechanical
sha256_hash = hashlib.sha256()
with open(STEP_PATH, "rb") as f:
    for chunk in iter(lambda: f.read(65536), b""):
        sha256_hash.update(chunk)
actual_sha256 = sha256_hash.hexdigest().lower()

print(f"[{time.strftime('%H:%M:%S')}] PID={os.getpid()} STEP file: {STEP_PATH}", flush=True)
print(f"[{time.strftime('%H:%M:%S')}] Calculated SHA-256: {actual_sha256}", flush=True)
print(f"[{time.strftime('%H:%M:%S')}] Expected SHA-256:   {EXPECTED_SHA256}", flush=True)

if actual_sha256 != EXPECTED_SHA256:
    write_raw_status({
        "ok": False,
        "stage": "sha256_check",
        "updated_utc": time.strftime("%Y-%m-%dT%H:%M:%SZ", time.gmtime()),
        "error": f"SHA-256 mismatch: {actual_sha256} != {EXPECTED_SHA256}",
    })
    print("ERROR: SHA-256 mismatch! Stopping without meshing.", flush=True)
    sys.exit(1)

def get_free_port(preferred=10000):
    with socket.socket(socket.AF_INET, socket.SOCK_STREAM) as s:
        if s.connect_ex(("127.0.0.1", preferred)) != 0:
            return preferred
    with socket.socket(socket.AF_INET, socket.SOCK_STREAM) as s:
        s.bind(("127.0.0.1", 0))
        return s.getsockname()[1]

port = get_free_port(10000)
write_raw_status({
    "ok": False,
    "stage": "launching_mechanical",
    "pid": os.getpid(),
    "port": port,
    "updated_utc": time.strftime("%Y-%m-%dT%H:%M:%SZ", time.gmtime()),
})
print(f"[{time.strftime('%H:%M:%S')}] Launching ANSYS Mechanical Student in batch mode on port {port}...", flush=True)

try:
    from ansys.mechanical.core import launch_mechanical

    mechanical = launch_mechanical(
        exec_file=EXEC_FILE,
        batch=True,
        port=port,
        cleanup_on_exit=False,
    )
    print(f"[{time.strftime('%H:%M:%S')}] Mechanical launched on port {port}.", flush=True)
except BaseException as launch_exc:
    tb_str = traceback.format_exc()
    print(f"[{time.strftime('%H:%M:%S')}] ERROR launching Mechanical: {launch_exc}\n{tb_str}", flush=True)
    write_raw_status({
        "ok": False,
        "stage": "launch_mechanical_failed",
        "updated_utc": time.strftime("%Y-%m-%dT%H:%M:%SZ", time.gmtime()),
        "error": str(launch_exc),
        "traceback": tb_str,
    })
    sys.exit(1)

ironpython_script = r"""
import clr
clr.AddReference("System")
from System.IO import FileStream, FileMode, FileAccess, FileShare, StreamWriter
from System.IO.Compression import GZipStream, CompressionMode
from System.Text import Encoding

import json
import math
import os
import time
import traceback

out_dir = r"G:\Mi unidad\00_Mecanica\00_TFG\Data\definicion-piezas\resultados\mallas\export-calculix"
raw_report_path = os.path.join(out_dir, "_raw_ironpython_report.json")
step_path = r"G:\Mi unidad\00_Mecanica\00_TFG\Data\cad\entrega\culata-entrega.step"

def save_progress(data):
    with open(raw_report_path, "wb") as f:
        f.write(json.dumps(data, indent=2).encode("utf-8"))

report = {"ok": False, "stage": "init", "updated_utc": time.strftime("%Y-%m-%dT%H:%M:%SZ", time.gmtime())}
save_progress(report)

try:
    def read_messages():
        res = []
        for m in ExtAPI.Application.Messages:
            res.append({
                "severity": str(m.Severity),
                "display_string": str(m.DisplayString) if hasattr(m, "DisplayString") else str(m),
                "summary": str(m.Summary) if hasattr(m, "Summary") else "",
                "string_id": str(m.StringID) if hasattr(m, "StringID") else "None",
                "source": str(m.Source) if hasattr(m, "Source") else "",
            })
        return res

    def clear_messages():
        try:
            ExtAPI.Application.Messages.Clear()
        except Exception:
            for m in list(ExtAPI.Application.Messages):
                try:
                    ExtAPI.Application.Messages.Remove(m)
                except Exception:
                    pass

    def find_prop(obj, targets):
        if isinstance(targets, str):
            targets = [targets]
        for p in obj.Properties:
            if str(p.Name) in targets or str(p.APIName) in targets or str(p.Caption) in targets:
                return {
                    "Name": str(p.Name),
                    "Caption": str(p.Caption),
                    "APIName": str(p.APIName),
                    "InternalValue": str(p.InternalValue),
                    "StringValue": str(p.StringValue),
                    "Visible": str(p.Visible),
                    "ReadOnly": str(p.ReadOnly),
                }
        return None

    clear_messages()
    report["stage"] = "importing_step"
    report["updated_utc"] = time.strftime("%Y-%m-%dT%H:%M:%SZ", time.gmtime())
    save_progress(report)

    t0_imp = time.time()
    geo_import = Model.GeometryImportGroup.AddGeometryImport()
    geo_import.Import(step_path)
    t_imp = time.time() - t0_imp
    msgs_import = read_messages()

    tree_body = Model.Geometry.Children[0].Children[0]
    geo_body = tree_body.GetGeoBody()
    mesh = Model.Mesh

    geodata_unit = str(ExtAPI.DataModel.GeoData.Unit) if hasattr(ExtAPI.DataModel.GeoData, "Unit") else "unknown"
    tree_units_info = {
        "GeoData_Unit": geodata_unit,
        "tree_body_LengthX": str(tree_body.LengthX),
        "tree_body_LengthY": str(tree_body.LengthY),
        "tree_body_LengthZ": str(tree_body.LengthZ),
        "tree_body_Volume": str(tree_body.Volume),
        "mesh_ElementSize_initial": str(mesh.ElementSize),
    }

    # Geometric identification of ALL cylindrical faces of radius ~3 mm, ~15.5 mm, and ~17.5 mm
    # Do NOT discard any R~3mm faces by area or zmin; include id, area, bbox, and edges_count for every face.
    scale_to_mm = 1000.0 if geodata_unit == "m" else 1.0

    guias_d6_faces = []
    cajas_escape_d31_faces = []
    cajas_admision_d35_faces = []

    for face in geo_body.Faces:
        st = str(face.SurfaceType) if hasattr(face, "SurfaceType") else ""
        if "Cylinder" not in st:
            continue
        r_raw = float(face.Radius)
        r_mm = r_raw * scale_to_mm
        area_raw = float(face.Area)
        area_mm2 = area_raw * (scale_to_mm * scale_to_mm)
        f_xs = [float(v.X) * scale_to_mm for v in face.Vertices]
        f_ys = [float(v.Y) * scale_to_mm for v in face.Vertices]
        f_zs = [float(v.Z) * scale_to_mm for v in face.Vertices]
        bbox_mm = {
            "xmin": min(f_xs) if f_xs else None,
            "xmax": max(f_xs) if f_xs else None,
            "ymin": min(f_ys) if f_ys else None,
            "ymax": max(f_ys) if f_ys else None,
            "zmin": min(f_zs) if f_zs else None,
            "zmax": max(f_zs) if f_zs else None,
        }
        cent = list(face.Centroid) if hasattr(face, "Centroid") else [0.0, 0.0, 0.0]
        cx_mm = float(cent[0]) * scale_to_mm
        cy_mm = float(cent[1]) * scale_to_mm
        cz_mm = float(cent[2]) * scale_to_mm

        f_entry = {
            "face_id": int(face.Id),
            "surface_type": st,
            "radius_leido": r_raw,
            "unidad_radio_leido": geodata_unit,
            "radius_mm": r_mm,
            "diameter_mm": 2.0 * r_mm,
            "area_leida": area_raw,
            "area_mm2": area_mm2,
            "edges_count": int(face.Edges.Count),
            "vertices_count": int(face.Vertices.Count),
            "centroid_mm": [cx_mm, cy_mm, cz_mm],
            "bbox_mm": bbox_mm,
        }

        if abs(r_mm - 3.0) < 0.05:
            guias_d6_faces.append(f_entry)
        elif abs(r_mm - 15.5) < 0.1:
            cajas_escape_d31_faces.append(f_entry)
        elif abs(r_mm - 17.5) < 0.1:
            cajas_admision_d35_faces.append(f_entry)

    guias_d6_faces.sort(key=lambda d: d["face_id"])
    cajas_escape_d31_faces.sort(key=lambda d: d["face_id"])
    cajas_admision_d35_faces.sort(key=lambda d: d["face_id"])

    # Add AutomaticMethod (AllTriAllTet Patch Conforming, Quadratic) on the single solid body
    sel = ExtAPI.SelectionManager.CreateSelectionInfo(SelectionTypeEnum.GeometryEntities)
    sel.Ids = [geo_body.Id]
    method = mesh.AddAutomaticMethod()
    method.Location = sel
    method.Method = MethodType.AllTriAllTet
    method.Algorithm = MeshMethodAlgorithm.PatchConforming
    method.ElementOrder = ElementOrder.Quadratic

    def run_and_export_mesh(mesh_label, size_mm_str, nodes_gz_path, elems_gz_path, faces_json_path):
        report["stage"] = "configuring_" + mesh_label
        report["updated_utc"] = time.strftime("%Y-%m-%dT%H:%M:%SZ", time.gmtime())
        save_progress(report)

        if mesh_label != "malla4":
            mesh.ClearGeneratedData()

        method.Method = MethodType.AllTriAllTet
        method.Algorithm = MeshMethodAlgorithm.PatchConforming
        method.ElementOrder = ElementOrder.Quadratic

        mesh.PhysicsPreference = MeshPhysicsPreferenceType.Mechanical
        mesh.ElementOrder = ElementOrder.Quadratic
        mesh.UseAdaptiveSizing = False
        mesh.CaptureCurvature = True
        mesh.ElementSize = Quantity(size_mm_str + " [mm]")
        mesh.MinimumSize = Quantity("1.2 [mm]")
        mesh.CurvatureNormalAngle = Quantity("12 [deg]")
        mesh.AutomaticMeshBasedDefeaturing = 1
        mesh.DefeatureTolerance = Quantity("0.5 [mm]")

        try:
            mesh.CheckMeshQuality = MeshQualityCheck.YesErrorsAndWarnings
        except Exception:
            try:
                mesh.CheckMeshQuality = 1
            except Exception:
                for p in mesh.Properties:
                    if str(p.Name) == "UseCustomQualityLimit" or str(p.Caption) == "Check Mesh Quality":
                        p.InternalValue = 1
                        break

        configured_controls = {
            "Method": str(method.Method),
            "Algorithm": str(method.Algorithm),
            "Method_ElementOrder": str(method.ElementOrder),
            "PhysicsPreference": find_prop(mesh, ["PhysicsPreference", "Physics Preference"]),
            "ElementOrder": str(mesh.ElementOrder),
            "CheckMeshQuality": find_prop(mesh, ["CheckMeshQuality", "UseCustomQualityLimit", "Check Mesh Quality"]),
            "ShapeChecking": find_prop(mesh, ["ShapeChecking", "Error Limits"]),
            "TargetSkewness_untouched": find_prop(mesh, ["TargetSkewness", "Target Skewness"]),
            "ElementSize": str(mesh.ElementSize),
            "MinimumSize": str(mesh.MinimumSize),
            "CurvatureNormalAngle": str(mesh.CurvatureNormalAngle),
            "AutomaticMeshBasedDefeaturing": int(mesh.AutomaticMeshBasedDefeaturing),
            "DefeatureTolerance": str(mesh.DefeatureTolerance),
            "UseAdaptiveSizing": bool(mesh.UseAdaptiveSizing),
            "CaptureCurvature": bool(mesh.CaptureCurvature),
        }

        clear_messages()
        report["stage"] = "meshing_" + mesh_label
        report["updated_utc"] = time.strftime("%Y-%m-%dT%H:%M:%SZ", time.gmtime())
        save_progress(report)

        t0_mesh = time.time()
        mesh.GenerateMesh()
        t_mesh = time.time() - t0_mesh

        mesh_object_state_immediate = str(mesh.ObjectState)
        body_object_state_immediate = str(tree_body.ObjectState)
        msgs_after_mesh = read_messages()

        tree_nodes = int(mesh.Nodes)
        tree_elements = int(mesh.Elements)
        tree_corner_nodes = int(mesh.CornerNodes) if hasattr(mesh, "CornerNodes") else None
        tree_mid_nodes = int(mesh.MidNodes) if hasattr(mesh, "MidNodes") else None
        tree_solid_elements = int(mesh.SolidElements) if hasattr(mesh, "SolidElements") else None
        tree_shell_elements = int(mesh.ShellElements) if hasattr(mesh, "ShellElements") else None
        tree_tet10 = int(mesh.Tet10) if hasattr(mesh, "Tet10") else None
        tree_tet4 = int(mesh.Tet4) if hasattr(mesh, "Tet4") else None
        tree_tri6 = int(mesh.Tri6) if hasattr(mesh, "Tri6") else None
        tree_tri3 = int(mesh.Tri3) if hasattr(mesh, "Tri3") else None

        md = ExtAPI.DataModel.MeshDataByName("Global")
        md_unit = str(md.Unit) if hasattr(md, "Unit") else "unknown"
        md_node_count = int(md.NodeCount)
        md_elem_count = int(md.ElementCount)

        report["stage"] = "exporting_nodes_" + mesh_label
        report["updated_utc"] = time.strftime("%Y-%m-%dT%H:%M:%SZ", time.gmtime())
        save_progress(report)
        t0_exp_nodes = time.time()

        xmin = 1e300
        xmax = -1e300
        ymin = 1e300
        ymax = -1e300
        zmin = 1e300
        zmax = -1e300
        written_nodes = 0

        fs_n = FileStream(nodes_gz_path, FileMode.Create, FileAccess.Write, FileShare.None, 1048576)
        gz_n = GZipStream(fs_n, CompressionMode.Compress)
        sw_n = StreamWriter(gz_n, Encoding.ASCII, 1048576)
        try:
            sw_n.Write("id,x,y,z # unit=" + md_unit + "\n")
            buf_n = []
            for n in md.Nodes:
                nid = int(n.Id)
                x = float(n.X)
                y = float(n.Y)
                z = float(n.Z)
                if x < xmin: xmin = x
                if x > xmax: xmax = x
                if y < ymin: ymin = y
                if y > ymax: ymax = y
                if z < zmin: zmin = z
                if z > zmax: zmax = z
                buf_n.append("%d,%.16g,%.16g,%.16g\n" % (nid, x, y, z))
                written_nodes += 1
                if len(buf_n) >= 10000:
                    sw_n.Write("".join(buf_n))
                    del buf_n[:]
            if buf_n:
                sw_n.Write("".join(buf_n))
                del buf_n[:]
        finally:
            sw_n.Flush()
            sw_n.Close()
            gz_n.Close()
            fs_n.Close()

        t_exp_nodes = time.time() - t0_exp_nodes

        report["stage"] = "exporting_elements_" + mesh_label
        report["updated_utc"] = time.strftime("%Y-%m-%dT%H:%M:%SZ", time.gmtime())
        save_progress(report)
        t0_exp_elems = time.time()

        type_counts = {}
        corner_nodes_set = set()
        written_tet10 = 0
        sample_ordering_checks = []
        corner_prefix_matches_all = True

        fs_e = FileStream(elems_gz_path, FileMode.Create, FileAccess.Write, FileShare.None, 1048576)
        gz_e = GZipStream(fs_e, CompressionMode.Compress)
        sw_e = StreamWriter(gz_e, Encoding.ASCII, 1048576)
        try:
            sw_e.Write("id,n1,n2,n3,n4,n5,n6,n7,n8,n9,n10 # order=Element.NodeIds (n1..n4=CornerNodeIds[0..3]; n5=mid(1-2),n6=mid(2-3),n7=mid(1-3),n8=mid(1-4),n9=mid(2-4),n10=mid(3-4))\n")
            buf_e = []
            for el in md.Elements:
                et_str = str(el.Type)
                type_counts[et_str] = type_counts.get(et_str, 0) + 1
                cids = el.CornerNodeIds
                for cid in cids:
                    corner_nodes_set.add(int(cid))
                if et_str == "kTet10":
                    nids = el.NodeIds
                    n0 = int(nids[0])
                    n1 = int(nids[1])
                    n2 = int(nids[2])
                    n3 = int(nids[3])
                    n4 = int(nids[4])
                    n5 = int(nids[5])
                    n6 = int(nids[6])
                    n7 = int(nids[7])
                    n8 = int(nids[8])
                    n9 = int(nids[9])
                    if written_tet10 < 5:
                        c_list = [int(cids[0]), int(cids[1]), int(cids[2]), int(cids[3])]
                        n_list = [n0, n1, n2, n3, n4, n5, n6, n7, n8, n9]
                        if c_list != n_list[:4]:
                            corner_prefix_matches_all = False
                        coords = {}
                        for qid in n_list:
                            qn = md.NodeById(qid)
                            coords[qid] = (float(qn.X), float(qn.Y), float(qn.Z))
                        pairs = [(0, 1), (1, 2), (0, 2), (0, 3), (1, 3), (2, 3)]
                        mid_map = []
                        for mid_idx in range(4, 10):
                            mx, my, mz = coords[n_list[mid_idx]]
                            best_pair = None
                            best_dist = 1e300
                            for i_c, j_c in pairs:
                                ax, ay, az = coords[c_list[i_c]]
                                bx, by, bz = coords[c_list[j_c]]
                                dist = math.sqrt((0.5*(ax+bx) - mx)**2 + (0.5*(ay+by) - my)**2 + (0.5*(az+bz) - mz)**2)
                                if dist < best_dist:
                                    best_dist = dist
                                    best_pair = "c%d-c%d" % (i_c + 1, j_c + 1)
                            mid_map.append({"pos_1based": mid_idx + 1, "edge": best_pair, "midpoint_offset": best_dist})
                        sample_ordering_checks.append({
                            "element_id": int(el.Id),
                            "corner_nodes_match_first_4_node_ids": (c_list == n_list[:4]),
                            "midside_mapping": mid_map,
                        })
                    buf_e.append("%d,%d,%d,%d,%d,%d,%d,%d,%d,%d,%d\n" % (int(el.Id), n0, n1, n2, n3, n4, n5, n6, n7, n8, n9))
                    written_tet10 += 1
                    if len(buf_e) >= 10000:
                        sw_e.Write("".join(buf_e))
                        del buf_e[:]
            if buf_e:
                sw_e.Write("".join(buf_e))
                del buf_e[:]
        finally:
            sw_e.Flush()
            sw_e.Close()
            gz_e.Close()
            fs_e.Close()

        t_exp_elems = time.time() - t0_exp_elems

        report["stage"] = "exporting_faces_" + mesh_label
        report["updated_utc"] = time.strftime("%Y-%m-%dT%H:%M:%SZ", time.gmtime())
        save_progress(report)

        def build_group_export(face_entries, group_name, nominal_diam_mm, nominal_rad_mm):
            faces_out = []
            group_node_ids_set = set()
            group_elem_count = 0
            group_node_sum_faces = 0
            group_elem_types = {}

            for fe in face_entries:
                fid = fe["face_id"]
                reg = md.MeshRegionById(fid)
                f_elem_count = int(reg.ElementCount)
                f_node_count = int(reg.NodeCount)
                f_types = {}
                for el in reg.Elements:
                    ts = str(el.Type)
                    f_types[ts] = f_types.get(ts, 0) + 1
                    group_elem_types[ts] = group_elem_types.get(ts, 0) + 1
                try:
                    f_nids = sorted([int(nid) for nid in reg.NodeIds])
                except Exception:
                    f_nids = sorted([int(n.Id) for n in reg.Nodes])
                for nid in f_nids:
                    group_node_ids_set.add(nid)
                group_elem_count += f_elem_count
                group_node_sum_faces += f_node_count

                faces_out.append({
                    "face_id": fid,
                    "surface_type": fe["surface_type"],
                    "radius_leido": fe["radius_leido"],
                    "unidad_radio_leido": fe["unidad_radio_leido"],
                    "radius_mm": fe["radius_mm"],
                    "diameter_mm": fe["diameter_mm"],
                    "area_leida": fe["area_leida"],
                    "area_mm2": fe["area_mm2"],
                    "edges_count": fe["edges_count"],
                    "vertices_count": fe["vertices_count"],
                    "bbox_mm": fe["bbox_mm"],
                    "element_count": f_elem_count,
                    "element_types": f_types,
                    "node_count": f_node_count,
                    "node_ids": f_nids,
                })

            sorted_group_nids = sorted(list(group_node_ids_set))
            return {
                "grupo": group_name,
                "diametro_nominal_mm": nominal_diam_mm,
                "radio_nominal_mm": nominal_rad_mm,
                "num_caras": len(faces_out),
                "face_ids": [f["face_id"] for f in faces_out],
                "radios_leidos": [f["radius_leido"] for f in faces_out],
                "unidad_radios_leidos": geodata_unit,
                "radios_mm": [f["radius_mm"] for f in faces_out],
                "areas_mm2": [f["area_mm2"] for f in faces_out],
                "edges_counts": [f["edges_count"] for f in faces_out],
                "element_count_total": group_elem_count,
                "element_types_total": group_elem_types,
                "node_count_suma_caras": group_node_sum_faces,
                "node_count_unicos_grupo": len(sorted_group_nids),
                "node_ids": sorted_group_nids,
                "caras": faces_out,
            }

        stations_payload = {
            "malla": mesh_label,
            "tamano_global_mm": float(size_mm_str),
            "criterio_identificacion_geometrica": {
                "metodo": "Inspeccion de todas las caras de geo_body.Faces con SurfaceType == GeoSurfaceCylinder filtradas unicamente por radio (~3 mm, ~15.5 mm y ~17.5 mm) en unidad GeoData.Unit = " + geodata_unit + ", sin descartar por area ni por zmin. Cada cara incluye id, radio, area, caja (bbox_mm), numero de aristas (edges_count), ElementCount, Element.Type y node_ids de superficie.",
            },
            "grupos": {
                "guias_d6": build_group_export(guias_d6_faces, "guias_d6", 6.0, 3.0),
                "cajas_escape_d31": build_group_export(cajas_escape_d31_faces, "cajas_escape_d31", 31.0, 15.5),
                "cajas_admision_d35": build_group_export(cajas_admision_d35_faces, "cajas_admision_d35", 35.0, 17.5),
            },
        }

        with open(faces_json_path, "wb") as f_st:
            f_st.write(json.dumps(stations_payload, indent=2).encode("utf-8"))

        report["stage"] = "quality_" + mesh_label
        report["updated_utc"] = time.strftime("%Y-%m-%dT%H:%M:%SZ", time.gmtime())
        save_progress(report)

        ws_computed = False
        ws_compute_err = None
        try:
            mesh.ComputeMeshQualityMetrics()
            ws_computed = True
        except Exception as ex:
            ws_compute_err = str(ex)

        quality_info = {
            "ComputeMeshQualityMetrics_called": ws_computed,
            "ComputeMeshQualityMetrics_error": ws_compute_err,
            "worksheet": {},
            "mesh_property_read": {},
        }

        for m_key, m_enum in [("ElementQuality", MeshMetricType.ElementQuality), ("Skewness", MeshMetricType.Skewness)]:
            try:
                quality_info["worksheet"][m_key] = {
                    "metric_enum": "MeshMetricType." + m_key,
                    "GetVolumeMeshQualityName": str(mesh.GetVolumeMeshQualityName(m_enum)),
                    "GetVolumeMeshQualityWorstMetricValue": str(mesh.GetVolumeMeshQualityWorstMetricValue(m_enum)),
                    "GetVolumeMeshQualityAverageMetricValue": str(mesh.GetVolumeMeshQualityAverageMetricValue(m_enum)),
                    "GetVolumeMeshQualityWarningLimit": str(mesh.GetVolumeMeshQualityWarningLimit(m_enum)),
                    "GetVolumeMeshQualityErrorLimit": str(mesh.GetVolumeMeshQualityErrorLimit(m_enum)),
                    "GetVolumeMeshQualityWarningCountFailed": int(mesh.GetVolumeMeshQualityWarningCountFailed(m_enum)),
                    "GetVolumeMeshQualityCountFailed": int(mesh.GetVolumeMeshQualityCountFailed(m_enum)),
                    "worst_value_function_name": "mesh.GetVolumeMeshQualityWorstMetricValue(MeshMetricType." + m_key + ")",
                }
            except Exception as ex:
                quality_info["worksheet"][m_key] = {"error": str(ex)}

            try:
                mesh.MeshMetric = m_enum
                p_min = find_prop(mesh, ["MeshMetricMin", "Minimum"])
                p_max = find_prop(mesh, ["MeshMetricMax", "Maximum"])
                p_avg = find_prop(mesh, ["MeshMetricAverage", "Average"])
                p_std = find_prop(mesh, ["MeshMetricSTDV", "Standard Deviation"])
                quality_info["mesh_property_read"][m_key] = {
                    "metric_enum": "MeshMetricType." + m_key,
                    "mesh.Minimum": str(mesh.Minimum),
                    "mesh.Maximum": str(mesh.Maximum),
                    "mesh.Average": str(mesh.Average),
                    "mesh.StandardDeviation": str(mesh.StandardDeviation),
                    "MeshMetricMin_InternalValue": p_min["InternalValue"] if p_min else None,
                    "MeshMetricMax_InternalValue": p_max["InternalValue"] if p_max else None,
                    "MeshMetricAverage_InternalValue": p_avg["InternalValue"] if p_avg else None,
                    "MeshMetricSTDV_InternalValue": p_std["InternalValue"] if p_std else None,
                    "function_names": "mesh.MeshMetric = MeshMetricType." + m_key + " -> mesh.Minimum / mesh.Maximum (y PropertyByName('MeshMetricMin'/'MeshMetricMax').InternalValue)",
                }
            except Exception as ex:
                quality_info["mesh_property_read"][m_key] = {"error": str(ex)}

        try:
            mesh.MeshMetric = MeshMetricType.None
        except Exception:
            pass

        mesh_object_state_after_quality = str(mesh.ObjectState)
        body_object_state_after_quality = str(tree_body.ObjectState)

        dx = xmax - xmin
        dy = ymax - ymin
        dz = zmax - zmin
        inferred_coord_unit = "m" if dx < 5.0 else "mm"

        return {
            "malla_id": mesh_label,
            "tamano_global_mm": float(size_mm_str),
            "controles_configurados": configured_controls,
            "tiempo_mallado_s": t_mesh,
            "tiempo_exportacion_nodos_s": t_exp_nodes,
            "tiempo_exportacion_elementos_s": t_exp_elems,
            "estado_objeto": {
                "Mesh_ObjectState_tras_GenerateMesh": mesh_object_state_immediate,
                "Body_ObjectState_tras_GenerateMesh": body_object_state_immediate,
                "Mesh_ObjectState_tras_ComputeMeshQualityMetrics": mesh_object_state_after_quality,
                "Body_ObjectState_tras_ComputeMeshQualityMetrics": body_object_state_after_quality,
            },
            "recuentos_por_tipo_Element_Type": type_counts,
            "recuentos_elementos_arbol": {
                "Elements": tree_elements,
                "SolidElements": tree_solid_elements,
                "ShellElements": tree_shell_elements,
                "Tet10": tree_tet10,
                "Tet4": tree_tet4,
                "Tri6": tree_tri6,
                "Tri3": tree_tri3,
                "MeshData_ElementCount": md_elem_count,
                "tet10_escritos_csv": written_tet10,
            },
            "recuentos_nodos": {
                "totales_MeshData_NodeCount": md_node_count,
                "totales_Mesh_Nodes": tree_nodes,
                "nodos_escritos_csv": written_nodes,
                "esquina_Mesh_CornerNodes": tree_corner_nodes,
                "esquina_unicos_CornerNodeIds": len(corner_nodes_set),
                "intermedios_Mesh_MidNodes": tree_mid_nodes,
                "intermedios_calculados_totales_menos_esquina": md_node_count - len(corner_nodes_set),
            },
            "unidad_coordenadas": {
                "MeshData_Unit": md_unit,
                "GeoData_Unit": geodata_unit,
                "tree_body_LengthX": str(tree_body.LengthX),
                "tree_body_LengthY": str(tree_body.LengthY),
                "tree_body_LengthZ": str(tree_body.LengthZ),
                "rango_nodos_leido": {
                    "xmin": xmin,
                    "xmax": xmax,
                    "ymin": ymin,
                    "ymax": ymax,
                    "zmin": zmin,
                    "zmax": zmax,
                    "dx": dx,
                    "dy": dy,
                    "dz": dz,
                },
                "unidad_real_verificada_por_rango": inferred_coord_unit,
                "cabecera_csv_nodos": "id,x,y,z # unit=" + md_unit,
            },
            "orden_nodos_tet10": {
                "propiedad_leida": "Element.NodeIds (10 nodos) y Element.CornerNodeIds (4 nodos de esquina)",
                "esquinas_coinciden_con_primeros_4_de_NodeIds": corner_prefix_matches_all,
                "descripcion_orden": "n1,n2,n3,n4 son los 4 nodos de esquina en el orden de Element.CornerNodeIds; n5..n10 son los 6 nodos intermedios de arista en el orden devuelto por Element.NodeIds: n5=(1-2), n6=(2-3), n7=(1-3), n8=(1-4), n9=(2-4), n10=(3-4).",
                "muestra_verificacion_geometrica": sample_ordering_checks,
            },
            "calidad": quality_info,
            "mensajes_mechanical": msgs_after_mesh,
            "resumen_caras_estaciones": {
                "archivo_json": faces_json_path,
                "guias_d6": {
                    "num_caras": stations_payload["grupos"]["guias_d6"]["num_caras"],
                    "face_ids": stations_payload["grupos"]["guias_d6"]["face_ids"],
                    "radios_leidos": stations_payload["grupos"]["guias_d6"]["radios_leidos"],
                    "unidad_radios_leidos": geodata_unit,
                    "radios_mm": stations_payload["grupos"]["guias_d6"]["radios_mm"],
                    "areas_mm2": stations_payload["grupos"]["guias_d6"]["areas_mm2"],
                    "edges_counts": stations_payload["grupos"]["guias_d6"]["edges_counts"],
                    "element_count": stations_payload["grupos"]["guias_d6"]["element_count_total"],
                    "element_types": stations_payload["grupos"]["guias_d6"]["element_types_total"],
                    "node_count_suma_caras": stations_payload["grupos"]["guias_d6"]["node_count_suma_caras"],
                    "node_count_unicos_grupo": stations_payload["grupos"]["guias_d6"]["node_count_unicos_grupo"],
                },
                "cajas_escape_d31": {
                    "num_caras": stations_payload["grupos"]["cajas_escape_d31"]["num_caras"],
                    "face_ids": stations_payload["grupos"]["cajas_escape_d31"]["face_ids"],
                    "radios_leidos": stations_payload["grupos"]["cajas_escape_d31"]["radios_leidos"],
                    "unidad_radios_leidos": geodata_unit,
                    "radios_mm": stations_payload["grupos"]["cajas_escape_d31"]["radios_mm"],
                    "areas_mm2": stations_payload["grupos"]["cajas_escape_d31"]["areas_mm2"],
                    "edges_counts": stations_payload["grupos"]["cajas_escape_d31"]["edges_counts"],
                    "element_count": stations_payload["grupos"]["cajas_escape_d31"]["element_count_total"],
                    "element_types": stations_payload["grupos"]["cajas_escape_d31"]["element_types_total"],
                    "node_count_suma_caras": stations_payload["grupos"]["cajas_escape_d31"]["node_count_suma_caras"],
                    "node_count_unicos_grupo": stations_payload["grupos"]["cajas_escape_d31"]["node_count_unicos_grupo"],
                },
                "cajas_admision_d35": {
                    "num_caras": stations_payload["grupos"]["cajas_admision_d35"]["num_caras"],
                    "face_ids": stations_payload["grupos"]["cajas_admision_d35"]["face_ids"],
                    "radios_leidos": stations_payload["grupos"]["cajas_admision_d35"]["radios_leidos"],
                    "unidad_radios_leidos": geodata_unit,
                    "radios_mm": stations_payload["grupos"]["cajas_admision_d35"]["radios_mm"],
                    "areas_mm2": stations_payload["grupos"]["cajas_admision_d35"]["areas_mm2"],
                    "edges_counts": stations_payload["grupos"]["cajas_admision_d35"]["edges_counts"],
                    "element_count": stations_payload["grupos"]["cajas_admision_d35"]["element_count_total"],
                    "element_types": stations_payload["grupos"]["cajas_admision_d35"]["element_types_total"],
                    "node_count_suma_caras": stations_payload["grupos"]["cajas_admision_d35"]["node_count_suma_caras"],
                    "node_count_unicos_grupo": stations_payload["grupos"]["cajas_admision_d35"]["node_count_unicos_grupo"],
                },
            },
            "archivos_exportados": {
                "nodos_csv_gz": nodes_gz_path,
                "tet10_csv_gz": elems_gz_path,
                "caras_estaciones_json": faces_json_path,
            },
        }

    malla4_res = run_and_export_mesh(
        "malla4",
        "10",
        os.path.join(out_dir, "malla4-10mm-nodos.csv.gz"),
        os.path.join(out_dir, "malla4-10mm-tet10.csv.gz"),
        os.path.join(out_dir, "malla4-caras-estaciones.json"),
    )
    report["malla4_completed"] = True
    report["updated_utc"] = time.strftime("%Y-%m-%dT%H:%M:%SZ", time.gmtime())
    save_progress(report)

    malla6_res = run_and_export_mesh(
        "malla6",
        "4",
        os.path.join(out_dir, "malla6-4mm-nodos.csv.gz"),
        os.path.join(out_dir, "malla6-4mm-tet10.csv.gz"),
        os.path.join(out_dir, "malla6-caras-estaciones.json"),
    )

    report = {
        "ok": True,
        "stage": "done",
        "updated_utc": time.strftime("%Y-%m-%dT%H:%M:%SZ", time.gmtime()),
        "product_version": str(ExtAPI.DataModel.Project.ProductVersion),
        "import_time_s": t_imp,
        "messages_import": msgs_import,
        "tree_units_info": tree_units_info,
        "malla4": malla4_res,
        "malla6": malla6_res,
    }
    save_progress(report)

except Exception as e:
    report = {
        "ok": False,
        "stage": report.get("stage", "unknown"),
        "updated_utc": time.strftime("%Y-%m-%dT%H:%M:%SZ", time.gmtime()),
        "error": str(e),
        "traceback": traceback.format_exc(),
    }
    save_progress(report)
"""

try:
    t0_total = time.time()
    print(f"[{time.strftime('%H:%M:%S')}] Running IronPython script inside Mechanical (meshing + exporting malla 4 and malla 6)...", flush=True)
    mechanical.run_python_script(ironpython_script)
    t_total = time.time() - t0_total
    print(f"[{time.strftime('%H:%M:%S')}] IronPython script completed in {t_total:.1f} s.", flush=True)
except BaseException as outer_exc:
    tb_str = traceback.format_exc()
    print(f"[{time.strftime('%H:%M:%S')}] Outer exception in run_python_script: {outer_exc}\n{tb_str}", flush=True)
    try:
        cur = {}
        if os.path.exists(raw_report_path):
            with open(raw_report_path, "r", encoding="utf-8") as rf:
                cur = json.load(rf)
        if not cur.get("ok"):
            cur["outer_error"] = str(outer_exc)
            cur["outer_traceback"] = tb_str
            with open(raw_report_path, "w", encoding="utf-8") as wf:
                json.dump(cur, wf, indent=2)
    except Exception:
        pass
finally:
    print(f"[{time.strftime('%H:%M:%S')}] Closing Mechanical instance...", flush=True)
    try:
        mechanical.exit()
        print(f"[{time.strftime('%H:%M:%S')}] Mechanical closed cleanly.", flush=True)
    except Exception as e:
        print(f"[{time.strftime('%H:%M:%S')}] Warning during mechanical.exit(): {e}", flush=True)

with open(raw_report_path, "r", encoding="utf-8") as f:
    raw_report = json.load(f)

if not raw_report.get("ok"):
    print("ERROR in IronPython script:", json.dumps(raw_report, indent=2), flush=True)
    sys.exit(1)

def inspect_gzip_file(gz_path):
    size_bytes = os.path.getsize(gz_path)
    line_count = 0
    header_line = ""
    with gzip.open(gz_path, "rt", encoding="ascii") as gf:
        for i, line in enumerate(gf):
            if i == 0:
                header_line = line.rstrip("\r\n")
            line_count += 1
    return {
        "ruta": gz_path,
        "tamano_bytes": size_bytes,
        "cabecera": header_line,
        "lineas_totales": line_count,
        "filas_datos": line_count - 1,
    }

print(f"[{time.strftime('%H:%M:%S')}] Verifying exported gzip files...", flush=True)
gz_m4_nodes = inspect_gzip_file(os.path.join(OUT_DIR, "malla4-10mm-nodos.csv.gz"))
gz_m4_elems = inspect_gzip_file(os.path.join(OUT_DIR, "malla4-10mm-tet10.csv.gz"))
gz_m6_nodes = inspect_gzip_file(os.path.join(OUT_DIR, "malla6-4mm-nodos.csv.gz"))
gz_m6_elems = inspect_gzip_file(os.path.join(OUT_DIR, "malla6-4mm-tet10.csv.gz"))

m4 = raw_report["malla4"]
m6 = raw_report["malla6"]

m4_tet10_count = m4["recuentos_por_tipo_Element_Type"].get("kTet10", 0)
m4_node_count = m4["recuentos_nodos"]["totales_MeshData_NodeCount"]
m6_tet10_count = m6["recuentos_por_tipo_Element_Type"].get("kTet10", 0)
m6_node_count = m6["recuentos_nodos"]["totales_MeshData_NodeCount"]

informe = {
    "ok": True,
    "fecha_utc": time.strftime("%Y-%m-%dT%H:%M:%SZ", time.gmtime()),
    "programa": {
        "ejecutable": EXEC_FILE,
        "version": raw_report.get("product_version"),
        "interprete_python": sys.executable,
        "puerto_usado": port,
        "modo": "batch",
    },
    "solido": {
        "ruta": STEP_PATH,
        "sha256_calculado": actual_sha256,
        "sha256_esperado": EXPECTED_SHA256,
        "sha256_coincide": (actual_sha256 == EXPECTED_SHA256),
        "tiempo_importacion_s": raw_report.get("import_time_s"),
        "mensajes_importacion": raw_report.get("messages_import"),
    },
    "comparacion_con_referencia": {
        "referencia_malla4_ktet10": 1253529,
        "referencia_malla4_nodos": 1914096,
        "leido_malla4_ktet10": m4_tet10_count,
        "leido_malla4_nodos": m4_node_count,
        "malla4_coincide_con_1253529_y_1914096": (m4_tet10_count == 1253529 and m4_node_count == 1914096),
        "referencia_malla6_ktet10": 1506666,
        "referencia_malla6_nodos": 2295167,
        "leido_malla6_ktet10": m6_tet10_count,
        "leido_malla6_nodos": m6_node_count,
        "malla6_coincide_con_1506666_y_2295167": (m6_tet10_count == 1506666 and m6_node_count == 2295167),
    },
    "archivos_gzip": {
        "malla4_nodos_csv_gz": gz_m4_nodes,
        "malla4_tet10_csv_gz": gz_m4_elems,
        "malla6_nodos_csv_gz": gz_m6_nodes,
        "malla6_tet10_csv_gz": gz_m6_elems,
    },
    "archivos_caras_estaciones_json": {
        "malla4_caras_estaciones_json": {
            "ruta": os.path.join(OUT_DIR, "malla4-caras-estaciones.json"),
            "tamano_bytes": os.path.getsize(os.path.join(OUT_DIR, "malla4-caras-estaciones.json")),
        },
        "malla6_caras_estaciones_json": {
            "ruta": os.path.join(OUT_DIR, "malla6-caras-estaciones.json"),
            "tamano_bytes": os.path.getsize(os.path.join(OUT_DIR, "malla6-caras-estaciones.json")),
        },
    },
    "malla4": m4,
    "malla6": m6,
}

with open(informe_path, "w", encoding="utf-8") as f:
    json.dump(informe, f, indent=2, ensure_ascii=False)

print(f"[{time.strftime('%H:%M:%S')}] SUCCESS: Report written to {informe_path}", flush=True)
