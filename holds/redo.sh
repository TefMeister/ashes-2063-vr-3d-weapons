#!/bin/sh
# redo.sh <gun> ... : fit those guns' reload holds again, then the data file (from this folder; the pictures are reload_look.py's)
export OPENBLAS_NUM_THREADS=2
for g in "$@"; do python fit_holds.py data "$g" --extra & done; wait
python build_holds.py ../body/build/hand_holds.pk3 | tail -1
