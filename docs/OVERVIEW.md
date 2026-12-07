<!-- Path: Software-Rasterizer/docs/OVERVIEW.md -->

# Software Rasterizer with Z-Buffer: Master Overview and Session Handoff

**How to use this file:** paste it at the start of a new session and add one line:
*"We ended at: [item from the Progress Tracker]. Continue."*
Update the **Progress Tracker** (section 3) and the **Handoff Block** (section 10) at the end of every session.

---

## 1. Instructions for Claude (read first)

**The learner:** Jay, a CS student, working in a group of 8. He is learning computer graphics from zero. He has **not** met triangles-as-3D-building-blocks before. Never assume prior graphics knowledge. If a term has not been defined in an earlier manual file, define it first.

**Teaching rules**
1. Go one manual file at a time, in order. Do not jump ahead.
2. Each manual file follows the same pattern: (a) the question it answers, (b) explanation starting from things already known, (c) link to the exact function in the code, (d) 3 or 4 self-check questions answered in Jay's own words.
3. Do not move to the next file until Jay has answered the self-check.
4. Teach concept first, code second.

**Output rules (Jay's standing preferences)**
- **Documentation** (manuals, reports, handoffs) is delivered as **`.md` only**. No Claude Docs, no other format.
- **Creating docs in the repo:** downloads from file cards do not work and long pasted heredocs get truncated in Jay's terminal. Give the .md as raw markdown in a four-backtick code block (so inner code fences survive) and tell Jay to paste it into Notepad (`notepad docs/...`), then verify with `wc -l`, `head -1` and `grep -c '^|'`. Never tell him to select text from a rendered card. The target path is typically under `docs/`. Jay copies the same content into Idemora himself.
- **Code fixes:** give **before/after in separate copyable code blocks** with correct indentation, suitable for find-and-replace. Never rewrite a whole file for a minor edit.
- **When sharing a file:** state its full path in the project, and put that path as a comment on the first line of every code file.
- **Verification:** give **Git Bash commands** for Jay to run and paste back. Do not run verification in Claude's sandbox.

---

## 2. Project snapshot

**Goal:** a software 3D renderer in Python and NumPy with no OpenGL. It loads a model, transforms it, rasterizes its triangles, depth-tests, and shades. Target is 640 x 480. Time budget is 15 hours total (Phase 1 = 4 h, Phase 2 = 4 h, Phase 3 = 3 h, Phase 4 = 4 h).

**Repo:** `Software-Rasterizer`. Git remote is `personal` (github.com/Kimpemb/software-rasterizer-3d); `origin` only has `main`. Branches: `main`, `dev`, `phase-1` to `phase-4`. Workflow: work on the phase branch, then fast-forward `dev` once verified.

**Conventions (from README):** right-handed coordinates, camera looks down -Z, front faces are counter-clockwise (CCW). Framebuffer is color `(480,640,3) uint8` plus depth `(480,640) float` starting at infinity.

```
Software-Rasterizer/
├── obj_loader.py       load_obj() -> vertices (N,3), normals (N,3), faces (M,3)
├── transforms.py       model_matrix, look_at, perspective_matrix,
│                       _clip_triangle_near_plane, prepare_triangles
│                       -> TransformedTriangle (screen_x/y, depth_z, inv_w, world_pos, world_normal)
├── rasterizer.py       edge function, top-left rule, rasterize_triangle,
│                       create_framebuffer, render_mesh, save_outputs
├── main.py             Phase 1 entry point: python main.py [model] [--rot-x] [--rot-y] [--prefix]
├── shading.py          Phase 2: lights, material, flat/Gouraud/Phong, vectorized Phong shader
├── render_phase2.py    Phase 2 demo: 3 modes x 3 lights, culling and clipping evidence
├── checkerboard_demo.py Phase 3: affine vs perspective-correct checkerboard
├── benchmark.py        Phase 3: cProfile + before/after timings -> outputs/benchmark_results.md
├── render_final.py     Phase 4: final 640x480 render + turntable GIF
├── verify_all.sh       End-to-end check: bash verify_all.sh (6 PASS lines expected)
├── models/             suzanne.obj (Blender monkey, 507 vertices, 968 triangles)
├── outputs/            phase1_zbuffer_*.png (two-quad test), phase1_model_*.png, phase1_suzanne_side_*.png
├── docs/               this manual (see section 4 onward)
└── README.md
```

**State at the end of the code review (Phase 1):**
- Done: OBJ loader, model/view/projection/viewport, edge-function rasterizer with bounding box, barycentric weights and top-left rule, Z-buffer, depth image. The two-quad test shows correct depth ordering.
- **Phase 1 code is complete and verified:** `models/suzanne.obj` and `main.py` were added, and Suzanne renders at 640 x 480 with correct depth (`PHASE 1 OK`). Baseline render time is about 0.84 s (keep for the Phase 3 benchmarks).
- **Already present from later phases (still must be demonstrated and understood then):** back-face culling and near-plane clipping (in `prepare_triangles`), perspective-correct weights using 1/w (in `rasterize_triangle`).
- **Performance (resolved in Phase 3):** the per-pixel Python shader was the bottleneck (Phong 8.44 s). `rasterize_triangle` now accepts a `vector_shader` that lights all pixels of a triangle in one NumPy call (0.38 s, 22.3x, identical output). Flat and Gouraud were already about 0.35 s.
- **How the earlier design decisions were resolved:** flat and Gouraud colours are stored per vertex in `TransformedTriangle.vertex_color` (set by a hook from `shading.py`) and interpolated in the rasterizer; Phong uses a per-pixel shader or the vectorized `vector_shader`. The checkerboard uses the interpolated world-space (x, z) position instead of UVs, so `load_obj` did not need `vt`. `rasterize_triangle` also has a `perspective_correct` flag (False = affine, used only for the comparison).

---

## 3. Progress Tracker

Mark each item `[x]` when Jay has answered its self-check (manual file) or the code is verified (code item).

**Order change:** all code for Phases 1 to 4 was finished first (verified with `bash verify_all.sh`). The manuals and reports are studied afterward, starting at Phase 1, with the real renderer available to run while reading.

### Phase 1: Foundation and Core Renderer
**Code**
- [x] OBJ loader, transforms, rasterizer, Z-buffer, depth image (reviewed)
- [x] Add a real model to `models/` (`models/suzanne.obj`, 507 vertices, 968 triangles)
- [x] Add `main.py` (load model, render at 640 x 480, save color and depth images)
- [x] Git Bash verification passes (`PHASE 1 OK`, 41,535 covered pixels, 0.84 s render)

**Manual (`docs/phase1/`)** (written = file exists; [x] only after Jay answers the self-check)
- [ ] 00-big-picture (written, in repo)
- [ ] 01-space-and-triangles (written)
- [ ] 02-why-triangles
- [ ] 03-meshes
- [ ] 04-obj-loader
- [ ] 05-vectors-matrices
- [ ] 06-camera-projection
- [ ] 07-rasterization
- [ ] 08-z-buffer
- [ ] 09-full-trace
- [ ] 10-run-and-verify
- [ ] glossary updated
- [ ] phase1-report

### Phase 2: Visibility and Shading
- [x] Code complete and verified (`shading.py`, `render_phase2.py`; patches to `transforms.py`, `rasterizer.py`)
- [ ] Manual (00 to 08), Report. See section 5.

### Phase 3: Perspective Correction and Optimization
- [x] Code complete and verified (`checkerboard_demo.py`, `benchmark.py`; Phong 8.44 s -> 0.38 s, 22.3x, identical output)
- [ ] Manual (00 to 06), Report. See section 6.

### Phase 4: Final Rendering, Documentation, Presentation
- [x] Code complete and verified (`render_final.py`, `verify_all.sh`: final render + 72-frame turntable GIF)
- [ ] Manual (00 to 06), Final report and slides. See section 7.

---

## 4. Phase 1 Manual: `docs/phase1/`

**Goal:** a renderer that loads a mesh and shows it with correct depth ordering. Deliverables: working renderer, 3D mesh at 640 x 480, correct depth, saved depth image.

| File | Question it answers | Code link |
|---|---|---|
| `00-big-picture.md` | What are we building? The pipeline in 5 steps. | whole project |
| `01-space-and-triangles.md` | Is a triangle 2D? Does 2D exist? How can a flat triangle have (x, y, z) corners? | none |
| `02-why-triangles.md` | Why is every object cut into triangles? | none |
| `03-meshes.md` | Vertices, edges, faces, index lists. The cube: 8 vertices, 12 triangles, 18 edges after triangulation. | none |
| `04-obj-loader.md` | How does a model file become arrays? | `obj_loader.load_obj` |
| `05-vectors-matrices.md` | Vectors, dot and cross product, matrices, the 4th coordinate `w`. | `transforms.normalize_vectors` |
| `06-camera-projection.md` | Model -> view -> projection -> viewport. Perspective vs orthographic. | `model_matrix`, `look_at`, `perspective_matrix`, `prepare_triangles` |
| `07-rasterization.md` | Bounding box, edge function, barycentric coordinates, top-left rule. | `rasterizer.rasterize_triangle`, `_edge_function`, `_is_top_left_edge` |
| `08-z-buffer.md` | How depth testing picks the visible surface; the depth image. | `create_framebuffer`, `save_outputs` |
| `09-full-trace.md` | One triangle followed through every stage with real numbers. | all |
| `10-run-and-verify.md` | `main.py`, Git Bash commands, final 640 x 480 render. | `main.py` |
| `glossary.md` | Every term in one line. Grows each phase. | n/a |
| `phase1-report.md` | Written once 00 to 10 are understood. | n/a |

**Notes:** Jay's own-words notes go in `docs/phase1/notes/`, one file per manual file (e.g. `notes/01-space-and-triangles.md`). Same pattern for later phases.

**Checkpoint:** a 3D model renders at 640 x 480 with depth testing, and Jay can explain each stage in his own words.

---

## 5. Phase 2 Manual: `docs/phase2/` (Visibility and Shading)

**Goal:** back-face culling, near-plane clipping, flat / Gouraud / Phong shading, directional and point lights. **Code:** new `shading.py` (lights and shader functions); changes to `main.py`; possible patch to the shader interface for Gouraud.

| File | Question it answers | Code link |
|---|---|---|
| `00-phase2-overview.md` | What changes from Phase 1? What is already in the code? | n/a |
| `01-normals-and-orientation.md` | Surface normals, winding order, which side is the front. | `obj_loader._compute_smooth_normals` |
| `02-backface-culling.md` | Why skip faces pointing away; the sign test. | `prepare_triangles` (cull block) |
| `03-near-plane-clipping.md` | Why triangles crossing the camera plane break the maths; how one triangle becomes 0, 1 or 2. | `_clip_triangle_near_plane` |
| `04-light-and-diffuse.md` | Directional vs point light, attenuation, Lambert's law (dot product of normal and light direction), ambient. | new `shading.py` |
| `05-flat-shading.md` | One colour per triangle. | `shading.py` |
| `06-gouraud-shading.md` | Light at vertices, interpolate colour across the triangle. | `shading.py`, shader interface patch |
| `07-phong-shading.md` | Interpolate normals, light per pixel, specular highlight. | `shading.py`, `rasterize_triangle` |
| `08-compare-and-verify.md` | Same model, 3 shading modes x 2 light types; Git Bash verification and screenshots. | `main.py` |
| `phase2-report.md` | Report section with screenshots. | n/a |

**Checkpoint:** a model renders with all three shading modes and both light types.

---

## 6. Phase 3 Manual: `docs/phase3/` (Perspective Correction and Optimization)

**Goal:** demonstrate perspective-correct interpolation, produce the checkerboard comparison, and profile and optimize with measured timings.

| File | Question it answers | Code link |
|---|---|---|
| `00-phase3-overview.md` | What is left, given the code already has 1/w weights? | n/a |
| `01-why-affine-fails.md` | Why screen-space interpolation distorts textures on tilted surfaces. | n/a |
| `02-perspective-correct.md` | Interpolate 1/w and attribute/w, then divide. | `rasterize_triangle` (w0_persp block) |
| `03-checkerboard-comparison.md` | Side-by-side affine vs perspective-correct image. Needs UVs (decision pending). | new test script |
| `04-profiling.md` | Where does the time go? `cProfile`, timing at 640 x 480. | new `benchmark.py` |
| `05-optimization.md` | Remove the per-pixel Python shader loop, vectorize `prepare_triangles`, and similar. One change at a time, measured. | `rasterizer.py`, `transforms.py` |
| `06-benchmarks.md` | Before/after table with hardware and resolution recorded. | `benchmark.py` |
| `phase3-report.md` | Report section. | n/a |

**Rule:** timings are measured, never estimated. Record the CPU, RAM, Python and NumPy versions, and resolution with every benchmark.

---

## 7. Phase 4 Manual: `docs/phase4/` (Final Rendering, Documentation, Presentation)

| File | Question it answers | Output |
|---|---|---|
| `00-phase4-overview.md` | What is the final deliverable list? | n/a |
| `01-final-render.md` | Final 640 x 480 render of Suzanne / teapot / bunny. | `outputs/final_render.png` |
| `02-turntable.md` | 360-degree rotation by stepping the model matrix; GIF via Pillow, or MP4. | `outputs/turntable.gif` |
| `03-end-to-end-testing.md` | Test the full demo, not just components; bug log. | test checklist |
| `04-technical-report.md` | Report structure: pipeline architecture; explanations of rasterization, depth, clipping, shading; screenshots; benchmark table. | `docs/report.md` |
| `05-worked-example.md` | One triangle computed by hand through the pipeline, matching the code. Reuse Phase 1 `09-full-trace`. | `docs/worked-example.md` |
| `06-presentation-and-walkthrough.md` | Slide outline, live-demo script, likely questions and answers. | slide outline |

---

## 8. Final deliverables checklist (from the assignment)

**Implementation:** model, view, projection and viewport transforms | OBJ loading | triangle rasterization with edge functions and bounding boxes | barycentric coordinates | top-left fill rule | Z-buffer and depth image | flat, Gouraud and Phong shading | directional and point lights | perspective-correct interpolation | affine vs perspective checkerboard | back-face culling | near-plane clipping | 640 x 480 render | 360-degree turntable | before/after benchmarks

**Report and presentation:** technical report | pipeline explanation | rasterization, depth, clipping and shading explanations | screenshots and comparisons | benchmark table | worked numerical example | tested live demo | group walkthrough

**Work packages (group of 8):** Pipeline and Matrices (2), Rasterizer (2), Shading (2), Optimization (1), Report and Presentation (2). One person covers two areas. Everyone must understand the whole pipeline.

---

## 9. Rules

- Mandatory requirements before anything optional. No stretch goals until every mandatory item is done.
- Integrate early, test together, and do not trust a component until the whole demo runs.
- Avoid unnecessary rewrites. Once something works and is verified, move on.
- Save screenshots, notes and test output as we go; the report is built from them.
- Measure, don't estimate.

---

## 10. Handoff Block (update at the end of every session)

```
Last session ended at:   ALL CODE (Phases 1-4) complete and verified by `bash verify_all.sh` (6 PASS); Phase 1 manual files 00 and 01 written
Manual files finished:   none (00-big-picture and 01-space-and-triangles written; self-checks not yet answered)
Branch state:            all code merged into dev and main on remote "personal"; dev at e01ed2a, main at c8f7253; docs/OVERVIEW.md and docs/phase1/01-*.md still to be committed
Code verified:           verify_all.sh: ALL CHECKS PASSED. Benchmark: Phong 8.44 s -> 0.38 s (22.3x), 640 x 480, Intel64 Family 6 Model 142, 8 logical cores, Python 3.11.9, NumPy 2.4.6
Next action:             Jay answers the self-checks for 00-big-picture and 01-space-and-triangles, then Claude writes 02-why-triangles
Open questions / bugs:   none logged
```