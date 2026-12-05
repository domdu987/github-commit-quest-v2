"""S139 (C2)  'แบตยังเต็ม 3 ขีด / ตัดโซ่ขาดแน่'  -- INSERT on the gate chain: the modelled cutter turned about its jaw
point and put on the loop's front link (v1's staging, the tool's handles toward the street, south-west of the post),
its tips round the link (jaw 0.45); no cut, no sparks.  The gauge's three green LEDs (screen left) and the jaws on the
link (screen right) in one frame, held under 'แบตยังเต็ม 3 ขีด', then a slow push toward the jaws for 'ตัดโซ่ขาดแน่'.
v2 (review): v1 copied the hook's S08 framing, which never showed the gauge (0 green pixels in all 79 frames), and was
the flattest insert of the scene (p95 luma 65: the hook's work lamp is off here and nothing replaced it).  Now the lens
is the hook's S09 macro axis (presets.table 'macro': off the gauge on its LED side) mapped through cutter_rig's turn,
CAM_D from the gauge, at LENS, aimed LOOK_W of the way from the gauge to the tip (and LOOK_DZ), so the LEDs sit above
the caption band and the jaws inside the right edge; the push (K_PUSH, on ones) closes PUSH of the distance toward the
jaws.  The gloves are on the handles (cutter3d hand=True; F.cut_hand is not parented to the cutter, so it is moved
here by the cutter's own matrix and put back by begin()).  The key: a sodium spot from the street-lamp side
(sc06_s139_key, KEY_CONE, on the tips, the link and the gauge; props_off hides it in the next shot), and
post_macro(EXPO) --
sc06_lib's MACRO_EXPO is not changed (sc06_lib is in every scene-06 shot's DEPS)."""
import os, sys, math, importlib.util
import bpy
from mathutils import Matrix
from epbase import *


def _lib():
    m = sys.modules.get("sc06_lib")
    if m is None:
        p = os.path.join(os.path.dirname(os.path.abspath(__file__)), "sc06_lib.py")
        sp = importlib.util.spec_from_file_location("sc06_lib", p); m = importlib.util.module_from_spec(sp)
        sys.modules["sc06_lib"] = m; sp.loader.exec_module(m)
    return m


L = _lib(); B = L.B
DEPS = L.DEPS
LOC = "RIV"; CLASS = "C2"; CAST = []
TOWARD = (-0.55, -0.83)                                     # (v1) the cutter's turn: its S08 lens side toward the street
S09_DIR = (0.55, 0.75, 0.22)                                # the hook's macro lens direction off the gauge (hook frame)
CAM_D, LENS = 2.0, 32                                       # v2: from the gauge (S09: 2.6 D, 50 mm: the tips were off frame)
LOOK_W, LOOK_DZ = 0.45, -0.08                               # v2: the look point, gauge -> tip, and its drop (m)
PUSH, K_PUSH = 0.08, (40, 79)                               # v2: the push toward the jaws (part of the distance; ones clock)
KEY_W, KEY_CONE, KEY_D, KEY_AIM = 2000.0, 30.0, 3.0, 0.5    # v2: the spot key (W, deg, m from the tip, aim tip -> gauge)
KEY_COL = (1.0, 0.60, 0.30)                                 # sodium (riv.SODIUM a little paler)
EXPO = 1.45                                                 # v2: post_macro's exposure for this shot (MACRO_EXPO 1.25)
ARMS = False                                                # the hook's S09: gloves on the handles, no arms


def setup(F):
    L.prep6(F)


def _move_hand(F, Mv):
    """the gloves (F.cut_hand, not parented to the cutter) by the cutter's own move; begin() puts them back."""
    h = F.cut_hand
    for o, m0 in F._moved:
        if o is h: H0 = m0; break
    else:
        bpy.context.view_layer.update(); H0 = h.matrix_world.copy(); F._moved.append((h, H0))
    h.matrix_world = Mv @ H0
    bpy.context.view_layer.update()


def frame(F, g, t, u):
    L.always6(F, g)
    tau, tc, tt = L.clock(F, t)
    tip = L.CHAIN + Z(0.02)
    R = L.L3.cutter_rig(F, tip, TOWARD)                     # the cutter turned about the hook's jaw point onto the link
    Mv = Matrix.Translation(tip) @ R.to_4x4() @ Matrix.Translation(-Vector(F.A["cutter_jaw"]))
    _move_hand(F, Mv)
    led = bpy.data.objects["cutter3d_led1"].matrix_world.translation.copy()
    jaws = tip + (led - tip) * 0.15                         # just behind the tips, on the link
    cam0 = led + (R @ Vector(S09_DIR)).normalized() * CAM_D
    look0 = led + (tip - led) * LOOK_W + Z(LOOK_DZ)
    w = L.ease(tc * 24.0, *K_PUSH)                          # the lens moves on ones
    cam = cam0 + (jaws - cam0) * (PUSH * w)
    look = look0 + (jaws - look0) * (0.25 * PUSH * w)
    F.camera(cam, look, F.pick(LENS, 26), focus=jaws, k=16.0, kmax=14, clip=0.02, shake=hand_cam(t, 0.06, 1.0))
    F.cutter3d(True, jaw=0.45, bars=3, hand=True, arms=ARMS)
    # the key: from the street lamp's side (south, high), on the tips and the link
    lamp = L.RL(2.0, -16.0, 14.6)                           # the nearest street lamp's head (riv STREET_LAMPS[0])
    src = tip + (lamp - tip).normalized() * KEY_D
    L.spot6("sc06_s139_key", src, tip + (led - tip) * KEY_AIM, KEY_W, colour=KEY_COL, cone=KEY_CONE, blend=0.6, radius=0.15)
    return L.post_macro(exposure=EXPO)


def late(F, g, t, u):
    if once(F):
        B.no_lamp(F)
