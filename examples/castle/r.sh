#!/bin/bash
# SPDX-FileCopyrightText: 2026 Raymond8196
# SPDX-License-Identifier: GPL-3.0-or-later

# r.sh name cam w spp [extra castle args] -- [post args]
n=$1;c=$2;w=$3;s=$4;shift 4;A=();while [ $# -gt 0 ]&&[ "$1" != "--" ];do A+=("$1");shift;done;shift
python3 castle.py $n.png cam=$c w=$w spp=$s "${A[@]}" 2>&1|grep -E "rror|done|Trace|line |ivy"|grep -v CUEW;python3 post.py tmp_$n.exr $n.png "$@" 2>&1|tail -1
