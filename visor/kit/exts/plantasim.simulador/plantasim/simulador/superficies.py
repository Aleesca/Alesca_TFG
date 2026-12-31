"""Materiales de los modelos propios. El color y el acabado son de aspecto y no salen de una ficha técnica."""

from pxr import Gf, Sdf, UsdShade

F = Sdf.ValueTypeNames


def tono(rgb):
    """Color lineal de un tono hexadecimal."""
    return Gf.Vec3f(*(((rgb >> d & 255) / 255) ** 2.2 for d in (16, 8, 0)))


# Tono, metal, rugosidad y, si la lleva, textura con los metros que ocupa.
SUPERFICIES = {
    "pintura_carretilla": (0xE8590C, 0.0, 0.32, "pintura", 0.6),
    "neumatico": (0x1B1B1C, 0.0, 0.82),
    "goma": (0x151515, 0.0, 0.9),
    "lona_negra": (0x141518, 0.0, 0.75),
    "plastico_negro": (0x1E2022, 0.0, 0.5),
    "asiento": (0x26282B, 0.0, 0.7),
    "acero_oscuro": (0x3A3F44, 0.7, 0.42),
    "acero_pulido": (0xB6BABD, 1.0, 0.28),
    "aluminio": (0xC9CDD0, 1.0, 0.35),
    "chapa_lagrimada": (0x8D9296, 1.0, 0.45),
    "piel": (0x8B8A86, 0.65, 0.72),
    "pieza": (0xA9AEB2, 1.0, 0.38),
    "estanteria_azul": (0x1F4E9E, 0.0, 0.38, "pintura", 0.6),
    "larguero": (0xE06A17, 0.0, 0.38, "pintura", 0.6),
    "bastidor_preforma": (0x5C7480, 0.0, 0.45, "pintura", 0.6),
    "bastidor_terminado": (0x2F7D5B, 0.0, 0.45, "pintura", 0.6),
    "matricula": (0xF2F2EC, 0.0, 0.6),
    "amarillo": (0xF2B705, 0.0, 0.5),
    "panel_puerta": (0xC8CDD0, 0.0, 0.45),
    "vidrio_oscuro": (0x10161A, 0.0, 0.06),
    "grafito": (0x212D36, 0.45, 0.32),
    "antracita": (0x383E42, 0.3, 0.42),  # RAL 7016
    "rojo_senal": (0xB4121B, 0.0, 0.45),
    "antepecho": (0x324753, 0.35, 0.22),
    "lama": (0xDFE3E2, 0.32, 0.35),
    "piedra": (0xBAB8AC, 0.02, 0.72, "hormigon", 3.0),
    "panel_fachada": (0xBFC6C7, 0.32, 0.42),
    "junta": (0x647078, 0.28, 0.47),
    "chapa_cubierta": (0x8B969B, 0.46, 0.5),
    "estructura": (0xD5D9DB, 0.0, 0.5),
    "hormigon": (0xA8A59F, 0.0, 0.8, "hormigon", 6.0),
    "hormigon_patio": (0x9B9993, 0.0, 0.85, "hormigon", 8.0),
    "asfalto": (0x46484A, 0.0, 0.92, "asfalto", 4.0),
    "terreno": (0x7D7350, 0.0, 1.0, "terreno", 18.0),
    "mantillo": (0x513E2D, 0.0, 0.93, "terreno", 1.6),
    "pradera": (0x718047, 0.0, 0.9, "terreno", 5.0),
    "grava": (0x99907E, 0.0, 1.0, "terreno", 9.0),
    "pintura_blanca": (0xE9E9E4, 0.0, 0.7),
    "pintura_amarilla": (0xE8B400, 0.0, 0.7),
}
# Lo que luce, con su intensidad.
LUCES = {
    "luz_roja": (0xFF2010, 900),
    "luz_verde": (0x18E060, 900),
    "luz_azul": (0x2F6BFF, 500),
    "faro": (0xFFF4DD, 900),
    "piloto_rojo": (0xC01010, 200),
    "luminaria": (0xFFF3DF, 4000),
}
TEXTURAS = {
    "pintura": {"normalmap_texture": "pintura_relieve"},
    "hormigon": {"diffuse_texture": "hormigon", "reflectionroughness_texture": "hormigon_rugoso"},
    "asfalto": {"diffuse_texture": "asfalto", "normalmap_texture": "asfalto_relieve"},
    "terreno": {"diffuse_texture": "terreno"},
}
# Las texturas de color tienen un gris medio: el tinte lo compensa para que mande el tono.
TINTE = 2.0


def _entradas(nombre, carpeta):
    if nombre.startswith(
        ("tree_small_02", "wild_rooibos_bush", "grass_medium_01", "flower_gazania")
    ):
        prefijo = nombre.removesuffix("_trunk").replace("_branches", "_branch")
        if nombre.startswith("wild_rooibos_bush"):
            prefijo = "wild_rooibos_bush"
            yield "diffuse_tint", F.Color3f, Gf.Vec3f(1.5, 2.3, 1.3)
        if nombre.startswith("grass_medium_01"):
            yield "diffuse_tint", F.Color3f, Gf.Vec3f(2.2, 2.9, 1.7)
        for canal, entrada in (
            ("diff", "diffuse_texture"),
            ("nor_gl", "normalmap_texture"),
            ("rough", "reflectionroughness_texture"),
            ("alpha", "opacity_texture"),
        ):
            archivo = next(carpeta.glob(f"{prefijo}_{canal}_1k.*"), None)
            if archivo:
                yield entrada, F.Asset, Sdf.AssetPath(archivo.as_posix())
                if canal == "alpha":
                    yield "enable_opacity", F.Bool, True
                    yield "enable_opacity_texture", F.Bool, True
                    yield "opacity_threshold", F.Float, 0.42
                if canal == "rough":
                    yield "reflection_roughness_texture_influence", F.Float, 1.0
        return
    if nombre in LUCES:
        rgb, intensidad = LUCES[nombre]
        yield "diffuse_color_constant", F.Color3f, tono(rgb)
        yield "enable_emission", F.Bool, True
        yield "emissive_color", F.Color3f, tono(rgb)
        yield "emissive_intensity", F.Float, intensidad
        return
    if nombre == "vidrio_azul":
        yield "diffuse_color_constant", F.Color3f, tono(0x466976)
        yield "enable_opacity", F.Bool, True
        yield "opacity_constant", F.Float, 0.66
        yield "reflection_roughness_constant", F.Float, 0.11
        yield "metallic_constant", F.Float, 0.35
        return
    if nombre == "lucernario":
        yield "diffuse_color_constant", F.Color3f, Gf.Vec3f(0.85, 0.92, 0.95)
        yield "enable_opacity", F.Bool, True
        yield "opacity_constant", F.Float, 0.25
        yield "reflection_roughness_constant", F.Float, 0.5
        return
    rgb, metal, rugosidad, *textura = SUPERFICIES[nombre]
    yield "diffuse_color_constant", F.Color3f, tono(rgb)
    yield "metallic_constant", F.Float, metal
    yield "reflection_roughness_constant", F.Float, rugosidad
    if not textura:
        return
    clase, metros = textura
    yield "project_uvw", F.Bool, True
    # El relieve va pegado a lo que se mueve. Los suelos siguen los ejes del mundo.
    yield "world_or_object", F.Bool, "diffuse_texture" in TEXTURAS[clase]
    yield "texture_scale", F.Float2, Gf.Vec2f(1 / metros)
    for entrada, archivo in TEXTURAS[clase].items():
        yield entrada, F.Asset, Sdf.AssetPath(str(carpeta / f"{archivo}.png"))
    if "diffuse_texture" in TEXTURAS[clase]:
        yield "diffuse_tint", F.Color3f, tono(rgb) * TINTE
    if "reflectionroughness_texture" in TEXTURAS[clase]:
        yield "reflection_roughness_texture_influence", F.Float, 1.0


def pintar(etapa, materiales, carpeta):
    """Da un sombreado OmniPBR a cada material de un archivo de modelos, según su nombre."""
    for prim in etapa.GetPrimAtPath(materiales).GetChildren():
        sombreado = UsdShade.Shader.Define(etapa, prim.GetPath().AppendChild("OmniPBR"))
        sombreado.SetSourceAsset("OmniPBR.mdl", "mdl")
        sombreado.SetSourceAssetSubIdentifier("OmniPBR", "mdl")
        salida = sombreado.CreateOutput("out", F.Token)
        UsdShade.Material(prim).CreateSurfaceOutput("mdl").ConnectToSource(salida)
        for nombre, tipo, valor in _entradas(prim.GetName(), carpeta):
            sombreado.CreateInput(nombre, tipo).Set(valor)
