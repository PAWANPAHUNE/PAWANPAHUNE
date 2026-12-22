#!/bin/zsh
# enc.sh <scene[:id]> <desktop|phone> <fps> <name> <quality> [width]   frames -> looping WebP and AVIF
set -e; o=${OUT:-out}; d=$o/f-$4; rm -rf "${d:?}"; node shoot.mjs $1 $2 $3 $d
if [[ -n $6 ]]; then r=$o/r-$4; rm -rf "${r:?}"; mkdir -p $r; ffmpeg -v error -y -i $d/%04d.png -vf "scale=$6:-2:flags=lanczos" $r/%04d.png; d=$r; fi
# regular key frames wipe the faint trails that lossy frame differences leave behind
img2webp -loop 0 -kmin 9 -kmax 24 -lossy -q $5 -m 4 -d $((1000/$3)) $d/*.png -o $o/$4.webp >/dev/null 2>&1; ls -l $o/$4.webp | awk '{print $5/1e6" MB",$9}'
# AVIF is what browsers load first (about five times smaller); WebP is the fallback
ffmpeg -v error -y -framerate $3 -i $d/%04d.png -vf format=yuv420p -c:v libsvtav1 -preset 6 -crf 32 -g 240 -loop 0 -f avif $o/$4.avif
