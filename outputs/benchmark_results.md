# Benchmark results

## Hardware and settings

- **CPU:** Intel64 Family 6 Model 142 Stepping 10, GenuineIntel
- **Logical cores:** 8
- **OS:** Windows-10-10.0.26300-SP0
- **Python:** 3.11.9
- **NumPy:** 2.4.6
- **Resolution:** 640 x 480
- **Model:** models/suzanne.obj (507 vertices, 968 triangles)
- **Lights:** both
- **Runs per row:** 3 (best and mean reported)

## Timings

| Mode | Variant | Best (s) | Mean (s) |
|---|---|---|---|
| flat | - | 0.369 | 0.371 |
| gouraud | - | 0.328 | 0.331 |
| phong | before: per-pixel shader | 8.436 | 8.509 |
| phong | after: vectorized shader | 0.378 | 0.429 |

**Phong speed-up (before / after, best run): 22.3x**

Output check: largest per-channel difference between before and after images = 0 (0 pixels differ).

## Profile (Phong, before)

```
9140231 function calls in 14.927 seconds

   Ordered by: internal time
   List reduced from 106 to 8 due to restriction <8>

   ncalls  tottime  percall  cumtime  percall filename:lineno(function)
    46691    3.629    0.000   14.320    0.000 C:\Users\Joshua\Software-Rasterizer\shading.py:55(shade)
   280830    1.754    0.000    5.522    0.000 C:\Users\Joshua\Software-Rasterizer\transforms.py:21(normalize_vectors)
   327521    1.696    0.000    2.932    0.000 C:\Users\Joshua\rasterizer\.venv\Lib\site-packages\numpy\linalg\_linalg.py:2599(norm)
   516326    1.314    0.000    1.314    0.000 {method 'reduce' of 'numpy.ufunc' objects}
   280830    0.887    0.000    1.135    0.000 C:\Users\Joshua\rasterizer\.venv\Lib\site-packages\numpy\_core\numeric.py:97(zeros_like)
   234073    0.588    0.000    0.588    0.000 C:\Users\Joshua\rasterizer\.venv\Lib\site-packages\numpy\_core\_methods.py:96(_clip)
   186764    0.433    0.000    1.131    0.000 C:\Users\Joshua\rasterizer\.venv\Lib\site-packages\numpy\_core\fromnumeric.py:66(_wrapreduction)
    46691    0.422    0.000    0.628    0.000 C:\Users\Joshua\rasterizer\.venv\Lib\site-packages\numpy\lib\_stride_tricks_impl.py:373(_broadcast_to)
```
