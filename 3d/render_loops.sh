#!/bin/zsh
# Render every scene loop, encode it to MP4 and make its poster. Resumable: re-run after an
# interruption and finished frames / finished videos are skipped. GPU first (6 tries), then CPU.
cd "$(dirname $0)/.."
B=/Applications/Blender.app/Contents/MacOS/Blender
FR=3d/frames; mkdir -p $FR
SAMPLES=${SAMPLES:-24}
if [ ! -s assets/loops/track2-pov.json ]; then
  $B -b --factory-startup -P 3d/mh_scenes.py -- pov assets/loops/track2-pov.json 1120 4 track > $FR/track.log 2>&1
  echo "TRACK_DONE $(date +%H:%M)"
fi
for spec in "worker 1120 288" "pov 1120 288" "studio 720 288" "captain 1120 288" "bench 1600 336" "counter 960 288"; do
  set -- ${=spec}; sc=$1; w=$2; want=$3
  [ -s assets/loops/loop2-$sc.mp4 ] && continue
  mkdir -p $FR/$sc
  find $FR/$sc -name "*.png" -size -2k -delete
  for attempt in 1 2 3 4 5 6 7; do
    have=$(ls $FR/$sc | grep -c "\.png$")
    [ "$have" -ge "$want" ] && break
    echo "RENDER $sc attempt $attempt ($have/$want) $(date +%H:%M)"
    if [ $attempt -lt 7 ]; then
      $B -b --factory-startup -P 3d/mh_scenes.py -- $sc $FR/$sc $w $SAMPLES anim >> $FR/$sc.log 2>&1
    else
      OWOW_CPU=1 $B -b --factory-startup -P 3d/mh_scenes.py -- $sc $FR/$sc $w $SAMPLES anim >> $FR/$sc.log 2>&1
    fi
  done
  have=$(ls $FR/$sc | grep -c "\.png$")
  if [ "$have" -lt "$want" ]; then echo "FAILED $sc ($have/$want)"; continue; fi
  $B -b --factory-startup -P 3d/encode.py -- $FR/$sc assets/loops/loop2-$sc.mp4 24 MEDIUM > $FR/$sc.enc.log 2>&1
  first=$(ls $FR/$sc/*.png | sort | head -1)
  sz=($($B -b --factory-startup --python-expr "import bpy,sys; i=bpy.data.images.load(sys.argv[-1]); print('SZ', *i.size)" -- "$first" 2>/dev/null | grep "^SZ" | cut -d' ' -f2-))
  $B -b --factory-startup -P 3d/crop_box.py -- "$first" assets/poster2-$sc.webp 0 0 ${sz[1]} ${sz[2]} > /dev/null 2>&1
  echo "SCENE_DONE $sc $(date +%H:%M) $(ls -la assets/loops/loop2-$sc.mp4 | awk '{print $5}') bytes"
done
echo "ALL_DONE $(date +%H:%M)"
