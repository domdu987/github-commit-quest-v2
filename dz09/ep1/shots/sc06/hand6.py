"""hand6.py -- scene 05's hand rule (sc05_lib.hand_keys / cutter_hand) for the scene-06 shots that hang the cutter from
Kong's hand (S134, S144, S145; v2, the sc04 builder's audit).  sc06_lib.cutter_hang uses scene 02's B.hang_cutter keys,
which put the cutter on the FAR arm of a q / side drawing facing screen-right and on arm_r of the back drawing: Kong's
anatomical LEFT hand, because draw9 shows a figure facing screen-right from its RIGHT side and its back drawing swaps
the limb labels (draw9.label_of).  sc06_lib is in every scene-06 shot's DEPS, so it is not edited; the three shots call
this module (in their own DEPS only).  Pure pose dicts, no bpy."""
import sys


def _d9():
    return sys.modules["sc06_lib"].D9                      # the shots load sc06_lib first (draw9, as scenes 03-05)


def hand_keys(v, s, anat):
    """(arm key, prop key) of Kong's anatomical `anat` hand ("L" / "R") in drawing (v, s), by draw9's own rule: the
    front drawing's labels are anatomical, the back / q / side / qb drawings swap them, and the near limb is labelled "L"
    when s > 0 (a figure facing screen-right shows its right side).  A copy of sc05_lib.hand_keys."""
    lab = _d9().label_of(anat, v, s, back=(v == "back"))
    if v in ("front", "back"):
        return "arm_" + lab.lower(), "prop_" + lab.lower()
    near = "L" if s > 0 else "R"
    return ("arm_n", "prop_n") if lab == near else ("arm_f", "prop_f")


def cutter_hang(v, s):
    """the cutter hanging from Kong's anatomical RIGHT hand in drawing (v, s): scene 02's hang_cutter arm and prop
    ('hold_cutter', the wet cutter with three bars) on the keys of hand_keys."""
    ak, pk = hand_keys(v, s, "R")
    return {ak: "hold_cutter", pk: dict(type="cutter", bars=3, wet=True)}
