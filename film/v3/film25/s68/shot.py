#!/usr/bin/env python3
"""s68 (T2 RE-STAGE, director 29 Nov) -- rows 68-70 FINAL CALLBACK: 3/4 REAR view down the Flers street, low 28 mm camera, the tank's whole rear (both track horns) is the big object (45-55 % of the width) crawling away;
the general marches right behind its backside, small, flag waving; Tommies cheer on both sides of the street (cheer poses with bounce, planted); the final 35 % is an eased PUSH to a sheepish waist-up on the general.
(T2 original docstring follows)  s68 (g 2009-2092, ends exactly on g 2092, no out-handle), STREET street_close_tail, Look A.
"และคนที่ เดินตามก้นมัน ใกล้ที่สุด ก็คือท่านนายพล": the tank rolls up the brick high street of Flers (tracks scroll, tail wheels roll); four Tommies march behind it,
cheering (varied); a slow eased PUSH (about 1.5x in scale) past them ends waist-up on the general25, marching knees-up right behind the tank's backside,
waving his little flag, cheering, sheepish.  Camera: behind-right, low; the group moves +y at V D/frame.
    python3 shot.py probe|draft|final <gspec>      post: python3 ../s21/post_d.py . <gspec>"""
import math, os, sys, json
HERE = os.path.dirname(os.path.abspath(__file__))
import d25 as D                                          # noqa: E402
C, F, cast25, bpy = D.C, D.F, D.C.cast25, D.bpy
from mathutils import Vector                             # noqa: E402
import tank25 as TK                                      # noqa: E402

PRESET = "street_close_tail"
G0, G1 = 2009, 2093
V = 0.06                                                 # D per frame (1.8 D/s)
PHI = 30.0                                               # view direction is rotated PHI deg left of the travel direction (+y): the group marches screen-right
TY0 = 44.0                                               # tank front y at G0
REAR = -19.8                                             # tail wheels' outer edge, tank-local x
GAP = 1.4                                                # general behind the tail wheels
GEN_X = 0.0
# Tommies: (member, x, depth behind the general, mode, phase offset)
TOM = [("tommy_c25", -4.6, 47.0, 0.15), ("tommy_a25", 4.9, 50.5, 0.55), ("tommy_d25", -5.0, 54.0, 0.8), ("tommy_b25", 4.6, 57.5, 0.35), ("tommy_a25", -4.8, 44.0, 0.9)]  # roadside cheerers: world-fixed, cheer pose + bounce


class Take(D.Rig):
    def __init__(self, work):
        D.Rig.__init__(self, PRESET, work, fstop=None, sun_e=12.0, sky_k=1.5, sun_left=28.0, sun_el=42.0)
        self.H = F.S["tank"]
        self.gen = self.actor("gen", "general25", contact=dict(width=1.8, depth=0.8, opacity=0.7))
        self.tm = {}
        for i, (m, *_r) in enumerate(TOM):
            self.tm[i] = self.actor('%s_%d' % (m, i), m, contact=dict(width=1.4, depth=0.7, opacity=0.6))
        self.ud = Vector((-math.sin(math.radians(PHI)), math.cos(math.radians(PHI)), 0.0))       # view direction (unit, horizontal)

    def ty(self, g):
        return TY0 + V * (g - G0)

    def gen_pos(self, g):
        y = self.ty(g) + REAR - GAP
        return Vector((GEN_X, y, F.gh(GEN_X, y)))

    def cam_of(self, g):
        u = (g - G0) / float(G1 - 1 - G0)
        drift = C.smooth(u / 0.65) if u < 0.65 else 1.0
        w = C.smooth((u - 0.65) / 0.35) if u > 0.65 else 0.0           # the final 35 %: eased PUSH onto the general
        dist = (22.0 - 2.0 * drift) * (1 - w) + 4.9 * w
        dist = 22.0 - 2.0 * drift - (22.0 - 2.0 * drift - 4.9) * w
        P = self.gen_pos(g)
        loc = P - self.ud * dist + Vector((0, 0, 1.15 + 0.35 * w))
        right = self.ud.cross(Vector((0, 0, 1))).normalized()
        far = P + self.ud * 9.0 + Vector((0, 0, 2.9))                    # the tank's rear, mid-height
        face = P + Vector((0, 0, 2.5)) + right * 0.2
        look = far * (1 - w) + face * w
        return (loc, look), 28.0

    # ------------------------------------------------------------------ acting
    def gen_pose(self, g):
        ph = (g - G0) / 24.0
        p = cast25.march_flag25(ph, facing=1, t=((g - G0) / 14.0) % 1.0)
        p = json.loads(json.dumps(p, default=list))
        u = (g - G0) / float(G1 - 1 - G0)
        p["expr"] = "excited" if u < 0.55 else "happy"
        p["mouth"] = ["open", 0.24, 0.17] if (g // 4) % 2 == 0 else ["open", 0.16, 0.10]          # cheering "huzzah"
        if u > 0.6:                                                                                # sheepish: a glance at us, a sweat drop, a blush
            p["fx"] = ["blush", "sweat"]
            w = C.smooth((u - 0.6) / 0.15)
            p["gaze"] = [round(-0.8 * w, 2), 0.0]; p["yaw"] = round(0.6 - 0.35 * w, 3)
        p["blink"] = D.blink(g, [2031, 2058, 2079])
        p["light25"] = -1; p["rim25"] = 0.6
        return p

    def tom_pose(self, m, off, g):
        ph = ((g - G0) / 24.0 + off)
        key = m + "_cheer"
        p = json.loads(json.dumps(cast25.STORY25[key][1] if key in cast25.STORY25 else cast25.STORY25[m + "_stand"][1], default=list))
        s_ = math.sin(ph * 2 * math.pi * 2)
        for k in ("arm_r", "arm_l"):                                       # arms pump up and down (varied by phase)
            if isinstance(p.get(k), dict) and "hand" in p[k]:
                h = list(p[k]["hand"]); h[1] = round(h[1] + 0.20 * s_ * (1 if k == "arm_r" else -1), 3); p[k]["hand"] = h
        p["squash"] = [round(1.0 - 0.035 * max(0.0, s_), 3), round(1.0 + 0.045 * max(0.0, s_), 3)]            # cheering bounce
        p["expr"] = "excited"
        p["mouth"] = ["open", 0.22, 0.15] if (g // 5 + int(off * 10)) % 2 == 0 else ["open", 0.14, 0.09]
        p["blink"] = D.blink(g, [2020 + int(off * 40), 2055 + int(off * 30)])
        p["light25"] = -1; p["rim25"] = 0.6
        return p

    def setup(self, gs):
        for g in gs:
            cam, lens = self.cam_of(g)
            G = self.gen_pos(g)
            per = dict(gen=dict(feet=G, pose=self.gen_pose(g)))
            for i, (m, x, y, off) in enumerate(TOM):
                q = Vector((x, y, 0.0))
                per["%s_%d" % (m, i)] = dict(feet=Vector((q.x, q.y, F.gh(q.x, q.y))), pose=self.tom_pose(m, off, g), hide=((q - cam[0]).dot(self.ud) < 0.7))
            self.key_frame(g, cam, lens, per)
        self.pose_frames(gs)
        for g in gs:                                   # no Tommy head cut by the top frame edge: such a Tommy is dropped for that frame (he is leaving the frame anyway)
            md = self.meta(g)
            for i, (m, *_r) in enumerate(TOM):
                nm = "%s_%d" % (m, i)
                a = md["actors"].get(nm)
                if a and a["head"][1] - a["hw"] * 0.8 < 10 and a["head"][1] > -a["hw"] * 1.2:
                    self._st[g][nm]["hide"] = True

    def on_frame(self, f):
        D.Rig.on_frame(self, f)
        for n, st in self._st[f].items():
            self.actors[n].card.hide_render = bool(st.get("hide"))
            if self.actors[n].proxy is not None: self.actors[n].proxy.hide_render = bool(st.get("hide"))
            if self.actors[n].contact is not None: self.actors[n].contact.hide_render = bool(st.get("hide"))
        TK.pose_on_ground(self.H, 0.0, self.ty(f), 90.0)
        TK.set_drive(self.H, V * (f - G0) + 5.0)


if __name__ == "__main__":
    D.cli(Take, G0, G1)
