"""cast_shots.py -> proof_shots.png: the cast in the five situations of the hook that are new for the 3D rig (studio light,
no set): the driver seated and slack (S18), the head lift (S20), the bite with two figures in contact (S21), the young
worker's scared close-up from below (S23), a frame of his walk to the door from the motion library (S19).
First-pass poses: they show what the rig does today, they are not the shots."""
import sys, os, math, time, json
HERE = os.path.dirname(os.path.abspath(__file__)); T = os.path.dirname(HERE)
sys.path.insert(0, HERE); sys.path.insert(0, T)
import bpy
import numpy as np
from mathutils import Vector
from PIL import Image, ImageDraw, ImageFont
import t3_studio as S, toon3d as T3, t3_motion as M, cast3d as C3

OUT = os.path.join(HERE, "out"); FONT = lambda s: ImageFont.truetype(T3.FONT, s)
PW, PH = 432, 640


def seated(a, lift=0.0):
    """in a car seat: pelvis 0.36 m down and leaning back, feet forward on the floor, hands in the lap; lift 0 = slumped
    and slack (S18), 1 = the head has come up and the eyes are open (S20)."""
    P = C3.neutral_pose(a, "slack" if lift < 0.5 else "lift"); st = a.spec["stance"]
    P["hips"] = (0.0, 0.0, -0.36, -10.0, 0.0, 0.0)
    P["spine"] = (10.0 - 4 * lift, 0.0, 0.0); P["chest"] = (10.0 - 6 * lift, 0.0, -3.0 * (1 - lift))
    P["neck"] = (12.0 - 14 * lift, 0.0, 4.0 * (1 - lift)); P["head"] = (12.0 - 18 * lift, 14.0 * lift, 9.0 * (1 - lift))
    P["footL"] = (st, -0.46, 0.0, 6.0, 0.0); P["footR"] = (-st, -0.44, 0.0, -6.0, 0.0)
    P["armL"] = T3.arm_fk(34, 4, 62, side=1) if lift < 0.5 else T3.arm_fk(62, 8, 40, side=1)        # S20: one hand goes to the wheel
    P["armR"] = T3.arm_fk(32, 4, 64, side=-1); P["fingL"] = (30.0, 40.0); P["fingR"] = (30.0, 40.0)
    return P


def bite_driver(a):
    P = C3.pose_lunge(a, "bite")
    P["head"] = (-6.0, -22.0, -10.0); P["armR"] = T3.arm_fk(70, 14, 62, side=-1); P["armL"] = T3.arm_fk(86, 16, 50, side=1)
    return P


def bite_victim(a):
    P = C3.pose_scared(a); st = a.spec["stance"]
    P["hips"] = (0.0, 0.05, -0.03, -10.0, 0.0, 0.0); P["chest"] = (-8.0, 0.0, 0.0); P["head"] = (-12.0, 30.0, 6.0)
    P["footL"] = (st, -0.10, 0.0, 12.0, 0.0); P["footR"] = (-st, 0.16, 0.0, -12.0, 0.0)
    P["armL"] = T3.arm_fk(40, 24, 84, side=1); P["armR"] = T3.arm_fk(46, 20, 70, side=-1)
    return P


def box(name, size, loc, col):
    bpy.ops.mesh.primitive_cube_add(size=1.0, location=loc); o = bpy.context.active_object; o.name = name; o.scale = size
    m = bpy.data.materials.new(name); m.use_nodes = True; nt = m.node_tree; nt.nodes.clear()
    out = nt.nodes.new("ShaderNodeOutputMaterial"); em = nt.nodes.new("ShaderNodeEmission"); em.inputs["Color"].default_value = T3.lin(col) + (1,)
    nt.links.new(em.outputs[0], out.inputs["Surface"]); o.data.materials.append(m); return o


def main():
    S.reset(); sc = S.setup(res=(PW, PH), spp=96, blur=False, denoise=True, noise=0.01); S.studio(); T3.set_env(size=0.85)
    drv = C3.Figure("driver", "driver"); crew = C3.Figure("crew", "crew"); walk = C3.Figure("crew_w", "crew")
    seat = [box("seat", (0.50, 0.50, 0.40), (0, 0.10, 0.20), (58, 60, 74)), box("seat_back", (0.50, 0.12, 0.62), (0, 0.42, 0.66), (58, 60, 74))]
    drv.pose(seated(drv, 0.0), frame=1); drv.pose(seated(drv, 1.0), frame=2); drv.pose(bite_driver(drv), frame=3)
    crew.pose(bite_victim(crew), frame=3); crew.pose(C3.pose_scared(crew), frame=4)
    st = M.Steps(center=(0.0, 0.9), heading=0.0, stance=walk.spec["stance"], cutter=False); st.wait(0.2); st.walk(4); st.wait(0.4)
    def pose_fn(t):
        P = st.pose(t); M.idle(P, t, 1.0); P["face"] = dict(P.get("face", {}), expr="neutral"); return P
    walk.bake(pose_fn, 20, 20 + int(st.t * 24)); fw = 20 + int(1.66 * 24)      # late swing of the third step
    ims = []; cost = []; info = {}
    def shot(lab, actors, f, cam, look, lens, places, seat_on=False):
        for a in (drv, crew, walk): a.hide(a not in actors)
        for o in seat: o.hide_render = not seat_on
        for a, (loc, rz) in places.items(): a.place(loc, rz)
        bpy.context.view_layer.update(); sc.frame_set(f)
        if look == "head":
            a0 = actors[0]; look_ = a0.arm.matrix_world @ (a0.Dlog[f]["head"] @ Vector(T3.HEAD_C)); cam_ = tuple(Vector(look_) + Vector(cam))
        else: look_ = look; cam_ = cam
        S.camera(cam_, tuple(look_), lens)
        fp = os.path.join(OUT, "shots_%d.png" % len(ims)); c0 = time.process_time(); t0 = time.time(); S.render(fp, actors, frame=f)
        cost.append((time.time() - t0, time.process_time() - c0)); im = Image.open(fp).convert("RGB"); ImageDraw.Draw(im).text((10, 8), lab, font=FONT(17), fill=(20, 20, 20)); ims.append(im)
    Z = (0, 0, 0)
    shot("S18: driver seated, slack (front)", [drv], 1, (0.0, -6.0, 0.25), "head", 150, {drv: (Z, 0)}, True)
    shot("S20: head lift, eyes open (3/4)", [drv], 2, (3.6, -4.6, 0.35), "head", 150, {drv: (Z, 0)}, True)
    shot("S21: the bite, two figures in contact", [drv, crew], 3, (0.0, -14.0, 1.15), (0.0, 0.0, 0.92), 220, {drv: ((-0.40, -0.13, 0), 90), crew: ((0.22, 0.06, 0), -90)})
    hd = drv.arm.matrix_world @ (drv.Dlog[3]["head"] @ Vector(T3.HEAD_C)); hc = crew.arm.matrix_world @ (crew.Dlog[3]["head"] @ Vector(T3.HEAD_C))
    info["bite_head_gap_mm"] = round(((hd - hc).length - drv.R * drv.scale - crew.R * crew.scale) * 1000, 1)
    shot("S23: scared, close from below", [crew], 4, (2.6, -3.9, -0.75), "head", 115, {crew: (Z, 0)})
    hp = walk.arm.matrix_world @ (walk.Dlog[fw]["head"] @ Vector(T3.HEAD_C))
    shot("S19: walk to the door (motion library)", [walk], fw, (14.0, hp.y, 1.15), (0.0, hp.y, 0.90), 220, {walk: (Z, 0)})
    sh = Image.new("RGB", (PW * len(ims), PH + 44), (255, 255, 255)); dr = ImageDraw.Draw(sh)
    dr.text((12, 10), "DEAD ZONE 09 - cast, first-pass poses for the hook's new situations (studio, no set): not final shots", font=FONT(20), fill=(20, 20, 20))
    for i, im in enumerate(ims): sh.paste(im, (i * PW, 44))
    sh.save(os.path.join(HERE, "proof_shots.png"))
    info["wall_s"] = [round(c[0], 1) for c in cost]; info["cpu_s"] = [round(c[1], 1) for c in cost]
    json.dump(info, open(os.path.join(OUT, "shots.json"), "w"), indent=1); print("proof_shots", sh.size, info)


if __name__ == "__main__":
    main()
