#!/usr/bin/env bash
# final_video.sh pasta_npy som.wav saida.mp4
set -euo pipefail
cd "$(dirname "$0")"; d=$(mktemp -d); trap 'rm -rf "$d"' EXIT
python3 - "$1" "$d" <<'PY'
import sys, glob, cv2, numpy as np
from escultura import tone
for i, f in enumerate(sorted(glob.glob(sys.argv[1]+'/*.npy'))):
    a = np.minimum(np.load(f).astype(np.float32), 6); m = cv2.medianBlur(a, 3); k = a.max(-1) > 1.5*m.max(-1)+.012; a[k] = m[k]
    t = cv2.fastNlMeansDenoisingColored(tone(a, 1.7)[..., ::-1].copy(), None, 5, 9, 5, 13); t = cv2.resize(t, None, fx=1.5, fy=1.5, interpolation=cv2.INTER_LANCZOS4); h, w = t.shape[:2]
    y, x = np.mgrid[-1:1:h*1j, -1:1:w*1j]; g = np.random.default_rng(i).normal(size=(h, w, 1))*3.2; t = np.clip(t*(1-.33*np.clip(x*x+y*y-.45, 0, 1))[..., None]+g, 0, 255).astype(np.uint8); cv2.imwrite('%s/%03d.png' % (sys.argv[2], i), t[:h//2*2, :w//2*2])
PY
ffmpeg -y -loglevel error -framerate 12 -i "$d/%03d.png" -i "$2" -vf "fps=24,tpad=stop_mode=add:stop_duration=0.6:color=black" -c:v libx264 -preset veryfast -crf 19 -pix_fmt yuv420p -c:a aac -b:a 192k -shortest -movflags +faststart "$3"
