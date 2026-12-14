#!/usr/bin/env python3
"""Build the GLB and printable STL from assets/model.json. Needs numpy."""
import json
import struct
from pathlib import Path

import numpy as np

ASSETS = Path(__file__).resolve().parent.parent / "assets"
HEIGHT_PX = 679.5     # height of the logo in the source artwork, in pixels

data = json.loads((ASSETS / "model.json").read_text())
V = np.array(data["vertices"])
COL = np.array(data["colors"]) / 255
EDGES = data["edges"]


def sphere(c, r, n=16, m=10):
    ph = np.linspace(0, np.pi, m + 1)
    t = np.arange(n) * 2 * np.pi / n
    vs = ([c + r * np.array([0, 1, 0])]
          + [c + r * np.array([np.sin(a) * np.cos(b), np.cos(a), np.sin(a) * np.sin(b)])
             for a in ph[1:-1] for b in t]
          + [c - r * np.array([0, 1, 0])])

    def ring(i, j):
        return 1 + i * n + j % n

    f, last = [], len(vs) - 1
    for j in range(n):
        f.append((0, ring(0, j + 1), ring(0, j)))
        for i in range(m - 2):
            f += [(ring(i, j), ring(i, j + 1), ring(i + 1, j + 1)),
                  (ring(i, j), ring(i + 1, j + 1), ring(i + 1, j))]
        f.append((last, ring(m - 2, j), ring(m - 2, j + 1)))
    return np.array(vs), np.array(f)


def tube(A, B, r, n=10):
    w = (B - A) / np.linalg.norm(B - A)
    a = np.cross(w, [0, 0, 1] if abs(w[2]) < .9 else [1, 0, 0])
    a /= np.linalg.norm(a)
    b = np.cross(w, a)
    t = np.arange(n) * 2 * np.pi / n
    circle = r * (np.cos(t)[:, None] * a + np.sin(t)[:, None] * b)
    vs = np.vstack([A + circle, B + circle, A, B])
    f = []
    for j in range(n):
        k = (j + 1) % n
        f += [(j, k, n + k), (j, n + k, n + j), (2 * n, k, j), (2 * n + 1, n + j, n + k)]
    return vs, np.array(f)


def mesh(node_radius, strut_radius):
    points, colours, faces, offset = [], [], [], 0

    def add(vs, f, c):
        nonlocal offset
        points.append(vs)
        colours.append(c)
        faces.append(f + offset)
        offset += len(vs)

    for i in range(len(V)):
        vs, f = sphere(V[i], node_radius)
        add(vs, f, np.tile(COL[i], (len(vs), 1)))
    for a, b in EDGES:
        vs, f = tube(V[a], V[b], strut_radius)
        n = (len(vs) - 2) // 2
        add(vs, f, np.vstack([np.tile(COL[a], (n, 1)), np.tile(COL[b], (n, 1)), COL[a], COL[b]]))
    return np.vstack(points), np.vstack(colours), np.vstack(faces)


def write_glb(path, points, colours, faces):
    linear = np.where(colours <= .04045, colours / 12.92, ((colours + .055) / 1.055) ** 2.4)
    blobs = [points.astype("<f4").tobytes(), linear.astype("<f4").tobytes(),
             faces.astype("<u4").tobytes()]
    views, offset = [], 0
    for i, blob in enumerate(blobs):
        views.append({"buffer": 0, "byteOffset": offset, "byteLength": len(blob),
                      "target": 34963 if i == 2 else 34962})
        offset += len(blob)
    doc = {
        "asset": {"version": "2.0"},
        "scene": 0,
        "scenes": [{"nodes": [0]}],
        "nodes": [{"mesh": 0, "name": "wireframe_logo"}],
        "extensionsUsed": ["KHR_materials_unlit"],
        "materials": [{"pbrMetallicRoughness": {"baseColorFactor": [1, 1, 1, 1], "metallicFactor": 0},
                       "extensions": {"KHR_materials_unlit": {}}}],
        "meshes": [{"primitives": [{"attributes": {"POSITION": 0, "COLOR_0": 1},
                                    "indices": 2, "material": 0}]}],
        "buffers": [{"byteLength": offset}],
        "bufferViews": views,
        "accessors": [
            {"bufferView": 0, "componentType": 5126, "count": len(points), "type": "VEC3",
             "min": points.astype("<f4").min(0).tolist(), "max": points.astype("<f4").max(0).tolist()},
            {"bufferView": 1, "componentType": 5126, "count": len(colours), "type": "VEC3"},
            {"bufferView": 2, "componentType": 5125, "count": faces.size, "type": "SCALAR"},
        ],
    }
    js = json.dumps(doc).encode()
    js += b" " * (-len(js) % 4)
    binary = b"".join(blobs)
    binary += b"\0" * (-len(binary) % 4)
    path.write_bytes(struct.pack("<III", 0x46546C67, 2, 28 + len(js) + len(binary))
                     + struct.pack("<II", len(js), 0x4E4F534A) + js
                     + struct.pack("<II", len(binary), 0x004E4942) + binary)


def write_stl(path, points, faces):
    tri = points[faces]
    normal = np.cross(tri[:, 1] - tri[:, 0], tri[:, 2] - tri[:, 0])
    normal /= np.linalg.norm(normal, axis=1)[:, None] + 1e-20
    rec = np.zeros(len(tri), dtype=[("n", "<f4", 3), ("v", "<f4", (3, 3)), ("a", "<u2")])
    rec["n"], rec["v"] = normal, tri
    path.write_bytes(bytes(80) + struct.pack("<I", len(tri)) + rec.tobytes())


write_glb(ASSETS / "wireframe_logo.glb", *mesh(5.2 / HEIGHT_PX, 1.4 / HEIGHT_PX))

# Thicker struts for printing: 150 mm wide, lying flat on the bed
p, _, f = mesh(7 / HEIGHT_PX, 4 / HEIGHT_PX)
p = p * (150 / np.ptp(p[:, 0]))
p[:, 2] -= p[:, 2].min()
write_stl(ASSETS / "wireframe_logo_printable.stl", p, f)
