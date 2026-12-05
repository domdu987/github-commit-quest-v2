"""S161 (C1)  end of the episode  -- plain black (the user's decision: no title, no logo, no text, no icons); the mix
carries a low room tone under it."""
from ep2d import *
from PIL import Image

CLASS = "C1"
DEPS = []


def draw(ctx):
    return Image.new("RGB", (ctx.W, ctx.H), (0, 0, 0))
