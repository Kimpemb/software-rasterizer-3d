<!-- Path: Software-Rasterizer/docs/phase1/01-space-and-triangles.md -->

# 01. Space and Triangles

## The questions this file answers
1. "A triangle is a 2D shape. So how can a 3D model be made of triangles?"
2. "Does 2D simply not exist in the real world?"
3. "So a triangle is 2D, and each of its corners still has three coordinates (x, y, z)?"

## Start here: two different things can be "2D" or "3D"
Most of the confusion comes from using one word for two ideas.

| Idea | The question it answers | Example |
|---|---|---|
| **The dimension of the shape itself** | How many independent directions can you move *inside* this shape? | A triangle: 2. You can slide left/right and up/down on its surface, but you cannot move "into" it. |
| **The dimension of the space it sits in** | How many numbers do you need to say *where a point is*? | Our room: 3 (how far right, how far up, how far forward). |

A triangle is a **2D shape**. It can sit in a **3D space**. Both statements are true at the same time.

Think of a sheet of paper:
- The paper itself is flat (2D).
- You can hold it flat on a desk, tilt it, or pin it to a wall. It is always flat, but you can put it anywhere and at any angle in the room (3D).

A triangle in a 3D model is a flat sheet of paper placed somewhere in 3D space.

## Does 2D exist in the real world?
Not perfectly. A real sheet of paper has a tiny thickness, so it is technically 3D.

But 2D is still a useful idea, the same way a "perfectly straight line" is. We use the ideal version because the maths is simpler, and the real thing is close enough.

There is also a better reason for graphics. **We only ever see the surface of an object.** When you look at a cube, you see its outside skin, never its inside. A skin is a surface, and a surface is 2D. So a 3D object, for our purposes, is a 2D skin wrapped into a 3D shape. That is exactly what a pile of triangles builds.

## Coordinates: giving a point an address
To say where a point is in 3D space, we use three numbers `(x, y, z)`:
- `x`: how far right (or left, if negative)
- `y`: how far up (or down)
- `z`: how far forward or back (depth)

(Which way "forward" points is a choice. Our project's convention is explained in file 06.)

A **vertex** is just a point with an address. Nothing more.

## Your third question: a triangle with three corners, each with three coordinates
Yes, that is exactly right. A triangle has 3 corners, and each corner is a vertex with 3 numbers, so a triangle is described by **9 numbers**.

Take this triangle:

| Vertex | x | y | z |
|---|---|---|---|
| A | 0 | 0 | 5 |
| B | 4 | 0 | 5 |
| C | 2 | 3 | 5 |

All three corners have `z = 5`, so the triangle lies flat on a "wall" 5 units away, facing you.

Now change only C:

| Vertex | x | y | z |
|---|---|---|---|
| A | 0 | 0 | 5 |
| B | 4 | 0 | 5 |
| C | 2 | 3 | **8** |

It is still one flat triangle, because any three points define a flat surface. But it is now **tilted**: the top corner leans away from you. We did not change the shape's dimension. We only changed where its corners sit in space.

That is the whole idea of a 3D model: many flat triangles, each with corners at chosen (x, y, z) positions, joined together into a skin.

## See it run
Your Suzanne model is 968 triangles. Print the three corners of the very first one:

```bash
python -c "from pathlib import Path; from obj_loader import load_obj; v,n,f = load_obj(Path('models/suzanne.obj')); print('corner numbers:', f[0]); print(v[f[0]])"
```

You will see one line of three whole numbers (which corners of the model make up triangle 0), then a 3 x 3 grid of decimals. Each row of the grid is one corner as `(x, y, z)`. Those 9 numbers are one flat triangle from Suzanne's face.

## Where this appears in the code
Nowhere yet. This file is only about the idea. File 03 shows how a whole model is stored, and file 04 shows `load_obj` reading it.

## Self-check (answer in your own words, in `notes/01-space-and-triangles.md`)
1. Is a triangle in a 3D model a 2D or a 3D object? Explain what "2D" is describing in your answer.
2. Why can a flat triangle still have corners with three coordinates each?
3. In the second table above, is the triangle still flat? What changed compared with the first table?
4. Why do we only need to build the *surface* of an object, and not its inside?

When you have answered all four, tell me and we move to `02-why-triangles.md`.