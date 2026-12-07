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
