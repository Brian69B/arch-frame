"""Render the spinning logo, with the lettering held still underneath.

    blender -b -P tools/render_turn.py

Frames are written to build/turn_frames/progress-1.png onwards.
"""
import math
import os

import bpy
import numpy as np

ROOT = os.path.dirname(os.path.dirname(os.path.abspath(__file__)))
MODEL = os.path.join(ROOT, "assets", "wireframe_logo.glb")
OUT = os.path.join(ROOT, "build", "turn_frames")
TEXT = os.path.join(ROOT, "assets", "archlinux_text_sharp.png")   # stays still

FRAMES = 240                 # one full turn: 2 seconds at 120 fps
WIDTH, HEIGHT = 1920, 1080
GLOW = 1.0                   # 0 turns the glow off
TOP, BOTTOM = (0, 0, 0), (0, 0, 0)        # background: pure black

# Line colours stay fixed on screen while the shape turns, as in the originals.
# (x position in a 1920 px wide frame, colour)
COLOURS = [(630, (240, 115, 0)), (700, (235, 65, 10)), (780, (240, 70, 15)),
           (850, (230, 70, 90)), (920, (220, 90, 200)), (960, (205, 85, 215)),
           (1000, (185, 95, 225)), (1070, (75, 85, 235)), (1140, (10, 90, 240)),
           (1220, (0, 100, 245)), (1290, (0, 130, 255))]

os.makedirs(OUT, exist_ok=True)
bpy.ops.wm.read_factory_settings(use_empty=True)
scene = bpy.context.scene

bpy.ops.import_scene.gltf(filepath=MODEL)
logo = next(o for o in scene.objects if o.type == "MESH")
logo.parent = None
logo.rotation_mode = "XYZ"

# Camera measured from the original frames: a long lens, straight on
cam = bpy.data.cameras.new("cam")
cam.lens, cam.sensor_width, cam.sensor_fit = 227, 36, "HORIZONTAL"
cam_obj = bpy.data.objects.new("cam", cam)
cam_obj.location = (0, -17.8, -0.037)
cam_obj.rotation_euler = (math.radians(90), 0, 0)
scene.collection.objects.link(cam_obj)
scene.camera = cam_obj

scene.render.engine = "CYCLES"
scene.cycles.samples = 16
scene.cycles.use_denoising = False
scene.render.resolution_x, scene.render.resolution_y = WIDTH, HEIGHT
scene.render.resolution_percentage = 100
scene.render.film_transparent = True
scene.render.image_settings.file_format = "PNG"
scene.render.image_settings.color_mode = "RGBA"
scene.view_settings.view_transform = "Standard"   # keeps the colours true


def blur(a, sigma):
    """Gaussian blur of an (h, w, 3) array."""
    h, w = a.shape[:2]
    fy = np.fft.fftfreq(h)[:, None]
    fx = np.fft.rfftfreq(w)[None, :]
    g = np.exp(-2 * (math.pi * sigma) ** 2 * (fx ** 2 + fy ** 2))
    return np.stack([np.fft.irfft2(np.fft.rfft2(a[..., c]) * g, s=(h, w))
                     for c in range(3)], axis=-1)


def load_text(scale):
    """The lettering, resized to fit the frame (rows run bottom to top)."""
    img = bpy.data.images.load(TEXT)
    w, h = round(460 * scale), round(125 * scale)     # its size at 1920 wide
    img.scale(w * 4, h * 4)
    px = np.empty(w * h * 64, dtype=np.float32)
    img.pixels.foreach_get(px)
    bpy.data.images.remove(img)
    return px.reshape(h, 4, w, 4, 4).mean(axis=(1, 3))[..., :3]   # smooth downscale


text = load_text(WIDTH / 1920)


def add_glow_and_background(path):
    img = bpy.data.images.load(path)
    w, h = img.size
    px = np.empty(w * h * 4, dtype=np.float32)
    img.pixels.foreach_get(px)
    px = px.reshape(h, w, 4)                       # rows run bottom to top
    scale = w / 1920
    x = np.arange(w) / scale
    xs = [c[0] for c in COLOURS]
    colour = np.stack([np.interp(x, xs, [c[1][k] for c in COLOURS])
                       for k in range(3)], axis=-1) / 255
    lines = colour[None, :, :] * px[..., 3:]      # alpha is the line coverage
    glow = 0.35 * blur(lines, 4 * scale) + 0.45 * blur(lines, 16 * scale)
    t = np.linspace(0, 1, h)[:, None, None]
    bg = (np.array(BOTTOM) * (1 - t) + np.array(TOP) * t) / 255
    a = px[..., 3:]
    px[..., :3] = np.clip(bg * (1 - a) + lines + GLOW * glow * (1 - a), 0, 1)
    px[..., 3] = 1
    # lay the lettering where it sits in the original frames
    th, tw = text.shape[:2]
    left, bottom = round(725 * scale), h - round(880 * scale) - th
    area = px[bottom:bottom + th, left:left + tw, :3]
    area[...] = 1 - (1 - area) * (1 - text)
    img.pixels.foreach_set(px.astype(np.float32).ravel())
    img.filepath_raw, img.file_format = path, "PNG"
    img.save()
    bpy.data.images.remove(img)


for i in range(FRAMES):
    logo.rotation_euler = (0, 0, 2 * math.pi * i / FRAMES)
    scene.render.filepath = os.path.join(OUT, f"progress-{i + 1}.png")
    bpy.ops.render.render(write_still=True)
    add_glow_and_background(scene.render.filepath)

print("Done:", OUT)
