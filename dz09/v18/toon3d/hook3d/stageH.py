"""hook3d/stageH.py -- HookStage: the look-H two-pass stage (film_b/stage3.Stage3 + fast/stageF.FastStage, both imported
read-only) generalised from "Kong alone" to the hook's whole cast, plus the puppet film's set helpers (door, hides, nudges,
fills, foreground props, windscreen) copied from v10/film/stage.py so the 24 hook shots can be staged shot by shot.

    F = HookStage(tier="preview", W=540, H=960, threads=1)
    F.begin(shot)                      # neutral set, shot.setup(F)
    F.bake(shot, g_first, g_last)      # poses of every actor of the shot, baked over the frames to render (half-frame keys)
    post = F.stage(shot, g)            # camera (keyed f-1, f, f+1), props, lights, face decals for film frame g
    F.render(out_noext, shot, g, post) # set pass + cast toon pass + composite + post18 (look H)

World = the hook's stage units (Kong 2.86). Film frame g = Blender frame g + 1. Nothing outside hook3d is written.
"""
import os, sys, math, time, json
sys.dont_write_bytecode = True
HERE = os.path.dirname(os.path.abspath(__file__)); T3DIR = os.path.dirname(HERE)
PROJ = os.path.abspath(os.path.join(T3DIR, "..", ".."))
for p in (os.path.join(T3DIR, "cast"), os.path.join(T3DIR, "fast"), os.path.join(T3DIR, "film_b"), os.path.join(T3DIR, "costume2"), HERE):
    if p not in sys.path: sys.path.insert(0, p)
sys.path.append(os.path.join(PROJ, "v10", "film"))            # common.py only (timing, cues, easing; no bpy, read-only)
import numpy as np
import bpy
from mathutils import Vector, Matrix, Euler, Quaternion
import stageF as SF
import stage3 as S3
from stage3 import B, T3, post18, KONG_LOOK, _alive, _cpu, _seg_dist
import presets
import t3_motion as M, t3_geom as G
import cast3d as C3
import costume2 as C2
import common as C

FPS = 24
KONG_H, CREW_H, DRV_H, DRV_SEAT_K = 2.86, 2.80, 2.70, 0.80     # the driver is 0.80 x his standing size in the seat (the puppet was 0.75 x: 2.03 / 2.70)
EXTRA_KINDS = ["rider", "old_man", "office_woman", "hoodie", "worker", "student", "teen", "salaryman", "pink", "yellow"]      # the stock cast3d extras (COSTUMES = False)
# ---- costume2 kits (v2 fix pass). COSTUMES = False gives the stock figures of the first staging pass back.
COSTUMES = True
KONG_KIT = None                     # the ONE-LINE SWITCH: "kong_plus" dresses Kong in the optional upgrade; None = the approved default Kong
CREW_KIT, DRV_KIT = "crew2", "driver2"
# the 7 costume2 extras over the 10 spots (EXTRA_SPOTS order; S04 lines spots 0-5 up in front of the dolly): people who stand next
# to each other are different kits; the delivery rider keeps spot 0 (the centre of S04, as the puppet film)
EXTRA_KITS = ["rider", "office_woman", "salaryman", "poncho", "worker", "student", "teen", "poncho", "office_woman", "worker"]
# look H set dressing of the approved test clip (film_b/perf.H_JOBS): flood split, work lamp at 30 % with its warm road pool x 4,
# the moon's mirror glint on the wet road x 0.02
LOOK_H = dict(flood_split=True, lamp_gain=0.30, light={"pool_lamp": 4.0, "moon_glint": 0.02}, hide=["paper_6"])


GLASS_TINT = (0.30, 0.36, 0.50)          # what the hero car's panes let through of a figure behind them (cast pass); the rest stays the set's glass
DIM_KEEP = 0.27                     # the driver in his seat in the dark car keeps this share of his toon colours (HookStage.dim)
DIM_AMBIENT = (0.006, 0.010, 0.026)  # what the cabin's dark adds instead


def facing(v):
    """rot_z (deg) of an actor that looks along the horizontal vector v (0 = toward -Y): the puppet film's convention."""
    return math.degrees(math.atan2(v[0], -v[1]))


def tree(ob):
    return [ob] + list(ob.children_recursive)


class HookStage(SF.FastStage):
    EXTRA_SPOTS = [(-6.9, 12.0, (0.3, 1.0)), (-6.1, 4.5, (-0.4, 1.0)), (-7.0, -4.0, (0.5, 1.0)), (-5.9, -13.0, (-0.2, 1.0)),
                   (-12.6, 8.0, (0.6, 1.0)), (-12.0, 47.5, (0.5, -1.0)), (-6.3, 52.0, (-0.3, -1.0)), (-12.7, 58.0, (0.4, -1.0)),
                   (-6.8, 64.0, (0.2, -1.0)), (-1.2, 44.0, (-0.8, -0.6))]          # v10/film/stage.Stage.EXTRA_SPOTS

    def __init__(self, tier="preview", W=540, H=960, threads=1, kspp=32, set_spp=4, extras=True):
        t0 = time.time()
        SF.FastStage.__init__(self, tier, W, H, threads=threads, kong_spp=kspp)
        self.tight = True
        self.kong_cy["adaptive_min_samples"] = min(8, kspp)
        if set_spp: self.set_cy["samples"] = set_spp; self.set_cy["adaptive_min_samples"] = min(self.set_cy["adaptive_min_samples"], set_spp)
        self.v = H >= W
        A = self.A; th = A["hero_heading"]
        self.fwd = Vector((-math.sin(th), math.cos(th), 0.0)); self.right = Vector((math.cos(th), math.sin(th), 0.0))
        self.K = Vector(A["kong_mark"]); self.seat = Vector(A["driver_seat"]); self.door_mid = Vector(A["door_mid"]); self.PM = Vector(A["kong_phone_mark"])
        for o in self.bike_a: o.hide_render = False             # Stage3 hid the fallen delivery bike for the test clip; the hook shows it (S06 hides it itself)
        self._door0 = None; self._hd = {}; self._hid = []; self._moved = []; self._fills = {}; self._undo = []; self._gl = {}
        self.cast_alpha = 1.0; self.glass_tint = GLASS_TINT
        # ---- cast
        k = self.kong
        self.crew = C3.Figure("crew", "crew", height=CREW_H)
        self.drv = C3.Figure("driver", "driver", height=DRV_H)
        if COSTUMES:
            C2.dress(self.crew, CREW_KIT); C2.dress(self.drv, DRV_KIT)
            if KONG_KIT: C2.dress(k, KONG_KIT)
        self.actors = {"kong": k, "crew": self.crew, "driver": self.drv}
        self.h0 = {"kong": KONG_H, "crew": CREW_H, "driver": DRV_H}
        self.extras = []
        if extras:
            for i, kind in enumerate(EXTRA_KINDS):
                h = 2.55 + 0.3 * C.hash01(i, 3)
                e = C2.make("x%d" % i, EXTRA_KITS[i], height=h) if COSTUMES else C3.Figure("x%d" % i, "extra_" + kind, height=h)
                self.actors["x%d" % i] = e; self.h0["x%d" % i] = h; self.extras.append(e)
        for a in self.actors.values(): a.arm.location = (0, 0, 0)
        self.extra_home = {}
        self._place_extras()
        import props3d
        self.props = props3d.build(self)                       # radio handset + hand, POV phone + hand, sweat drops, spark streaks
        import fixes3d
        fixes3d.ensure(self)                                   # v2 fix pass: hero cutter (S08 / S09), call screen on Kong's phone (S10), Kong's sweat drop
        self.refresh_cast()
        self._dim_setup()
        self.shot = None; self.on = []
        print("hook stage built in %.1f s (%d actors, %d cast objects)" % (time.time() - t0, len(self.actors), len(self.kong_objs)), flush=True)

    # ------------------------------------------------------------------------------------------------- bookkeeping
    def _dim_setup(self, who="driver"):
        """per-object dimmer for a figure inside the unlit car: every material of his meshes becomes
        surface * c + cabin ambient * (1 - c), c = the red of the OBJECT colour (Object Info node; white = 1 = untouched, which is
        every other object that shares the material). Opaque, so it writes no alpha (a tinted filter box round the seat did:
        it showed as a dark slab wherever it stuck out of the car). The ink shells (transparent back faces) are left alone."""
        self._dim_objs = [o for o in bpy.data.objects if o.type == "MESH" and o.name.startswith(who + "_")]
        done = set()
        for o in self._dim_objs:
            for m in o.data.materials:
                if m is None or m.name in done or not m.use_nodes: continue
                done.add(m.name); nt = m.node_tree
                if any(n.bl_idname == "ShaderNodeBsdfTransparent" for n in nt.nodes): continue
                out = next((n for n in nt.nodes if n.bl_idname == "ShaderNodeOutputMaterial"), None)
                if out is None or not out.inputs["Surface"].links: continue
                src = out.inputs["Surface"].links[0].from_socket
                oi = nt.nodes.new("ShaderNodeObjectInfo"); sep = nt.nodes.new("ShaderNodeSeparateColor"); nt.links.new(oi.outputs["Color"], sep.inputs[0])
                em = nt.nodes.new("ShaderNodeEmission"); em.inputs["Color"].default_value = DIM_AMBIENT + (1.0,); em.inputs["Strength"].default_value = 1.0
                mx = nt.nodes.new("ShaderNodeMixShader"); mx.name = "hook3d_dim"
                nt.links.new(sep.outputs[0], mx.inputs[0]); nt.links.new(em.outputs[0], mx.inputs[1]); nt.links.new(src, mx.inputs[2])
                nt.links.new(mx.outputs[0], out.inputs["Surface"])
        self.dim(1.0)

    def dim(self, c):
        """c = share of his own toon colours the driver keeps (1 = as lit as everybody)."""
        for o in self._dim_objs: o.color = (c, c, c, 1.0)

    def refresh_cast(self):
        """everything that belongs to the toon pass (actors, their props and ink shells, the hook props): pass index 2."""
        setn = set(o.name for o in self.set_objs if _alive(o)); rig = set(o.name for o in self.rig.values())
        self.kong_objs = [o for o in bpy.data.objects if o.name not in setn and o.name not in rig and o.type != "LIGHT" and o.type != "CAMERA"
                          and not o.name.startswith(("fg_", "FG_")) and not o.get("set_side")]
        self.hull_objs = set()
        for o in self.kong_objs:
            if o.type == "MESH":
                o.pass_index = 2
                if o.name.endswith("_ink"): self.hull_objs.add(o)
        return self.kong_objs

    def pick(self, vert, wide):
        return vert if self.v else wide

    def P(self, base, f=0.0, r=0.0, z=0.0):
        """base + f along the hero car's forward + r toward the driver's side (the action side) + z up."""
        return Vector(base) + self.fwd * f + self.right * r + Vector((0, 0, z))

    def DM0(self):
        return Vector((self.door_mid.x, self.door_mid.y, 0.0))

    def free(self, x, y, r=0.7):
        dg = bpy.context.evaluated_depsgraph_get()
        for dx, dy in ((0, 0), (r, 0), (-r, 0), (0, r), (0, -r)):
            hit, loc, n, i, ob, m = self.sc.ray_cast(dg, Vector((x + dx, y + dy, 6.0)), Vector((0, 0, -1)))
            if hit and loc.z > 0.25: return False
        return True

    def _place_extras(self):
        vis = [(a, [o.hide_viewport for o in a.objects]) for a in self.actors.values()]
        for a in self.actors.values(): a.arm.location = (0, 0, -500.0)           # out of the rays' way while looking for free deck
        bpy.context.view_layer.update()
        for i, e in enumerate(self.extras):
            x, y, fv = self.EXTRA_SPOTS[i]
            for k in range(40):
                dx = ((k % 5) - 2) * 0.35; dy = (k // 5) * 0.8 * (1 if k % 2 else -1)
                if self.free(x + dx, y + dy, 0.55): x, y = x + dx, y + dy; break
            self.extra_home[e.name] = ((x, y, 0.0), facing(fv))
        for a in self.actors.values(): a.arm.location = (0, 0, 0)
        bpy.context.view_layer.update()

    # ------------------------------------------------------------------------------------------------ set helpers
    # copies of v10/film/stage.Stage.door / hide_roots / nudge / fill and of its module helpers (the puppet film is not imported)
    def door(self, angle_deg):
        """swing the hero car's crushed driver door about its front hinge (0 = shut, 68 = pried open)."""
        ob = bpy.data.objects.get(self.A["hero_car"] + "_door_fr")
        if ob is None: return
        if self._door0 is None:
            bpy.context.view_layer.update()
            M0 = ob.matrix_world.copy(); pts = [M0 @ Vector(c) for c in ob.bound_box]
            f = [p.dot(self.fwd) for p in pts]; r = [p.dot(self.right) for p in pts]
            hinge = self.fwd * max(f) + self.right * (max(r) - 0.05)
            self._door0 = (M0, Vector((hinge.x, hinge.y, 0.0)))
            self._door_ang = 0.0
        if abs(getattr(self, "_door_ang", 1e9) - angle_deg) < 1e-6: return
        self._door_ang = angle_deg
        M0, h = self._door0
        R = Matrix.Translation(h) @ Matrix.Rotation(math.radians(angle_deg), 4, "Z") @ Matrix.Translation(-h)
        ob.matrix_world = R @ M0
        if not self._gl.get("all_clear"): self.door_glass(angle_deg > 5.0, only_door=True)
        for key, nm in (("m0", "_handle"), ("m1", "_mirror")):
            o2 = bpy.data.objects.get(self.A["hero_car"] + nm)
            if o2 is not None:
                if key not in self._hd: self._hd[key] = o2.matrix_world.copy()
                o2.matrix_world = R @ self._hd[key]

    def door_point(self, u=0.5, z=1.6, out=0.0):
        """world point on the swung door: u 0 = hinge (front) .. 1 = free edge, `out` = off the outer skin."""
        ob = bpy.data.objects.get(self.A["hero_car"] + "_door_fr"); M0, h = self._door0 if self._door0 else (None, None)
        if M0 is None: self.door(0.0); M0, h = self._door0
        pts = [M0 @ Vector(c) for c in ob.bound_box]; f = [p.dot(self.fwd) for p in pts]; r = [p.dot(self.right) for p in pts]
        p0 = self.fwd * (max(f) - (max(f) - min(f)) * u) + self.right * (max(r) + out); p0.z = z
        R = Matrix.Translation(h) @ Matrix.Rotation(math.radians(getattr(self, "_door_ang", 0.0)), 4, "Z") @ Matrix.Translation(-h)
        return R @ p0

    def door_glass(self, clear, only_door=False):
        GLs = self._gl
        if not only_door: GLs["all_clear"] = clear
        obs = [o for o in (bpy.data.objects.get(self.A["hero_car"] + n) for n in ("_door_fr", "_body")) if o]
        if "orig" not in GLs:
            GLs["orig"] = {o.name: [m.name for m in o.data.materials] for o in obs}
            m = bpy.data.materials.new("hook3d_no_glass"); m.use_nodes = True; nt = m.node_tree; nt.nodes.clear()
            o = nt.nodes.new("ShaderNodeOutputMaterial"); t = nt.nodes.new("ShaderNodeBsdfTransparent"); nt.links.new(t.outputs[0], o.inputs[0])
            GLs["none"] = m
        for d in (obs[:1] if only_door else obs):
            for i, nm in enumerate(GLs["orig"][d.name]):
                if nm.startswith("glass"): d.data.materials[i] = GLs["none"] if clear else bpy.data.materials[nm]

    def _glass_pass(self, clear):
        """cast pass only: every pane of the hero car becomes a plain transparent filter of colour self.glass_tint, so the car can
        be a holdout and the driver still shows behind the glass (Cycles keeps a holdout object's transparency): the cast pass
        then carries `tint` x the driver with alpha `tint`, and the composite leaves (1 - tint) of the set's own glass (its
        reflections, rain streaks, cracks) over him. Panes the shot cleared (door_glass(True)) stay fully clear. Restored after."""
        GLs = self._gl
        if "orig" not in GLs: self.door_glass(False); GLs["all_clear"] = False
        if "tint" not in GLs:
            m = bpy.data.materials.new("hook3d_glass_pass"); m.use_nodes = True; nt = m.node_tree; nt.nodes.clear()
            o = nt.nodes.new("ShaderNodeOutputMaterial"); t = nt.nodes.new("ShaderNodeBsdfTransparent"); nt.links.new(t.outputs[0], o.inputs[0]); GLs["tint"] = m
        tn = GLs["tint"].node_tree.nodes["Transparent BSDF"]; tn.inputs["Color"].default_value = tuple(self.glass_tint) + (1.0,)
        st = GLs.setdefault("pass_state", None)
        if clear and st is None:
            GLs["pass_state"] = {nm: [m.name if m else None for m in bpy.data.objects[nm].data.materials] for nm in GLs["orig"]}
            for nm in GLs["orig"]:
                d = bpy.data.objects[nm]
                for i, mn in enumerate(GLs["orig"][nm]):
                    if mn.startswith("glass") and d.data.materials[i] is not GLs["none"]: d.data.materials[i] = GLs["tint"]
        elif not clear and st is not None:
            for nm, mats in st.items():
                d = bpy.data.objects[nm]
                for i, mn in enumerate(mats):
                    if mn: d.data.materials[i] = bpy.data.materials[mn]
            GLs["pass_state"] = None

    def windscreen_soft(self, on):
        m = bpy.data.materials.get("glass_hero")
        if m is None: return
        for n in m.node_tree.nodes:
            if n.type == "BSDF_PRINCIPLED":
                if "s0" not in n: n["s0"] = n.inputs["Specular IOR Level"].default_value
                n.inputs["Specular IOR Level"].default_value = 0.05 if on else n["s0"]
            if n.type == "BSDF_GLOSSY":
                if "r0" not in n: n["r0"] = n.inputs["Roughness"].default_value
                n.inputs["Roughness"].default_value = 0.12 if on else n["r0"]
                if "c0" not in n: n["c0"] = list(n.inputs["Color"].default_value)
                n.inputs["Color"].default_value = [c * (0.22 if on else 1.0) for c in n["c0"][:3]] + [1.0]

    def crack_window(self, on, center=(0.5, 0.5), r0=0.14, r1=0.30, floor=0.0, ky=1.0):
        """thin the hero windscreen's crack overlay inside a soft window of the frame (v10/film/stage.crack_window)."""
        m = bpy.data.materials.get("glass_hero")
        if m is None: return
        nt = m.node_tree; mr = nt.nodes.get("film_crack_mask")
        if mr is None:
            mix = next((n for n in nt.nodes if n.type == "MIX_SHADER" and n.inputs[0].is_linked and n.inputs[0].links[0].from_node.type == "TEX_IMAGE"), None)
            if mix is None: return
            alpha = mix.inputs[0].links[0].from_socket
            tc = nt.nodes.new("ShaderNodeTexCoord"); mp = nt.nodes.new("ShaderNodeMapping"); mp.name = "film_crack_map"
            nt.links.new(tc.outputs["Window"], mp.inputs["Vector"])
            ln = nt.nodes.new("ShaderNodeVectorMath"); ln.operation = "LENGTH"; nt.links.new(mp.outputs[0], ln.inputs[0])
            mr = nt.nodes.new("ShaderNodeMapRange"); mr.name = "film_crack_mask"; mr.interpolation_type = "SMOOTHSTEP"
            nt.links.new(ln.outputs["Value"], mr.inputs["Value"])
            mul = nt.nodes.new("ShaderNodeMath"); mul.operation = "MULTIPLY"
            nt.links.new(alpha, mul.inputs[0]); nt.links.new(mr.outputs["Result"], mul.inputs[1]); nt.links.new(mul.outputs[0], mix.inputs[0])
        mp = nt.nodes["film_crack_map"]
        mp.inputs["Location"].default_value = (-center[0], -center[1] * ky, 0.0); mp.inputs["Scale"].default_value = (1.0, ky, 0.0)
        mr.inputs["From Min"].default_value = r0; mr.inputs["From Max"].default_value = r1
        mr.inputs["To Min"].default_value = floor if on else 1.0; mr.inputs["To Max"].default_value = 1.0

    def hide_roots(self, roots):
        for r in roots:
            ob = bpy.data.objects.get(r)
            if not ob: continue
            for o in tree(ob):
                if not o.hide_render: o.hide_render = True; self._hid.append(o)

    def hide_prefix(self, prefixes):
        for o in bpy.data.objects:
            if o.name.startswith(tuple(prefixes)) and not o.hide_render and o.name in self._setnames: o.hide_render = True; self._hid.append(o)

    def nudge(self, name, dloc=(0, 0, 0), scale=None):
        ob = bpy.data.objects.get(name)
        if ob is None: return None
        bpy.context.view_layer.update()
        if not any(o is ob for o, _ in self._moved): self._moved.append((ob, ob.matrix_world.copy()))
        Mx = ob.matrix_world.copy()
        if scale is not None:
            c = Mx.translation.copy(); Mx = Matrix.Translation(c) @ Matrix.Scale(scale, 4) @ Matrix.Translation(-c) @ Mx
        ob.matrix_world = Matrix.Translation(Vector(dloc)) @ Mx
        return ob

    def fill(self, name, loc=None, power=0.0, color=(0.72, 0.82, 1.0), size=0.5):
        ob = bpy.data.objects.get(name)
        if ob is None:
            ld = bpy.data.lights.new(name, "POINT"); ob = bpy.data.objects.new(name, ld); self.sc.collection.objects.link(ob)
            ob.visible_glossy = False; ob.visible_transmission = False; ob.visible_camera = False
            self.set_objs.append(ob); self.set_lights.append(ob)
        ob.data.energy = power; ob.data.color = color; ob.data.shadow_soft_size = size; ob.hide_render = power <= 0
        if loc is not None: ob.location = loc
        self._fills[name] = ob
        return ob

    def foreground(self, kind, side="left", cover=0.3, depth=1.4, seed=1):
        """a dark out-of-focus framing prop built at the current camera (v11/set/presets.foreground); it belongs to the set pass."""
        bpy.context.view_layer.update()
        before = set(o.name for o in bpy.data.objects)
        presets.foreground(self.cam, kind, side=side, cover=cover, depth=depth, seed=seed)
        for o in bpy.data.objects:
            if o.name not in before: o["set_side"] = 1; self.set_objs.append(o)
        self.refresh_cast()

    def practical(self, name, k):
        B.practical(name, k)

    # ------------------------------------------------------------------------------------------------------ camera
    def camera(self, loc, look, lens, roll=0.0, focus=None, k=7.0, kmax=22.0, clip=0.05, shake=None):
        """the puppet film's camera call (v10/film/stage.Stage.camera): loc / look world points, lens mm, roll deg, focus point,
        k / kmax = lens blur of the set's post, shake = (yaw, pitch, roll) deg from common.shake()."""
        cam = self.cam; loc = Vector(loc); look = Vector(look)
        q = (look - loc).to_track_quat("-Z", "Y")
        q = q @ Quaternion((0, 0, 1), math.radians(roll + (shake[2] if shake else 0.0)))
        if shake: q = q @ Euler((math.radians(shake[1]), math.radians(shake[0]), 0), "XYZ").to_quaternion()
        cam.rotation_mode = "XYZ"; cam.location = loc; cam.rotation_euler = q.to_euler("XYZ", cam.rotation_euler)
        cam.data.lens = lens; cam.data.clip_start = clip
        cam["preset"] = "look"; cam["aspect"] = "9:16" if self.v else "16:9"
        cam["focus"] = tuple(focus if focus is not None else look); cam["coc_k"] = float(k); cam["coc_max"] = float(kmax); cam["dof_k"] = 1.0
        return cam

    def cam_at(self, shot, gf):
        g0, g1 = shot.RANGE; u = (gf - g0) / float(max(g1 - g0 - 1, 1))
        return shot.cam(self, gf, gf / float(FPS), u)

    # --------------------------------------------------------------------------------------------- shot life cycle
    def begin(self, shot):
        """neutral stage (what v10/film/stage.Stage.begin resets), look-H dressing, then the shot's own setup."""
        self.shot = shot
        if not hasattr(self, "_setnames"): self._setnames = set(o.name for o in self.set_objs if _alive(o))
        for o in self._hid:
            try: o.hide_render = False
            except ReferenceError: pass
        self._hid = []
        for ob, m0 in self._moved: ob.matrix_world = m0
        self._moved = []
        for kind, o, v in self._undo:
            try:
                if kind == "energy": o.energy = v
            except ReferenceError: pass
        self._undo = []
        bpy.context.view_layer.update()
        presets.clear_foreground()
        for nm in list(self._fills): self.fill(nm)
        for nm in ("sodium_2_1", "sodium_2_-1", "moon_key", "flood_key", "headlight_l2_b_-1", "headlight_l2_b_1"): B.practical(nm, 1.0)
        B.pov_windscreen(self.A, False)
        self.door_glass(False); self.windscreen_soft(False); self.crack_window(False)
        self.door(0.0)
        self.hide_prefix(LOOK_H["hide"])
        S3.flood_split(LOOK_H["flood_split"])
        self.cast_alpha = 1.0; self.glass_tint = GLASS_TINT; self.lamp_spec = None; self.key_az = None; self.key_gain = 1.0; self.rim_gain = 1.0
        for a in self.actors.values(): a.hide(True)
        for p in self.props.values(): p.show(False)
        if getattr(self, "kscreen", None) is not None: self.kscreen.show(False)
        self.post = {"exposure": 1.6}
        g0, g1 = shot.RANGE
        self.cam_at(shot, (g0 + g1) // 2); bpy.context.view_layer.update()        # one-time decisions (foreground props) are taken at the middle frame
        if hasattr(shot, "setup"): shot.setup(self)
        lamp = self.lamp_spec or dict(base=(-0.9, 31.6), aim=(-4.9, 32.4, 0.6), energy=9000.0)
        self.lamp_spec = lamp
        self.lamp(tuple(lamp["base"])[:2], tuple(lamp["aim"]), lamp["energy"] * LOOK_H["lamp_gain"])
        seen = set()
        for nm, kk in LOOK_H["light"].items():
            for o in bpy.data.objects:
                if o.type == "LIGHT" and o.name.startswith(nm) and o.data.name not in seen:
                    seen.add(o.data.name); self._undo.append(("energy", o.data, o.data.energy)); o.data.energy *= kk
        self.refresh_cast()

    def set_lamp(self, base, aim, energy=9000.0):
        """the shot's warm work lamp (set light + the direction of the cast's key sun). Call it in setup()."""
        self.lamp_spec = dict(base=tuple(base)[:2], aim=tuple(aim), energy=energy)

    def _scale(self, nm, d):
        a = self.actors[nm]; h = d.get("h") or self.h0[nm]
        sc_ = S3.SC * h / KONG_H if nm == "kong" else h / a.h_model
        a.scale = sc_; a.arm.scale = (sc_,) * 3; a.arm.location = (0, 0, 0); a.arm.rotation_euler = (0, 0, 0)
        mt = getattr(a, "mat_top", None)
        if mt is not None:
            for nd in mt.node_tree.nodes:
                if nd.name == "inv_scale": nd.inputs[1].default_value = 1.0 / sc_
        return sc_

    @staticmethod
    def _pose(d, sc_):
        """cast entry -> solver pose. raw = the pose already carries its own root / planted feet in model metres (t3_motion.Steps)."""
        P = dict(d["P"])
        if d.get("raw"): return P
        loc = d["loc"]
        P["root"] = (loc[0] / sc_, loc[1] / sc_, (loc[2] if len(loc) > 2 else 0.0) / sc_, d.get("rot", 0.0))
        P.setdefault("foot_space", "root")
        return P

    def solve_point(self, shot, nm, g, bone, p_rest):
        """world position of a rest-space point carried by `bone` of actor nm in the shot's pose at film frame g (no bake, no springs)."""
        d = shot.cast(self, float(g))[nm]; return self.solve_entry(nm, d, bone, p_rest)

    def solve_entry(self, nm, d, bone, p_rest):
        a = self.actors[nm]; sc_ = self._scale(nm, d); D = a.solve(self._pose(d, sc_))
        return Matrix.Diagonal((sc_, sc_, sc_, 1.0)) @ (D[bone] @ Vector(p_rest))

    def bake(self, shot, ga, gb, _again=True):
        """bake every actor of the shot over film frames ga..gb (inclusive). cast(F, g) gives, per actor, dict(loc, rot, P[, h][, raw])."""
        cast0 = shot.cast(self, float(ga)); self.on = list(cast0.keys()); t0 = time.time()
        for nm, a in self.actors.items():
            if nm not in cast0: a.hide(True); continue
            a.hide(False)
            sc_ = self._scale(nm, cast0[nm])

            def fn(t, nm=nm, sc_=sc_):
                return self._pose(shot.cast(self, ga + t * FPS)[nm], sc_)
            a.bake(fn, ga + 1, gb + 1, fps=FPS)
        bpy.context.view_layer.update()
        self._baked = (ga, gb)
        if _again and hasattr(shot, "baked") and shot.baked(self, ga, gb): self.bake(shot, ga, gb, _again=False)   # the shot moved a mark from the baked pose
        return time.time() - t0

    def chest(self, nm, f):
        a = self.actors[nm]; return a.arm.matrix_world @ (a.Dlog[f]["chest"] @ a.rest["chest"])

    def head(self, nm, f):
        a = self.actors[nm]; return a.arm.matrix_world @ (a.Dlog[f]["head"] @ Vector(T3.HEAD_C))

    def stage(self, shot, g):
        """camera keyed, props, lights and face decals for film frame g. Returns the post options."""
        sc = self.sc; f = g + 1; t = g / float(FPS); g0, g1 = shot.RANGE; u = (g - g0) / float(max(g1 - g0 - 1, 1))
        sc.frame_set(f)
        self.key_camera(lambda ff: self.cam_at(shot, ff - 1), f)
        sc.frame_set(f); bpy.context.view_layer.update()
        post = dict(self.post)
        if hasattr(shot, "props"):
            r = shot.props(self, g, t, u)
            if r: post.update(r)
        post.update(getattr(shot, "POST", {}))
        bpy.context.view_layer.update()
        # ---- the cast's suns: warm key from the work lamp's side, cool rim from the far side of the lens axis (film_b/runB.stage)
        L = KONG_LOOK; lamp = self.lamp_spec
        subj = getattr(shot, "SUBJECT", None) or (self.on[0] if self.on else None)
        kp = self.chest(subj, f) if subj in self.on else Vector(self.cam["focus"])
        cp = self.cam.matrix_world.translation
        lp = Vector((lamp["base"][0], lamp["base"][1], 2.25)); kd = kp - lp; hl = Vector((kd.x, kd.y, 0)).length; kd.z = -0.36 * hl
        v = Vector((kp.x - cp.x, kp.y - cp.y, 0.0))
        v = v.normalized() if v.length > 1e-6 else Vector((0, 1, 0))
        if self.key_az is not None:
            az = math.radians(self.key_az); kd = Vector((v.x * math.cos(az) + v.y * math.sin(az), -v.x * math.sin(az) + v.y * math.cos(az), -0.36))
        kdh = Vector((kd.x, kd.y, 0)).normalized(); side = 1.0 if (v.x * kdh.y - v.y * kdh.x) > 0 else -1.0
        a_r = math.radians(132.0) * side
        rd = Vector((v.x * math.cos(a_r) - v.y * math.sin(a_r), v.x * math.sin(a_r) + v.y * math.cos(a_r), -0.42))
        e_key = L["key"] * self.key_gain; e_rim = L["rim"] * self.rim_gain
        self.aim("key", kd, e_key); self.aim("rim", rd, e_rim, tuple(L["rim_color"])); self.rig["red"].data.energy = 0.0
        # the driver in his seat in the dark car is seen through the cabin's shade filter, unless the shot is about him
        self.cabin_shade.show(False)                                   # the filter box is retired (it wrote alpha outside the car)
        self.dim(DIM_KEEP if ("driver" in self.on and getattr(shot, "CABIN_SHADE", subj != "driver")) else 1.0)
        acts = [self.actors[n] for n in self.on]
        for a in acts: T3.set_key(a, kd, e_key, L["key_color"])
        T3.sync(sc, acts, f)
        post["sharp_idx"] = sorted(set(list(post.get("sharp_idx", ())) + [2]))
        return post

    # ------------------------------------------------------------------------------------------------------ passes
    def _cast_objs(self):
        return [o for o in self.kong_objs if _alive(o)]

    def set_pass(self, out, f, post=None):
        sc = self.sc; cy = sc.cycles; rec = dict(f=f)
        kobjs = self._cast_objs(); vis0 = {o.name: o.hide_render for o in kobjs}
        for kk, v in self.set_cy.items(): self._put(cy, kk, v)
        self._put(sc.render, "use_motion_blur", False); self._put(sc.render, "resolution_percentage", self.set_pct); self._put(sc.render, "use_border", False)
        if sc.world != self.world_set: sc.world = self.world_set
        self._glass_pass(False)
        for o in kobjs:
            if o.type == "MESH":
                self._put(o, "visible_camera", False)
                if o in self.hull_objs or o is self.buzz or o.get("no_set"): self._put(o, "hide_render", True)
        for o in self.rig.values(): self._put(o, "hide_render", True)
        c0 = _cpu(); w0 = time.time(); r = B.X.render_still(out + "_set", frame=f, post=False, scene=sc); c1 = _cpu()
        rec["cpu_set"] = round(c1 - c0, 2); rec["wall_set"] = round(time.time() - w0, 2)
        for o in kobjs: self._put(o, "hide_render", vis0[o.name])
        self.make_info(f, post)
        return r, rec

    def _anchors(self, f):
        pts = []
        for n in self.on:
            a = self.actors[n]
            if f in a.Dlog: pts.append(self.chest(n, f)); pts.append(self.head(n, f))
        for p in self.props.values():
            if p.on: pts.append(p.root.matrix_world.translation.copy())
        return pts

    def _bbox(self, f, pad=0.42, margin=0.03):
        from bpy_extras.object_utils import world_to_camera_view as w2c
        xs = []; ys = []
        for n in self.on:
            k = self.actors[n]
            for g in (f - 1, f, f + 1):
                D = k.Dlog.get(g)
                if D is None: continue
                for bn, Mx in D.items():
                    if bn.startswith("hair."): continue
                    p = k.arm.matrix_world @ (Mx @ k.rest[bn])
                    for sx in (-1, 1):
                        for sy in (-1, 1):
                            for sz in (-1, 1):
                                v = w2c(self.sc, self.cam, p + Vector((sx, sy, sz)) * pad * k.scale)
                                if v.z > 0: xs.append(v.x); ys.append(v.y)
        for p in self.props.values():
            if not p.on: continue
            c = p.root.matrix_world.translation
            for sx in (-1, 1):
                for sy in (-1, 1):
                    for sz in (-1, 1):
                        v = w2c(self.sc, self.cam, c + Vector((sx, sy, sz)) * p.radius)
                        if v.z > 0: xs.append(v.x); ys.append(v.y)
                        else: xs += [0.0, 1.0]; ys += [0.0, 1.0]
        if not xs: return None
        b = (max(0.0, min(xs) - margin), max(0.0, min(ys) - margin), min(1.0, max(xs) + margin), min(1.0, max(ys) + margin))
        return b if b[2] > b[0] + 0.01 and b[3] > b[1] + 0.01 else None

    def kong_pass(self, out, f, near=2.4, shutter=0.5):
        sc = self.sc; cy = sc.cycles; rec = {}
        self.kong_enter()
        kobjs = self._cast_objs()
        for kk, v in self.kong_cy.items(): self._put(cy, kk, v)
        self._put(sc.render, "use_motion_blur", True); self._put(sc.render, "motion_blur_shutter", shutter)
        self._put(sc.render, "resolution_percentage", 100)
        if sc.world != self.world_black: sc.world = self.world_black
        self._glass_pass(True)
        for o in kobjs:
            if o.type == "MESH": self._put(o, "visible_camera", True)
        for o in self.rig.values(): self._put(o, "hide_render", o.data.energy <= 0.0)
        cp = self.cam.matrix_world.translation; anchors = self._anchors(f); nh = 0
        for o, h0, ho0 in self._kong_state:
            if not _alive(o): continue
            if o.type == "LIGHT": self._put(o, "hide_render", True); continue
            if h0 or o.type not in ("MESH", "CURVE", "EMPTY"): continue
            if o.type == "EMPTY" and o.instance_type != "COLLECTION": continue
            p = o.matrix_world.translation
            big = max(o.dimensions) if o.type != "EMPTY" else 8.0
            nm = o.name
            far = big > 40.0 or nm.startswith(("steam", "smoke", "haze", "fog", "rain", "decal", "glow", "flood_beam", "fire", "puddle", "splash", "pool"))
            if not far: far = min((_seg_dist(p, cp, kp) for kp in anchors), default=1e9) > near + 0.5 * big
            if far:
                self._put(o, "hide_render", True); self._put(o, "is_holdout", ho0)
            else:
                self._put(o, "hide_render", False); self._put(o, "is_holdout", True); nh += 1
        bb = self._bbox(f)
        if self.tight and bb:
            bt = self._bbox_tight(f)
            if bt: bb = (max(bb[0], bt[0]), max(bb[1], bt[1]), min(bb[2], bt[2]), min(bb[3], bt[3]))
            if bb[2] <= bb[0] + 0.01 or bb[3] <= bb[1] + 0.01: bb = self._bbox(f)
        self._bb = bb
        self._put(sc.render, "use_border", bb is not None); self._put(sc.render, "use_crop_to_border", False)
        if bb: sc.render.border_min_x, sc.render.border_min_y, sc.render.border_max_x, sc.render.border_max_y = bb
        c2 = _cpu(); w0 = time.time(); rk = B.X.render_still(out + "_kong", frame=f, post=False, scene=sc); c3 = _cpu()
        rec["cpu_kong"] = round(c3 - c2, 2); rec["wall_kong"] = round(time.time() - w0, 2); rec["holdouts"] = nh
        rec["bbox_frac"] = round((bb[2] - bb[0]) * (bb[3] - bb[1]), 3) if bb else 1.0
        self._glass_pass(False)
        return rk, rec

    def _bbox_tight(self, f, margin=0.035):
        from bpy_extras.object_utils import world_to_camera_view as w2c
        sc = self.sc; cam = self.cam
        dg = bpy.context.evaluated_depsgraph_get()
        Pm = np.array(cam.calc_matrix_camera(dg, x=sc.render.resolution_x, y=sc.render.resolution_y) @ cam.matrix_world.inverted())
        lo = np.array([1e9, 1e9]); hi = -lo; behind = False
        for o in self._cast_objs():
            if o.type != "MESH" or o.hide_render: continue
            ev = o.evaluated_get(dg); me = ev.data; n = len(me.vertices)
            if n == 0: continue
            co = np.empty(n * 3, np.float32); me.vertices.foreach_get("co", co); co = co.reshape(-1, 3).astype(np.float64)
            Mw = np.array(ev.matrix_world); w = co @ Mw[:3, :3].T + Mw[:3, 3]
            h = np.c_[w, np.ones(n)] @ Pm.T
            if (h[:, 3] <= 1e-4).any(): behind = True; continue
            xy = h[:, :2] / h[:, 3:4] * 0.5 + 0.5
            lo = np.minimum(lo, xy.min(0)); hi = np.maximum(hi, xy.max(0))
        if behind or hi[0] < lo[0]: return None
        mv = 0.0
        for nm in self.on:
            k = self.actors[nm]; D0, D1 = k.Dlog.get(f - 1), k.Dlog.get(f + 1)
            if D0 and D1:
                for n_ in D0:
                    if n_ not in D1: continue
                    a = w2c(sc, cam, k.arm.matrix_world @ (D0[n_] @ k.rest[n_])); b = w2c(sc, cam, k.arm.matrix_world @ (D1[n_] @ k.rest[n_]))
                    mv = max(mv, abs(a.x - b.x), abs(a.y - b.y))
        m = margin + 0.25 * mv
        return (max(0.0, lo[0] - m), max(0.0, lo[1] - m), min(1.0, hi[0] + m), min(1.0, hi[1] + m))

    def comp(self, out, r, rk, f, keep=False):
        c3 = _cpu(); W, H = self.W, self.H
        rgb, alpha, env, z, idx = B.render11.load_passes(r, W, H)
        ka = B.X._read_exr(rk["rgb"]); kz = B.X._read_exr(rk["z"])[..., 0]
        if ka.shape[1] != W:
            import cv2
            ka = cv2.resize(ka, (W, H), interpolation=cv2.INTER_AREA); kz = cv2.resize(kz, (W, H), interpolation=cv2.INTER_NEAREST)
        g_ = float(self.cast_alpha)                                  # < 1: the cast sits behind glass (S18): a share of the pane's cracks and streaks stays over it
        a = np.clip(ka[..., 3], 0, 1) * g_; krgb = np.maximum(ka[..., :3], 0) * KONG_LOOK["gain"] * g_
        rgb = krgb + rgb * (1 - a[..., None]); env = env * (1 - a[..., None]); alpha = a + alpha * (1 - a)
        m = a > 0.5; z = np.where(m, kz, z).astype(np.float32); idx = np.where(m, 2.0, idx).astype(np.float32)
        info = self.infos.pop(f) if not keep else self.infos[f]
        post18.process(rgb, z, idx, info, out + ".png", None, alpha=alpha, env=env, kong_a=a)
        if not keep:
            for d_ in (r, rk):
                for kk in ("rgb", "z", "idx", "env"):
                    try: os.remove(d_[kk])
                    except Exception: pass
        return dict(cpu_post=round(_cpu() - c3, 2))

    def render(self, out, shot, g, post, keep=False):
        """one film frame through the two-pass look-H pipeline -> out + '.png'. Call stage(shot, g) first."""
        f = g + 1
        r, rec = self.set_pass(out, f, post=post)
        rk, rec2 = self.kong_pass(out, f); rec.update(rec2)
        rec.update(self.comp(out, r, rk, f, keep=keep))
        self.kong_leave()
        rec["cpu"] = round(rec["cpu_set"] + rec["cpu_kong"] + rec["cpu_post"], 2)
        return rec
