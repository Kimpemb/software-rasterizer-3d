<!-- Path: Software-Rasterizer/docs/HANDOFF.md -->

# HANDOFF: Software Rasterizer (presentation phase)

Written at the end of a long session on Monday 7 December 2026. This file is self-contained. Read it fully before replying to the user.

---

## 0. How to resume

Jay pastes this file plus a zip into a new session and writes something like:
*"Continue the Software Rasterizer project from HANDOFF.md. Primary focus: the presentation."*

**First actions for Claude in the new session**
1. Read this file. Do not re-explain the whole project back to Jay.
2. Check the zip against section 1. If something needed for the task is missing (for example the .pptx when asked to edit slides), **ask Jay for that specific file**.
3. Ask for what is unknown in section 10 (deadline, presenter names, format requirements) only if it affects the task at hand.
4. Continue with section 11, in order, unless Jay says otherwise.

---

## 1. Files Jay should attach in the zip

| File | Why it matters |
|---|---|
| `docs/HANDOFF.md` | this file |
| `docs/OVERVIEW.md` | project snapshot and the paused docs plan (manual file list, tracker) |
| `Software-Rasterizer-Presentation.pptx` | the deck (15 slides). **Needed for any slide edit**: the generator script from this session is gone |
| `docs/presentation-study-guide.md` | slide-by-slide explanations (15 sections plus glossary) |
| `docs/presentation-cheatsheet.md` | slide order, presenters, "Remember" lines (Jay may have refactored it) |
| `demo.sh` | the video demo script |
| `outputs/` | all PNGs, `turntable.gif`, `benchmark_results.md` (used on slides) |
| `*.py`, `verify_all.sh` | only if a code question comes up: `main.py`, `shading.py`, `rasterizer.py`, `transforms.py`, `obj_loader.py`, `render_phase2.py`, `checkerboard_demo.py`, `benchmark.py`, `render_final.py`, `play.py` |

---

## 2. Standing instructions for Claude (Jay's preferences, learned this session)

- **Documentation is `.md` only.** No Claude Docs, no Word, no other format.
- **Deliver docs as raw markdown in a four-backtick code block** (inner code fences need the longer outer fence). Jay pastes it into Notepad (`notepad docs/...`). **Never tell him to copy from a rendered file card** (it breaks tables and drops the `<!-- Path -->` line) and **never rely on files landing in `~/Downloads`** (it didn't work). Long heredocs pasted into Git Bash got truncated, so avoid them for anything over about 20 lines.
- After each doc paste, give checks: `wc -l`, `head -1`, `grep -c '^|'`, and `tail -2`. `wc -l` is one lower than the true line count if the last line has no newline.
- **Code fixes:** before/after in separate copyable code blocks, proper indentation, find-and-replace style. Never rewrite a whole file for a minor edit.
- **State the full file path** when sharing a file, and put the path as a comment on the first line of every code file.
- **Verification:** give Git Bash commands for Jay to run and paste back. Don't run verification in Claude's sandbox.
- Jay's shell is **Git Bash on Windows** (Python 3.11.9, venv `.venv`). Project folder: `~/Software-Rasterizer` (once shown as `~/software-rasterizer`).
- **Concise answers when he asks for them** (he often says "max N lines"). Otherwise he likes complete, structured answers with commands.
- He decided: **code first, understanding after.** All code is done. Docs/manual work is paused in favour of the presentation.
- Be honest about what is unverified. Several claims in the deck and study guide are derived, not checked (section 4.6).
- Jay keeps his own notes in Idemora (a Notion-like app) and handles that himself.

---

## 3. Project state

**What it is:** a group project (8 members) building a software 3D renderer in Python and NumPy, no OpenGL, with a Z-buffer. Original plan: 4 phases, 15 hours.

**Code is complete and verified.** `bash verify_all.sh` printed six PASS lines and `ALL CHECKS PASSED`.

| Item | Value |
|---|---|
| Model | `models/suzanne.obj`: 507 vertices, 968 triangles |
| Resolution | 640 x 480 |
| Back-face culling | 968 in, 683 kept (culling on); 968 with culling off |
| Near-plane clipping demo | floor of 2 triangles became 3 after clipping; 192,640 pixels covered |
| Checkerboard | 146,526 floor pixels covered; 73,058 differ between affine and perspective-correct |
| Phase 1 render | 41,535 covered pixels; depth min/max 0.9254 / 0.9499 |
| Benchmark (best of 3) | Flat 0.369 s; Gouraud 0.328 s; **Phong before 8.436 s; Phong after 0.378 s; speed-up 22.3x**; max pixel difference 0 |
| Profile of Phong before | `shade` called 46,691 times; `normalize_vectors` about 280,000 calls |
| Hardware | Intel64 Family 6 Model 142, 8 logical cores, Windows-10-10.0.26300-SP0, Python 3.11.9, NumPy 2.4.6 (RAM not recorded) |
| Turntable | 72 frames (5 degrees each), about 2.1 MB GIF, `outputs/turntable.gif` |

**Files (project root `Software-Rasterizer/`):**
- `obj_loader.py`, `transforms.py`, `rasterizer.py`: Phase 1 (the original pipeline).
- `main.py`: Phase 1 entry point.
- `shading.py`: lights, material, flat/Gouraud/Phong, `build_vector_shader`.
- `render_phase2.py`: 3 modes x 3 light setups, culling and clipping evidence.
- `checkerboard_demo.py`: affine vs perspective-correct checkerboard.
- `benchmark.py`: cProfile and before/after timings; writes `outputs/benchmark_results.md`.
- `render_final.py`: final render and 72-frame turntable GIF.
- `play.py`: experiment tool with every knob (`--mode --light --rot-x/y/z --dist --fov --width --height --no-cull --affine --name --open`).
- `verify_all.sh`, `demo.sh`: end-to-end check and the video demo steps.

---

## 4. The presentation (PRIMARY FOCUS)

### 4.1 Deliverables

1. **`Software-Rasterizer-Presentation.pptx`**: 14 slides plus 1 backup slide, 16:9 wide (13.33 x 7.5 in).
2. **`presentation-study-guide.md`**: per slide: 20-second version, detail, numbers, "Try it" command, "If asked" Q&A, plus a glossary.
3. **`presentation-cheatsheet.md`**: table of slide number, title, presenter, "Remember" line. Jay plans to refactor it himself or with Claude.
4. **Video demo script** (section 5).

### 4.2 Deck structure

| # | Slide | Presenter | Picture | Key numbers |
|---|---|---|---|---|
| 1 | What is a software rasterizer? | 1 | final_render_color | 640 x 480 |
| 2 | Pipeline: model to picture in 7 steps | 2 | diagram (7 boxes) | n/a |
| 3 | Why triangles? | 3 | phase2_flat_directional_color | 507 vertices, 968 triangles |
| 4 | Camera and projection | 4 | phase1_suzanne_side_color | n/a |
| 5 | Rasterization: which pixels are covered? | 5 | phase1_zbuffer_color | n/a |
| 6 | Worked example: one pixel | 5 | drawn triangle with point P | see 4.5 |
| 7 | Z-buffer: who is in front? | 6 | final_render_depth | n/a |
| 8 | Culling and clipping | 7 | phase2_clipping_demo_color | 968 to 683; floor 2 to 3 |
| 9 | Shading: flat, Gouraud, Phong | 8 | phase2_comparison (3x3 grid) | n/a |
| 10 | Perspective-correct blending | 8 | phase3_checkerboard_comparison | 73,058 of 146,526 differ |
| 11 | Performance: before and after | 6 | table | 22.3x, hardware line |
| 12 | Final render and turntable | 2 | final_render_color plus turntable.gif | 72 frames = 360 degrees |
| 13 | Live demo | 3 | play_base_color | commands |
| 14 | Summary | 1 | phase2_phong_both_color | n/a |
| 15 | Backup: likely questions | all | none | 4 Q&As |

Every slide: title, up to 3 bullets (24 pt), a pale-blue "Remember" bar at the bottom (24 pt bold), a "Presenter N" tag at top right, and **speaker notes** (3 to 5 sentence script plus one likely question and answer).

### 4.3 Design facts (needed to edit consistently)

- Generated with pptxgenjs (script not saved). Font Calibri, text colour `1F2937`, accent blue `2563EB`, remember bar fill `DBEAFE` with text `1E3A8A`, footer "Software Rasterizer with Z-Buffer · Group project" and slide numbers on a layout named BASE.
- Title 32 pt bold at x 0.6, y 0.3. Standard slide: bullets left (x 0.6, y 1.4, w 6.3), image right (x 7.2, y 1.4, w 5.5, h 4.125). Remember bar y 5.95, h 0.95.
- Exceptions to "24 pt minimum" (to make things fit): pipeline box labels 18 pt, benchmark hardware lines 18 pt, table text 20 pt, backup Q&A 22 pt, footer 12 pt, presenter tag 14 pt.
- The GIF on slide 12 only animates in slideshow mode.
- Slide 6 is the only slide with 3 long bullets that may wrap heavily; check it first.

### 4.4 Stand-ins and gaps

- Slide 3 uses the flat-shaded render (facets visible) instead of a wireframe. Slide 4 uses a side view of Suzanne instead of a perspective-vs-orthographic diagram. Offer to generate better ones if Jay wants (a wireframe render would need a small script; the perspective diagram can be drawn as shapes).
- **The deck has not been opened in PowerPoint and not visually checked.** Highest risk: text overflowing boxes, long titles wrapping (slides 2, 5), bullet lengths on slides 5, 6, 10.
- The presenter assignments (Presenter 1 to 8) are placeholders: real names are not in the deck.

### 4.5 Worked example (slide 6) and its check

Triangle A(0,0), B(8,0), C(0,6) with depths 0.30, 0.90, 0.60. Pixel P = (2,2). Edge function `E(a,b,p) = (b.x-a.x)(p.y-a.y) - (b.y-a.y)(p.x-a.x)`.
- Total `E(A,B,C) = 48`.
- `E(B,C,P) = 20` (weight of A), `E(C,A,P) = 12` (weight of B), `E(A,B,P) = 16` (weight of C); sum 48; all positive, so inside.
- Weights 0.417, 0.25, 0.333; depth = 0.125 + 0.225 + 0.200 = **0.55**.
- Buffer holds 0.70; 0.55 is nearer; draw and store 0.55.
- Outside example: Q = (7,5) gives `E(B,C,Q) = -34`.

Jay's check command (plain arithmetic, not our code):
```
python -c "E=lambda a,b,p:(b[0]-a[0])*(p[1]-a[1])-(b[1]-a[1])*(p[0]-a[0]); A,B,C,P=(0,0),(8,0),(0,6),(2,2); ar=E(A,B,C); print(ar,[E(B,C,P),E(C,A,P),E(A,B,P)],(E(B,C,P)*.3+E(C,A,P)*.9+E(A,B,P)*.6)/ar)"
```
Expected: `48 [20, 12, 16] 0.55` (a tiny rounding tail is fine). **Not yet confirmed by Jay.**

### 4.6 Unverified claims (check or soften before the presentation)

1. **Culling rule (slide 8, study guide):** described as "triangles that appear clockwise on screen are skipped". Derived from the CCW front-face convention; the actual `prepare_triangles` cull block was not re-read.
2. **"2 became 3" explanation:** one floor triangle loses one corner (becomes 2), the other loses two (becomes 1). Derived from the floor coordinates; the 2 to 3 count itself is measured.
3. **Turntable time:** about 0.4 s per Phong frame comes from the benchmark. The actual total run time of `render_final.py` was never seen, so no total is claimed.
4. **Slide 7 depth rule:** "equal depth: the first drawn stays" assumes a strict `<` test (`closer = frag_z < cur_depth`, seen earlier in `rasterizer.py`).
5. **Slide 11:** "about 46,000 calls" comes from the cProfile run of the Phong "both" case.
6. Slide 4 says projection "divides by depth (w)". This is the standard definition; the exact matrix conventions in `transforms.py` were not re-checked.

### 4.7 Cheat sheet

Generated table with columns: `# | Slide | Presenter | Remember this`. Jay wants to refactor it (for example presenter names, timing per slide, order of speakers). When he does, keep the "Remember" lines identical to the deck's.

### 4.8 Study guide

15 sections, one per slide, with commands to run. It mirrors the deck, so **any change to a slide must be mirrored in the guide and the cheat sheet.**

---

## 5. Video demo (about 90 to 100 seconds, no need to reach 2:00)

**Approach:** record the screen with OBS (**Display Capture**, not Window Capture; Game Bar ignores the image pop-ups and Snipping Tool showed a green screen). Run `bash demo.sh`. After each Enter, an image pops up; hold 2 to 3 seconds while talking, switch back to Git Bash, press Enter. Cut the window switching in the editor. Voice-over can be live or added afterward (silent first is easier).

**`demo.sh`** (project root; Jay keeps it out of git with `.gitignore`):
```
#!/usr/bin/env bash
# Software-Rasterizer/demo.sh
step() { read -p "[Enter] $1 "; }
clear
step "1 pipeline";   python main.py; start outputs/phase1_model_color.png; start outputs/phase1_model_depth.png
step "2 flat";       clear; python play.py --mode flat --light point --name d1 --open
step "3 gouraud";    clear; python play.py --mode gouraud --light point --name d2 --open
step "4 phong";      clear; python play.py --mode phong --light point --name d3 --open
step "5 checker";    clear; python checkerboard_demo.py; start outputs/phase3_checkerboard_comparison.png
step "6 clipping";   clear; start outputs/phase2_clipping_demo_color.png
step "7 benchmark";  clear; head -25 outputs/benchmark_results.md
step "8 turntable";  clear; start outputs/turntable.gif
```

**Voice script (about 85 to 90 seconds of speech, about 1:40 with pauses):**
1. *Pipeline (15 s):* "This is our software rasterizer: a 3D renderer written from scratch in Python and NumPy, with no OpenGL. One command loads the model, transforms it, rasterizes its 968 triangles and depth-tests them. Here is the picture, and here is the depth buffer, where brighter means nearer."
2. *Flat (8 s):* "First, flat shading. Each triangle gets a single colour, so you can see the facets."
3. *Gouraud (8 s):* "Gouraud shading lights the corners of each triangle and blends the colours across it, so it looks smooth."
4. *Phong (10 s):* "Phong shading lights every pixel, which gives a smooth surface and a sharp highlight. This is a point light."
5. *Perspective (12 s):* "On a slanted floor, blending evenly across the screen bends the checkerboard, on the left. Perspective-correct blending keeps the lines straight, on the right."
6. *Culling and clipping (12 s):* "Back-face culling skips triangles facing away: 683 of the 968 remain. Near-plane clipping cuts triangles that pass behind the camera. This floor stretches behind us and still renders cleanly."
7. *Performance (12 s):* "We profiled the renderer and found the lighting ran once per pixel. Running it on whole arrays took Phong from 8.4 seconds to 0.38, about 22 times faster, with an identical image."
8. *Close (8 s):* "And here is the full 360-degree turntable: 72 frames, all rendered by our own code. Thank you."

If over 1:50, cut the Gouraud line. Fallbacks if a run fails: `outputs/phase2_comparison.png`, `outputs/phase3_checkerboard_comparison.png`, `outputs/turntable.gif`. Jay confirmed his OBS recording works and the workflow above is what he does.

---

## 6. Git state

- Remote **`personal`** (github.com/Kimpemb/software-rasterizer-3d). `origin` only has `main` (ignore it).
- Branches: `main`, `dev`, `phase-1` to `phase-4`. Last known: `dev` at `efa9115`, `main` at `2cab8d4` (merge commit on main; fast-forward is not possible, use `git merge --no-edit dev`).
- **Not yet committed** (as of this handoff): `play.py`; the deck, the study guide and the cheat sheet (suggested location `docs/`); `demo.sh` (Jay may prefer to keep it ignored). `outputs/play_*` is git-ignored.
- Commit pattern Jay uses:
```
git add play.py docs/presentation-study-guide.md docs/presentation-cheatsheet.md docs/Software-Rasterizer-Presentation.pptx
git commit -m "Docs: presentation deck, study guide, cheat sheet; add play.py"
git push personal dev
git checkout main && git merge --no-edit dev && git push personal main && git checkout dev
git status --short
```
- Git prints harmless `CRLF will be replaced by LF` warnings on Windows. `verify_all.sh` rewrites `outputs/benchmark_results.md` each run; use `git restore outputs/benchmark_results.md` to keep the committed numbers.

---

## 7. Docs state (paused)

- Phase 1 manual (`docs/phase1/`): `00-big-picture.md` and `01-space-and-triangles.md` are written and in the repo. **No self-checks answered.** Next file would be `02-why-triangles.md`.
- Plan after the presentation: resume the manual (`OVERVIEW.md` lists all 38 planned files across Phases 1 to 4 and the report). Suggestion given to Jay: batch 2 or 3 files per round trip, and write depth for files 06 to 09 (camera/projection, rasterization, Z-buffer, full trace).
- `OVERVIEW.md` in the repo is slightly stale: it does not mention `play.py`, `demo.sh`, the deck, the study guide or the video.

---

## 8. Lessons about Jay's environment

- Clipboard pastes of long text into Git Bash get truncated. Short files via `cat > file << 'EOF'` are fine.
- Selecting text from a rendered card changes it (hidden lines dropped, tables exploded, doubled blank lines). Use raw markdown blocks.
- Downloads from chat cards did not land in `~/Downloads`.
- Windows OBS needs Display Capture. If preview is black or green, set `obs64.exe` graphics preference to Power saving.
- The user is time-pressed: presentation and video are due soon (date not known).

---

## 9. Verified evidence (from Jay's own terminal output this session)

`verify_all.sh` six PASS lines; `render_phase2.py` printed PHASE 2 OK with culling and clipping lines and the 9-row timing table; `checkerboard_demo.py` PHASE 3 CHECKERBOARD OK; `benchmark.py` PHASE 3 BENCHMARK OK with 22.3x; `main.py` PHASE 1 OK. Timings per frame in `render_phase2.py` (seconds): flat 0.33 to 0.40, Gouraud 0.30 to 0.36, Phong (per-pixel loop) 5.1 to 8.6.

---

## 10. Unknowns to ask Jay (only when needed)

- Presentation deadline, time limit and slide limit set by the lecturer.
- Real names of the 8 presenters and who covers which slide.
- Whether the lecturer wants a written technical report in a particular format (the assignment lists a report with pipeline architecture, screenshots, benchmark table and worked example).
- Whether he wants better pictures for slides 3 and 4.
- Whether slide 6 and the study guide were checked against the code.

---

## 11. Next steps (in order)

1. Open the deck in PowerPoint, flip through all 15 slides, and send Claude a note (or screenshots) of any overflow. Fix with targeted edits to the .pptx (needs the file attached).
2. Run the slide 6 check command. Confirm or fix the unverified claims in section 4.6 (the cull block in `transforms.py` is the main one).
3. Refactor the cheat sheet (presenter names, timing per slide). Mirror any slide changes into the study guide.
4. Rehearse: each presenter explains their slide from the 20-second version in the study guide, then answers its "If asked" questions.
5. Record the video with `demo.sh`, add the voice-over, trim to about 90 to 100 seconds.
6. Commit the new files (section 6).
7. After the presentation: resume the Phase 1 manual (`02-why-triangles.md`), then the later manuals and the final report.