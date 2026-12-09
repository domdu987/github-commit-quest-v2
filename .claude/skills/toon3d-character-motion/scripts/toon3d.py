"""toon3d.py -- DEAD ZONE 09 true-3D toon cast: Kong built, rigged, shaded and outlined by code (Blender 5.3, Cycles CPU).

    import toon3d as T3
    k = T3.Kong("kong", height=1.80)            # figure height in scene units (the hook's stage uses 2.86)
    k.give("cutter", "R")
    k.bake(pose_fn, f0, f1, fps=24)             # pose_fn(t seconds) -> pose dict (see t3_motion.py)
    T3.sync(scene, [k])                         # per frame, after scene.frame_set: outline px, face decal, face cheat

Model space: metres, soles z = 0, the figure faces -Y, the character's LEFT is +X. See API.md.
"""
import os, math
import numpy as np
import bpy
from mathutils import Matrix, Vector, Quaternion, Euler
import t3_geom as G
import t3_face as FACE

HERE = os.path.dirname(os.path.abspath(__file__))
TEX = os.path.join(HERE, "tex")
PROJ = os.path.abspath(os.path.join(HERE, "..", ".."))
FONT = next((p for p in (os.environ.get("T3_FONT", ""), os.path.join(HERE, "fonts", "WorkSans-Black.ttf"),
                         os.path.join(PROJ, "fonts", "WorkSans-Black.ttf")) if p and os.path.exists(p)), None)   # skill copy: bundled font first

# ---------------------------------------------------------------------------------------------------------- palette
def lin(c):
    return tuple(((x / 255.0) / 12.92 if x / 255.0 <= 0.04045 else ((x / 255.0 + 0.055) / 1.055) ** 2.4) for x in c)

C_HEAD = lin(FACE.HEAD_SRGB)
C_ORANGE = lin((236, 128, 32))
C_CHAR = lin((66, 63, 62))            # the sheet's "black" trousers (sampled 67, 64, 61)
C_GEAR = lin((54, 54, 55))            # gloves, boots, backpack (sampled 51-56)
C_DARK = lin((36, 36, 37))            # belt, straps, soles, radio
C_CUFF = lin((150, 74, 22))           # the inside of the sleeve opening: shaded orange (a near-black disc read as a hole when the arm is raised)
C_HAIR = lin((30, 29, 30))            # sampled 30, 30, 30
C_GREY = lin((200, 200, 200))
C_STEEL = lin((196, 202, 210))
C_CREAM = lin((246, 240, 228))
C_BLUE = lin((98, 170, 236))
C_GREEN = lin((70, 214, 96))
INK = (0.004, 0.0035, 0.004)

OUTLINE_PX = 7.6                      # outline thickness in px of a 1280-high frame WHEN the figure is OUTLINE_H0 px tall
INNER_PX = 5.0                        # drawn (texture) lines, same law
OUTLINE_H0 = 900.0                    # figure height (px of a 1280 frame) at which the line is exactly OUTLINE_PX: the sheet's 0.82 %
OUTLINE_GAMMA = 0.5                   # 0 = the same px at any distance, 1 = a fixed share of the figure; 0.5: px ~ sqrt(figure size),
                                      # so a close-up gets a bolder line (as the sheet and the references draw it) and a wide shot a finer one
REF_H = 1280.0

# -------------------------------------------------------------------------------------------------- proportions (m)
H_TOTAL = 1.80                        # soles to the top of the hair
HEAD_R = 0.213                        # sheet: circle fitted to the jaw line = 137.3 px outer ink diameter of 545 px total (1 / 3.97); white radius = that minus the ink
HEAD_C = (0.0, 0.0, 1.533)
J = {   # joint: (parent, rest position)
    "root": (None, (0, 0, 0)),
    "hips": ("root", (0, 0, 0.86)),
    "spine": ("hips", (0, 0, 0.97)),
    "chest": ("spine", (0, 0, 1.10)),
    "neck": ("chest", (0, 0, 1.285)),
    "head": ("neck", (0, 0, 1.345)),
    "pack": ("chest", (0, 0.10, 1.27)),
}
SH_X, SH_Z, EL_Z, WR_Z, HAND_Z = 0.186, 1.250, 1.005, 0.770, 0.722
HIP_X, HIP_Z, KN_Z, AN_Z = 0.086, 0.835, 0.470, 0.105
TOE_Y, HEEL_Y = -0.135, 0.104
TOE_LEN = 0.100                       # ball of the foot to the tip of the sole: the toe cap bends at TOE_Y and stays on the floor
STANCE_X, STANCE_YAW = 0.145, 15.0    # the sheet's A-stance: feet apart, toes out         # sole pivots (ball of the foot, heel) relative to the ankle, at z = 0
for s, sx in (("L", 1), ("R", -1)):
    J["shoulder." + s] = ("chest", (sx * SH_X, 0, SH_Z))
    J["upper_arm." + s] = ("shoulder." + s, (sx * SH_X, 0, SH_Z))
    J["forearm." + s] = ("upper_arm." + s, (sx * SH_X, 0, EL_Z))
    # the hand hangs off the UPPER arm in the armature (its pose is solved in model space anyway): the forearm bone can then
    # be stretched along its length (pose key stretchL / stretchR, the phone pose) without the hand inheriting the scale
    J["hand." + s] = ("upper_arm." + s, (sx * SH_X, 0, WR_Z))
    J["prop." + s] = ("hand." + s, (sx * SH_X, 0, HAND_Z))
    J["fing1." + s] = ("hand." + s, (sx * SH_X, 0, 0.700))          # the four fingers as one two-joint chain (knuckles, middle joint)
    J["fing2." + s] = ("fing1." + s, (sx * SH_X, 0, 0.664))
    J["thigh." + s] = ("hips", (sx * HIP_X, 0, HIP_Z))
    J["shin." + s] = ("thigh." + s, (sx * HIP_X, 0, KN_Z))
    J["foot." + s] = ("shin." + s, (sx * HIP_X, 0, AN_Z))
    J["toe." + s] = ("foot." + s, (sx * HIP_X, TOE_Y, 0.0))
L_ARM = (SH_Z - EL_Z, EL_Z - WR_Z); L_LEG = (HIP_Z - KN_Z, KN_Z - AN_Z)
FING_ZK, FING_ZM, FING_ZT = 0.700, 0.664, 0.630     # knuckle line, middle joint, finger tips (rest: the hand hangs straight down)
FING_RELAX = (14.0, 20.0)                           # finger curl (deg at the knuckles, at the middle joint): a relaxed open hand
FING_GRIP = {"cutter": (78.0, 88.0), "phone": (7.0, 11.0)}      # default curl of a hand that holds a prop (a fist round the handle; fingers lying along the phone's back)

# hair spikes: (name, base direction on the skull, tip position in head radii from the head centre, base width, base thickness, bulge)
# x = the character's left (screen right from the front), y = back, z = up. Tips read off the sheet's front silhouette.
HAIR_C = (0.0, 0.03, 0.09)            # hair cap centre (head radii from the head centre) and radius
HAIR_R = 1.065
HAIR_PEAK = -8.0                      # the forehead's highest point sits a little to the character's right (the sheet's swept fringe)
# degrees round from the forehead peak -> polar angle of the hairline. From 70 deg on (a little in front of the ears) the cap
# comes down as a sideburn to below eye level: the side locks lie on hair, not on skin, so no white wedge shows between
# them at any head angle (v1: 72 -> 88, 90 -> 98: the locks hung over bare skin and the hair looked torn in 3/4 views)
HAIRLINE = ([0, 28, 52, 68, 82, 100, 135, 180], [46, 53, 68, 84, 112, 118, 130, 142])


def hairline(az):
    """polar angle (deg from the crown) of the hairline at azimuth az (rad; 0 = +X, pi/2 = back): an arch over the forehead
    as on the sheet (high in the middle, down to the temples), ear level at the sides, the nape at the back."""
    phi = abs(((math.degrees(az) + 90.0 - HAIR_PEAK + 180.0) % 360.0) - 180.0)
    x, y = HAIRLINE; i = max(j for j in range(len(x) - 1) if x[j] <= phi + 1e-9) if phi < x[-1] else len(x) - 2
    u = (phi - x[i]) / (x[i + 1] - x[i]); u = u * u * (3 - 2 * u)
    return y[i] + (y[i + 1] - y[i]) * u
SPIKES = [
    # fringe (lies on the forehead)
    ("fr0", (-0.600, -0.500, 0.640), (-0.810, -0.560, 0.270), 0.56, 0.26, 0.04),
    ("fr1", (-0.300, -0.560, 0.860), (-0.470, -0.770, 0.500), 0.54, 0.26, 0.05),
    ("fr2", (0.120, -0.540, 0.900), (0.310, -0.740, 0.620), 0.56, 0.26, 0.04),
    ("fr3", (0.560, -0.500, 0.680), (0.800, -0.560, 0.310), 0.56, 0.26, 0.04),
    # the character's right side (screen left): tips G, H, I of the sheet
    ("sr0", (-0.744, -0.047, 0.346), (-1.339, -0.019, 0.206), 0.69, 0.41, 0.06),
    ("sr1", (-0.781, 0.047, 0.067), (-1.237, 0.037, -0.157), 0.65, 0.39, 0.05),
    ("sr2", (-0.744, 0.093, -0.157), (-1.014, 0.037, -0.436), 0.56, 0.35, 0.04),
    # left side (screen right): D, E, F
    ("sl0", (0.744, -0.047, 0.420), (1.116, -0.019, 0.476), 0.65, 0.41, 0.05),
    ("sl1", (0.781, 0.047, 0.160), (1.153, 0.037, 0.067), 0.63, 0.39, 0.05),
    ("sl2", (0.744, 0.093, -0.101), (0.958, 0.037, -0.324), 0.54, 0.35, 0.04),
    # top: A, B, C and a blunt crown tuft
    ("tp1", (-0.651, -0.019, 0.532), (-1.181, -0.056, 0.755), 0.69, 0.43, 0.06),
    ("tp0", (-0.600, -0.093, 0.700), (-0.370, -0.186, 1.205), 0.86, 0.50, 0.16),      # the sheet's big lock: rises on his right and sweeps over
    ("tp3", (0.093, 0.047, 0.848), (0.120, 0.019, 1.120), 0.92, 0.50, 0.05),
    ("tp2", (0.500, -0.037, 0.700), (0.660, -0.074, 1.125), 0.46, 0.40, 0.04),
    # back
    ("bk0", (-0.428, 0.614, 0.420), (-0.651, 1.079, 0.606), 0.69, 0.43, 0.06),
    ("bk1", (0.428, 0.614, 0.420), (0.632, 1.097, 0.550), 0.69, 0.43, 0.06),
    ("bk2", (0.000, 0.800, 0.234), (0.028, 1.265, 0.197), 0.74, 0.45, 0.06),
    ("bk3", (-0.465, 0.688, -0.175), (-0.595, 1.097, -0.417), 0.65, 0.39, 0.05),
    ("bk4", (0.465, 0.688, -0.175), (0.577, 1.097, -0.454), 0.65, 0.39, 0.05),
    ("bk5", (0.000, 0.800, -0.305), (0.000, 1.116, -0.659), 0.69, 0.39, 0.05),
]
for _n, *_r in SPIKES:
    J["hair." + _n] = ("head", tuple(np.array(HEAD_C) + G.nrm(_r[0]) * HEAD_R * 0.97))


# ----------------------------------------------------------------------------------------------------------- shading
def _env_group():
    ng = bpy.data.node_groups.get("T3_ENV")
    if ng: return ng
    ng = bpy.data.node_groups.new("T3_ENV", "ShaderNodeTree")
    for nm, tp in (("Shade", "NodeSocketColor"), ("Size", "NodeSocketFloat"), ("Smooth", "NodeSocketFloat"), ("LineK", "NodeSocketFloat"), ("Ink", "NodeSocketColor"), ("Gain", "NodeSocketFloat"), ("LineE", "NodeSocketFloat")):
        ng.interface.new_socket(nm, in_out="OUTPUT", socket_type=tp)
    out = ng.nodes.new("NodeGroupOutput")
    sh = ng.nodes.new("ShaderNodeRGB"); sh.name = "shade"; sh.outputs[0].default_value = (0.46, 0.44, 0.74, 1)
    ink = ng.nodes.new("ShaderNodeRGB"); ink.name = "ink"; ink.outputs[0].default_value = INK + (1,)
    for nm, v in (("size", 0.85), ("smooth", 0.02), ("line_k", 0.001), ("gain", 1.0), ("line_e", 1.0)):
        n = ng.nodes.new("ShaderNodeValue"); n.name = nm; n.outputs[0].default_value = v
    L = ng.links.new
    L(sh.outputs[0], out.inputs["Shade"]); L(ng.nodes["size"].outputs[0], out.inputs["Size"]); L(ng.nodes["smooth"].outputs[0], out.inputs["Smooth"])
    L(ng.nodes["line_k"].outputs[0], out.inputs["LineK"]); L(ink.outputs[0], out.inputs["Ink"]); L(ng.nodes["gain"].outputs[0], out.inputs["Gain"])
    L(ng.nodes["line_e"].outputs[0], out.inputs["LineE"])
    _toon_gain(ng)
    return ng


def _toon_gain(ng):
    """Cycles normalises the Toon BSDF over its cone (1 / (2 pi (1 - cos a))), so a wider lit band is dimmer. The gain undoes
    that: a light of irradiance pi gives exactly the base colour in the lit tone, whatever the band size."""
    a = (ng.nodes["size"].outputs[0].default_value + ng.nodes["smooth"].outputs[0].default_value) * math.pi / 2
    ng.nodes["gain"].outputs[0].default_value = 2.0 * (1.0 - math.cos(min(a, math.pi / 2)))


def set_env(shade=None, size=None, smooth=None, ink=None):
    """scene-wide toon response: shade = RGB multiplier of the base colour where no light reaches (the blue-violet band),
    size / smooth = the Toon BSDF terminator (0..1), ink = outline colour."""
    ng = _env_group()
    if shade is not None: ng.nodes["shade"].outputs[0].default_value = tuple(shade)[:3] + (1,)
    if ink is not None: ng.nodes["ink"].outputs[0].default_value = tuple(ink)[:3] + (1,)
    if size is not None: ng.nodes["size"].outputs[0].default_value = size
    if smooth is not None: ng.nodes["smooth"].outputs[0].default_value = smooth
    _toon_gain(ng)


def _toon_tree(mat, col_socket_fn):
    """lit = colour * (1 - shade) through a Toon BSDF + colour * shade as emission: two flat tones, rims from any light."""
    mat.use_nodes = True
    nt = mat.node_tree; nt.nodes.clear(); N = nt.nodes.new; L = nt.links.new
    out = N("ShaderNodeOutputMaterial")
    env = N("ShaderNodeGroup"); env.node_tree = _env_group()
    col = col_socket_fn(nt, env)
    inv = N("ShaderNodeVectorMath"); inv.operation = "SUBTRACT"; inv.inputs[0].default_value = (1, 1, 1); L(env.outputs["Shade"], inv.inputs[1])
    lit0 = N("ShaderNodeVectorMath"); lit0.operation = "MULTIPLY"; L(col, lit0.inputs[0]); L(inv.outputs[0], lit0.inputs[1])
    lit = N("ShaderNodeVectorMath"); lit.operation = "SCALE"; L(lit0.outputs[0], lit.inputs[0]); L(env.outputs["Gain"], lit.inputs["Scale"])
    amb = N("ShaderNodeVectorMath"); amb.operation = "MULTIPLY"; L(col, amb.inputs[0]); L(env.outputs["Shade"], amb.inputs[1])
    toon = N("ShaderNodeBsdfToon"); toon.component = "DIFFUSE"
    L(lit.outputs[0], toon.inputs["Color"]); L(env.outputs["Size"], toon.inputs["Size"]); L(env.outputs["Smooth"], toon.inputs["Smooth"])
    em = N("ShaderNodeEmission"); L(amb.outputs[0], em.inputs["Color"]); em.inputs["Strength"].default_value = 1.0
    add = N("ShaderNodeAddShader"); L(toon.outputs[0], add.inputs[0]); L(em.outputs[0], add.inputs[1])
    L(add.outputs[0], out.inputs["Surface"])
    return nt


def mat_flat(name="T3_flat"):
    m = bpy.data.materials.get(name)
    if m: return m
    m = bpy.data.materials.new(name)
    def col(nt, env):
        a = nt.nodes.new("ShaderNodeAttribute"); a.attribute_name = "col"; return a.outputs["Color"]
    _toon_tree(m, col); return m


def _line_mask(nt, env, sdf_socket, rng, inv_scale):
    """SDF (1 at the line centre, 0 at `rng` metres) -> 0..1 ink mask of even screen width (half width = depth * LineK)."""
    N = nt.nodes.new; L = nt.links.new
    cam = N("ShaderNodeCameraData")
    dp = N("ShaderNodeMath"); dp.operation = "MULTIPLY"; L(cam.outputs["View Z Depth"], dp.inputs[0]); dp.inputs[1].default_value = inv_scale; dp.name = "inv_scale"   # depth in model metres
    pw = N("ShaderNodeMath"); pw.operation = "POWER"; L(dp.outputs[0], pw.inputs[0]); L(env.outputs["LineE"], pw.inputs[1])
    hw2 = N("ShaderNodeMath"); hw2.operation = "MULTIPLY"; L(pw.outputs[0], hw2.inputs[0]); L(env.outputs["LineK"], hw2.inputs[1])
    cl = N("ShaderNodeClamp"); L(hw2.outputs[0], cl.inputs["Value"]); cl.inputs["Min"].default_value = 0.0012; cl.inputs["Max"].default_value = 0.008
    d = N("ShaderNodeMath"); d.operation = "MULTIPLY_ADD"; L(sdf_socket, d.inputs[0]); d.inputs[1].default_value = -rng; d.inputs[2].default_value = rng   # metres from the line
    lo = N("ShaderNodeMath"); lo.operation = "MULTIPLY"; L(cl.outputs[0], lo.inputs[0]); lo.inputs[1].default_value = 0.72
    hi = N("ShaderNodeMath"); hi.operation = "MULTIPLY"; L(cl.outputs[0], hi.inputs[0]); hi.inputs[1].default_value = 1.28
    mr = N("ShaderNodeMapRange"); mr.interpolation_type = "SMOOTHSTEP"
    L(d.outputs[0], mr.inputs["Value"]); L(lo.outputs[0], mr.inputs["From Min"]); L(hi.outputs[0], mr.inputs["From Max"])
    mr.inputs["To Min"].default_value = 1.0; mr.inputs["To Max"].default_value = 0.0
    return mr.outputs["Result"]


def mat_tex(name, image_path, sdf_range=None, inv_scale=1.0):
    """textured toon material; with sdf_range the image alpha is a distance field of the drawn lines."""
    m = bpy.data.materials.new(name)
    def col(nt, env):
        N = nt.nodes.new; L = nt.links.new
        t = N("ShaderNodeTexImage"); t.image = bpy.data.images.load(image_path, check_existing=True); t.interpolation = "Cubic"; t.extension = "EXTEND"
        t.image.alpha_mode = "CHANNEL_PACKED"
        if not t.image.packed_file: t.image.pack()            # keep the pixels in memory: a reload must not depend on the file
        if sdf_range is None: return t.outputs["Color"]
        mask = _line_mask(nt, env, t.outputs["Alpha"], sdf_range, inv_scale)
        mx = N("ShaderNodeMix"); mx.data_type = "RGBA"; L(mask, mx.inputs[0]); L(t.outputs["Color"], mx.inputs[6]); L(env.outputs["Ink"], mx.inputs[7])
        return mx.outputs[2]
    _toon_tree(m, col); return m


def mat_head(name, proj_obj, radius, color=None, face_path=None):       # cast: color (linear RGB) = another skin, face_path = that character's first decal; defaults = Kong
    """head colour + the face decal projected along the -Y axis of `proj_obj` (an empty at the head centre).

    The head is NOT shaded by the lights: a two-tone terminator or a cast shadow across the face reads as a two-coloured mask.
    It is one flat tone = what the toon shader gives in full key light, colour * ((1 - shade) * key + shade), with `key` =
    key colour * irradiance / pi (node "key", set by set_key / Actor.frame). Volume comes from one soft, narrow crescent of
    the shade tone on the rim away from the key (node "rim_dir" = that direction in the view plane, world space; HEAD_RIM =
    width, softness and depth). The crescent's inner edge stays outside the stubble ring (0.935 R) for HEAD_RIM["o"] +
    HEAD_RIM["s"] <= 0.06, so it never crosses an eye, a brow, the mouth or the stubble."""
    m = bpy.data.materials.new(name)
    def col(nt, env):
        N = nt.nodes.new; L = nt.links.new
        tc = N("ShaderNodeTexCoord"); tc.object = proj_obj
        sep = N("ShaderNodeSeparateXYZ"); L(tc.outputs["Object"], sep.inputs[0])
        u = N("ShaderNodeMath"); u.operation = "MULTIPLY_ADD"; L(sep.outputs["X"], u.inputs[0]); u.inputs[1].default_value = 0.5 / radius; u.inputs[2].default_value = 0.5
        v = N("ShaderNodeMath"); v.operation = "MULTIPLY_ADD"; L(sep.outputs["Z"], v.inputs[0]); v.inputs[1].default_value = 0.5 / radius; v.inputs[2].default_value = 0.5
        cmb = N("ShaderNodeCombineXYZ"); L(u.outputs[0], cmb.inputs["X"]); L(v.outputs[0], cmb.inputs["Y"])
        t = N("ShaderNodeTexImage"); t.name = "face"; t.interpolation = "Cubic"; t.extension = "CLIP"
        t.image = bpy.data.images.load(face_path or FACE.face_png(), check_existing=True); t.image.alpha_mode = "CHANNEL_PACKED"
        L(cmb.outputs[0], t.inputs["Vector"])
        fr = N("ShaderNodeMapRange"); fr.interpolation_type = "SMOOTHSTEP"; L(sep.outputs["Y"], fr.inputs["Value"])
        fr.inputs["From Min"].default_value = -0.10 * radius; fr.inputs["From Max"].default_value = -0.02 * radius
        fr.inputs["To Min"].default_value = 1.0; fr.inputs["To Max"].default_value = 0.0
        a0 = N("ShaderNodeMath"); a0.operation = "MULTIPLY"; L(t.outputs["Alpha"], a0.inputs[0]); L(fr.outputs["Result"], a0.inputs[1])
        # features fade out before they reach the silhouette (no half eye hanging on the edge of the head in side views)
        geo = N("ShaderNodeNewGeometry"); nv = N("ShaderNodeVectorMath"); nv.operation = "DOT_PRODUCT"
        L(geo.outputs["Normal"], nv.inputs[0]); L(geo.outputs["Incoming"], nv.inputs[1])
        ef = N("ShaderNodeMapRange"); ef.interpolation_type = "SMOOTHSTEP"; ef.name = "edge_fade"; L(nv.outputs["Value"], ef.inputs["Value"])
        ef.inputs["From Min"].default_value = 0.10; ef.inputs["From Max"].default_value = 0.30
        # ... except the jaw stubble (decal radius > 0.845): it is a rim feature on the sheet and stays painted on the sphere
        rr = N("ShaderNodeVectorMath"); rr.operation = "LENGTH"; cxz = N("ShaderNodeCombineXYZ"); L(sep.outputs["X"], cxz.inputs["X"]); L(sep.outputs["Z"], cxz.inputs["Y"]); L(cxz.outputs[0], rr.inputs[0])
        st = N("ShaderNodeMath"); st.operation = "GREATER_THAN"; L(rr.outputs["Value"], st.inputs[0]); st.inputs[1].default_value = 0.845 * radius
        mxf = N("ShaderNodeMath"); mxf.operation = "MAXIMUM"; L(ef.outputs["Result"], mxf.inputs[0]); L(st.outputs[0], mxf.inputs[1])
        a = N("ShaderNodeMath"); a.operation = "MULTIPLY"; L(a0.outputs[0], a.inputs[0]); L(mxf.outputs[0], a.inputs[1])
        base = N("ShaderNodeRGB"); base.outputs[0].default_value = tuple(color or C_HEAD)[:3] + (1,)
        mx = N("ShaderNodeMix"); mx.data_type = "RGBA"; L(a.outputs[0], mx.inputs[0]); L(base.outputs[0], mx.inputs[6]); L(t.outputs["Color"], mx.inputs[7])
        return mx.outputs[2]
    return _head_tree(m, col)


HEAD_RIM = dict(o=0.045, s=0.015, depth=0.85)      # crescent width at the far rim (head radii), softness of its inner edge, how far it goes to the shade tone


def _head_tree(mat, col_socket_fn):
    mat.use_nodes = True
    nt = mat.node_tree; nt.nodes.clear(); N = nt.nodes.new; L = nt.links.new
    out = N("ShaderNodeOutputMaterial"); env = N("ShaderNodeGroup"); env.node_tree = _env_group()
    col = col_socket_fn(nt, env)
    key = N("ShaderNodeRGB"); key.name = "key"; key.outputs[0].default_value = (1, 1, 1, 1)
    inv = N("ShaderNodeVectorMath"); inv.operation = "SUBTRACT"; inv.inputs[0].default_value = (1, 1, 1); L(env.outputs["Shade"], inv.inputs[1])
    kl = N("ShaderNodeVectorMath"); kl.operation = "MULTIPLY"; L(inv.outputs[0], kl.inputs[0]); L(key.outputs[0], kl.inputs[1])
    lv = N("ShaderNodeVectorMath"); lv.operation = "ADD"; L(kl.outputs[0], lv.inputs[0]); L(env.outputs["Shade"], lv.inputs[1])        # lit level
    # crescent: d = | N_perp + o * b |, N_perp = the normal's part across the view axis = the point's place on the head disc
    geo = N("ShaderNodeNewGeometry")
    nv = N("ShaderNodeVectorMath"); nv.operation = "DOT_PRODUCT"; L(geo.outputs["Normal"], nv.inputs[0]); L(geo.outputs["Incoming"], nv.inputs[1])
    ax = N("ShaderNodeVectorMath"); ax.operation = "SCALE"; L(geo.outputs["Incoming"], ax.inputs[0]); L(nv.outputs["Value"], ax.inputs["Scale"])
    npv = N("ShaderNodeVectorMath"); npv.operation = "SUBTRACT"; L(geo.outputs["Normal"], npv.inputs[0]); L(ax.outputs[0], npv.inputs[1])
    rd = N("ShaderNodeCombineXYZ"); rd.name = "rim_dir"; rd.inputs[0].default_value = HEAD_RIM["o"]; rd.inputs[1].default_value = 0.0; rd.inputs[2].default_value = 0.0   # o * b
    sm = N("ShaderNodeVectorMath"); sm.operation = "ADD"; L(npv.outputs[0], sm.inputs[0]); L(rd.outputs[0], sm.inputs[1])
    ln = N("ShaderNodeVectorMath"); ln.operation = "LENGTH"; L(sm.outputs[0], ln.inputs[0])
    mr = N("ShaderNodeMapRange"); mr.interpolation_type = "SMOOTHSTEP"; mr.name = "rim"; L(ln.outputs["Value"], mr.inputs["Value"])
    mr.inputs["From Min"].default_value = 1.0 - HEAD_RIM["s"]; mr.inputs["From Max"].default_value = 1.0 + HEAD_RIM["o"] * 0.6
    mr.inputs["To Min"].default_value = 0.0; mr.inputs["To Max"].default_value = HEAD_RIM["depth"]
    lvl = N("ShaderNodeMix"); lvl.data_type = "RGBA"; L(mr.outputs["Result"], lvl.inputs[0]); L(lv.outputs[0], lvl.inputs[6]); L(env.outputs["Shade"], lvl.inputs[7])
    fin = N("ShaderNodeVectorMath"); fin.operation = "MULTIPLY"; L(col, fin.inputs[0]); L(lvl.outputs[2], fin.inputs[1])
    em = N("ShaderNodeEmission"); L(fin.outputs[0], em.inputs["Color"]); em.inputs["Strength"].default_value = 1.0
    L(em.outputs[0], out.inputs["Surface"])
    return mat


def set_key(actor, direction=None, energy=math.pi, color=(1.0, 1.0, 1.0)):
    """tell an actor its key light: `direction` = the way the light travels (world), energy = irradiance (a sun's strength;
    pi = the base colour), colour. The head's flat tone and its rim crescent follow it. Call it before T3.sync when the key
    moves; without it the actor uses the scene's sun named "key" (the proof studio), else white light from the camera's upper left."""
    actor.key = dict(dir=(Vector(direction).normalized() if direction is not None else None), level=tuple(c * energy / math.pi for c in color))


def mat_ink():
    m = bpy.data.materials.get("T3_INK")
    if m: return m
    m = bpy.data.materials.new("T3_INK"); m.use_nodes = True
    nt = m.node_tree; nt.nodes.clear(); N = nt.nodes.new; L = nt.links.new
    out = N("ShaderNodeOutputMaterial"); env = N("ShaderNodeGroup"); env.node_tree = _env_group()
    geo = N("ShaderNodeNewGeometry"); lp = N("ShaderNodeLightPath")
    ff = N("ShaderNodeMath"); ff.operation = "SUBTRACT"; ff.inputs[0].default_value = 1.0; L(geo.outputs["Backfacing"], ff.inputs[1])
    vis = N("ShaderNodeMath"); vis.operation = "MULTIPLY"; L(ff.outputs[0], vis.inputs[0]); L(lp.outputs["Is Camera Ray"], vis.inputs[1])
    tr = N("ShaderNodeBsdfTransparent"); em = N("ShaderNodeEmission"); L(env.outputs["Ink"], em.inputs["Color"])
    mx = N("ShaderNodeMixShader"); L(vis.outputs[0], mx.inputs[0]); L(tr.outputs[0], mx.inputs[1]); L(em.outputs[0], mx.inputs[2])
    L(mx.outputs[0], out.inputs["Surface"])
    return m


def outline_group():
    """Geometry Nodes inverted hull: a copy pushed out along the normals by depth * k (even screen thickness), faces flipped, ink."""
    ng = bpy.data.node_groups.get("T3_OUTLINE")
    if ng: return ng
    ng = bpy.data.node_groups.new("T3_OUTLINE", "GeometryNodeTree"); ng.is_modifier = True
    ng.interface.new_socket("Geometry", in_out="INPUT", socket_type="NodeSocketGeometry")
    ng.interface.new_socket("Geometry", in_out="OUTPUT", socket_type="NodeSocketGeometry")
    N = ng.nodes.new; L = ng.links.new
    gi = N("NodeGroupInput"); go = N("NodeGroupOutput")
    cam = N("GeometryNodeInputActiveCamera"); oi = N("GeometryNodeObjectInfo"); oi.transform_space = "RELATIVE"
    L(cam.outputs[0], oi.inputs["Object"])
    rv = N("FunctionNodeRotateVector"); rv.inputs["Vector"].default_value = (0, 0, -1); L(oi.outputs["Rotation"], rv.inputs["Rotation"])
    pos = N("GeometryNodeInputPosition"); nor = N("GeometryNodeInputNormal")
    sub = N("ShaderNodeVectorMath"); sub.operation = "SUBTRACT"; L(pos.outputs[0], sub.inputs[0]); L(oi.outputs["Location"], sub.inputs[1])
    dot = N("ShaderNodeVectorMath"); dot.operation = "DOT_PRODUCT"; L(sub.outputs[0], dot.inputs[0]); L(rv.outputs[0], dot.inputs[1])
    for nm, v in (("k", 0.004), ("tmin", 0.0022), ("tmax", 0.022), ("e", 1.0)):
        n = N("ShaderNodeValue"); n.name = nm; n.outputs[0].default_value = v
    dpos = N("ShaderNodeMath"); dpos.operation = "MAXIMUM"; L(dot.outputs["Value"], dpos.inputs[0]); dpos.inputs[1].default_value = 0.01
    pw = N("ShaderNodeMath"); pw.operation = "POWER"; L(dpos.outputs[0], pw.inputs[0]); L(ng.nodes["e"].outputs[0], pw.inputs[1])
    mul = N("ShaderNodeMath"); mul.operation = "MULTIPLY"; L(pw.outputs[0], mul.inputs[0]); L(ng.nodes["k"].outputs[0], mul.inputs[1])
    cl = N("ShaderNodeClamp"); L(mul.outputs[0], cl.inputs["Value"]); L(ng.nodes["tmin"].outputs[0], cl.inputs["Min"]); L(ng.nodes["tmax"].outputs[0], cl.inputs["Max"])
    ow = N("GeometryNodeInputNamedAttribute"); ow.data_type = "FLOAT"; ow.inputs["Name"].default_value = "ow"
    mw = N("ShaderNodeMath"); mw.operation = "MULTIPLY"; L(cl.outputs[0], mw.inputs[0]); L(ow.outputs["Attribute"], mw.inputs[1])
    sc = N("ShaderNodeVectorMath"); sc.operation = "SCALE"; L(nor.outputs[0], sc.inputs[0]); L(mw.outputs[0], sc.inputs["Scale"])
    sp = N("GeometryNodeSetPosition"); L(gi.outputs[0], sp.inputs["Geometry"]); L(sc.outputs[0], sp.inputs["Offset"])
    fl = N("GeometryNodeFlipFaces"); L(sp.outputs[0], fl.inputs[0])
    sm = N("GeometryNodeSetMaterial"); L(fl.outputs[0], sm.inputs["Geometry"]); sm.inputs["Material"].default_value = mat_ink()
    L(sm.outputs[0], go.inputs[0])
    return ng


def add_hull(ob, arm, coll):
    """the ink shell is its own object (same mesh data, same armature) seen by camera rays only, so shadow rays never have to
    step through it."""
    h = bpy.data.objects.new(ob.name + "_ink", ob.data); coll.objects.link(h); h.parent = arm
    md = h.modifiers.new("arm", "ARMATURE"); md.object = arm; md.use_deform_preserve_volume = ob.modifiers["arm"].use_deform_preserve_volume
    gn = h.modifiers.new("outline", "NODES"); gn.node_group = outline_group()
    h.visible_shadow = False; h.visible_diffuse = False; h.visible_glossy = False; h.visible_transmission = False; h.visible_volume_scatter = False
    return h


def px_per_depth(scene, cam=None):
    """frame height at depth 1 divided by 1280: metres per reference pixel per metre of depth."""
    cam = cam or scene.camera
    fr = cam.data.view_frame(scene=scene)
    h = max(v.y for v in fr) - min(v.y for v in fr); d = abs(fr[0].z)
    return h / d / REF_H


def sync(scene, actors=(), frame=None):
    """call after scene.frame_set(f) and before rendering: outline + drawn-line widths for the active camera, each actor's
    face decal and face cheat for this frame."""
    k = px_per_depth(scene)
    # thickness (model m) = PX * k * depth * (figure px / H0) ** g, figure px = H_TOTAL / (k * depth)  ->  K * depth ** (1 - g)
    g = OUTLINE_GAMMA; K = k ** (1.0 - g) * (H_TOTAL / OUTLINE_H0) ** g
    ng = outline_group(); ng.nodes["k"].outputs[0].default_value = K * OUTLINE_PX; ng.nodes["e"].outputs[0].default_value = 1.0 - g
    env = _env_group(); env.nodes["line_k"].outputs[0].default_value = K * INNER_PX * 0.5; env.nodes["line_e"].outputs[0].default_value = 1.0 - g
    f = scene.frame_current if frame is None else frame
    for a in actors: a.frame(f, scene.camera)


# ---------------------------------------------------------------------------------------------------------- textures
def _sdf_alpha(line_mask, px_m, rng):
    """line mask (uint8, 255 = line centre) -> alpha: 255 at the centre line, 0 at rng metres."""
    import cv2
    inv = (line_mask < 128).astype(np.uint8)
    d = cv2.distanceTransform(inv, cv2.DIST_L2, 5) * px_m
    return np.clip(255.0 * (1.0 - d / rng), 0, 255).astype(np.uint8)


def vest_texture(perim, z0, z1, path):
    """the orange vest unrolled: u = arc length round the chest (0.5 = front centre), v = height z0..z1.
    Colour: orange, one grey-white reflective band, the black RESCUE label. Alpha: distance field of the drawn lines."""
    from PIL import Image, ImageDraw, ImageFont
    rng = 0.02
    if os.path.exists(path): return rng              # never rewritten: other render processes may be reading it
    W = 2048; Hh = int(round((z1 - z0) / perim * W)); px = perim / W
    im = Image.new("RGB", (W, Hh), (236, 128, 32)); d = ImageDraw.Draw(im)
    ln = Image.new("L", (W, Hh), 0); dl = ImageDraw.Draw(ln)
    Y = lambda z: (z1 - z) / (z1 - z0) * Hh
    Xp = lambda x: (0.5 + x / perim) * W                       # x metres to the character's left of the front centre
    # reflective band (sheet: one band, grey with a white lower stripe)
    b0, b1 = 0.932, 0.978
    d.rectangle([0, Y(b1), W, Y(b0)], fill=(196, 198, 200)); d.rectangle([0, Y(b0 + (b1 - b0) * 0.42), W, Y(b0)], fill=(238, 238, 236))
    for z in (b0, b1): dl.line([(0, Y(z)), (W, Y(z))], fill=255, width=1)
    # zip
    lx0, lx1, lz0, lz1 = -0.092, 0.096, 1.040, 1.120
    dl.line([(Xp(0), Y(z1)), (Xp(0), Y(lz1))], fill=255, width=1); dl.line([(Xp(0), Y(lz0)), (Xp(0), Y(z0))], fill=255, width=1)
    # label
    d.rectangle([Xp(lx0), Y(lz1), Xp(lx1), Y(lz0)], fill=(40, 40, 42)); dl.rectangle([Xp(lx0), Y(lz1), Xp(lx1), Y(lz0)], outline=255, width=1)
    fs = int((Y(lz0) - Y(lz1)) * 0.92)
    while True:
        font = ImageFont.truetype(FONT, fs) if FONT else ImageFont.load_default(size=fs); bb = d.textbbox((0, 0), "RESCUE", font=font)
        if bb[2] - bb[0] <= (Xp(lx1) - Xp(lx0)) * 0.90 or fs < 12: break
        fs -= 2
    cx = (Xp(lx0) + Xp(lx1)) / 2; cy = (Y(lz0) + Y(lz1)) / 2
    d.text((cx - (bb[0] + bb[2]) / 2, cy - (bb[1] + bb[3]) / 2), "RESCUE", font=font, fill=(250, 250, 248))
    a = _sdf_alpha(np.asarray(ln), px, rng)
    im.putalpha(Image.fromarray(a)); tmp = path + ".%d.tmp.png" % os.getpid(); im.save(tmp); os.replace(tmp, path)
    return rng


def flag_texture(path):
    from PIL import Image, ImageDraw
    if os.path.exists(path): return
    W, Hh = 256, 176; im = Image.new("RGB", (W, Hh), (250, 250, 248)); d = ImageDraw.Draw(im)
    m = 14; h = Hh - 2 * m
    cols = [(206, 38, 46), (250, 250, 248), (40, 60, 150), (40, 60, 150), (250, 250, 248), (206, 38, 46)]
    for i, c in enumerate(cols):
        d.rectangle([m, m + h * i / 6.0, W - m, m + h * (i + 1) / 6.0], fill=c)
    tmp = path + ".%d.tmp.png" % os.getpid(); im.save(tmp); os.replace(tmp, path)


# ---------------------------------------------------------------------------------------------------------------- math
def E3(p, y, r):
    """degrees: pitch about +X (forward lean / nod down), yaw about +Z (to the character's left), roll about +Y (tilt left)."""
    return Matrix.Rotation(math.radians(y), 3, "Z") @ Matrix.Rotation(math.radians(p), 3, "X") @ Matrix.Rotation(math.radians(r), 3, "Y")


def _frame(d, n):
    """rotation whose -Z is the bone direction d and whose X is the hinge axis n."""
    z = (-Vector(d)).normalized(); x = Vector(n); x = (x - z * x.dot(z)).normalized(); y = z.cross(x)
    return Matrix((x, y, z)).transposed()


def ik2(S, W, l1, l2, pole, arm):
    """two-bone IK. Returns (d1, d2, n, reach_error). `arm` picks the hinge sense (elbows fold forward, knees back)."""
    c = Vector(W) - Vector(S); Lr = c.length; lo = abs(l1 - l2) + 1e-4; hi = (l1 + l2) * 0.9995
    Lc = min(max(Lr, lo), hi); ch = c / Lr if Lr > 1e-9 else Vector((0, 0, -1))
    ca = (l1 * l1 + Lc * Lc - l2 * l2) / (2 * l1 * Lc); ca = max(-1.0, min(1.0, ca)); sa = math.sqrt(max(0.0, 1 - ca * ca))
    p = Vector(pole); p = p - ch * p.dot(ch)
    if p.length < 1e-6:
        p = Vector((0, 1, 0)) - ch * ch.y
        if p.length < 1e-6: p = Vector((1, 0, 0))
    p.normalize()
    d1 = ch * ca + p * sa; Ej = Vector(S) + d1 * l1
    d2 = (Vector(S) + ch * Lc - Ej).normalized()
    n = ch.cross(p) if arm else p.cross(ch)
    return d1, d2, n.normalized(), max(0.0, Lr - hi)


def arm_fk(fwd=0.0, out=8.0, elbow=10.0, twist=0.0, side=1):
    """FK arm spec -> canonical dict(w=wrist rel. shoulder (chest space), pole=elbow direction). Degrees.
    fwd: swing forward, out: away from the body, elbow: flexion, twist: + turns the elbow outward."""
    R = Matrix.Rotation(math.radians(-side * out), 3, "Y") @ Matrix.Rotation(math.radians(-fwd), 3, "X") @ Matrix.Rotation(math.radians(side * twist), 3, "Z")
    d1 = R @ Vector((0, 0, -1)); d2 = R @ (Matrix.Rotation(math.radians(-elbow), 3, "X") @ Vector((0, 0, -1)))
    w = d1 * L_ARM[0] + d2 * L_ARM[1]
    pole = R @ Vector((0, 1, 0))
    return dict(w=tuple(w), pole=tuple(pole), hand=(0.0, 0.0, 0.0))


def lerp(a, b, t):
    if isinstance(a, dict):
        return {k: (lerp(a[k], b[k], t) if k in b else a[k]) for k in a} | {k: b[k] for k in b if k not in a}
    if isinstance(a, (tuple, list)):
        return tuple(lerp(x, y, t) for x, y in zip(a, b))
    if isinstance(a, (int, float)) and not isinstance(a, bool):
        return a + (b - a) * t
    return b if t >= 0.5 else a


def rest_pose():
    return dict(root=(0.0, 0.0, 0.0, 0.0), hips=(0.0, 0.0, 0.0, 0.0, 0.0, 0.0), spine=(0.0, 0.0, 0.0), chest=(0.0, 0.0, 0.0),
                neck=(0.0, 0.0, 0.0), head=(0.0, 0.0, 0.0), shrugL=0.0, shrugR=0.0,
                armL=arm_fk(0, 9, 12, side=1), armR=arm_fk(0, 9, 12, side=-1),
                footL=(STANCE_X, 0.0, 0.0, STANCE_YAW, 0.0), footR=(-STANCE_X, 0.0, 0.0, -STANCE_YAW, 0.0), foot_space="root",
                propL=(0.0, 0.0, 0.0), propR=(0.0, 0.0, 0.0),
                face=dict(expr="determined", mouth=0, blink=0, gaze=(0.0, 0.0)))


HAIR_GAIN, PACK_GAIN = 1.5, 1.25      # how far a hair spike / the pack leans for a given spring lag. Raised from 0.65 / 0.55 when the
                                      # pelvis track was smoothed: the gentler body gave the springs half the kick and the follow-through
                                      # had become too small to see (5 deg peak for the hair, 2.4 deg for the pack)


class Spring:
    """damped follower of a moving point (secondary motion): a spring to the point, a damper to the point's velocity."""

    def __init__(self, hz=3.2, zeta=0.38):
        self.w = 2 * math.pi * hz; self.z = zeta; self.x = None; self.v = Vector((0, 0, 0))

    def step(self, target, dt, sub=6):
        target = Vector(target)
        if self.x is None: self.x = target.copy(); self.prev = target.copy(); return Vector((0, 0, 0))
        h = dt / sub; vt = (target - self.prev) / dt          # the damper acts on the velocity RELATIVE to the target:
        for i in range(sub):                                  # no lag at constant speed, only on accelerations and turns
            tg = self.prev.lerp(target, (i + 1) / sub)
            a = (tg - self.x) * self.w * self.w - (self.v - vt) * 2 * self.z * self.w
            self.v += a * h; self.x += self.v * h
        self.prev = target.copy()
        return self.x - target


# ---------------------------------------------------------------------------------------------------------------- actor
class Actor:
    """armature + skinned toon meshes + pose solver. Subclasses build the meshes (Kong)."""

    def __init__(self, name, height=H_TOTAL, collection=None, joints=None):
        """joints: another rest skeleton with the same bone names (cast/cast3d.py moves the shoulders and hips in x); None = Kong's J."""
        self.name = name; self.scale = height / H_TOTAL
        self.coll = collection or bpy.context.scene.collection
        self.joints = dict(J if joints is None else joints); self.rest = {k: Vector(v[1]) for k, v in self.joints.items()}
        self._arm(); self.objects = []; self.hulls = []; self.props = {}
        self.springs = {}; self.faces = {}; self.Dlog = {}; self.reach = {}; self._q = {}
        self.face_cheat = 0.50                # v1: 0.38 (at a 45 deg head turn the far brow and the mouth were on the edge of the disc)
        self.key = None; self.grip = {}
        self.fps = 24.0

    # -------------------------------------------------------------------------------------------------- armature
    def _arm(self):
        ad = bpy.data.armatures.new(self.name + "_rig"); ob = bpy.data.objects.new(self.name + "_rig", ad)
        self.coll.objects.link(ob); self.arm = ob; ob.scale = (self.scale,) * 3
        bpy.context.view_layer.objects.active = ob
        bpy.ops.object.mode_set(mode="EDIT")
        eb = {}
        for nm, (par, pos) in self.joints.items():
            b = ad.edit_bones.new(nm); b.head = pos; b.tail = (pos[0], pos[1], pos[2] + 0.08); b.roll = 0.0
            eb[nm] = b
        for nm, (par, pos) in self.joints.items():
            if par: eb[nm].parent = eb[par]; eb[nm].use_connect = False
        bpy.ops.object.mode_set(mode="OBJECT")
        self.restM = {}; self.relM = {}
        for nm, (par, pos) in self.joints.items():
            b = ad.bones[nm]; self.restM[nm] = b.matrix_local.copy()
        for nm, (par, pos) in self.joints.items():
            self.relM[nm] = (self.restM[par].inverted() @ self.restM[nm]).inverted() if par else self.restM[nm].inverted()
        for pb in ob.pose.bones: pb.rotation_mode = "QUATERNION"
        ob.show_in_front = False

    def place(self, loc=(0, 0, 0), rot_z=0.0):
        """static placement of the whole rig (scene units); motion goes through the pose `root`."""
        self.arm.location = loc; self.arm.rotation_euler = (0, 0, math.radians(rot_z))

    def _skin(self, ob):
        ob.parent = self.arm
        md = ob.modifiers.new("arm", "ARMATURE"); md.object = self.arm; md.use_deform_preserve_volume = True
        self.objects.append(ob); h = add_hull(ob, self.arm, self.coll); self.objects.append(h); self.hulls.append(h)
        return ob

    # ------------------------------------------------------------------------------------------------------ solve
    def solve(self, P, dt=None):
        """pose dict -> {bone: skinning matrix D (rest -> posed, model space)}. Pure math; springs advance when dt is given."""
        r = self.rest; D = {}; Rw = {}; Pw = {}
        def put(n, R, p):
            Rw[n] = R; Pw[n] = Vector(p)
            D[n] = Matrix.Translation(p) @ R.to_4x4() @ Matrix.Translation(-r[n])
        x, y, z, yaw = P["root"]; Rr = E3(0, yaw, 0); pr = Vector((x, y, z)); put("root", Rr, pr)
        h = P["hips"]; ph = pr + Rr @ (r["hips"] + Vector(h[:3])); Rh = Rr @ E3(*h[3:6]); put("hips", Rh, ph)
        def child(n, par, e, off=(0, 0, 0)):
            R = Rw[par] @ E3(*e); p = Pw[par] + Rw[par] @ (r[n] - r[par] + Vector(off)); put(n, R, p); return R, p
        child("spine", "hips", P["spine"]); Rc, pc = child("chest", "spine", P["chest"])
        child("neck", "chest", P["neck"]); Rhd, phd = child("head", "neck", P["head"])
        self.reach = {}
        for s, sx, arm in (("L", 1, P["armL"]), ("R", -1, P["armR"])):
            Rs, S = child("shoulder." + s, "chest", (0, 0, 0), (0, 0, P.get("shrug" + s, 0.0)))
            W = S + Rc @ Vector(arm["w"]); pole = Rc @ Vector(arm["pole"])
            st = float(P.get("stretch" + s, 1.0)); l2 = L_ARM[1] * st            # forearm stretch (a 2D cheat: the phone at the ear of a head this big)
            d1, d2, n, err = ik2(S, W, L_ARM[0], l2, pole, True)
            R1 = _frame(d1, n); R2 = _frame(d2, n)
            put("upper_arm." + s, R1, S); Ej = S + d1 * L_ARM[0]; put("forearm." + s, R2, Ej)
            if abs(st - 1.0) > 1e-6: D["forearm." + s] = Matrix.Translation(Ej) @ (R2 @ Matrix.Diagonal((1.0, 1.0, st))).to_4x4() @ Matrix.Translation(-r["forearm." + s])
            Wj = Ej + d2 * l2; Rhand = R2 @ E3(*arm.get("hand", (0, 0, 0)))
            hw = float(arm.get("hw", 0.0))
            if hw > 1e-6 and "habs" in arm:                                       # hand orientation given in chest space (weight hw): the hand holds a prop against the head
                qa = Quaternion(arm["habs"]); qa.normalize(); Rhand = Rhand.to_quaternion().slerp((Rc.to_quaternion() @ qa), min(1.0, hw)).to_matrix()
            put("hand." + s, Rhand, Wj)
            put("prop." + s, Rhand @ E3(*P.get("prop" + s, (0, 0, 0))), Wj + Rhand @ (r["prop." + s] - r["hand." + s] + Vector(P.get("propoff" + s, (0, 0, 0)))))
            c1, c2 = P.get("fing" + s, getattr(self, "grip", {}).get(s, FING_RELAX))
            Rf1 = Rhand @ Matrix.Rotation(math.radians(sx * c1), 3, "Y"); pf1 = Wj + Rhand @ (r["fing1." + s] - r["hand." + s]); put("fing1." + s, Rf1, pf1)
            put("fing2." + s, Rf1 @ Matrix.Rotation(math.radians(sx * c2), 3, "Y"), pf1 + Rf1 @ (r["fing2." + s] - r["fing1." + s]))
        world = P.get("foot_space", "world") == "world"
        for s, sx in (("L", 1), ("R", -1)):
            fx, fy, fz, fyaw, fpitch = P["foot" + s]
            pf = Vector((fx, fy, fz)); Rf_yaw = E3(0, fyaw, 0)
            if not world: pf = pr + Rr @ pf; Rf_yaw = Rr @ Rf_yaw
            Rf = Rf_yaw @ Matrix.Rotation(math.radians(fpitch), 3, "X")
            piv = Vector((0, TOE_Y if fpitch > 0 else HEEL_Y, 0)); a0 = Vector((0, 0, AN_Z))
            ankle = pf + Rf_yaw @ piv + Rf @ (a0 - piv)
            Hj = ph + Rh @ (r["thigh." + s] - r["hips"])
            fwd = (Rf_yaw @ Vector((0, -1, 0))) * 0.6 + (Rh @ Vector((0, -1, 0))) * 0.4 + (Rh @ Vector((sx, 0, 0))) * 0.06
            d1, d2, n, err = ik2(Hj, ankle, L_LEG[0], L_LEG[1], fwd, False)
            self.reach[s] = err
            put("thigh." + s, _frame(d1, n), Hj); Kj = Hj + d1 * L_LEG[0]; put("shin." + s, _frame(d2, n), Kj)
            pfoot = Kj + d2 * L_LEG[1]; put("foot." + s, Rf, pfoot)
            # toe cap: bends at the ball of the foot so that its tip never goes under the floor (heel-off, toe-off, early swing)
            tp = fpitch
            if fpitch > 0: tp = min(fpitch, math.degrees(math.asin(max(0.0, min(1.0, (fz * 0.5 + 0.001) / TOE_LEN)))))   # the tip rises half as fast as the ball: it lifts off at once, it does not drag
            Rt = Rf_yaw @ Matrix.Rotation(math.radians(tp), 3, "X")
            put("toe." + s, Rt, pfoot + Rf @ (r["toe." + s] - r["foot." + s]))
        # secondary: backpack (pendulum from the shoulders) and hair spikes (each tip follows with a damped spring)
        pk_rest = r["pack"]; com0 = Vector((0, 0.19, 1.02))
        pk_p = pc + Rc @ (pk_rest - r["chest"]); com_t = pk_p + Rc @ (com0 - pk_rest)
        Rp = Rc; off = Vector((0, 0, 0))
        if dt is not None:
            sp = self.springs.setdefault("pack", Spring(2.6, 0.33)); lag = Rc.inverted() @ sp.step(com_t, dt)
            L0 = (com0 - pk_rest).length
            rx = max(-7.0, min(7.0, math.degrees(lag.y / L0) * PACK_GAIN)); ry = max(-6.0, min(6.0, math.degrees(lag.x / L0) * PACK_GAIN))
            Rp = Rc @ E3(-rx, 0, ry); off = Vector((0, 0, max(-0.012, min(0.012, lag.z * 0.5))))
        put("pack", Rp, pk_p + Rc @ off)
        hc = Vector(HEAD_C)
        for nm, bdir, tip, *_ in SPIKES:
            bn = "hair." + nm; base = r[bn]; tip0 = hc + Vector(tip) * HEAD_R
            pb = phd + Rhd @ (base - r["head"]); R = Rhd
            if dt is not None:
                tw = phd + Rhd @ (tip0 - r["head"])
                sp = self.springs.setdefault(bn, Spring(4.2 + 0.5 * math.sin(len(nm) + ord(nm[-1])), 0.36))
                lag = Rhd.inverted() @ sp.step(tw, dt)
                d = tip0 - base; Ld = max(d.length, 0.06); dn = d.normalized()
                lp = lag - dn * lag.dot(dn)
                if lp.length > 1e-6:
                    ang = max(-0.30, min(0.30, math.atan2(lp.length * HAIR_GAIN, Ld)))
                    R = Rhd @ Matrix.Rotation(ang, 3, dn.cross(lp).normalized())
            put(bn, R, pb)
        self.Rw = Rw; self.Pw = Pw
        return D

    def apply(self, D, frame=None):
        """write the skinning matrices to the pose bones (and key them at `frame`)."""
        pose = {n: D[n] @ self.restM[n] for n in D}
        for pb in self.arm.pose.bones:
            n = pb.name; par = self.joints[n][0]
            B = self.relM[n] @ ((pose[par].inverted() @ pose[n]) if par else pose[n])
            loc, q, sc = B.decompose()
            pq = self._q.get(n)
            if pq is not None and pq.dot(q) < 0: q.negate()
            self._q[n] = q.copy()
            pb.location = loc; pb.rotation_quaternion = q
            stretchy = n.startswith("forearm.")
            if stretchy: pb.scale = sc
            if frame is not None:
                pb.keyframe_insert("location", frame=frame); pb.keyframe_insert("rotation_quaternion", frame=frame)
                if stretchy: pb.keyframe_insert("scale", frame=frame)

    def pose(self, P, frame=None):
        """immediate pose (stills): no springs."""
        D = self.solve(P); self.apply(D, frame)
        f = bpy.context.scene.frame_current if frame is None else frame
        self.faces[f] = dict(P.get("face", {})); self.Dlog[f] = D
        return D

    def bake(self, pose_fn, f0, f1, fps=24.0, pre=12, sub=2):
        """key every 1 / sub frame from f0-1 to f1+1 from pose_fn(t), t = (f - f0) / fps. Springs warm up `pre` frames before
        f0. Linear keys: motion-blur sub-frames interpolate between neighbouring keys, and with sub = 2 a planted foot stays
        within a fraction of a millimetre inside the shutter (one key per frame let it wander by up to 3.5 mm)."""
        self.fps = fps; self.springs = {}; self._q = {}
        try: bpy.context.preferences.edit.keyframe_new_interpolation_type = "LINEAR"
        except Exception: pass
        if self.arm.animation_data: self.arm.animation_data_clear()
        self.faces = {}; self.Dlog = {}; self.reach_log = {}
        for i in range((f0 - 1 - pre) * sub, (f1 + 1) * sub + 1):
            f = i / float(sub)
            P = pose_fn((f - f0) / fps)
            D = self.solve(P, dt=1.0 / (fps * sub))
            if f >= f0 - 1:
                self.apply(D, frame=f)
                if i % sub == 0:
                    fi = i // sub; self.faces[fi] = dict(P.get("face", {})); self.Dlog[fi] = D; self.reach_log[fi] = dict(self.reach)
        return self

    # ------------------------------------------------------------------------------------------------- per frame
    def set_face(self, expr="determined", mouth=0, blink=0, gaze=(0.0, 0.0)):
        fp = (getattr(self, "face_fn", None) or FACE.face_png)(expr, mouth, blink, gaze)      # face_fn: a cast member's own decal set (cast/cast_face.py)
        self.mat_head.node_tree.nodes["face"].image = bpy.data.images.load(fp, check_existing=True)
        self.mat_head.node_tree.nodes["face"].image.alpha_mode = "CHANNEL_PACKED"

    def frame(self, f, cam=None):
        """face decal of frame f and the face cheat toward the camera (the decal turns less than the skull up to ~60 deg)."""
        fc = self.faces.get(f) or self.faces.get(max([k for k in self.faces if k <= f], default=None)) if self.faces else None
        if fc: self.set_face(**fc)
        if cam is None or not hasattr(self, "face_proj"): return
        D = self.Dlog.get(f)
        if D is None: return
        Mh = self.arm.matrix_world @ D["head"]
        c = (Mh.inverted() @ cam.matrix_world.translation) - Vector(HEAD_C)
        self.face_proj.rotation_quaternion = self.cheat_quat(c)
        self._head_light(cam, Mh @ Vector(HEAD_C))

    def _head_light(self, cam, hc):
        """the head's flat tone (key colour and level) and the direction of its rim crescent: the side away from the key, in
        the view plane."""
        if not hasattr(self, "mat_head"): return
        key = self.key
        if key is None:
            ko = bpy.data.objects.get("key")
            if ko is not None and ko.type == "LIGHT" and ko.data.type == "SUN":
                key = dict(dir=(ko.matrix_world.to_3x3() @ Vector((0, 0, -1))).normalized(), level=tuple(c * ko.data.energy / math.pi for c in ko.data.color))
            else: key = dict(dir=None, level=(1.0, 1.0, 1.0))
        v = (hc - cam.matrix_world.translation).normalized()
        Rc = cam.matrix_world.to_3x3(); kd = key["dir"]
        if kd is None: kd = (Rc @ Vector((0.6, -0.6, -0.5))).normalized()          # from the camera's upper left
        b = kd - v * kd.dot(v)
        if b.length < 0.12: b = Rc @ Vector((0.7, -0.7, 0.0))                       # key along the lens: the crescent sits lower right
        b.normalize()
        nt = self.mat_head.node_tree
        nt.nodes["key"].outputs[0].default_value = tuple(key["level"])[:3] + (1.0,)
        rd = nt.nodes["rim_dir"]
        for i in range(3): rd.inputs[i].default_value = b[i] * HEAD_RIM["o"]
        mr = nt.nodes["rim"]; mr.inputs["From Min"].default_value = 1.0 - HEAD_RIM["s"]; mr.inputs["From Max"].default_value = 1.0 + HEAD_RIM["o"] * 0.6
        mr.inputs["To Max"].default_value = HEAD_RIM["depth"]

    def cheat_quat(self, c):
        """c = direction to the camera in head space. The decal's forward axis moves from the skull's -Y toward the camera by
        cheat * angle (full up to 60 deg, fading to 0 by 140 deg so the face still leaves at the back)."""
        c = Vector(c)
        if c.length < 1e-6: return Quaternion()
        c.normalize(); f = Vector((0, -1, 0)); th = f.angle(c)
        w = 1.0 - G.smooth01((math.degrees(th) - 60.0) / 80.0)
        d = self.face_cheat * th * w
        ax = f.cross(c)
        if ax.length < 1e-6: return Quaternion()
        return Quaternion(ax.normalized(), d)

    def hide(self, h=True):
        for o in self.objects: o.hide_render = h
        for nm, (o, hand) in self.props.items():
            o.hide_render = h or not o.get("t3_on", True); o["t3_hull"].hide_render = o.hide_render

    def world(self, bone, p_rest, f):
        """world position at baked frame f of a rest-space point carried by `bone` (from the solver's matrices)."""
        return self.arm.matrix_world @ (self.Dlog[f][bone] @ Vector(p_rest))


# ----------------------------------------------------------------------------------------------------------------- Kong
def _torso_ab(z):
    """half width, half depth of the vest at height z."""
    pts = [(0.862, 0.118, 0.074), (0.872, 0.150, 0.100), (0.890, 0.157, 0.106), (0.98, 0.153, 0.104), (1.10, 0.159, 0.108),
           (1.20, 0.161, 0.108), (1.255, 0.150, 0.100), (1.292, 0.112, 0.082), (1.312, 0.066, 0.056)]
    zs = [p[0] for p in pts]
    return float(np.interp(z, zs, [p[1] for p in pts])), float(np.interp(z, zs, [p[2] for p in pts]))

TORSO_P = 2.9
# sleeve: a short tube round the upper arm (length, radius at the shoulder / at the cuff, outward tilt (tan) of its axis).
# v1 was 0.240 / 0.066 / 0.083 / 0.24: a bell as long as the whole upper arm and 17 cm wide at the cuff; with the arm folded
# for the phone it stood out as a flat slab over the chest and hid the forearm and the RESCUE plate
SLV_LEN, SLV_R0, SLV_R1, SLV_TILT = 0.178, 0.057, 0.063, 0.11


def _slv_c(sx, z):
    """sleeve centre line: leans outward from the shoulder."""
    return (sx * (SH_X - 0.012 + (SH_Z - z) * SLV_TILT), 0.0, z)



def _torso_y(x, z, front=True):
    a, b = _torso_ab(z); t = max(0.0, 1.0 - abs(x / a) ** TORSO_P) ** (1.0 / TORSO_P)
    return (-b if front else b) * t


def w_z(z0, z1, lo, hi):
    """weights blending bone lo (below z0) to hi (above z1)."""
    def f(P):
        t = G.smooth01((P[:, 2] - z0) / (z1 - z0)); return {lo: 1 - t, hi: t}
    return f


def w_torso(P):
    z = P[:, 2]
    a = G.smooth01((z - 0.86) / 0.10); b = G.smooth01((z - 1.00) / 0.12)
    return {"hips": 1 - a, "spine": a * (1 - b), "chest": b}


def w_fing(s):
    """finger weights: hand above the knuckle line, fing1 to the middle joint, fing2 below (1.6 cm blends: the fingers bend as tubes)."""
    def f(P):
        z = P[:, 2]
        a = G.smooth01((FING_ZK + 0.008 - z) / 0.016); b = G.smooth01((FING_ZM + 0.008 - z) / 0.016)
        return {"hand." + s: 1 - a, "fing1." + s: a * (1 - b), "fing2." + s: b}
    return f


def w_toe(s):
    """boot weights: the toe cap in front of the ball of the foot follows toe.s, with a 5 cm blend."""
    def f(P):
        t = G.smooth01((TOE_Y + 0.025 - P[:, 1]) / 0.05); return {"foot." + s: 1 - t, "toe." + s: t}
    return f


class Kong(Actor):
    """Kong from the user's first sheet. sleeves = "skin" (the sheet: white stick forearms) or "black" (long black sleeves)."""

    def __init__(self, name="kong", height=H_TOTAL, sleeves="skin", pack=True, collection=None):
        Actor.__init__(self, name, height, collection)
        self.sleeves = sleeves
        os.makedirs(TEX, exist_ok=True)
        self._build(pack)

    def _build(self, pack):
        F = mat_flat(); R = HEAD_R; hc = np.array(HEAD_C)
        # face projector: an empty riding the head bone at the head centre
        e = bpy.data.objects.new(self.name + "_face_proj", None); self.coll.objects.link(e)
        e.parent = self.arm; e.parent_type = "BONE"; e.parent_bone = "head"
        e.matrix_parent_inverse = (self.restM["head"] @ Matrix.Translation((0, self.arm.data.bones["head"].length, 0))).inverted()
        e.location = HEAD_C; e.rotation_mode = "QUATERNION"; self.face_proj = e
        self.mat_head = mat_head(self.name + "_head", e, R)
        # vest texture
        ring = G.sring((0, 0, 0), 0.108, 0.159, G.Y3, -G.X3, 720, TORSO_P)      # rx runs along +Y (depth), ry along -X (width)
        seg = np.linalg.norm(np.roll(ring, -1, 0) - ring, axis=1); perim = float(seg.sum())
        Z0, Z1 = 0.862, 1.312
        vp = os.path.join(TEX, "vest_kong_v3.png"); rng = vest_texture(perim, Z0, Z1, vp)
        fp = os.path.join(TEX, "flag_th_v3.png"); flag_texture(fp)
        m_vest = mat_tex(self.name + "_vest", vp, sdf_range=rng, inv_scale=1.0 / self.scale); m_flag = mat_tex(self.name + "_flag", fp)

        B = G.MeshBuilder(self.name + "_body")
        # ---- head, neck
        B.add(G.sellipsoid(hc, (R, R, R), n=48, k=30), self.mat_head, C_HEAD, {"head": 1})
        B.add(G.sweep([(0, 0.005, 1.27), (0, 0.0, 1.36)], 0.036, 0.036, up=G.Y3, n=14, round0=False, round1=False), F, C_HEAD, w_z(1.28, 1.35, "chest", "head"))
        # ---- torso (vest), unrolled UVs: u by arc length, front centre at 0.5
        n = 48; t = np.linspace(0, 2 * math.pi, n, endpoint=False)
        rr = G.sring((0, 0, 0), 0.108, 0.159, G.Y3, -G.X3, n, TORSO_P)
        sg = np.linalg.norm(np.roll(rr, -1, 0) - rr, axis=1); us = np.concatenate([[0], np.cumsum(sg)]) / sg.sum()
        zs = [0.862, 0.866, 0.872, 0.880, 0.890, 0.92, 0.95, 0.98, 1.02, 1.06, 1.10, 1.15, 1.20, 1.235, 1.255, 1.275, 1.292, 1.304, 1.312]
        rings = [G.sring((0, 0, z), _torso_ab(z)[1], _torso_ab(z)[0], G.Y3, -G.X3, n, TORSO_P) for z in zs]
        vs = [(z - Z0) / (Z1 - Z0) for z in zs]
        B.add(G.loft(np.array(rings), us=us, vs=vs), m_vest, C_ORANGE, w_torso)
        # ---- collar: a band round the neck with two pointed flaps in front
        cr = []; nc = 48
        def t_rad(a, z):                                         # radial extent of the vest in direction a at height z
            aa, bb = _torso_ab(z); cx_, sy_ = abs(math.sin(a)), abs(math.cos(a))
            return 1.0 / ((cx_ / aa) ** TORSO_P + (sy_ / bb) ** TORSO_P) ** (1.0 / TORSO_P)
        for j in range(nc):
            a = 2 * math.pi * j / nc                         # 0 = back, pi = front
            fa = math.degrees(abs((a % (2 * math.pi)) - math.pi))          # angle from the front
            flap = 0.034 + 0.085 * math.exp(-((fa - 30) / 15.0) ** 2) - 0.020 * math.exp(-(fa / 6.0) ** 2)
            dirv = np.array([-math.sin(a), math.cos(a), 0.0])       # a = 0 -> +Y (back), a = pi/2 -> -X
            c0 = np.array([0, 0.002, 1.296]); r0 = 1.0 / math.hypot(dirv[0] / 0.070, dirv[1] / 0.062)
            zb = 1.296 - flap; rb = max(t_rad(a, zb) + 0.012, r0 * 1.15)
            top_in = c0 + dirv * r0 * 0.80 + np.array([0, 0, 0.030]); top_out = c0 + dirv * r0 * 1.02 + np.array([0, 0, 0.036])
            bot_out = np.array([0, 0, zb]) + dirv * rb; bot_in = np.array([0, 0, zb + 0.006]) + dirv * (rb - 0.014)
            cr.append([top_in, top_out, bot_out, bot_in])
        B.add(G.loft(np.array(cr), wrap=True), F, C_ORANGE, {"chest": 1})
        # ---- sleeves, arms, hands
        skin = self.sleeves == "skin"; ar = 0.0215 if skin else 0.031; acol = C_HEAD if skin else C_CHAR
        for s, sx in (("L", 1), ("R", -1)):
            x = sx * SH_X
            zz = np.linspace(SH_Z + 0.022, SH_Z - SLV_LEN, 9)
            rad = np.interp(zz, [SH_Z - SLV_LEN, SH_Z - 0.04, SH_Z + 0.022], [SLV_R1, SLV_R0, 0.056])
            sl = G.sweep([_slv_c(sx, z) for z in zz], rad, rad * 0.96, up=G.Y3, n=24, p=2.3, m=3, round1=False)
            B.add(sl, F, C_ORANGE, {"upper_arm." + s: 1})
            zc = SH_Z - SLV_LEN; c1 = np.array(_slv_c(sx, zc))      # the dark inside of the cuff
            B.add(G.sweep([tuple(c1 + (0, 0, 0.012)), tuple(c1 - (0, 0, 0.0015))], SLV_R1 * 0.86, SLV_R1 * 0.82, up=G.Y3, n=20, round0=False, round1=False), F, C_CUFF, {"upper_arm." + s: 1})
            zz = np.concatenate([np.linspace(SH_Z, EL_Z + 0.07, 5), np.linspace(EL_Z + 0.055, EL_Z - 0.055, 9), np.linspace(EL_Z - 0.07, WR_Z, 5)])
            B.add(G.sweep([(x, 0, z) for z in zz], ar, ar, up=G.Y3, n=14, m=3), F, acol,
                  w_z(EL_Z - 0.05, EL_Z + 0.05, "forearm." + s, "upper_arm." + s))
            hw = {"hand." + s: 1}
            B.add(G.sweep([(x, 0, WR_Z + 0.028), (x, 0, WR_Z - 0.012)], 0.040, 0.043, up=G.Y3, n=16, p=2.3, m=2), F, C_GEAR, hw)       # cuff
            # hand: a palm, four fingers on a two-joint chain (fing1 / fing2: curl by pose key fingL / fingR) and the thumb.
            # v1 was one mitten ellipsoid: a slab in close-ups
            B.add(G.sellipsoid((x, -0.004, 0.735), (0.027, 0.050, 0.047), n=20, k=12, p=2.6, q=2.6), F, C_GEAR, hw)                # palm
            for fi, (fy, fr, fl) in enumerate(((-0.0375, 0.0128, 0.0), (-0.0125, 0.0132, -0.004), (0.0125, 0.0130, 0.0), (0.0365, 0.0118, 0.010))):   # index .. little
                zs_ = np.concatenate([[FING_ZK + 0.016], np.linspace(FING_ZK + 0.008, FING_ZK - 0.008, 5), np.linspace(FING_ZM + 0.008, FING_ZM - 0.008, 5), [FING_ZT + fl]])
                B.add(G.sweep([(x, fy - 0.004, z) for z in zs_], fr, fr, up=G.Y3, n=10, m=3), F, C_GEAR, w_fing(s))
            B.add(G.sweep(G.bezier2((x - sx * 0.008, -0.030, HAND_Z + 0.014), (x - sx * 0.014, -0.068, HAND_Z + 0.006), (x - sx * 0.026, -0.068, HAND_Z - 0.036), 6),
                          0.0165, 0.0165, up=G.X3, n=12, m=3), F, C_GEAR, hw)                                                     # thumb
        # Thai flag patch on the character's right sleeve (screen left from the front)
        a0, a1 = math.radians(190), math.radians(270); zf0, zf1 = SH_Z - SLV_LEN + 0.016, SH_Z - SLV_LEN + 0.124
        def srad(z): return float(np.interp(z, [SH_Z - SLV_LEN, SH_Z - 0.04], [SLV_R1, SLV_R0]))
        pr = []
        for a in np.linspace(a0, a1, 11):
            dv = np.array([math.cos(a), math.sin(a) * 0.96, 0.0])                 # 180 deg = -X (outward), 270 = -Y (front)
            q0 = np.array(_slv_c(-1, zf0)); q1 = np.array(_slv_c(-1, zf1))
            pr.append([q0 + dv * (srad(zf0) - 0.012), q0 + dv * (srad(zf0) + 0.006), q1 + dv * (srad(zf1) + 0.006), q1 + dv * (srad(zf1) - 0.012)])
        pv, pf, puv = G.loft(np.array(pr))
        def flag_uv(P):
            cxz = np.array([_slv_c(-1, z)[0] for z in P[:, 2]])
            ang = np.arctan2(P[:, 1], P[:, 0] - cxz) % (2 * math.pi)
            return np.stack([np.clip((ang - a0) / (a1 - a0), 0, 1), np.clip((P[:, 2] - zf0) / (zf1 - zf0), 0, 1)], 1)
        fuv = flag_uv(pv); puv = [tuple((float(fuv[i][0]), float(fuv[i][1])) for i in f) for f in pf]
        B.add((pv, pf, puv), m_flag, (1, 1, 1), {"upper_arm.R": 1}, ow=0.7)
        # ---- pelvis, legs, pockets, belt
        B.add(G.sellipsoid((0, 0, 0.800), (0.150, 0.100, 0.105), n=32, k=14, p=2.8, q=2.5), F, C_CHAR, {"hips": 1})
        for s, sx in (("L", 1), ("R", -1)):
            x = sx * HIP_X
            zz = np.concatenate([np.linspace(HIP_Z, KN_Z + 0.09, 6), np.linspace(KN_Z + 0.075, KN_Z - 0.075, 11), np.linspace(KN_Z - 0.09, 0.19, 5)])
            rx = np.interp(zz, [0.19, KN_Z, HIP_Z], [0.060, 0.064, 0.071]); ry = np.interp(zz, [0.19, KN_Z, HIP_Z], [0.064, 0.068, 0.078])
            B.add(G.sweep([(x, 0, z) for z in zz], rx, ry, up=G.Y3, n=22, m=4), F, C_CHAR, w_z(KN_Z - 0.07, KN_Z + 0.07, "shin." + s, "thigh." + s))
            B.add(G.sellipsoid((x + sx * 0.062, 0.004, 0.615), (0.026, 0.060, 0.070), n=18, k=10, p=3.5, q=3.5), F, C_CHAR, {"thigh." + s: 1})    # cargo pocket
            B.add(G.sellipsoid((x + sx * 0.066, 0.004, 0.668), (0.026, 0.064, 0.024), n=18, k=8, p=3.5, q=3.0), F, C_CHAR, {"thigh." + s: 1})     # its flap
            # boot: shaft, foot, sole
            zz = np.linspace(0.285, 0.05, 9)
            B.add(G.sweep([(x, 0.006, z) for z in zz], np.interp(zz, [0.05, 0.285], [0.076, 0.078]), np.interp(zz, [0.05, 0.285], [0.084, 0.084]), up=G.Y3, n=22, m=3, round1=False),
                  F, C_GEAR, w_z(0.07, 0.15, "foot." + s, "shin." + s))
            B.add(G.sweep([(x, 0.006, 0.292), (x, 0.006, 0.262)], 0.085, 0.091, up=G.Y3, n=22, p=2.2, m=2), F, C_GEAR, {"shin." + s: 1})      # boot top band
            ys = np.array([0.100, 0.080, 0.03, -0.04, -0.10, -0.16, -0.20, -0.225]); fr = []
            for yv in ys:
                wdt = float(np.interp(yv, [-0.225, -0.18, -0.07, 0.05, 0.100], [0.046, 0.074, 0.080, 0.074, 0.054]))
                hgt = float(np.interp(yv, [-0.225, -0.17, -0.07, 0.02, 0.100], [0.036, 0.056, 0.070, 0.080, 0.056]))
                fr.append(G.sring((x, yv, 0.026 + hgt), wdt, hgt, G.X3, G.Z3, 20, 2.7))
            B.add(G.loft(np.array(fr)), F, C_GEAR, w_toe(s))
            sr = [G.sring((x, yv, 0.017), float(np.interp(yv, [-0.235, -0.18, -0.07, 0.05, 0.110], [0.050, 0.082, 0.088, 0.082, 0.060])), 0.017, G.X3, G.Z3, 16, 3.4)
                  for yv in np.array([0.110, 0.08, 0.03, -0.04, -0.10, -0.16, -0.21, -0.235])]
            B.add(G.loft(np.array(sr)), F, C_DARK, w_toe(s))
        br = []
        for j in range(44):
            a = 2 * math.pi * j / 44; c = G.sring((0, 0, 0.848), 0.107, 0.158, G.Y3, -G.X3, 44, TORSO_P)[j]
            o = G.nrm(np.array([c[0] / 0.158 ** 2, c[1] / 0.107 ** 2, 0])) * 0.011
            br.append([c - o + (0, 0, 0.024), c + o + (0, 0, 0.024), c + o + (0, 0, -0.024), c - o + (0, 0, -0.024)])
        B.add(G.loft(np.array(br), wrap=True), F, C_DARK, {"hips": 1})
        B.add(G.sellipsoid((0.012, -0.124, 0.848), (0.044, 0.010, 0.034), n=16, k=8, p=5, q=4), F, C_GREY, {"hips": 1}, ow=0.8)     # buckle
        B.add(G.sellipsoid((0.012, -0.133, 0.848), (0.020, 0.004, 0.013), n=14, k=6, p=5, q=4), F, C_DARK, {"hips": 1}, ow=0.3)
        B.add(G.sellipsoid((-0.108, -0.104, 0.812), (0.042, 0.028, 0.056), n=18, k=10, p=3.6, q=3.6), F, C_GEAR, {"hips": 1})       # belt pouch
        B.add(G.sellipsoid((0.150, -0.030, 0.800), (0.022, 0.034, 0.050), n=16, k=10, p=3.6, q=3.6), F, C_GEAR, {"hips": 1})        # side holster
        # ---- radio on the character's left strap
        rx0, rz0 = 0.126, 1.186; ry0 = _torso_y(rx0, rz0) - 0.030
        cw = {"chest": 1}
        B.add(G.sellipsoid((rx0, ry0, rz0), (0.036, 0.021, 0.062), n=18, k=10, p=4.5, q=4.5), F, C_DARK, cw)
        B.add(G.sweep([(rx0 + 0.020, ry0, rz0 + 0.055), (rx0 + 0.022, ry0 - 0.004, rz0 + 0.132)], 0.0085, 0.0085, up=G.Y3, n=10, m=2), F, C_DARK, cw, ow=0.7)
        B.add(G.sellipsoid((rx0 - 0.004, ry0 - 0.021, rz0 + 0.026), (0.021, 0.004, 0.013), n=12, k=6, p=5, q=4), F, C_BLUE, cw, ow=0.3)
        B.add(G.sellipsoid((rx0 - 0.016, ry0, rz0 + 0.068), (0.009, 0.009, 0.011), n=10, k=6, p=3, q=3), F, C_DARK, cw, ow=0.6)
        self.body = self._skin(B.build(self.coll))
        self._hair();
        if pack: self._pack()

    def _hair(self):
        F = mat_flat(); R = HEAD_R; hc = np.array(HEAD_C)
        B = G.MeshBuilder(self.name + "_hair")
        # skull cap: a thick shell above a hairline that is high on the forehead and low at the nape
        n = 44; k = 14; rings = []
        cc = hc + np.array(HAIR_C) * R; Rc = R * HAIR_R
        for i in range(k + 1):
            f = i / k; rg = []
            for j in range(n):
                az = 2 * math.pi * j / n                      # 0 = +X, pi/2 = +Y (back)
                th_max = math.radians(hairline(az))                                            # polar angle of the hairline
                th = max(0.02, f) * th_max
                rg.append(cc + Rc * np.array([math.sin(th) * math.cos(az), math.sin(th) * math.sin(az), math.cos(th)]))
            rings.append(rg)
        last = np.array(rings[-1]); inner = hc + (last - hc) * 0.84
        rings.append(inner.tolist())
        # the cap's ink shell fades out and turns inward toward the rim: where the rim lies on the skull, a full shell dips
        # under the skin and leaves a white hairline between the hair and its own ink
        capv, capf, capuv = G.loft(np.array(rings)); nr = len(rings)
        ring_ow = [1.0 - 1.3 * float(G.smooth01((i / k - 0.70) / 0.30)) for i in range(nr)]; ring_ow[-1] = -0.3
        cap_ow = np.concatenate([np.repeat(ring_ow, n), [1.0, -0.3]])
        B.add((capv, capf, capuv), F, C_HAIR, {"head": 1}, ow=cap_ow)
        for nm, bpos, tip, wd, th, bulge in SPIKES:
            fr = nm.startswith("fr")
            base = hc + G.nrm(bpos) * R * (1.0 if fr else 0.97); tp = hc + np.array(tip) * R
            mid = (base + tp) / 2; out = G.nrm(mid - hc)
            ctrl = hc + out * max(np.linalg.norm(mid - hc) + R * bulge, R * (1.06 if fr else 1.10))
            if np.linalg.norm(tp - hc) < R * 1.035: tp = hc + G.nrm(tp - hc) * R * 1.035
            path = G.bezier2(base, ctrl, tp, 8)
            sv = np.linspace(0, 1, 8)
            prof = np.clip(1 - sv, 0.0, 1) ** 0.85 * 0.95 + 0.05
            B.add(G.sweep(path, wd * R * 0.5 * prof, th * R * 0.5 * prof, up=out, n=12, round0=True, round1=True, m=2), F, C_HAIR, {"hair." + nm: 1},
                  ow=(-0.35 if nm[:2] in ("fr", "sr", "sl") else 1.0))
            # locks that lie on the head get no ink shell of their own (it is pulled inside them): a shell round a lock that
            # rests on the skull dips under the skin beside it and leaves a white hairline between the lock and its ink
        self.hair = self._skin(B.build(self.coll))
        self.hair.visible_shadow = False            # the fringe must not put the whole face in the shade band

    def _pack(self):
        F = mat_flat(); B = G.MeshBuilder(self.name + "_pack"); w = {"pack": 1}
        B.add(G.sellipsoid((0, 0.185, 1.085), (0.165, 0.082, 0.205), n=28, k=14, p=3.6, q=3.2), F, C_GEAR, w)
        B.add(G.sellipsoid((0, 0.268, 1.03), (0.105, 0.030, 0.105), n=20, k=10, p=3.6, q=3.4), F, C_GEAR, w)                # back pocket
        for sx in (1, -1):
            B.add(G.sellipsoid((sx * 0.172, 0.185, 0.99), (0.030, 0.055, 0.085), n=16, k=10, p=3.4, q=3.2), F, C_GEAR, w)   # side pockets
        B.add(G.sellipsoid((-0.085, 0.150, 1.262), (0.050, 0.050, 0.022), n=16, k=8, p=3.4, q=3.0), F, C_ORANGE, w)         # the sheet's orange tab on top
        B.add(G.sweep(G.bezier2((-0.04, 0.17, 1.28), (0, 0.17, 1.335), (0.04, 0.17, 1.28), 8), 0.012, 0.012, up=G.Y3, n=10, m=2), F, C_DARK, w)   # grab handle
        # shoulder straps lying on the vest (they move with the torso, not with the pack's swing)
        for sx in (1, -1):
            x = sx * 0.122; pts = []
            for z in (0.90, 0.98, 1.06, 1.14, 1.21, 1.26): pts.append((x, _torso_y(x, z) - 0.006, z))
            zt = 1.287
            pts += [(x, -0.045, zt - 0.004), (x, 0.0, zt + 0.006), (x, 0.05, zt - 0.006)]
            for z in (1.25, 1.18): pts.append((x, _torso_y(x, z, False) + 0.006, z))
            path = G.catmull(pts, 5)
            B.add(G.sweep(path, 0.021, 0.008, up=(0, -1, 0.2), n=12, p=3.5, m=2), F, C_DARK, w_torso)
        self.pack = self._skin(B.build(self.coll))

    # --------------------------------------------------------------------------------------------------------- props
    def give(self, prop, hand="R", on=True):
        """parent a prop ("cutter" | "phone") to a hand; give(prop, hand, on=False) hides it."""
        key = prop
        if key in self.props and self.props[key][1] != hand:
            ob = self.props[key][0]; bpy.data.objects.remove(ob["t3_hull"]); bpy.data.objects.remove(ob); del self.props[key]
        if key not in self.props:
            ob = build_prop(self, prop, hand); self.props[key] = (ob, hand)
        ob = self.props[key][0]; ob["t3_on"] = bool(on)
        if on: self.grip[hand] = FING_GRIP.get(prop, FING_RELAX)                 # default finger curl of the hand that holds it (pose keys fingL / fingR override)
        for o in (ob, ob["t3_hull"]): o.hide_render = not on; o.hide_viewport = not on
        return ob


PHONE_C = (-0.0345, 0.002, -0.105)       # phone centre relative to the prop bone (the palm centre), left hand (x mirrored for the right): on the palm side, toward the fingertips
PHONE_H = (0.0070, 0.039, 0.080)         # half thickness, half width, half length


def build_prop(actor, prop, hand):
    """props are modelled at the hand's rest place and skinned to prop.L / prop.R (a child of the hand)."""
    F = mat_flat(); sx = 1 if hand == "L" else -1
    o = np.array([sx * SH_X, 0.0, HAND_Z]); w = {"prop." + hand: 1}
    B = G.MeshBuilder("%s_%s" % (actor.name, prop))
    if prop == "cutter":
        # the orange cordless rescue cutter hanging from its D-handle; blades in the XZ plane (seen from the front)
        P = lambda x, y, z: tuple(o + np.array([x * 0.92, y * 0.92, z if z > -0.11 else -0.11 + (z + 0.11) * 0.74]))      # sheet: 0.49 m from the fist to the tips
        loop = [P(-0.075, 0, 0.0), P(0.0, 0, 0.012), P(0.075, 0, 0.0), P(0.082, 0, -0.06), P(0.05, 0, -0.118), P(-0.05, 0, -0.118), P(-0.082, 0, -0.06)]
        lp = G.catmull(loop + [loop[0]], 6)[:-1]
        T, Nn, Bn = G.frames_along(np.vstack([lp, lp[:1]]), G.Y3)
        rings = [G.sring(lp[i], 0.015, 0.015, Bn[i], Nn[i], 10) for i in range(len(lp))]
        B.add(G.loft(np.array(rings), wrap=True), F, C_DARK, w)
        seg = lambda z0, z1, r, col, p=2.0: B.add(G.sweep([P(0, 0, z0), P(0, 0, z1)], r, r, up=G.Y3, n=20, p=p, m=2, round0=False, round1=False), F, col, w)
        seg(-0.105, -0.150, 0.050, C_DARK); seg(-0.150, -0.235, 0.046, C_CREAM); seg(-0.235, -0.345, 0.049, C_ORANGE)
        seg(-0.345, -0.385, 0.044, C_DARK); seg(-0.385, -0.425, 0.058, C_ORANGE)
        for i in range(3):                                         # battery gauge: three bars on the cream section
            B.add(G.sellipsoid(P(0, -0.046, -0.170 - i * 0.022), (0.022, 0.004, 0.007), n=12, k=6, p=5, q=4), F, C_GREEN, w, ow=0.3)
        for s2 in (1, -1):                                         # two curved steel blades
            path = G.bezier2(P(s2 * 0.030, 0, -0.415), P(s2 * 0.105, 0, -0.52), P(s2 * 0.016, 0, -0.665), 12)
            sv = np.linspace(0, 1, 12); wd = 0.034 * (1 - sv ** 1.5) + 0.004
            B.add(G.sweep(path, 0.011, wd, up=(s2, 0, 0), n=12, p=2.6, m=2), F, C_STEEL, w)
        B.add(G.sellipsoid(P(0, -0.004, -0.455), (0.020, 0.020, 0.020), n=14, k=8), F, C_DARK, w)
    elif prop == "phone":
        # the phone lies in the palm, its back against the palm and the fingers, the screen facing away from the hand, and it
        # runs on PAST THE FINGERTIPS: the hand holds its lower half, the upper 8 cm are free (v1: it lay along the forearm and
        # had to be flipped by the prop rotation; only 3 cm showed beyond the mitten). PHONE = centre / half size in the hand.
        P = lambda x, y, z: tuple(o + np.array([x, y, z]))
        cx, cy, cz = PHONE_C; hx, hy, hz = PHONE_H
        B.add(G.sellipsoid(P(sx * cx, cy, cz), (hx, hy, hz), n=18, k=10, p=5, q=5), F, C_GREY, w)      # light case: it must read against the black hair and glove
        B.add(G.sellipsoid(P(sx * (cx + hx + 0.0015), cy - 0.020, cz - hz + 0.026), (0.003, 0.012, 0.012), n=12, k=6, p=3, q=3), F, C_DARK, w, ow=0.3)   # camera on the back, at the top
        B.add(G.sellipsoid(P(sx * (cx - hx), cy, cz), (0.002, hy - 0.007, hz - 0.010), n=16, k=8, p=6, q=6), F, C_BLUE, w, ow=0.3)
    else:
        raise ValueError(prop)
    ob = B.build(actor.coll); ob.parent = actor.arm
    md = ob.modifiers.new("arm", "ARMATURE"); md.object = actor.arm
    ob["t3_hull"] = add_hull(ob, actor.arm, actor.coll)
    return ob
