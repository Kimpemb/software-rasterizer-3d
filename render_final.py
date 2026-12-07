# Software-Rasterizer/render_final.py
"""Phase 4: final 640x480 render + 360-degree turntable GIF.

Usage (from the project root, in Git Bash):
    python render_final.py                 # final render + 72-frame turntable
    python render_final.py --frames 36     # smaller/faster GIF
    python render_final.py --no-turntable  # final render only
Outputs (in outputs/):
    final_render_color.png, final_render_depth.png
    turntable.gif
"""
import argparse
import time
from pathlib import Path

import numpy as np
from PIL import Image

from main import normalize_to_unit_sphere
from obj_loader import load_obj
from rasterizer import HEIGHT, WIDTH, render_mesh, save_outputs
from shading import build_lights, build_shading, build_vector_shader
from transforms import look_at, model_matrix, perspective_matrix

EYE = (0.0, 0.0, 3.2)
FINAL_ANGLE_Y = 25.0
TILT_X = -10.0


def main() -> None:
    parser = argparse.ArgumentParser(description="Phase 4 final render and turntable")
    parser.add_argument("model", nargs="?", default="models/suzanne.obj")
    parser.add_argument("--mode", default="phong", choices=["flat", "gouraud", "phong"])
    parser.add_argument("--light", default="both", choices=["directional", "point", "both"])
    parser.add_argument("--frames", type=int, default=72, help="turntable frames (72 = 5 degrees per frame)")
    parser.add_argument("--no-turntable", action="store_true")
    args = parser.parse_args()

    vertices, normals, faces = load_obj(args.model)
    vertices = normalize_to_unit_sphere(vertices)

    view = look_at(eye=EYE, target=(0.0, 0.0, 0.0), up=(0.0, 1.0, 0.0))
    proj = perspective_matrix(fov_y_deg=45.0, aspect=WIDTH / HEIGHT, near=0.1, far=100.0)
    lights = build_lights(args.light)

    def render(angle_y: float):
        shader, hook = build_shading(args.mode, lights, EYE)
        vector_shader = build_vector_shader(lights, EYE) if args.mode == "phong" else None
        model = model_matrix(rot_deg=(TILT_X, angle_y, 0.0))
        return render_mesh(vertices, normals, faces, model, view, proj,
                           shader=shader, tri_hook=hook, vector_shader=vector_shader)

    # --- Final still
    start = time.perf_counter()
    color, depth = render(FINAL_ANGLE_Y)
    elapsed = time.perf_counter() - start
    color_path, depth_path = save_outputs(color, depth, prefix="final_render")
    covered = int(np.isfinite(depth).sum())
    print(f"final render: {color.shape[1]} x {color.shape[0]}, {covered} pixels covered, {elapsed:.2f} s")
    print(f"saved: {color_path}  {depth_path}")
    ok = color.shape == (HEIGHT, WIDTH, 3) and covered > 1000

    # --- Turntable
    if not args.no_turntable:
        frames = []
        start = time.perf_counter()
        for i in range(args.frames):
            frame_color, _ = render(360.0 * i / args.frames)
            frames.append(Image.fromarray(frame_color))
            if (i + 1) % 12 == 0 or i + 1 == args.frames:
                print(f"  turntable frame {i + 1}/{args.frames}")
        gif_path = Path("outputs") / "turntable.gif"
        frames[0].save(gif_path, save_all=True, append_images=frames[1:], duration=40, loop=0)
        total = time.perf_counter() - start
        n_frames = Image.open(gif_path).n_frames
        size_mb = gif_path.stat().st_size / 1e6
        print(f"turntable: {n_frames} frames, {size_mb:.1f} MB, {total:.1f} s total")
        print(f"saved: {gif_path}")
        ok = ok and n_frames == args.frames

    print("PHASE 4 OK" if ok else "PHASE 4 CHECK FAILED")


if __name__ == "__main__":
    main()
