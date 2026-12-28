#!/bin/bash
# maps -> data (in /root/v7/out): OUT/Data = Data+Ground+Shapes, OUT/Models = after the car step
set -e
mkdir -p /root/v7/out; cd /root/mp; OUT=/root/v7/out/ python3 export.py > /root/v7/out/ex.log 2>&1 || (tail -20 /root/v7/out/ex.log; exit 1)
tail -12 /root/v7/out/ex.log
cd /root/v7/out; mkdir -p Data; rm -f Data/*; cp MapData/*.luau Data/; MD=/root/v7/out/MapModelData/ MO=/root/v7/out/Models/ python3 /root/lod/packreal.py
