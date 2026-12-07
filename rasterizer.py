from pathlib import Path
from typing import Callable
import numpy as np
from PIL import Image

from obj_loader import load_obj
from transforms import TransformedTriangle, look_at, model_matrix, perspective_matrix, prepare_triangles

WIDTH = 640
HEIGHT = 480

# Fragment shader signature:
#   (world_pos: (3,), world_normal: (3,), depth_z: float) -> (3,) float in [0.0, 1.0]
FragmentShader = Callable[[np.ndarray, np.ndarray, float], np.ndarray]


def create_framebuffer(width: int = WIDTH, height: int = HEIGHT) -> tuple[np.ndarray, np.ndarray]:
    """Create color buffer (H, W, 3) uint8 and depth buffer (H, W) float initialized to inf."""
    color = np.zeros((height, width, 3), dtype=np.uint8)
    depth = np.full((height, width), np.inf, dtype=np.float64)
    return color, depth


def _edge_function(ax: float, ay: float, bx: float, by: float, px: np.ndarray, py: np.ndarray) -> np.ndarray:
    """2D edge function for edge A -> B evaluated at pixel coordinates (px, py)."""
    return (px - ax) * (by - ay) - (py - ay) * (bx - ax)


def _is_top_left_edge(x0: float, y0: float, x1: float, y1: float) -> bool:
    """Top-left rule in screen space where +Y points downward:
    An edge is 'top' if horizontal and goes left-to-right (dy == 0 and dx > 0),
    or 'left' if it goes upward (dy < 0).
    """
    dx = x1 - x0
    dy = y1 - y0
    return (dy < 0.0) or (dy == 0.0 and dx > 0.0)


def _default_normal_shader(world_pos: np.ndarray, world_normal: np.ndarray, depth_z: float) -> np.ndarray:
    del world_pos, depth_z
    n = world_normal
    norm_len = np.linalg.norm(n)
    if norm_len > 1e-12:
        n = n / norm_len
    return np.clip(n * 0.5 + 0.5, 0.0, 1.0)


def rasterize_triangle(
    tri: TransformedTriangle,
    color: np.ndarray,
    depth: np.ndarray,
    shader: FragmentShader = _default_normal_shader,
    vector_shader: Callable | None = None,
    perspective_correct: bool = True,
) -> None:
    """Rasterize a single TransformedTriangle into color (H, W, 3) and depth (H, W)."""
    height, width = depth.shape

    x0, x1, x2 = float(tri.screen_x[0]), float(tri.screen_x[1]), float(tri.screen_x[2])
    y0, y1, y2 = float(tri.screen_y[0]), float(tri.screen_y[1]), float(tri.screen_y[2])

    # Signed area in screen space (with +Y down, CCW world triangles have negative or positive
    # area depending on projection flip; normalize winding so edge signs stay consistent).
    area = _edge_function(x0, y0, x1, y1, np.array([x2]), np.array([y2]))[0]
    if abs(area) < 1e-12:
        return

    # Ensure consistent positive signed area by swapping v1 and v2 if area < 0
    if area < 0.0:
        x1, x2 = x2, x1
        y1, y2 = y2, y1
        z0, z1, z2 = float(tri.depth_z[0]), float(tri.depth_z[2]), float(tri.depth_z[1])
        iw0, iw1, iw2 = float(tri.inv_w[0]), float(tri.inv_w[2]), float(tri.inv_w[1])
        wp0, wp1, wp2 = tri.world_pos[0], tri.world_pos[2], tri.world_pos[1]
        wn0, wn1, wn2 = tri.world_normal[0], tri.world_normal[2], tri.world_normal[1]
        if tri.vertex_color is not None:
            vc0, vc1, vc2 = tri.vertex_color[0], tri.vertex_color[2], tri.vertex_color[1]
        area = -area
    else:
        z0, z1, z2 = float(tri.depth_z[0]), float(tri.depth_z[1]), float(tri.depth_z[2])
        iw0, iw1, iw2 = float(tri.inv_w[0]), float(tri.inv_w[1]), float(tri.inv_w[2])
        wp0, wp1, wp2 = tri.world_pos[0], tri.world_pos[1], tri.world_pos[2]
        wn0, wn1, wn2 = tri.world_normal[0], tri.world_normal[1], tri.world_normal[2]
        if tri.vertex_color is not None:
            vc0, vc1, vc2 = tri.vertex_color[0], tri.vertex_color[1], tri.vertex_color[2]

    xmin = max(0, int(np.floor(min(x0, x1, x2))))
    xmax = min(width - 1, int(np.floor(max(x0, x1, x2))))
    ymin = max(0, int(np.floor(min(y0, y1, y2))))
    ymax = min(height - 1, int(np.floor(max(y0, y1, y2))))

    if xmin > xmax or ymin > ymax:
        return

    # Pixel centers over bounding box
    px = np.arange(xmin, xmax + 1, dtype=np.float64)[None, :] + 0.5
    py = np.arange(ymin, ymax + 1, dtype=np.float64)[:, None] + 0.5

    # Edge weights:
    #   w0 corresponds to edge v1 -> v2 (opposite v0)
    #   w1 corresponds to edge v2 -> v0 (opposite v1)
    #   w2 corresponds to edge v0 -> v1 (opposite v2)
    e0 = _edge_function(x1, y1, x2, y2, px, py)
    e1 = _edge_function(x2, y2, x0, y0, px, py)
    e2 = _edge_function(x0, y0, x1, y1, px, py)

    tl0 = _is_top_left_edge(x1, y1, x2, y2)
    tl1 = _is_top_left_edge(x2, y2, x0, y0)
    tl2 = _is_top_left_edge(x0, y0, x1, y1)

    m0 = (e0 > 0.0) if not tl0 else (e0 >= 0.0)
    m1 = (e1 > 0.0) if not tl1 else (e1 >= 0.0)
    m2 = (e2 > 0.0) if not tl2 else (e2 >= 0.0)

    inside = m0 & m1 & m2
    if not np.any(inside):
        return

    yy, xx = np.where(inside)
    b0 = e0[yy, xx] / area
    b1 = e1[yy, xx] / area
    b2 = e2[yy, xx] / area

    # Depth interpolation
    frag_z = b0 * z0 + b1 * z1 + b2 * z2

    sub_y = ymin + yy
    sub_x = xmin + xx
    cur_depth = depth[sub_y, sub_x]
    closer = frag_z < cur_depth
    if not np.any(closer):
        return

    b0 = b0[closer]
    b1 = b1[closer]
    b2 = b2[closer]
    frag_z = frag_z[closer]
    sub_y = sub_y[closer]
    sub_x = sub_x[closer]

    # Perspective-correct interpolation using 1/w
    denom = b0 * iw0 + b1 * iw1 + b2 * iw2
    safe_denom = np.where(np.abs(denom) > 1e-12, denom, 1.0)

    w0_persp = (b0 * iw0) / safe_denom
    w1_persp = (b1 * iw1) / safe_denom
    w2_persp = (b2 * iw2) / safe_denom

    if not perspective_correct:
        # Affine (screen-space) weights: only used to demonstrate the distortion
        w0_persp, w1_persp, w2_persp = b0, b1, b2

    interp_pos = (
        w0_persp[:, None] * wp0[None, :]
        + w1_persp[:, None] * wp1[None, :]
        + w2_persp[:, None] * wp2[None, :]
    )
    interp_norm = (
        w0_persp[:, None] * wn0[None, :]
        + w1_persp[:, None] * wn1[None, :]
        + w2_persp[:, None] * wn2[None, :]
    )

    depth[sub_y, sub_x] = frag_z

    if tri.vertex_color is not None:
        # Flat / Gouraud: colors were already computed per vertex, so just interpolate them
        shaded = (
            w0_persp[:, None] * vc0[None, :]
            + w1_persp[:, None] * vc1[None, :]
            + w2_persp[:, None] * vc2[None, :]
        )
    elif vector_shader is not None:
        # Optimized: shade every fragment of this triangle in one NumPy call
        shaded = vector_shader(interp_pos, interp_norm)
    else:
        # Phong / normals: run the shader once per pixel
        shaded = np.empty((len(frag_z), 3), dtype=np.float64)
        for idx in range(len(frag_z)):
            shaded[idx] = shader(interp_pos[idx], interp_norm[idx], float(frag_z[idx]))

    color[sub_y, sub_x] = np.clip(shaded * 255.0, 0.0, 255.0).astype(np.uint8)


def render_mesh(
    vertices: np.ndarray,
    normals: np.ndarray,
    faces: np.ndarray,
    model: np.ndarray,
    view: np.ndarray,
    proj: np.ndarray,
    width: int = WIDTH,
    height: int = HEIGHT,
    near: float = 0.1,
    backface_cull: bool = True,
    shader: FragmentShader = _default_normal_shader,
    tri_hook: Callable | None = None,
    vector_shader: Callable | None = None,
    perspective_correct: bool = True,
) -> tuple[np.ndarray, np.ndarray]:
    """Full geometry + rasterization pass returning (color, depth)."""
    color, depth = create_framebuffer(width=width, height=height)
    tris = prepare_triangles(
        vertices=vertices,
        normals=normals,
        faces=faces,
        model=model,
        view=view,
        proj=proj,
        width=width,
        height=height,
        near=near,
        backface_cull=backface_cull,
    )
    if tri_hook is not None:
        tris = tri_hook(tris)
    for tri in tris:
        rasterize_triangle(
            tri,
            color=color,
            depth=depth,
            shader=shader,
            vector_shader=vector_shader,
            perspective_correct=perspective_correct,
        )
    return color, depth


def save_outputs(color: np.ndarray, depth: np.ndarray, prefix: str = "phase1_test") -> tuple[Path, Path]:
    """Save color PNG and normalized depth preview PNG under outputs/."""
    out_dir = Path("outputs")
    out_dir.mkdir(parents=True, exist_ok=True)

    color_path = out_dir / f"{prefix}_color.png"
    Image.fromarray(color, mode="RGB").save(color_path)

    depth_path = out_dir / f"{prefix}_depth.png"
    finite_mask = np.isfinite(depth)
    depth_img = np.zeros_like(depth, dtype=np.uint8)
    if np.any(finite_mask):
        d_vals = depth[finite_mask]
        d_min, d_max = float(np.min(d_vals)), float(np.max(d_vals))
        if d_max > d_min:
            norm_d = (d_vals - d_min) / (d_max - d_min)
            # Closer = brighter (255), farther = darker (40)
            depth_img[finite_mask] = np.clip((1.0 - norm_d) * 215.0 + 40.0, 0.0, 255.0).astype(np.uint8)
        else:
            depth_img[finite_mask] = 200

    Image.fromarray(depth_img, mode="L").save(depth_path)
    return color_path, depth_path


if __name__ == "__main__":
    # Overlapping CCW quads at z = +0.4 (front) and z = -0.4 (back) to verify Z-buffer occlusion
    front_v = np.array([
        [-0.35, -0.35, 0.4],
        [ 0.35, -0.35, 0.4],
        [ 0.35,  0.35, 0.4],
        [-0.35,  0.35, 0.4],
    ], dtype=np.float64)
    back_v = np.array([
        [-0.65, -0.65, -0.4],
        [ 0.65, -0.65, -0.4],
        [ 0.65,  0.65, -0.4],
        [-0.65,  0.65, -0.4],
    ], dtype=np.float64)

    verts = np.vstack([back_v, front_v])
    norms = np.tile(np.array([[0.0, 0.0, 1.0]]), (len(verts), 1))
    faces = np.array([
        [0, 1, 2], [0, 2, 3],
        [4, 5, 6], [4, 6, 7],
    ], dtype=np.int64)

    m = model_matrix(rot_deg=(12.0, -18.0, 0.0))
    vw = look_at(eye=(0.0, 0.0, 3.0), target=(0.0, 0.0, 0.0))
    p = perspective_matrix(fov_y_deg=60.0, aspect=WIDTH / HEIGHT, near=0.1, far=100.0)

    col, dep = render_mesh(verts, norms, faces, m, vw, p)
    c_path, d_path = save_outputs(col, dep, prefix="phase1_zbuffer")

    finite = dep[np.isfinite(dep)]
    print("color shape/dtype:", col.shape, col.dtype)
    print("depth shape/dtype:", dep.shape, dep.dtype)
    print("covered pixels:", int(np.isfinite(dep).sum()))
    print("depth min/max:", round(float(finite.min()), 4), round(float(finite.max()), 4))
    print("saved:", c_path, d_path)
