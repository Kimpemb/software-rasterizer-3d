# Software-Rasterizer/checkerboard_demo.py
"""Phase 3 demo: affine (screen-space) vs perspective-correct interpolation on a checkerboard floor.

Usage (from the project root, in Git Bash):
    python checkerboard_demo.py
Output:
    outputs/phase3_checkerboard_comparison.png   left = affine (wrong), right = perspective-correct

The checker pattern is computed from the interpolated world position (x, z) of each pixel.
If the interpolation is perspective-correct, the squares shrink smoothly toward the horizon.
If it is affine, the pattern bends along the diagonal that splits the floor into 2 triangles.
"""
from pathlib import Path

import numpy as np
from PIL import Image, ImageDraw

from rasterizer import HEIGHT, WIDTH, render_mesh
from transforms import look_at, model_matrix, perspective_matrix

LIGHT_TILE = np.array([0.90, 0.90, 0.90])
DARK_TILE = np.array([0.15, 0.15, 0.20])


def checker_vector_shader(world_pos: np.ndarray, world_normal: np.ndarray) -> np.ndarray:
    """Shade K fragments at once: (K,3) positions -> (K,3) colors."""
    del world_normal
    parity = (np.floor(world_pos[:, 0]) + np.floor(world_pos[:, 2])) % 2 == 0
    return np.where(parity[:, None], LIGHT_TILE[None, :], DARK_TILE[None, :])


def main() -> None:
    # A long floor that stretches away from the camera: strong perspective
    vertices = np.array([
        [-4.0, -1.0, -30.0],
        [4.0, -1.0, -30.0],
        [4.0, -1.0, 4.0],
        [-4.0, -1.0, 4.0],
    ], dtype=np.float64)
    normals = np.tile(np.array([[0.0, 1.0, 0.0]]), (4, 1))
    faces = np.array([[0, 2, 1], [0, 3, 2]], dtype=np.int64)

    model = model_matrix()
    view = look_at(eye=(0.0, 1.2, 6.0), target=(0.0, -1.0, -8.0), up=(0.0, 1.0, 0.0))
    proj = perspective_matrix(fov_y_deg=50.0, aspect=WIDTH / HEIGHT, near=0.1, far=100.0)

    affine, _ = render_mesh(vertices, normals, faces, model, view, proj,
                            vector_shader=checker_vector_shader, perspective_correct=False)
    correct, _ = render_mesh(vertices, normals, faces, model, view, proj,
                             vector_shader=checker_vector_shader, perspective_correct=True)

    sheet = Image.new("RGB", (WIDTH * 2, HEIGHT))
    left, right = Image.fromarray(affine), Image.fromarray(correct)
    draw_left, draw_right = ImageDraw.Draw(left), ImageDraw.Draw(right)
    draw_left.text((8, 6), "AFFINE (screen-space): distorted", fill=(255, 60, 60))
    draw_right.text((8, 6), "PERSPECTIVE-CORRECT: straight, shrinking squares", fill=(60, 255, 60))
    sheet.paste(left, (0, 0))
    sheet.paste(right, (WIDTH, 0))

    out = Path("outputs")
    out.mkdir(parents=True, exist_ok=True)
    sheet.save(out / "phase3_checkerboard_comparison.png")

    differing = int((np.abs(affine.astype(int) - correct.astype(int)).sum(axis=2) > 0).sum())
    covered = int((correct.sum(axis=2) > 0).sum())
    print(f"floor pixels covered:       {covered}")
    print(f"pixels that differ:         {differing}")
    print("saved: outputs/phase3_checkerboard_comparison.png")
    print("PHASE 3 CHECKERBOARD OK" if covered > 1000 and differing > 1000 else "CHECK FAILED")


if __name__ == "__main__":
    main()
