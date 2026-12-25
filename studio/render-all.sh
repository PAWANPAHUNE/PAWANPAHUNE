#!/bin/zsh
# Records every scene, both themes -> looping AVIF plus a still WebP
export PW=${PW:?playwright-core path}; O=${OUT:-out}; mkdir -p $O
enc(){ ffmpeg -v error -y -i $O/$1.mkv -vf "scale=$2:-2:flags=lanczos:out_color_matrix=bt709:out_range=pc,format=yuv420p10le" -c:v libsvtav1 -preset 5 -crf $3 -g 600 -svtav1-params tune=0 -color_primaries bt709 -color_trc iec61966-2-1 -colorspace bt709 -color_range pc -loop 0 -f avif $O/$1.avif >/dev/null 2>&1
  ffmpeg -v error -y -ss $4 -i $O/$1.mkv -frames:v 1 -vf "scale=$2:-2:flags=lanczos" $O/$1.png &&
  python3 -c "import sys; from PIL import Image; Image.open(sys.argv[1]).convert('RGB').save(sys.argv[2], quality=84)" $O/$1.png $O/$1-still.webp && rm -f $O/$1.mkv $O/$1.png; echo "$1 $(stat -f %z $O/$1.avif)"; }
one(){ for try in 1 2 3; do FPS=$3 SUB=$4 MAXS=150 node render.cjs $1 $2 $5 $O/$1-$2 | grep -E "frames|FAIL|WATCH|ERR"; [[ ${pipestatus[1]} == 0 ]] && break; done; }
LIST=${JOBS:-"hero:20:12:1440:1280:47:0 plane:20:12:1440:1280:46:6.5 planephone:20:10:900:760:46:6.5 reel:20:10:1440:1280:47:0.8 foliox:15:6:900:760:44:1 ciat:15:6:900:760:44:1 courser:15:6:900:760:46:1 deakin:15:6:900:760:44:1"}
for m in ${=THEMES:-dark light}; do for j in ${=LIST}; do
 a=(${(s.:.)j}); [[ -s $O/$a[1]-$m.mkv ]] || one $a[1] $m $a[2] $a[3] $a[4]; wait; enc $a[1]-$m $a[5] $a[6] $a[7] & done; done; wait; echo ALLDONE
