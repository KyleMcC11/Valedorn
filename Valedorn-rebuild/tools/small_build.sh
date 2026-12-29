#!/bin/bash
# Builds the Windows game small enough for GitHub (100 MB a file). bash tools/small_build.sh <godot> <work folder>
# Works on a copy: the lighting maps there are rounded by at most three steps in 256, which halves their size. The art here is not touched.
set -e
G=$1; W=$2; HERE="$(cd "$(dirname "$0")/.." && pwd)"; rm -rf "$W/small"; mkdir -p "$W/small/Valedorn"; cp -r "$HERE" "$W/small/project"
cd "$W/small/project"; python3 - <<'P'
import glob,numpy as np
from PIL import Image
from concurrent.futures import ProcessPoolExecutor as Pool
def f(p):
    a=np.array(Image.open(p).convert('RGBA'));c=a[...,:3].astype(int);a[...,:3]=np.clip(np.round((c-128)/6)*6+128,0,255);a[a[...,3]==0]=[128,128,255,0];Image.fromarray(a).save(p,compress_level=1)
if __name__=='__main__':
    with Pool(4) as e: list(e.map(f,glob.glob('art/*_n.png')))
P
"$G" --headless --import > ../import.log 2>&1
"$G" --headless --export-release Windows ../Valedorn/Valedorn.exe > ../export.log 2>&1
cp "$HERE/../media/HOW_TO_PLAY.txt" ../Valedorn/; cd ..; zip -9qr Valedorn_Windows.zip Valedorn; ls -l Valedorn_Windows.zip
