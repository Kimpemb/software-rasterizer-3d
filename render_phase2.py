# Software-Rasterizer/render_phase2.py
"""Phase 2 demo: renders Suzanne in 3 shading modes x 3 light setups, plus culling and clipping evidence.

Usage (from the project root, in Git Bash):
    python render_phase2.py
Outputs (in outputs/):
    phase2_<mode>_<light>_color.png   9 individual renders
    phase2_comparison.png             3x3 labelled contact sheet
    phase2_clipping_demo_color.png    floor that extends behind the camera (near-plane clipping)
"""
import time
from pathlib import Path

import numpy as np
from PIL import Image, ImageDraw

from main import normalize_to_unit_sphere
from obj_loader import load_obj
from rasterizer import HEIGHT, WIDTH, render_mesh
from shading import Material, PointLight, build_lights, build_shading, make_phong_shader
from transforms import look_at, model_matrix, perspective_matrix, prepare_triangles

MODES = ("flat", "gouraud", "phong")
LIGHTS = ("directional", "point", "both")
EYE = (0.0, 0.0, 3.2)
OUT = Path("outputs")


def count_colors(color: np.ndarray) -> int:
    return len(np.unique(color.reshape(-1, 3), axis=0))


def covered(color: np.ndarray) -> int:
    return int((color.sum(axis=2) > 0).sum())


def culling_stats(vertices, normals, faces, model, view, proj) -> tuple[int, int]:
    kwargs = dict(vertices=vertices, normals=normals, faces=faces, model=model, view=view,
                  proj=proj, width=WIDTH, height=HEIGHT, near=0.1)
    with_cull = len(prepare_triangles(backface_cull=True, **kwargs))
    without_cull = len(prepare_triangles(backface_cull=False, **kwargs))
    return with_cull, without_cull


def clipping_demo() -> tuple[int, int, int]:
    """Big floor quad that passes behind the camera, so its triangles cross the near plane."""
    floor_v = np.array([[-10, -1, -10], [10, -1, -10], [10, -1, 10], [-10, -1, 10]], dtype=np.float64)
    floor_n = np.tile(np.array([[0.0, 1.0, 0.0]]), (4, 1))
    floor_f = np.array([[0, 2, 1], [0, 3, 2]], dtype=np.int64)

    eye = (0.0, 0.5, 3.0)
    model = model_matrix()
    view = look_at(eye=eye, target=(0.0, -0.3, 0.0), up=(0.0, 1.0, 0.0))
    proj = perspective_matrix(fov_y_deg=60.0, aspect=WIDTH / HEIGHT, near=0.1, far=100.0)

    lights = [PointLight(position=(0.0, 1.5, 0.5), intensity=1.5, attenuation=(1.0, 0.0, 0.08))]
    base = make_phong_shader(eye, lights, Material(albedo=(0.8, 0.8, 0.8)))

    def checker_shader(pos, normal, z):
        c = base(pos, normal, z)
        tile = (int(np.floor(pos[0])) + int(np.floor(pos[2]))) % 2
        return c * (0.45 if tile else 1.0)

    tris = prepare_triangles(vertices=floor_v, normals=floor_n, faces=floor_f, model=model, view=view,
                             proj=proj, width=WIDTH, height=HEIGHT, near=0.1, backface_cull=True)
    color, _ = render_mesh(floor_v, floor_n, floor_f, model, view, proj, shader=checker_shader)
    Image.fromarray(color).save(OUT / "phase2_clipping_demo_color.png")
    return len(floor_f), len(tris), covered(color)


def main() -> None:
    OUT.mkdir(parents=True, exist_ok=True)
    vertices, normals, faces = load_obj("models/suzanne.obj")
    vertices = normalize_to_unit_sphere(vertices)

    model = model_matrix(rot_deg=(-10.0, 25.0, 0.0))
    view = look_at(eye=EYE, target=(0.0, 0.0, 0.0), up=(0.0, 1.0, 0.0))
    proj = perspective_matrix(fov_y_deg=45.0, aspect=WIDTH / HEIGHT, near=0.1, far=100.0)

    # --- 1. Back-face culling evidence
    with_cull, without_cull = culling_stats(vertices, normals, faces, model, view, proj)
    print(f"back-face culling: {len(faces)} triangles in -> {with_cull} kept (culling on), "
          f"{without_cull} kept (culling off)")

    # --- 2. Shading modes x light setups
    tile_w, tile_h = WIDTH // 2, HEIGHT // 2
    sheet = Image.new("RGB", (tile_w * len(MODES), tile_h * len(LIGHTS)))
    unique_colors = {}
    all_covered = True
    print(f"{'mode':<9}{'light':<13}{'time (s)':>9}{'colors':>9}")
    for row, light_kind in enumerate(LIGHTS):
        lights = build_lights(light_kind)
        for col, mode in enumerate(MODES):
            shader, hook = build_shading(mode, lights, EYE)
            start = time.perf_counter()
            color, _ = render_mesh(vertices, normals, faces, model, view, proj, shader=shader, tri_hook=hook)
            elapsed = time.perf_counter() - start

            img = Image.fromarray(color)
            img.save(OUT / f"phase2_{mode}_{light_kind}_color.png")
            tile = img.resize((tile_w, tile_h), Image.LANCZOS)
            ImageDraw.Draw(tile).text((6, 4), f"{mode} / {light_kind}", fill=(255, 255, 0))
            sheet.paste(tile, (col * tile_w, row * tile_h))

            n_colors = count_colors(color)
            unique_colors[(mode, light_kind)] = n_colors
            all_covered &= covered(color) > 1000
            print(f"{mode:<9}{light_kind:<13}{elapsed:>9.2f}{n_colors:>9}")
    sheet.save(OUT / "phase2_comparison.png")

    # --- 3. Near-plane clipping evidence
    n_in, n_out, floor_px = clipping_demo()
    print(f"near-plane clipping: floor of {n_in} triangles -> {n_out} triangles after clipping, "
          f"{floor_px} pixels covered")

    # --- 4. Checks
    flat_lt_gouraud = unique_colors[("flat", "directional")] < unique_colors[("gouraud", "directional")]
    ok = all_covered and flat_lt_gouraud and with_cull < without_cull and n_out > 0 and floor_px > 1000
    print("saved: outputs/phase2_comparison.png and 10 individual renders")
    print("PHASE 2 OK" if ok else "PHASE 2 CHECK FAILED")


if __name__ == "__main__":
    main()
