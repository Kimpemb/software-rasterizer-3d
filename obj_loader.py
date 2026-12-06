from pathlib import Path
import numpy as np


def _resolve_index(raw_idx: str, count: int) -> int:
    idx = int(raw_idx)
    if idx > 0:
        return idx - 1
    if idx < 0:
        return count + idx
    raise ValueError("OBJ indices are 1-based; 0 is invalid.")


def _compute_smooth_normals(vertices: np.ndarray, faces: np.ndarray) -> np.ndarray:
    normals = np.zeros_like(vertices, dtype=np.float64)
    if len(vertices) == 0 or len(faces) == 0:
        return normals

    v0 = vertices[faces[:, 0]]
    v1 = vertices[faces[:, 1]]
    v2 = vertices[faces[:, 2]]
    face_normals = np.cross(v1 - v0, v2 - v0)

    np.add.at(normals, faces[:, 0], face_normals)
    np.add.at(normals, faces[:, 1], face_normals)
    np.add.at(normals, faces[:, 2], face_normals)

    lengths = np.linalg.norm(normals, axis=1, keepdims=True)
    normals = np.divide(normals, lengths, out=np.zeros_like(normals), where=lengths > 1e-12)
    return normals


def load_obj(filepath: str | Path) -> tuple[np.ndarray, np.ndarray, np.ndarray]:
    """Load a Wavefront .obj mesh and return (vertices, normals, faces) as NumPy arrays.

    - vertices: (N, 3) float64
    - normals:  (N, 3) float64
    - faces:    (M, 3) int64 (CCW triangle vertex indices)
    """
    raw_vertices: list[list[float]] = []
    raw_normals: list[list[float]] = []
    face_v_indices: list[list[int]] = []
    face_vn_indices: list[list[int | None]] = []

    path = Path(filepath)
    with path.open("r", encoding="utf-8", errors="replace") as f:
        for line in f:
            line = line.strip()
            if not line or line.startswith("#"):
                continue

            parts = line.split()
            prefix = parts[0]

            if prefix == "v" and len(parts) >= 4:
                raw_vertices.append([float(parts[1]), float(parts[2]), float(parts[3])])
            elif prefix == "vn" and len(parts) >= 4:
                raw_normals.append([float(parts[1]), float(parts[2]), float(parts[3])])
            elif prefix == "f" and len(parts) >= 4:
                poly_v: list[int] = []
                poly_vn: list[int | None] = []
                cur_v_count = len(raw_vertices)
                cur_vn_count = len(raw_normals)

                for token in parts[1:]:
                    segments = token.split("/")
                    v_idx = _resolve_index(segments[0], cur_v_count)
                    vn_idx: int | None = None
                    if len(segments) >= 3 and segments[2] != "":
                        vn_idx = _resolve_index(segments[2], cur_vn_count)
                    poly_v.append(v_idx)
                    poly_vn.append(vn_idx)

                # Fan triangulation preserves polygon winding order
                for i in range(1, len(poly_v) - 1):
                    face_v_indices.append([poly_v[0], poly_v[i], poly_v[i + 1]])
                    face_vn_indices.append([poly_vn[0], poly_vn[i], poly_vn[i + 1]])

    vertices = np.asarray(raw_vertices, dtype=np.float64).reshape(-1, 3)
    faces = np.asarray(face_v_indices, dtype=np.int64).reshape(-1, 3)

    if len(raw_normals) > 0 and any(vn is not None for row in face_vn_indices for vn in row):
        vn_array = np.asarray(raw_normals, dtype=np.float64).reshape(-1, 3)
        normals = np.zeros_like(vertices, dtype=np.float64)
        for tri_v, tri_vn in zip(face_v_indices, face_vn_indices):
            for v_i, vn_i in zip(tri_v, tri_vn):
                if vn_i is not None:
                    normals[v_i] += vn_array[vn_i]
        lengths = np.linalg.norm(normals, axis=1, keepdims=True)
        normals = np.divide(normals, lengths, out=np.zeros_like(normals), where=lengths > 1e-12)
        # Fallback to smooth normals for any vertex that had no explicit vn
        missing_mask = (lengths[:, 0] <= 1e-12)
        if np.any(missing_mask):
            smooth = _compute_smooth_normals(vertices, faces)
            normals[missing_mask] = smooth[missing_mask]
    else:
        normals = _compute_smooth_normals(vertices, faces)

    return vertices, normals, faces


if __name__ == "__main__":
    sample_obj = """
    # Quad + triangle test
    v 0.0 0.0 0.0
    v 1.0 0.0 0.0
    v 1.0 1.0 0.0
    v 0.0 1.0 0.0
    v 0.5 0.5 1.0
    f 1 2 3 4
    f 1 2 5
    """
    tmp_path = Path("outputs/_test_cube_patch.obj")
    tmp_path.write_text(sample_obj.strip(), encoding="utf-8")
    verts, norms, tris = load_obj(tmp_path)
    tmp_path.unlink(missing_ok=True)

    print("vertices:", verts.shape, verts.dtype)
    print("normals: ", norms.shape, norms.dtype)
    print("faces:   ", tris.shape, tris.dtype)
