"""S160 (C1)  (carry through 'ใคร')  -- BLACK: the cut to black as the bar comes down (no picture of the blow)."""
from ep2d import *
from PIL import Image

CLASS = "C1"
DEPS = []


def draw(ctx):
    return Image.new("RGB", (ctx.W, ctx.H), (0, 0, 0))
