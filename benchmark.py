# Software-Rasterizer/benchmark.py
"""Phase 3: profile the renderer and record before/after timings with hardware info.

Usage (from the project root, in Git Bash):
    python benchmark.py
Output:
    printed table + outputs/benchmark_results.md

'before' = the shader is a Python function called once per pixel.
'after'  = the same lighting maths runs once per triangle on arrays of pixels (NumPy vectorized).
"""
import cProfile
import io
import os
import platform
import pstats
import sys
import time
from pathlib import Path

import numpy as np

from main import normalize_to_unit_sphere
from obj_loader import load_obj
from rasterizer import HEIGHT, WIDTH, render_mesh
from shading import build_lights, build_shading, build_vector_shader
from transforms import look_at, model_matrix, perspective_matrix

EYE = (0.0, 0.0, 3.2)
LIGHT_KIND = "both"
REPEATS = 3


def hardware_info() -> dict:
    info = {
        "CPU": platform.processor() or platform.machine(),
        "Logical cores": os.cpu_count(),
        "OS": platform.platform(),
        "Python": sys.version.split()[0],
        "NumPy": np.__version__,
        "Resolution": f"{WIDTH} x {HEIGHT}",
    }
    try:
        import psutil

        info["RAM (GB)"] = round(psutil.virtual_memory().total / 1e9, 1)
    except ImportError:
        pass
    return info


def timed(fn, repeats: int):
    times = []
    result = None
    for _ in range(repeats):
        start = time.perf_counter()
        result = fn()
        times.append(time.perf_counter() - start)
    return result, min(times), sum(times) / len(times)


def main() -> None:
    vertices, normals, faces = load_obj("models/suzanne.obj")
    vertices = normalize_to_unit_sphere(vertices)
    model = model_matrix(rot_deg=(-10.0, 25.0, 0.0))
    view = look_at(eye=EYE, target=(0.0, 0.0, 0.0), up=(0.0, 1.0, 0.0))
    proj = perspective_matrix(fov_y_deg=45.0, aspect=WIDTH / HEIGHT, near=0.1, far=100.0)
    lights = build_lights(LIGHT_KIND)

    def run(mode: str, vectorized: bool) -> np.ndarray:
        shader, hook = build_shading(mode, lights, EYE)
        vector_shader = build_vector_shader(lights, EYE) if vectorized else None
        color, _ = render_mesh(vertices, normals, faces, model, view, proj,
                               shader=shader, tri_hook=hook, vector_shader=vector_shader)
        return color

    # --- Profile the slowest configuration (Phong, per-pixel shader)
    profiler = cProfile.Profile()
    profiler.enable()
    run("phong", vectorized=False)
    profiler.disable()
    stream = io.StringIO()
    pstats.Stats(profiler, stream=stream).sort_stats("tottime").print_stats(8)
    profile_text = stream.getvalue().strip()
    print("=== cProfile: Phong, per-pixel shader (top 8 by own time) ===")
    print(profile_text)

    # --- Timings
    run("flat", False)  # warm-up
    rows = []
    _, flat_best, flat_mean = timed(lambda: run("flat", False), REPEATS)
    rows.append(("flat", "-", flat_best, flat_mean))
    _, gouraud_best, gouraud_mean = timed(lambda: run("gouraud", False), REPEATS)
    rows.append(("gouraud", "-", gouraud_best, gouraud_mean))
    before_img, before_best, before_mean = timed(lambda: run("phong", False), REPEATS)
    rows.append(("phong", "before: per-pixel shader", before_best, before_mean))
    after_img, after_best, after_mean = timed(lambda: run("phong", True), REPEATS)
    rows.append(("phong", "after: vectorized shader", after_best, after_mean))

    speedup = before_best / after_best
    max_diff = int(np.abs(before_img.astype(int) - after_img.astype(int)).max())
    differing = int((np.abs(before_img.astype(int) - after_img.astype(int)).sum(axis=2) > 0).sum())

    info = hardware_info()
    lines = ["# Benchmark results", "", "## Hardware and settings", ""]
    lines += [f"- **{k}:** {v}" for k, v in info.items()]
    lines += [
        f"- **Model:** models/suzanne.obj ({len(vertices)} vertices, {len(faces)} triangles)",
        f"- **Lights:** {LIGHT_KIND}",
        f"- **Runs per row:** {REPEATS} (best and mean reported)",
        "",
        "## Timings",
        "",
        "| Mode | Variant | Best (s) | Mean (s) |",
        "|---|---|---|---|",
    ]
    lines += [f"| {m} | {v} | {b:.3f} | {a:.3f} |" for m, v, b, a in rows]
    lines += [
        "",
        f"**Phong speed-up (before / after, best run): {speedup:.1f}x**",
        "",
        f"Output check: largest per-channel difference between before and after images = {max_diff} "
        f"({differing} pixels differ).",
        "",
        "## Profile (Phong, before)",
        "",
        "```",
        profile_text,
        "```",
        "",
    ]
    out = Path("outputs")
    out.mkdir(parents=True, exist_ok=True)
    (out / "benchmark_results.md").write_text("\n".join(lines), encoding="utf-8")

    print()
    print("=== Hardware ===")
    for k, v in info.items():
        print(f"{k}: {v}")
    print()
    print(f"{'mode':<9}{'variant':<27}{'best (s)':>10}{'mean (s)':>10}")
    for m, v, b, a in rows:
        print(f"{m:<9}{v:<27}{b:>10.3f}{a:>10.3f}")
    print(f"\nPhong speed-up: {speedup:.1f}x   (max pixel difference before/after: {max_diff})")
    print("saved: outputs/benchmark_results.md")
    print("PHASE 3 BENCHMARK OK" if speedup > 1.5 and max_diff <= 2 else "PHASE 3 BENCHMARK CHECK FAILED")


if __name__ == "__main__":
    main()
