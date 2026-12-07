<!-- Path: Software-Rasterizer/docs/phase1/00-big-picture.md -->

# 00. The Big Picture

## The question this file answers
What are we actually building, and what happens between "a model file" and "a picture on the screen"?

## The one-sentence answer
A **rasterizer** takes a list of **triangles floating in 3D space** and turns them into a **grid of coloured dots (pixels)**, which is a flat 2D image.

"**Software**" means our own Python code does this work, instead of the graphics card (GPU) doing it for us.

## An everyday picture
Take a photo of a chair.

- The chair is 3D. It has width, height and depth.
- The photo is flat. It is a grid of coloured dots.

Your phone camera did three jobs to turn one into the other:
1. It sat somewhere and pointed at the chair.
2. It squashed the 3D scene onto a flat sheet.
3. It recorded one colour for every dot on that sheet.

We are building a tiny camera in code. Each job becomes a piece of our program.

## What is a pixel?
One dot of the image. Our image is 640 dots wide and 480 dots tall, so 640 x 480 = 307,200 pixels.

For every pixel we keep two things:
- a **colour** (3 numbers: red, green, blue)
- a **depth** (1 number: how far away the thing drawn there is)

The colour grid is the picture. The depth grid is the **Z-buffer**, and it is what lets near things hide far things.

## The pipeline in 5 steps
A "pipeline" is a fixed sequence of steps. Data goes in one end and a picture comes out the other.

| Step | Plain question | Where in our code |
|---|---|---|
| 1. Load | What is the object, written as numbers? | `obj_loader.py` |
| 2. Place and look | Where is the object, and where is the camera? | `transforms.py`: `model_matrix`, `look_at` |
| 3. Flatten | Where does each corner of each triangle land on the screen? | `transforms.py`: `perspective_matrix`, `prepare_triangles` |
| 4. Fill in | Which pixels does each triangle cover? | `rasterizer.py`: `rasterize_triangle` |
| 5. Decide | If two triangles cover the same pixel, which one is in front? | the depth array (Z-buffer) in `rasterizer.py` |

Colouring and lighting (making the object look solid and shiny) is Phase 2. It is already built: `shading.py`.

## See it run
All of the code is finished, so you can watch the pipeline work before you study it:

```bash
python main.py                 # the pipeline end to end: prints PHASE 1 OK
python main.py --rot-y 70      # same model from the side: depth ordering still correct
```

Then open `outputs/phase1_model_color.png` (the picture) and `outputs/phase1_model_depth.png` (the Z-buffer: bright = near, dark = far).

## Where this appears in `main.py`
`main.py` runs the whole pipeline in a few lines:

1. `load_obj(...)` is step 1: read the model.
2. `model_matrix`, `look_at`, `perspective_matrix` are steps 2 and 3: build the camera and projection.
3. `render_mesh(...)` is steps 3, 4 and 5: flatten the triangles, fill the pixels, depth-test them.
4. `save_outputs(...)` writes the colour picture and the depth picture to `outputs/`.

You do not need to understand any of these yet. Each later file takes one step and explains it from scratch.

## What you are not expected to know yet
Words like vertex, matrix, normal and barycentric will appear in later files. Each is explained in the file where it first matters, and added to `glossary.md`.

## Self-check (answer in your own words, in `notes/00-big-picture.md`)
1. In one sentence, what goes into a rasterizer and what comes out?
2. What does "software" mean in "software rasterizer"?
3. List the 5 pipeline steps in order, in your own words.
4. How many pixels are in a 640 x 480 image, and what two things do we store for each pixel?

When you have answered all four, tell me and we move to `01-space-and-triangles.md`.