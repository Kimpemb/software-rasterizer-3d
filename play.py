# Software-Rasterizer/play.py
"""Experiment tool: render a model with every knob exposed.

Examples (Git Bash, project root):
    python play.py --mode phong --light point --rot-y 40 --name a
    python play.py --fov 90 --dist 1.6 --name wide --open
Outputs: outputs/play_<name>_color.png and outputs/play_<name>_depth.png
"""
import argparse
import os
import time
from pathlib import Path

import numpy as np

from main import normalize_to_unit_sphere
from obj_loader import load_obj
from rasterizer import render_mesh, save_outputs
from shading import build_lights, build_shading, build_vector_shader
from transforms import look_at, model_matrix, perspective_matrix


def main() -> None:
    p = argparse.ArgumentParser(description="Render with every knob exposed")
    p.add_argument("model", nargs="?", default="models/suzanne.obj")
    p.add_argument("--mode", default="phong", choices=["normals", "flat", "gouraud", "phong"])
    p.add_argument("--light", default="both", choices=["directional", "point", "both"])
    p.add_argument("--rot-x", type=float, default=-10.0)
    p.add_argument("--rot-y", type=float, default=25.0)
    p.add_argument("--rot-z", type=float, default=0.0)
    p.add_argument("--dist", type=float, default=3.2, help="camera distance from the model")
    p.add_argument("--fov", type=float, default=45.0, help="vertical field of view in degrees")
    p.add_argument("--width", type=int, default=640)
    p.add_argument("--height", type=int, default=480)
    p.add_argument("--no-cull", action="store_true", help="turn back-face culling off")
    p.add_argument("--affine", action="store_true", help="turn perspective-correct interpolation off")
    p.add_argument("--name", default="test")
    p.add_argument("--open", action="store_true", help="open the color image when done")
    args = p.parse_args()

    vertices, normals, faces = load_obj(Path(args.model))
    vertices = normalize_to_unit_sphere(vertices)

    eye = (0.0, 0.0, args.dist)
    model = model_matrix(rot_deg=(args.rot_x, args.rot_y, args.rot_z))
    view = look_at(eye=eye, target=(0.0, 0.0, 0.0), up=(0.0, 1.0, 0.0))
    proj = perspective_matrix(fov_y_deg=args.fov, aspect=args.width / args.height, near=0.1, far=100.0)

    kwargs = dict(width=args.width, height=args.height,
                  backface_cull=not args.no_cull, perspective_correct=not args.affine)
    if args.mode != "normals":
        lights = build_lights(args.light)
        shader, hook = build_shading(args.mode, lights, eye)
        kwargs.update(shader=shader, tri_hook=hook)
        if args.mode == "phong":
            kwargs["vector_shader"] = build_vector_shader(lights, eye)

    start = time.perf_counter()
    color, depth = render_mesh(vertices, normals, faces, model, view, proj, **kwargs)
    elapsed = time.perf_counter() - start

    color_path, depth_path = save_outputs(color, depth, prefix=f"play_{args.name}")
    finite = depth[np.isfinite(depth)]
    print(f"{args.width}x{args.height}  mode={args.mode}  light={args.light}  "
          f"cull={'off' if args.no_cull else 'on'}  interpolation={'affine' if args.affine else 'perspective-correct'}")
    print(f"covered pixels: {finite.size}   time: {elapsed:.2f} s")
    if finite.size:
        print(f"depth min/max:  {finite.min():.4f} / {finite.max():.4f}")
    print(f"saved: {color_path}  {depth_path}")
    if args.open and hasattr(os, "startfile"):
        os.startfile(str(color_path))


if __name__ == "__main__":
    main()