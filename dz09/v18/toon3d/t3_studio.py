"""t3_studio.py -- the neutral proof studio: light backdrop, soft key, rim, shadow-catching floor, Cycles CPU settings."""
import os, math, time
import numpy as np
import bpy
from mathutils import Vector, Matrix
import toon3d as T3

BG = (253, 243, 232)            # the sheet's paper colour


def reset():
    bpy.ops.wm.read_factory_settings(use_empty=True)
    sc = bpy.context.scene
    return sc


def setup(res=(720, 1280), spp=96, blur=True, threads=4, shutter=0.5, denoise=False, noise=0.012, min_spp=8):
    """spp = the adaptive ceiling: flat backdrop pixels stop at min_spp, the two-light toon surfaces and blurred edges go on."""
    sc = bpy.context.scene
    sc.render.engine = "CYCLES"; cy = sc.cycles
    cy.device = "CPU"; cy.samples = spp; cy.use_denoising = denoise
    cy.use_adaptive_sampling = True; cy.adaptive_threshold = noise; cy.adaptive_min_samples = min_spp
    cy.max_bounces = 0; cy.diffuse_bounces = 0; cy.glossy_bounces = 0; cy.transmission_bounces = 0; cy.volume_bounces = 0
    cy.transparent_max_bounces = 24; cy.caustics_reflective = False; cy.caustics_refractive = False
    cy.pixel_filter_type = "BLACKMAN_HARRIS"; cy.filter_width = 1.5
    sc.render.threads_mode = "FIXED"; sc.render.threads = threads
    sc.render.resolution_x, sc.render.resolution_y = res; sc.render.resolution_percentage = 100
    sc.render.film_transparent = True
    sc.render.use_motion_blur = blur; sc.render.motion_blur_shutter = shutter
    sc.render.image_settings.file_format = "PNG"; sc.render.image_settings.color_mode = "RGBA"; sc.render.image_settings.compression = 15
    sc.view_settings.view_transform = "Standard"; sc.view_settings.look = "None"; sc.view_settings.exposure = 0; sc.view_settings.gamma = 1
    sc.render.fps = 24
    try: sc.render.use_persistent_data = True
    except Exception: pass
    return sc


def _lin(c):
    return tuple(((x / 255.0) / 12.92 if x / 255.0 <= 0.04045 else ((x / 255.0 + 0.055) / 1.055) ** 2.4) for x in c)


def studio(key=3.14159, rim=1.6, shadow=0.74, bg=BG):
    """backdrop of one flat colour: the floor is a diffuse + emission plane whose lit tone equals the world colour (no horizon),
    its shadow tone is `shadow` x that. Key sun from the front right of the character, rim sun from behind his left (the rim is
    light-linked away from the floor so the floor has one light and converges at the minimum sample count)."""
    sc = bpy.context.scene; sc.render.film_transparent = False
    B = _lin(bg)
    w = bpy.data.worlds.new("w"); sc.world = w; w.use_nodes = True; nt = w.node_tree
    lp = nt.nodes.new("ShaderNodeLightPath"); bgn = nt.nodes["Background"]; bgn.inputs[0].default_value = B + (1,)
    nt.links.new(lp.outputs["Is Camera Ray"], bgn.inputs[1])
    me = bpy.data.meshes.new("floor"); s = 80
    me.from_pydata([(-s, -s, 0), (s, -s, 0), (s, s, 0), (-s, s, 0)], [], [(0, 1, 2, 3)])
    fl = bpy.data.objects.new("floor", me); sc.collection.objects.link(fl)
    def sun(name, strength, rot, angle=4.0, col=(1, 1, 1)):
        ld = bpy.data.lights.new(name, "SUN"); ld.energy = strength; ld.angle = math.radians(angle); ld.color = col
        ob = bpy.data.objects.new(name, ld); sc.collection.objects.link(ob); ob.rotation_euler = [math.radians(a) for a in rot]
        return ob
    k = sun("key", key, (62, 0, -30), 1.5)
    r = sun("rim", rim, (76, 0, 152), 1.0, (0.92, 0.96, 1.0))
    cosz = math.cos(math.radians(62))
    m = bpy.data.materials.new("floor"); m.use_nodes = True; me.materials.append(m); nt = m.node_tree; nt.nodes.clear()
    out = nt.nodes.new("ShaderNodeOutputMaterial"); df = nt.nodes.new("ShaderNodeBsdfDiffuse"); em = nt.nodes.new("ShaderNodeEmission"); ad = nt.nodes.new("ShaderNodeAddShader")
    df.inputs["Color"].default_value = tuple(min(1.0, c * (1 - shadow) / (cosz * key / math.pi)) for c in B) + (1,)
    em.inputs["Color"].default_value = tuple(c * shadow for c in B) + (1,); em.inputs["Strength"].default_value = 1.0
    nt.links.new(df.outputs[0], ad.inputs[0]); nt.links.new(em.outputs[0], ad.inputs[1]); nt.links.new(ad.outputs[0], out.inputs["Surface"])
    try:
        col = bpy.data.collections.new("rim_not_floor"); col.objects.link(fl)
        r.light_linking.receiver_collection = col
        col.collection_objects[0].light_linking.link_state = "EXCLUDE"
    except Exception as e:
        print("light linking failed", e)
    return dict(floor=fl, key=k, rim=r)


def camera(loc, look, lens=50.0, name="cam"):
    sc = bpy.context.scene
    cd = bpy.data.cameras.get(name) or bpy.data.cameras.new(name)
    ob = bpy.data.objects.get(name)
    if ob is None:
        ob = bpy.data.objects.new(name, cd); sc.collection.objects.link(ob)
    cd.lens = lens; cd.sensor_width = 36; cd.clip_start = 0.05; cd.clip_end = 500
    d = Vector(look) - Vector(loc)
    ob.location = loc; ob.rotation_euler = d.to_track_quat("-Z", "Y").to_euler()
    sc.camera = ob
    return ob


def comp(src, dst=None, bg=BG):
    """premultiplied RGBA render over the flat backdrop colour -> RGB png."""
    from PIL import Image
    im = np.asarray(Image.open(src).convert("RGBA")).astype(np.float32) / 255.0
    a = im[..., 3:4]; out = im[..., :3] * a + (np.array(bg, np.float32) / 255.0) * (1 - a)      # PNG stores straight alpha
    Image.fromarray((np.clip(out, 0, 1) * 255 + 0.5).astype(np.uint8)).save(dst or src)


def border_for(actors, frame, margin=0.045, pad=0.38):
    """render border (0..1) round the actors and their key-light shadows at frame-1 .. frame+1; the rest of the frame is the
    flat backdrop and is not traced."""
    from bpy_extras.object_utils import world_to_camera_view
    sc = bpy.context.scene; cam = sc.camera; key = bpy.data.objects.get("key")
    d = key.matrix_world.to_3x3() @ Vector((0, 0, -1)) if key else None
    xs = []; ys = []
    for a in actors:
        for f in (frame - 1, frame, frame + 1):
            D = a.Dlog.get(f)
            if D is None: continue
            for n, M in D.items():
                p = a.arm.matrix_world @ (M @ a.rest[n])
                pts = [p + Vector((sx * pad, sy * pad, sz * pad)) * a.scale for sx in (-1, 1) for sy in (-1, 1) for sz in (-0.4, 1)]
                if d is not None and d.z < -1e-3:
                    pts += [q - d * (max(q.z, 0.0) / d.z) for q in list(pts)]
                for q in pts:
                    v = world_to_camera_view(sc, cam, q)
                    if v.z > 0: xs.append(v.x); ys.append(v.y)
    if not xs: return None
    return (max(0.0, min(xs) - margin), max(0.0, min(ys) - margin), min(1.0, max(xs) + margin), min(1.0, max(ys) + margin))


def render(path, actors=(), bg=BG, frame=None, border=False):
    sc = bpy.context.scene
    if frame is not None: sc.frame_set(frame)
    T3.sync(sc, actors)
    bd = border_for(actors, sc.frame_current) if border else None
    sc.render.use_border = bd is not None; sc.render.use_crop_to_border = False
    if bd: sc.render.border_min_x, sc.render.border_min_y, sc.render.border_max_x, sc.render.border_max_y = bd
    sc.render.filepath = path; t = time.time()
    bpy.ops.render.render(write_still=True)
    dt = time.time() - t
    if bg is not None and (sc.render.film_transparent or bd): comp(path, path, bg)
    return dt
