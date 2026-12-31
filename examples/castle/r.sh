#!/bin/bash
# SPDX-FileCopyrightText: 2026 Raymond8196
# SPDX-License-Identifier: GPL-3.0-or-later

# r.sh name cam w spp [extra castle args] -- [post args]
set -e
if (( $# < 4 )); then
  echo "Usage: ./r.sh name cam width samples [castle options] -- [post options]" >&2
  exit 2
fi
name=$1
camera=$2
width=$3
samples=$4
shift 4
options=()
while (( $# )) && [[ $1 != -- ]]; do
  options+=("$1")
  shift
done
if (( $# )); then
  shift
fi

# Stop before post-processing if rendering fails, even if an old EXR exists.
python3 castle.py "$name.png" "cam=$camera" "w=$width" "spp=$samples" "${options[@]}"
exec python3 post.py "tmp_${name}.exr" "$name.png" "$@"
