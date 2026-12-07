# Software-Rasterizer/shading.py
"""Phase 2: lights, material, and the three shading modes (flat, Gouraud, Phong).

How the three modes plug into the rasterizer:
  flat    -> one color per triangle (lit once at the centroid with the face normal)
  gouraud -> lit at the 3 vertices, the colors are interpolated across the triangle
  phong   -> normals are interpolated, lit again at every pixel
Flat and Gouraud store their colors in tri.vertex_color (set by a "hook" that runs
after prepare_triangles). Phong uses the per-pixel shader function.
"""
from dataclasses import dataclass
from typing import Callable, Optional

import numpy as np

from transforms import TransformedTriangle, normalize_vectors


@dataclass
class DirectionalLight:
    """Light from infinitely far away (like the sun). `direction` is the way the light TRAVELS."""
    direction: tuple = (-0.5, -0.7, -1.0)
    color: tuple = (1.0, 1.0, 1.0)
    intensity: float = 1.0


@dataclass
class PointLight:
    """Light at a position that fades with distance: 1 / (c0 + c1*d + c2*d^2)."""
    position: tuple = (2.0, 2.0, 3.0)
    color: tuple = (1.0, 1.0, 1.0)
    intensity: float = 1.0
    attenuation: tuple = (1.0, 0.0, 0.05)


@dataclass
class Material:
    albedo: tuple = (0.75, 0.75, 0.80)  # base surface color
    ambient: float = 0.12               # constant light so shadows are not pure black
    specular: float = 0.5               # strength of the shiny highlight
    shininess: float = 32.0             # higher = smaller, sharper highlight


def build_lights(kind: str) -> list:
    """kind: 'directional', 'point' or 'both'."""
    if kind == "directional":
        return [DirectionalLight(intensity=1.0)]
    if kind == "point":
        return [PointLight(intensity=1.3)]
    if kind == "both":
        return [DirectionalLight(intensity=0.6), PointLight(intensity=0.8)]
    raise ValueError(f"unknown light kind: {kind}")


def shade(points: np.ndarray, normals: np.ndarray, eye, lights: list, material: Material) -> np.ndarray:
    """Blinn-Phong lighting for K points. points, normals: (K,3). Returns (K,3) RGB in [0,1]."""
    points = np.atleast_2d(np.asarray(points, dtype=np.float64))
    n = normalize_vectors(np.atleast_2d(np.asarray(normals, dtype=np.float64)))
    eye = np.asarray(eye, dtype=np.float64)
    albedo = np.asarray(material.albedo, dtype=np.float64)

    view_dir = normalize_vectors(eye[None, :] - points)
    color = np.ones((len(points), 1)) * (material.ambient * albedo)[None, :]

    for light in lights:
        light_rgb = np.asarray(light.color, dtype=np.float64) * light.intensity
        if isinstance(light, DirectionalLight):
            to_light = normalize_vectors(-np.asarray(light.direction, dtype=np.float64))
            l = np.broadcast_to(to_light[None, :], points.shape)
            atten = np.ones(len(points))
        else:
            vec = np.asarray(light.position, dtype=np.float64)[None, :] - points
            dist = np.linalg.norm(vec, axis=1)
            l = normalize_vectors(vec)
            c0, c1, c2 = light.attenuation
            atten = 1.0 / (c0 + c1 * dist + c2 * dist * dist)

        n_dot_l = np.clip(np.sum(n * l, axis=1), 0.0, 1.0)
        diffuse = (n_dot_l * atten)[:, None] * albedo[None, :] * light_rgb[None, :]

        half = normalize_vectors(l + view_dir)
        n_dot_h = np.clip(np.sum(n * half, axis=1), 0.0, 1.0)
        spec_amount = material.specular * atten * (n_dot_h ** material.shininess) * (n_dot_l > 0.0)
        specular = spec_amount[:, None] * light_rgb[None, :]

        color = color + diffuse + specular

    return np.clip(color, 0.0, 1.0)


def make_flat_hook(eye, lights: list, material: Material) -> Callable[[list], list]:
    def hook(tris: list) -> list:
        for tri in tris:
            p = tri.world_pos
            face_normal = np.cross(p[1] - p[0], p[2] - p[0])
            length = np.linalg.norm(face_normal)
            if length < 1e-12:
                face_normal = tri.world_normal.mean(axis=0)
            else:
                face_normal = face_normal / length
            centroid = p.mean(axis=0)
            rgb = shade(centroid, face_normal, eye, lights, material)[0]
            tri.vertex_color = np.tile(rgb, (3, 1))
        return tris

    return hook


def make_gouraud_hook(eye, lights: list, material: Material) -> Callable[[list], list]:
    def hook(tris: list) -> list:
        for tri in tris:
            tri.vertex_color = shade(tri.world_pos, tri.world_normal, eye, lights, material)
        return tris

    return hook


def make_phong_shader(eye, lights: list, material: Material):
    def shader(world_pos: np.ndarray, world_normal: np.ndarray, depth_z: float) -> np.ndarray:
        del depth_z
        return shade(world_pos, world_normal, eye, lights, material)[0]

    return shader


def build_shading(mode: str, lights: list, eye, material: Optional[Material] = None):
    """Return (shader, hook) to pass to render_mesh(shader=..., tri_hook=...)."""
    material = material or Material()
    shader = make_phong_shader(eye, lights, material)
    if mode == "flat":
        return shader, make_flat_hook(eye, lights, material)
    if mode == "gouraud":
        return shader, make_gouraud_hook(eye, lights, material)
    if mode == "phong":
        return shader, None
    raise ValueError(f"unknown shading mode: {mode}")



def build_vector_shader(lights: list, eye, material: Optional[Material] = None):
    """Phong shading for K fragments at once: (K,3) positions + (K,3) normals -> (K,3) colors."""
    material = material or Material()

    def vector_shader(world_pos: np.ndarray, world_normal: np.ndarray) -> np.ndarray:
        return shade(world_pos, world_normal, eye, lights, material)

    return vector_shader