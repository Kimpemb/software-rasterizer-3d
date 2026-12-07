from dataclasses import dataclass
import numpy as np


@dataclass
class TransformedTriangle:
    """Per-vertex handoff for a single clipped, front-facing triangle.

    Each field has shape (3,) for screen_x, screen_y, depth_z, inv_w
    and shape (3, 3) for world_pos and world_normal.
    """
    screen_x: np.ndarray     # (3,) float64 in pixel space [0, width)
    screen_y: np.ndarray     # (3,) float64 in pixel space [0, height)
    depth_z: np.ndarray      # (3,) float64 depth value for Z-buffer
    inv_w: np.ndarray        # (3,) float64 (1.0 / clip_w) for perspective interpolation
    world_pos: np.ndarray    # (3, 3) float64 world coordinates
    world_normal: np.ndarray # (3, 3) float64 unit world normals
    vertex_color: "np.ndarray | None" = None  # (3, 3) float64 RGB per vertex (flat/Gouraud) or None


def normalize_vectors(v: np.ndarray, axis: int = -1, eps: float = 1e-12) -> np.ndarray:
    norms = np.linalg.norm(v, axis=axis, keepdims=True)
    return np.divide(v, norms, out=np.zeros_like(v, dtype=np.float64), where=norms > eps)


def model_matrix(
    scale: tuple[float, float, float] = (1.0, 1.0, 1.0),
    rot_deg: tuple[float, float, float] = (0.0, 0.0, 0.0),
    translation: tuple[float, float, float] = (0.0, 0.0, 0.0),
) -> np.ndarray:
    """Build a 4x4 model matrix (Scale -> RotX -> RotY -> RotZ -> Translate)."""
    sx, sy, sz = scale
    s_mat = np.diag([sx, sy, sz, 1.0]).astype(np.float64)

    rx, ry, rz = np.radians(rot_deg)
    cx, sx_r = np.cos(rx), np.sin(rx)
    cy, sy_r = np.cos(ry), np.sin(ry)
    cz, sz_r = np.cos(rz), np.sin(rz)

    rot_x = np.array([
        [1.0, 0.0, 0.0, 0.0],
        [0.0, cx, -sx_r, 0.0],
        [0.0, sx_r, cx, 0.0],
        [0.0, 0.0, 0.0, 1.0],
    ], dtype=np.float64)

    rot_y = np.array([
        [cy, 0.0, sy_r, 0.0],
        [0.0, 1.0, 0.0, 0.0],
        [-sy_r, 0.0, cy, 0.0],
        [0.0, 0.0, 0.0, 1.0],
    ], dtype=np.float64)

    rot_z = np.array([
        [cz, -sz_r, 0.0, 0.0],
        [sz_r, cz, 0.0, 0.0],
        [0.0, 0.0, 1.0, 0.0],
        [0.0, 0.0, 0.0, 1.0],
    ], dtype=np.float64)

    t_mat = np.eye(4, dtype=np.float64)
    t_mat[:3, 3] = translation

    return t_mat @ rot_z @ rot_y @ rot_x @ s_mat


def look_at(
    eye: tuple[float, float, float] = (0.0, 0.0, 3.0),
    target: tuple[float, float, float] = (0.0, 0.0, 0.0),
    up: tuple[float, float, float] = (0.0, 1.0, 0.0),
) -> np.ndarray:
    """Right-handed view matrix where camera local -Z points toward target."""
    eye_v = np.asarray(eye, dtype=np.float64)
    target_v = np.asarray(target, dtype=np.float64)
    up_v = np.asarray(up, dtype=np.float64)

    # Forward direction in world space is from eye toward target;
    # camera's local -Z axis aligns with forward, so +Z_cam = -forward.
    forward = normalize_vectors(target_v - eye_v)
    right = normalize_vectors(np.cross(forward, up_v))
    cam_up = np.cross(right, forward)

    view = np.eye(4, dtype=np.float64)
    view[0, :3] = right
    view[1, :3] = cam_up
    view[2, :3] = -forward
    view[0, 3] = -np.dot(right, eye_v)
    view[1, 3] = -np.dot(cam_up, eye_v)
    view[2, 3] = np.dot(forward, eye_v)
    return view


def perspective_matrix(
    fov_y_deg: float = 60.0,
    aspect: float = 640.0 / 480.0,
    near: float = 0.1,
    far: float = 100.0,
) -> np.ndarray:
    """Right-handed perspective projection mapping camera -Z in [near, far] to clip w > 0."""
    f = 1.0 / np.tan(np.radians(fov_y_deg) * 0.5)
    proj = np.zeros((4, 4), dtype=np.float64)
    proj[0, 0] = f / aspect
    proj[1, 1] = f
    proj[2, 2] = (far + near) / (near - far)
    proj[2, 3] = (2.0 * far * near) / (near - far)
    proj[3, 2] = -1.0
    return proj


def _clip_triangle_near_plane(
    tri_world: np.ndarray,
    tri_norm: np.ndarray,
    tri_view: np.ndarray,
    near: float = 0.1,
) -> list[tuple[np.ndarray, np.ndarray, np.ndarray]]:
    """Clip a triangle against view-space plane z_view <= -near (since camera looks down -Z).

    Signed distance d = (-z_view) - near = -z_view - near:
      - d >= 0 means inside the near plane (-z_view >= near).
      - d < 0 means clipped (closer than near or behind camera).
    """
    dists = -tri_view[:, 2] - near
    out_w: list[np.ndarray] = []
    out_n: list[np.ndarray] = []
    out_v: list[np.ndarray] = []

    n_pts = len(tri_world)
    for i in range(n_pts):
        j = (i + 1) % n_pts
        di, dj = dists[i], dists[j]
        wi, wj = tri_world[i], tri_world[j]
        ni, nj = tri_norm[i], tri_norm[j]
        vi, vj = tri_view[i], tri_view[j]

        in_i = di >= 0.0
        in_j = dj >= 0.0

        if in_i and in_j:
            out_w.append(wj)
            out_n.append(nj)
            out_v.append(vj)
        elif in_i and not in_j:
            t = di / (di - dj)
            out_w.append(wi + t * (wj - wi))
            out_n.append(normalize_vectors(ni + t * (nj - ni)))
            out_v.append(vi + t * (vj - vi))
        elif not in_i and in_j:
            t = di / (di - dj)
            out_w.append(wi + t * (wj - wi))
            out_n.append(normalize_vectors(ni + t * (nj - ni)))
            out_v.append(vi + t * (vj - vi))
            out_w.append(wj)
            out_n.append(nj)
            out_v.append(vj)

    if len(out_w) < 3:
        return []

    tris: list[tuple[np.ndarray, np.ndarray, np.ndarray]] = []
    poly_w = np.asarray(out_w, dtype=np.float64)
    poly_n = np.asarray(out_n, dtype=np.float64)
    poly_v = np.asarray(out_v, dtype=np.float64)

    for k in range(1, len(poly_w) - 1):
        sub_n = normalize_vectors(np.stack([poly_n[0], poly_n[k], poly_n[k + 1]]), axis=1)
        tris.append((
            np.stack([poly_w[0], poly_w[k], poly_w[k + 1]]),
            sub_n,
            np.stack([poly_v[0], poly_v[k], poly_v[k + 1]]),
        ))
    return tris


def prepare_triangles(
    vertices: np.ndarray,
    normals: np.ndarray,
    faces: np.ndarray,
    model: np.ndarray,
    view: np.ndarray,
    proj: np.ndarray,
    width: int = 640,
    height: int = 480,
    near: float = 0.1,
    backface_cull: bool = True,
) -> list[TransformedTriangle]:
    """Transform mesh into per-triangle handoff packets for the rasterizer.

    Performs:
      1. Model transform -> world position & world normal.
      2. View transform -> view space (camera looks down -Z).
      3. Back-face culling in view space (CCW front faces).
      4. Near-plane clipping in view space.
      5. Perspective projection + divide + viewport mapping to (width, height).
    """
    if len(faces) == 0:
        return []

    n_verts = len(vertices)
    verts_h = np.hstack([vertices, np.ones((n_verts, 1), dtype=np.float64)])
    world_verts = (verts_h @ model.T)[:, :3]

    # Inverse-transpose of upper-left 3x3 handles non-uniform scale safely
    normal_mat = np.linalg.inv(model[:3, :3]).T
    world_normals = normalize_vectors(normals @ normal_mat.T, axis=1)

    world_h = np.hstack([world_verts, np.ones((n_verts, 1), dtype=np.float64)])
    view_verts = (world_h @ view.T)[:, :3]

    results: list[TransformedTriangle] = []

    for tri_idx in faces:
        i0, i1, i2 = int(tri_idx[0]), int(tri_idx[1]), int(tri_idx[2])
        tri_w = world_verts[[i0, i1, i2]]
        tri_n = world_normals[[i0, i1, i2]]
        tri_v = view_verts[[i0, i1, i2]]

        if backface_cull:
            # In right-handed view space (-Z forward, +X right, +Y up),
            # a CCW triangle facing the camera has positive Z component of (v1 - v0) x (v2 - v0).
            edge1 = tri_v[1] - tri_v[0]
            edge2 = tri_v[2] - tri_v[0]
            face_normal_view = np.cross(edge1, edge2)
            if face_normal_view[2] <= 0.0:
                continue

        clipped_tris = _clip_triangle_near_plane(tri_w, tri_n, tri_v, near=near)
        for cw, cn, cv in clipped_tris:
            cv_h = np.hstack([cv, np.ones((3, 1), dtype=np.float64)])
            clip_coords = cv_h @ proj.T  # (3, 4)

            w = clip_coords[:, 3]
            if np.any(np.abs(w) < 1e-8):
                continue

            ndc = clip_coords[:, :3] / w[:, None]
            inv_w = 1.0 / w

            # Map NDC [-1, 1] to pixel space [0, width) x [0, height)
            # y_ndc = +1 -> top (y = 0), y_ndc = -1 -> bottom (y = height - 1)
            screen_x = (ndc[:, 0] * 0.5 + 0.5) * width
            screen_y = (1.0 - (ndc[:, 1] * 0.5 + 0.5)) * height
            depth_z = ndc[:, 2]

            results.append(
                TransformedTriangle(
                    screen_x=screen_x,
                    screen_y=screen_y,
                    depth_z=depth_z,
                    inv_w=inv_w,
                    world_pos=cw,
                    world_normal=cn,
                )
            )

    return results


if __name__ == "__main__":
    # Front-facing CCW quad in front of camera at z = 0 looking from z = 3 toward (0,0,0)
    v = np.array([
        [-0.5, -0.5, 0.0],
        [ 0.5, -0.5, 0.0],
        [ 0.5,  0.5, 0.0],
        [-0.5,  0.5, 0.0],
    ], dtype=np.float64)
    n = np.tile(np.array([[0.0, 0.0, 1.0]]), (4, 1))
    f = np.array([[0, 1, 2], [0, 2, 3]], dtype=np.int64)

    m = model_matrix()
    vw = look_at(eye=(0.0, 0.0, 3.0), target=(0.0, 0.0, 0.0))
    p = perspective_matrix(fov_y_deg=60.0, aspect=640.0 / 480.0, near=0.1, far=100.0)

    out_tris = prepare_triangles(v, n, f, m, vw, p, width=640, height=480, near=0.1)
    print("Visible triangles:", len(out_tris))
    if out_tris:
        t0 = out_tris[0]
        print("screen_x:", np.round(t0.screen_x, 2))
        print("screen_y:", np.round(t0.screen_y, 2))
        print("depth_z: ", np.round(t0.depth_z, 4))
        print("inv_w:   ", np.round(t0.inv_w, 4))
        print("world_pos shape:", t0.world_pos.shape)
        print("world_normal shape:", t0.world_normal.shape)
