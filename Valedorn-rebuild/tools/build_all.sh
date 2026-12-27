#!/bin/sh
# Rebuilds every picture. sh tools/build_all.sh <v0.9.1 folder>
cd "$(dirname "$0")"
python3 convert_art.py "$1" ../art && python3 rig_pilgrim.py "$1" ../art && python3 rig_doctor.py "$1" ../art && python3 rig_sister.py "$1" ../art && python3 make_foul.py "$1" ../art && python3 make_props.py ../art && python3 make_hud.py ../art && python3 make_ground.py ../art && python3 make_far.py "$1" ../art && python3 make_layers.py ../art && python3 make_citadel.py ../art && python3 clean_sprites.py ../art && python3 rig_citadel.py "$1" ../art && python3 armour_guard.py ../art && python3 make_vistas.py ../art && python3 make_wheat.py "$1" ../art && python3 make_mother.py "$1" ../art && python3 smith.py ../art && python3 paint_old_steps.py ../art && python3 paint_parish.py
