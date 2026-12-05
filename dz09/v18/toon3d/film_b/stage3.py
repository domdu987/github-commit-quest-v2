"""film_b/stage3.py -- VARIANT H: the hook's rescue zone (v11/set, imported read-only) with its ORIGINAL light and grade, the toon-3D
Kong on top, and the two-pass render (copy of film/stage3.py; see RELIGHT below for what was undone).

    F = Stage3(tier="final", W=720, H=1280, threads=1)
    F.render(out_noext, f)          # Blender frame f (clip frame g = f - 1): set pass + Kong pass + composite + post18

Passes
  set   the v11 set with its own Cycles settings (few samples + OIDN, bounces, no motion blur). Kong is in the scene but
        invisible to camera rays: he still casts his shadows from the practicals and shows in the wet-road reflections.
  kong  Kong alone: 0 bounces, adaptive to 64 spp, motion blur on, no denoiser, film transparent, the set as holdouts near him
        (so the car or a cone can cover him) and hidden further away; only HIS light rig is on (three suns, see kong_lights).
  comp  Kong (premultiplied, linear) over the set in scene-linear, depth / index passes patched (index 2 = cast), then the
        set's post (post18 = copy of v11/set/post11 with the relight grade) so haze, bloom, rain, grade and vignette are common.
Nothing outside v18/toon3d is written.
"""
import os, sys, math, json, time, resource
sys.dont_write_bytecode = True
HERE = os.path.dirname(os.path.abspath(__file__)); T3DIR = os.path.dirname(HERE)
PROJ = os.path.abspath(os.path.join(T3DIR, "..", ".."))
for p in (os.path.join(PROJ, "v11", "set"), T3DIR, HERE):
    if p not in sys.path: sys.path.insert(0, p)
import numpy as np
import bpy
from mathutils import Vector, Matrix, Euler, Quaternion
import beauty as B
import presets
import toon3d as T3, t3_motion as M, t3_geom as G, t3_face as FACE
import post18

TEX = os.path.join(HERE, "tex"); os.makedirs(TEX, exist_ok=True)
KONG_H = 2.86                      # stage units, as the hook's puppet (1 unit = 0.60 m -> 1.72 m)
SC = KONG_H / T3.H_TOTAL

# ---------------------------------------------------------------------------------------------------------- relight
# film_b = variant H: the approved hook's set look (v11/set exactly as v10/film used it) with the toon-3D Kong on top.
# Everything stage3 (v18/toon3d/film) changed on the SET is undone here by simply not doing it:
#   sky / ambient      B.SKY is not overridden (v11 clear blue; film: blue-violet zenith / horizon / clouds)
#   moon               moon_key 3.6 / (0.66, 0.78, 1.0) / 1.4 deg, glint 1.0   (film: 3.0, (0.60, 0.64, 1.0), 3 deg, 1.1)
#   street lamps       sodium 7500 W, soft 0.10                                 (film: 5200 W, 0.55)
#   truck flood        20 kW cool (0.92, 0.96, 1.0), soft 0.08, lens emission as built   (film: 17 kW warm, 0.45, glossy split, lens 5)
#   headlights         soft 0.04 (film 0.20);  beacons: v11 gains (film: red x 1.5, blue x 0.30, soft 0.25)
#   removed            truck_side strip, pool_flood, the rotating red beacon_sweep, sign_amber / sign_magenta / sign_cyan + pools
# Kept from the film: Kong's own rig (key + cool rim; no red sun), the work lamp as his motivated key with ONE modest warm
# road-only pool under him (pool_lamp), the cutter3d / bike_a hides.
RELIGHT = dict(
    pool_lamp=(6000.0, (1.0, 0.68, 0.40), 62.0),          # film: 11000 W. Road only, diffuse only (no change to reflections)
    work_energy=9000.0, work_soft=0.06, work_color=(1.0, 0.64, 0.34),   # the hook's F.lamp(..., 9000) / v11 work lamp colour and radius
    flood_split=False, flood_glossy=0.22,                 # option: the film's diffuse / glossy split of the truck flood (wet-road sheet x 0.22)
    flood_color=(0.92, 0.96, 1.0),
)
# shade: the unlit band of the toon shader. The film's (0.34, 0.33, 0.66) is blue-VIOLET; H uses clear night blue of the same value.
KONG_LOOK = dict(shade=(0.30, 0.37, 0.66), size=0.86, smooth=0.03, gain=1.0,
                 key=3.25, key_color=(1.0, 0.90, 0.76), key_angle=5.0, rim=2.1, rim_color=(0.62, 0.78, 1.0), red=0.0, red_color=(1.0, 0.10, 0.07))


def _sign_art(kind):
    """wordless code-drawn poster art (colour fields and shapes; no text, no brand)."""
    from PIL import Image, ImageDraw
    p = os.path.join(TEX, "sign_%s.png" % kind)
    if os.path.exists(p): return p
    if kind == "cyan": W, H = 480, 800
    else: W, H = 880, 500
    yy, xx = np.mgrid[0:H, 0:W].astype(np.float32); u = xx / W; v = yy / H
    if kind == "magenta":
        a = np.stack([255 * (0.98 - 0.18 * v), 40 + 70 * v, 170 + 60 * (1 - v)], -1)
        im = Image.fromarray(np.clip(a, 0, 255).astype(np.uint8)); d = ImageDraw.Draw(im)
        d.ellipse((W * 0.56, H * 0.14, W * 0.56 + H * 0.62, H * 0.76), fill=(255, 224, 150))
        for i in range(5): d.rectangle((0, H * (0.66 + i * 0.07), W, H * (0.69 + i * 0.07)), fill=(150, 26, 130))
        d.polygon([(0, H), (0, H * 0.62), (W * 0.20, H * 0.40), (W * 0.36, H * 0.66), (W * 0.48, H)], fill=(70, 14, 96))
        d.rectangle((0, 0, W, 14), fill=(255, 240, 250)); d.rectangle((0, H - 14, W, H), fill=(255, 240, 250))
    elif kind == "cyan":
        a = np.stack([20 + 30 * v, 190 + 50 * (1 - v), 240 - 20 * v], -1)
        im = Image.fromarray(np.clip(a, 0, 255).astype(np.uint8)); d = ImageDraw.Draw(im)
        for i, c in enumerate([(250, 252, 255), (255, 96, 170), (255, 226, 80)]):
            y = H * (0.10 + i * 0.29); d.rounded_rectangle((W * 0.20, y, W * 0.80, y + H * 0.22), 40, fill=c)
            d.ellipse((W * 0.38, y + H * 0.045, W * 0.62, y + H * 0.045 + W * 0.24), fill=(18, 96, 190))
        d.rectangle((0, 0, 14, H), fill=(240, 252, 255)); d.rectangle((W - 14, 0, W, H), fill=(240, 252, 255))
    else:
        im = Image.new("RGB", (W, H), (252, 158, 30)); d = ImageDraw.Draw(im)
        for i in range(8):
            for j in range(4):
                c = (255, 232, 130) if (i + j) % 2 else (222, 84, 22)
                d.rounded_rectangle((26 + i * 105, 24 + j * 116, 112 + i * 105, 118 + j * 116), 16, fill=c)
        d.ellipse((W * 0.36, H * 0.16, W * 0.36 + H * 0.68, H * 0.84), fill=(255, 250, 232))
    tmp = p + ".%d.tmp.png" % os.getpid(); im.save(tmp); os.replace(tmp, p)
    return p


def _emit_img(name, path, strength):
    m = bpy.data.materials.new(name); m.use_nodes = True; nt = m.node_tree; nt.nodes.clear()
    o = nt.nodes.new("ShaderNodeOutputMaterial"); e = nt.nodes.new("ShaderNodeEmission"); e.name = "Emission"
    t = nt.nodes.new("ShaderNodeTexImage"); t.image = bpy.data.images.load(path, check_existing=True); t.extension = "EXTEND"
    if not t.image.packed_file: t.image.pack()
    nt.links.new(t.outputs["Color"], e.inputs["Color"]); nt.links.new(e.outputs[0], o.inputs[0]); e.inputs["Strength"].default_value = strength
    return m


def _emit(name, col, strength):
    m = bpy.data.materials.new(name); m.use_nodes = True; nt = m.node_tree; nt.nodes.clear()
    o = nt.nodes.new("ShaderNodeOutputMaterial"); e = nt.nodes.new("ShaderNodeEmission"); e.name = "Emission"
    e.inputs["Color"].default_value = tuple(col) + (1,); e.inputs["Strength"].default_value = strength
    nt.links.new(e.outputs[0], o.inputs[0]); return m


def _solid(name, col, rough=0.6):
    m = bpy.data.materials.new(name); m.use_nodes = True
    b = m.node_tree.nodes["Principled BSDF"]; b.inputs["Base Color"].default_value = tuple(col) + (1,); b.inputs["Roughness"].default_value = rough
    return m


def _quad(name, w, h, mat, coll, idx=4):
    me = bpy.data.meshes.new(name)
    me.from_pydata([(0, -w / 2, -h / 2), (0, w / 2, -h / 2), (0, w / 2, h / 2), (0, -w / 2, h / 2)], [], [(0, 1, 2, 3)])
    uv = me.uv_layers.new()
    for i, c in enumerate([(1, 0), (0, 0), (0, 1), (1, 1)]): uv.data[i].uv = c
    me.materials.append(mat); ob = bpy.data.objects.new(name, me); coll.objects.link(ob); ob.pass_index = idx
    return ob


def _box(name, size, loc, mat, coll, rot=(0, 0, 0), idx=4):
    bpy.ops.mesh.primitive_cube_add(size=1.0); ob = bpy.context.active_object
    ob.name = name; ob.scale = size; ob.location = loc; ob.rotation_euler = rot; ob.data.materials.append(mat); ob.pass_index = idx
    for c in list(ob.users_collection): c.objects.unlink(ob)
    coll.objects.link(ob); return ob


def relight(A):
    """variant H: the v11 light design is left exactly as the hook had it (see the list at RELIGHT). This only makes the
    collections the film's helpers expect and, as an option, the film's flood split."""
    R = RELIGHT; sc = bpy.context.scene
    lc = bpy.data.collections.get("LIGHTS") or sc.collection
    col = bpy.data.collections.get("FILM18") or bpy.data.collections.new("FILM18")
    if col.name not in sc.collection.children: sc.collection.children.link(col)
    bpy.context.view_layer.update()
    rc = bpy.data.collections.get("POOL18_RECEIVERS") or bpy.data.collections.new("POOL18_RECEIVERS")
    for nm in ("road_L", "road_R"):
        r_ = bpy.data.objects.get(nm)
        if r_ and r_.name not in rc.objects: rc.objects.link(r_)
    # option (off = the hook exactly): the film's diffuse / glossy split of the truck flood. flood_split(True) keeps the flood's
    # light as it is and shows its mirror image on the wet road (the white sheet toward the lens) at x flood_glossy.
    ob = bpy.data.objects.get("flood_key")
    if ob is not None:
        Lt = ob.data
        L2 = Lt.copy(); L2.name = "flood_key_gloss"; L2.energy = Lt.energy * R["flood_glossy"]
        o2 = bpy.data.objects.new("flood_key_gloss", L2); lc.objects.link(o2); o2.matrix_world = ob.matrix_world.copy()
        o2.visible_diffuse = False; o2.visible_transmission = False; o2.visible_volume_scatter = False
    flood_split(R.get("flood_split", False))


def flood_split(on):
    fk = bpy.data.objects.get("flood_key"); fg = bpy.data.objects.get("flood_key_gloss")
    if fk is None or fg is None: return
    fk.visible_glossy = not on; fg.hide_render = not on


def fg_cone(name, loc, h=0.62, coll=None):
    """a small traffic cone (foreground dressing): orange body, white band, black base."""
    coll = coll or bpy.data.collections["FILM18"]
    org = bpy.data.materials.get("fg_cone_org") or _solid("fg_cone_org", (0.80, 0.16, 0.02), 0.45)
    wht = bpy.data.materials.get("fg_cone_wht") or _solid("fg_cone_wht", (0.80, 0.80, 0.78), 0.4)
    blk = bpy.data.materials.get("fg_cone_blk") or _solid("fg_cone_blk", (0.02, 0.02, 0.022), 0.6)
    obs = []
    for z0, z1, r0, r1, m in ((0.05, 0.42 * h, 0.30 * h, 0.21 * h, org), (0.42 * h, 0.62 * h, 0.21 * h, 0.15 * h, wht), (0.62 * h, h, 0.15 * h, 0.05 * h, org)):
        bpy.ops.mesh.primitive_cone_add(vertices=20, radius1=r0, radius2=r1, depth=z1 - z0); ob = bpy.context.active_object
        ob.name = name + "_%d" % len(obs); ob.location = (loc[0], loc[1], (z0 + z1) / 2); ob.data.materials.append(m); ob.pass_index = 5
        bpy.ops.object.shade_smooth()
        for c in list(ob.users_collection): c.objects.unlink(ob)
        coll.objects.link(ob); obs.append(ob)
    obs.append(_box(name + "_base", (0.78 * h, 0.78 * h, 0.05), (loc[0], loc[1], 0.025), blk, coll, idx=5))
    return obs


def fg_pole(name, loc, h=3.4, r=0.045, coll=None):
    """a barrier-tape post (foreground dressing): dark steel with red / white bands near the top."""
    coll = coll or bpy.data.collections["FILM18"]
    stl = bpy.data.materials.get("fg_pole_stl") or _solid("fg_pole_stl", (0.035, 0.038, 0.05), 0.35)
    red = bpy.data.materials.get("fg_pole_red") or _solid("fg_pole_red", (0.70, 0.03, 0.03), 0.4)
    wht = bpy.data.materials.get("fg_cone_wht") or _solid("fg_cone_wht", (0.80, 0.80, 0.78), 0.4)
    obs = []
    def cyl(z0, z1, rr, m):
        bpy.ops.mesh.primitive_cylinder_add(vertices=16, radius=rr, depth=z1 - z0); ob = bpy.context.active_object
        ob.name = name + "_%d" % len(obs); ob.location = (loc[0], loc[1], (z0 + z1) / 2); ob.data.materials.append(m); ob.pass_index = 5
        bpy.ops.object.shade_smooth()
        for c in list(ob.users_collection): c.objects.unlink(ob)
        coll.objects.link(ob); obs.append(ob)
    cyl(0.0, h, r, stl)
    for i in range(4): cyl(h - 0.95 + i * 0.2, h - 0.75 + i * 0.2, r * 1.35, red if i % 2 == 0 else wht)
    return obs


class Stage3:
    def __init__(self, tier="final", W=720, H=1280, threads=1, pct=None, kong_spp=64, kong_noise=0.02):
        t0 = time.time()
        self.A = A = B.build()
        B.setup_render({"draft": "preview", "preview": "preview", "final": "final"}[tier], threads=threads)
        sc = self.sc = bpy.context.scene; cy = sc.cycles
        self.tier = tier; self.W, self.H = W, H
        if tier == "draft": cy.samples = 2
        elif tier == "preview": cy.samples = 4
        sc.render.resolution_x, sc.render.resolution_y = W, H
        self.pct = pct or (100 if tier != "final" else 100)
        B.X._STATE["pct"] = self.pct; sc.render.resolution_percentage = self.pct
        cy.adaptive_min_samples = min(cy.adaptive_min_samples, cy.samples)
        sc.render.fps = 24; sc.render.use_motion_blur = False
        self.set_cy = {k: getattr(cy, k) for k in ("samples", "use_adaptive_sampling", "adaptive_threshold", "adaptive_min_samples", "use_denoising", "max_bounces", "diffuse_bounces",
                                                   "glossy_bounces", "transmission_bounces", "transparent_max_bounces", "sample_clamp_indirect", "sample_clamp_direct")}
        self.kong_cy = dict(samples=kong_spp, use_adaptive_sampling=True, adaptive_threshold=kong_noise, adaptive_min_samples=8, use_denoising=False, max_bounces=0, diffuse_bounces=0,
                            glossy_bounces=0, transmission_bounces=0, transparent_max_bounces=24, sample_clamp_indirect=0.0, sample_clamp_direct=0.0)
        self.cam = B.X.make_camera(); sc.camera = self.cam; self.cam.rotation_mode = "XYZ"
        for ob in bpy.data.objects:
            for con in ob.constraints:
                if con.type == "TRACK_TO": con.target = self.cam
        cu = bpy.data.objects.get(A.get("cutter3d", "cutter3d"))           # the set's modelled cutter at the door: Kong carries his own
        if cu:
            for o in [cu] + list(cu.children_recursive): o.hide_render = True
        B.pov_windscreen(A, False)
        self.bike_a = [o for o in bpy.data.objects if o.name.startswith("bike_a")]
        for o in self.bike_a: o.hide_render = True                           # as the film (and the hook's S06): the delivery bike's green box stands at Kong's legs
        relight(A)
        self.world_set = sc.world
        wb = bpy.data.worlds.new("W_black18"); wb.use_nodes = True; wb.node_tree.nodes["Background"].inputs[1].default_value = 0.0; self.world_black = wb
        self.set_objs = [o for o in bpy.data.objects]                     # everything that exists before the cast
        self.set_lights = [o for o in self.set_objs if o.type == "LIGHT"]
        self._kong()
        self.fg = []
        self.log = []
        print("stage3 built in %.1f s (%d objects)" % (time.time() - t0, len(bpy.data.objects)), flush=True)

    # ------------------------------------------------------------------------------------------------------- cast
    def _kong(self):
        L = KONG_LOOK
        FACE.EXPR.setdefault("serious", dict(brow=(0.235, 0.39), eyes="oval", mouth="flat"))        # the sheet's brows without the smile (as the hook)
        FACE.EXPR.setdefault("soft", dict(brow=(0.36, 0.30), eyes="oval", mouth="flat", brow_th=0.08))    # on the phone to his daughter
        T3.set_env(shade=L["shade"], size=L["size"], smooth=L["smooth"])
        k = self.kong = T3.Kong("kong", height=KONG_H)
        k.give("cutter", "R"); k.give("phone", "L", on=False)
        import perf
        self.buzz_mat = _emit("kong_buzz", (0.45, 0.80, 1.0), 0.0)
        self.extra = perf.dress(k, self.buzz_mat); self.buzz = self.extra["buzz"]
        self.kong_objs = [o for o in bpy.data.objects if o not in set(self.set_objs)]
        for o in self.kong_objs:
            if o.type == "MESH": o.pass_index = 2
        # his own light rig (kong pass only): warm key, cool rim, red beacon rim. Suns: no falloff, so the two flat tones hold
        col = bpy.data.collections.new("KONG_RIG"); self.sc.collection.children.link(col); self.rig = {}
        for nm, e, c, ang in (("key", L["key"], L["key_color"], L["key_angle"]), ("rim", L["rim"], L["rim_color"], 3.0), ("red", 0.0, L["red_color"], 6.0), ("fill", 0.0, (1, 1, 1), 8.0)):
            ld = bpy.data.lights.new("kong_" + nm, "SUN"); ld.energy = e; ld.color = c; ld.angle = math.radians(ang)
            ob = bpy.data.objects.new("kong_" + nm, ld); col.objects.link(ob); ob.hide_render = True; self.rig[nm] = ob

    def aim(self, nm, direction, energy=None, color=None):
        """point rig sun `nm` so its light travels along `direction` (world)."""
        ob = self.rig[nm]; ob.rotation_euler = Vector(direction).normalized().to_track_quat("-Z", "Y").to_euler()
        if energy is not None: ob.data.energy = energy
        if color is not None: ob.data.color = color

    # ----------------------------------------------------------------------------------------------------- camera
    def camera(self, loc, look, lens, focus=None, roll=0.0):
        cam = self.cam; loc = Vector(loc); look = Vector(look)
        q = (look - loc).to_track_quat("-Z", "Y") @ Quaternion((0, 0, 1), math.radians(roll))
        cam.location = loc; cam.rotation_euler = q.to_euler("XYZ", cam.rotation_euler)
        cam.data.lens = lens; cam.data.clip_start = 0.05
        cam["preset"] = "look"; cam["aspect"] = "9:16"; cam["focus"] = tuple(focus if focus is not None else look)
        cam["coc_k"] = 7.0; cam["coc_max"] = 22.0; cam["dof_k"] = 1.0
        return cam

    def key_camera(self, cam_fn, f):
        """cam_fn(f) sets the camera for (fractional) frame f. Keyed on f-1, f, f+1 (linear) so motion blur sees the move."""
        cam = self.cam
        if cam.animation_data: cam.animation_data_clear()
        if cam.data.animation_data: cam.data.animation_data_clear()
        for g in (f - 1, f + 1, f):
            cam_fn(g); cam.keyframe_insert("location", frame=g); cam.keyframe_insert("rotation_euler", frame=g); cam.data.keyframe_insert("lens", frame=g)
        act = cam.animation_data.action
        try:
            for fc in act.fcurves:
                for kp in fc.keyframe_points: kp.interpolation = "LINEAR"
        except Exception: pass
        return cam

    def lamp(self, base, aim, energy=None):
        R = RELIGHT
        B.place_work_lamp(self.A, base=tuple(base)[:2], aim=tuple(aim), energy=energy or R["work_energy"])
        ob = bpy.data.objects.get("work_lamp"); ob.data.shadow_soft_size = R["work_soft"]; ob.data.color = R["work_color"]
        e, c_, sp = R["pool_lamp"]; po = bpy.data.objects.get("pool_lamp")
        if po is None:
            Lt = bpy.data.lights.new("pool_lamp", "SPOT"); po = bpy.data.objects.new("pool_lamp", Lt); (bpy.data.collections.get("LIGHTS") or self.sc.collection).objects.link(po)
            po.visible_glossy = False; po.light_linking.receiver_collection = bpy.data.collections["POOL18_RECEIVERS"]; self.set_objs.append(po)
        po.data.energy = e; po.data.color = c_; po.data.spot_size = math.radians(sp); po.data.spot_blend = 0.9; po.data.shadow_soft_size = 0.38; po.hide_render = e <= 0
        po.location = ob.matrix_world.translation; po.rotation_euler = (Vector((aim[0], aim[1], 0.0)) - Vector(po.location)).to_track_quat("-Z", "Y").to_euler()
        for nm in B._WL:
            o = bpy.data.objects.get(nm)
            if o is not None and o not in self.set_objs: self.set_objs.append(o)
        self.set_lights = [o for o in self.set_objs if _alive(o) and o.type == "LIGHT"]
        return ob

    # ------------------------------------------------------------------------------------------------------ render
    def _bbox(self, f, pad=0.42, margin=0.03):
        from bpy_extras.object_utils import world_to_camera_view as w2c
        k = self.kong; xs = []; ys = []
        for g in (f - 1, f, f + 1):
            D = k.Dlog.get(g)
            if D is None: continue
            for n, Mx in D.items():
                p = k.arm.matrix_world @ (Mx @ k.rest[n])
                for sx in (-1, 1):
                    for sy in (-1, 1):
                        for sz in (-1, 1):
                            v = w2c(self.sc, self.cam, p + Vector((sx, sy, sz)) * pad * k.scale)
                            if v.z > 0: xs.append(v.x); ys.append(v.y)
        if not xs: return None
        b = (max(0.0, min(xs) - margin), max(0.0, min(ys) - margin), min(1.0, max(xs) + margin), min(1.0, max(ys) + margin))
        return b if b[2] > b[0] + 0.01 and b[3] > b[1] + 0.01 else None

    def render(self, out, f, post=None, keep=False, near=2.4):
        """two passes + composite + post for Blender frame f. The caller has set the scene to f (frame_set), the camera (keyed),
        the lights, the rig suns and called T3.sync."""
        sc = self.sc; cy = sc.cycles; k = self.kong; rec = dict(f=f)
        hulls = set(k.hulls) | {o["t3_hull"] for o, h in k.props.values()}
        kobjs = [o for o in self.kong_objs if _alive(o)]
        vis0 = {o.name: o.hide_render for o in kobjs}
        # ---- set pass
        for kk, v in self.set_cy.items(): setattr(cy, kk, v)
        sc.render.use_motion_blur = False; sc.render.resolution_percentage = self.pct; sc.render.use_border = False; sc.world = self.world_set
        for o in kobjs:
            if o.type == "MESH":
                o.visible_camera = False
                if o in hulls or o is self.buzz: o.hide_render = True
        for o in self.rig.values(): o.hide_render = True
        c0 = _cpu(); r = B.X.render_still(out + "_set", frame=f, post=False, scene=sc); c1 = _cpu(); rec["cpu_set"] = round(c1 - c0, 2)
        # ---- kong pass
        for kk, v in self.kong_cy.items(): setattr(cy, kk, v)
        sc.render.use_motion_blur = True; sc.render.motion_blur_shutter = 0.5; sc.render.resolution_percentage = 100; sc.world = self.world_black
        for o in kobjs:
            if o.type == "MESH": o.visible_camera = True; o.hide_render = vis0[o.name]
        for o in self.rig.values(): o.hide_render = o.data.energy <= 0.0
        kp = k.arm.matrix_world @ (k.Dlog[f]["chest"] @ k.rest["chest"]); cp = self.cam.matrix_world.translation
        st = []
        for o in self.set_objs:
            if not _alive(o): continue
            st.append((o, o.hide_render, o.is_holdout))
            if o.type == "LIGHT": o.hide_render = True; continue
            if o.hide_render or o.type not in ("MESH", "CURVE", "EMPTY"): continue
            if o.type == "EMPTY" and o.instance_type != "COLLECTION": continue
            # holdouts: only what can stand between the lens and Kong (a few objects; the whole set would cost a BVH per frame)
            p = o.matrix_world.translation
            big = max(o.dimensions) if o.type != "EMPTY" else 8.0
            nm = o.name
            if big > 40.0 or _seg_dist(p, cp, kp) > near + 0.5 * big or nm.startswith(("steam", "smoke", "haze", "fog", "rain", "decal", "glow", "flood_beam", "fire", "puddle", "splash", "pool")):
                o.hide_render = True
            else:
                o.is_holdout = True
        bb = self._bbox(f)
        sc.render.use_border = bb is not None; sc.render.use_crop_to_border = False
        if bb: sc.render.border_min_x, sc.render.border_min_y, sc.render.border_max_x, sc.render.border_max_y = bb
        c2 = _cpu(); rk = B.X.render_still(out + "_kong", frame=f, post=False, scene=sc); c3 = _cpu(); rec["cpu_kong"] = round(c3 - c2, 2)
        for o, h, ho in st: o.hide_render = h; o.is_holdout = ho
        sc.render.use_border = False
        for kk, v in self.set_cy.items(): setattr(cy, kk, v)
        sc.render.use_motion_blur = False; sc.world = self.world_set
        # ---- composite + post
        W, H = self.W, self.H
        rgb, alpha, env, z, idx = B.render11.load_passes(r, W, H)
        ka = B.X._read_exr(rk["rgb"]); kz = B.X._read_exr(rk["z"])[..., 0]
        if ka.shape[1] != W:
            import cv2
            ka = cv2.resize(ka, (W, H), interpolation=cv2.INTER_AREA); kz = cv2.resize(kz, (W, H), interpolation=cv2.INTER_NEAREST)
        a = np.clip(ka[..., 3], 0, 1); krgb = np.maximum(ka[..., :3], 0) * KONG_LOOK["gain"]
        rgb = krgb + rgb * (1 - a[..., None]); env = env * (1 - a[..., None]); alpha = a + alpha * (1 - a)
        m = a > 0.5; z = np.where(m, kz, z).astype(np.float32); idx = np.where(m, 2.0, idx).astype(np.float32)
        shl = None
        if B.X._STATE.get("shafts", "post") == "post":
            import shafts as SH
            cones = [o for o in bpy.data.objects if o.get("fx") == "cone" and not o.hide_render]
            shl = SH.collect(sc, sc.camera, cones)
        info = dict(shafts=shl, frame=f, **B.render11.cam_info(sc)); info.update(post or {})
        info["sharp_idx"] = sorted(set(list(info.get("sharp_idx", ())) + [2]))
        post18.process(rgb, z, idx, info, out + ".png", None, alpha=alpha, env=env, kong_a=a)
        c4 = _cpu(); rec["cpu_post"] = round(c4 - c3, 2); rec["cpu"] = round(c4 - c0, 2)
        if not keep:
            for d_ in (r, rk):
                for kk in ("rgb", "z", "idx", "env"):
                    try: os.remove(d_[kk])
                    except Exception: pass
        self.log.append(rec)
        return rec


def _alive(o):
    try: o.name; return True
    except ReferenceError: return False


def _cpu():
    r = resource.getrusage(resource.RUSAGE_SELF); return r.ru_utime + r.ru_stime


def _seg_dist(p, a, b):
    ab = b - a; t = max(0.0, min(1.0, (p - a).dot(ab) / max(ab.length_squared, 1e-9)))
    return (p - (a + ab * t)).length
