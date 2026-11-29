#!/usr/bin/env python3
"""s12: row 12 (g 285-315) M "เจอปืนกลทันที": the German MG nest across the wire puffs; the helmet on tommy_c25's stick PINGS and SPINS (comic, bloodless); PUNCH 20 % on the ping (g 295).
FRONT front_parapet (mg nest with flash).  german_c25 crouched at the gun."""
import math, os, sys
HERE = os.path.dirname(os.path.abspath(__file__)); sys.path.insert(0, os.path.join(os.path.dirname(HERE), "s06"))
import ck, rig25 as R
C, F = R.C, R.F; from mathutils import Vector
PRESET = "front_parapet"; HAZE = 0.0006; ROWS = (12, 285, 316)
ACTORS = dict(tc="tommy_c25", gc="german_c25"); CANVAS_POSE = dict(tc="tommy_c25_helmet_on_stick", gc="german_c25_mg_fire"); PLATE = None; FACTORY = False
PRE = dict(cards=[])
TX, TY = -29.5, 0.4
NX, NY = -5.2, 0.4
PING = 295


def gz(x, y): return F.gh(x, y)


def cam(g):
    k = C.out_cubic((g - PING) / 7.0) if g >= PING else 0.0                   # PUNCH 20 %
    u = C.calm((g - 279) / 43.0)
    loc = Vector((-33.0, -0.5, 2.6))
    look = Vector((-4.0 + 1.0 * u, 3.0, gz(-4, 5) + 3.4))                        # tilted up: the helmet rides in the upper third with sky behind it
    return loc, look, 24.0 * (1 + 0.2 * k)


def helmet_world(rig, g):
    """world position of the helmet on the stick (anchor helmet_stick_r of the card at frame g)"""
    try:
        an = rig.anch[("tc", g)]["anchors"]; a = rig.actors["tc"]
        res = a.feet.get(g)
        return C.actors.local_to_world(a, an["helmet_stick_r"], g, res, rig.cam)
    except Exception:
        return None


SPARK = [None]


def hook(rig, g):
    import bpy
    ob = SPARK[0]
    if ob is None:
        bpy.ops.mesh.primitive_ico_sphere_add(radius=0.5, subdivisions=2)
        ob = bpy.context.active_object; ob.name = "spark"
        m = bpy.data.materials.new("sparkm"); m.use_nodes = True; nt = m.node_tree
        for n in list(nt.nodes): nt.nodes.remove(n)
        em = nt.nodes.new("ShaderNodeEmission"); em.inputs["Color"].default_value = (1.0, 0.85, 0.35, 1); em.inputs["Strength"].default_value = 30.0
        o = nt.nodes.new("ShaderNodeOutputMaterial"); nt.links.new(em.outputs[0], o.inputs[0]); ob.data.materials.append(m)
        ob.visible_shadow = False; SPARK[0] = ob
    k = g - PING
    pos = helmet_world(rig, g) if 0 <= k < 4 else None
    if pos is None:
        ob.hide_render = True
    else:
        ob.hide_render = False; ob.location = pos; s_ = 0.5 * (1.0 + (3 - k) * 0.35) if k < 3 else 0.2; ob.scale = (s_, s_, s_)


def acts(g):
    k = g - 285
    tc = R.story("tommy_c25_helmet_on_stick"); tc["light25"] = -1; tc["rim25"] = 0.6
    pr = dict(tc["prop_r"]) if isinstance(tc.get("prop_r"), dict) else {"type": "helmet_stick25", "angle": -82}
    base = pr.get("angle", -82)
    since = g - PING
    if since >= 0:                                                                # ping: the stick whirls (helmet spins ~1.5 turns) then wobbles
        pr["angle"] = round(base + 48 * math.exp(-since / 7.0) * math.sin(since * 1.9), 2)          # the stick whips round and wobbles; the helmet stays up in the sky
        tc["squash"] = [1.05, 0.95] if since < 3 else [1.0, 1.0]
        tc["expr"] = "shocked"
    else:
        pr["angle"] = round(base + 3 * math.sin(k * 0.5), 2)
    tc["prop_r"] = pr; tc["blink"] = R.blink(g, [289]); tc["yaw"] = 0.2
    gcp = R.story("german_c25_mg_fire"); gcp["light25"] = -1; gcp["rim25"] = 0.6
    gcp["fire25"] = 1.0 if ((g - 285) % 3 == 0 or 289 <= g <= 295) else 0.0          # muzzle puffs, steady just before the ping
    return {"tc": dict(pos=(TX, TY, gz(TX, TY)), pose=tc, flip=True),
            "gc": dict(pos=(NX + 0.6, NY, gz(NX + 0.6, NY)), pose=gcp, flip=True, scale=2.3)}


def focus(g): return (TX, TY, gz(TX, TY) + 2.5)


ck.main(sys.modules[__name__])
