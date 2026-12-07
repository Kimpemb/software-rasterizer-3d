# Software-Rasterizer/main.py
"""Phase 1 entry point: load an OBJ model, render it at 640x480, save color + depth images.

Usage (from the project root, in Git Bash):
    python main.py
    python main.py models/suzanne.obj --rot-y 40 --prefix phase1_suzanne
"""
import argparse
import time
from pathlib import Path

import numpy as np

from obj_loader import load_obj
from rasterizer import HEIGHT, WIDTH, render_mesh, save_outputs
from transforms import look_at, model_matrix, perspective_matrix


def normalize_to_unit_sphere(vertices: np.ndarray) -> np.ndarray:
    """Center the mesh at the origin and scale it so its farthest point is at distance 1.

    Models come in arbitrary sizes and positions; this makes any model fit the camera.
    """
    vmin = vertices.min(axis=0)
    vmax = vertices.max(axis=0)
    center = (vmin + vmax) * 0.5
    centered = vertices - center
    radius = float(np.linalg.norm(centered, axis=1).max())
    if radius < 1e-12:
        return centered
    return centered / radius


def main() -> None:
    parser = argparse.ArgumentParser(description="Phase 1 software rasterizer demo")
    parser.add_argument("model", nargs="?", default="models/suzanne.obj", help="path to .obj file")
    parser.add_argument("--rot-x", type=float, default=-10.0, help="model rotation about X (degrees)")
    parser.add_argument("--rot-y", type=float, default=25.0, help="model rotation about Y (degrees)")
    parser.add_argument("--prefix", default="phase1_model", help="output file prefix in outputs/")
    args = parser.parse_args()

    model_path = Path(args.model)
    if not model_path.exists():
        raise SystemExit(f"Model not found: {model_path}. Put an .obj file there first.")

    # 1. Load mesh
    vertices, normals, faces = load_obj(model_path)
    vertices = normalize_to_unit_sphere(vertices)
    print(f"loaded {model_path}: {len(vertices)} vertices, {len(faces)} triangles")

    # 2. Build the three matrices
    model = model_matrix(rot_deg=(args.rot_x, args.rot_y, 0.0))
    view = look_at(eye=(0.0, 0.0, 3.2), target=(0.0, 0.0, 0.0), up=(0.0, 1.0, 0.0))
    proj = perspective_matrix(fov_y_deg=45.0, aspect=WIDTH / HEIGHT, near=0.1, far=100.0)

    # 3. Render (transform -> rasterize -> Z-buffer)
    start = time.perf_counter()
    color, depth = render_mesh(vertices, normals, faces, model, view, proj, width=WIDTH, height=HEIGHT)
    elapsed = time.perf_counter() - start

    # 4. Save color image and depth image
    color_path, depth_path = save_outputs(color, depth, prefix=args.prefix)

    # 5. Report
    finite = depth[np.isfinite(depth)]
    covered = int(finite.size)
    print(f"image size:      {color.shape[1]} x {color.shape[0]}")
    print(f"covered pixels:  {covered}")
    if covered:
        print(f"depth min/max:   {finite.min():.4f} / {finite.max():.4f}")
    print(f"render time:     {elapsed:.2f} s")
    print(f"saved:           {color_path}  {depth_path}")

    ok = (
        color.shape == (HEIGHT, WIDTH, 3)
        and depth.shape == (HEIGHT, WIDTH)
        and covered > 1000
        and finite.max() > finite.min()
    )
    print("PHASE 1 OK" if ok else "PHASE 1 CHECK FAILED: model did not render as expected")


if __name__ == "__main__":
    main()
