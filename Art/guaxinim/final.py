"""Media das passadas .npy, limpa ruido e grava PNG:  python3 final.py saida.png passada1.npy [passada2.npy ...]"""
import sys, cv2, numpy as np
from escultura import tone
a = np.mean([np.minimum(np.load(f).astype(np.float32), 8) for f in sys.argv[2:]], 0)
m = cv2.medianBlur(a, 3); l = a.max(-1); k = l > 1.6*m.max(-1)+.03; a[k] = m[k]                 # pontos soltos
t = cv2.fastNlMeansDenoisingColored(tone(a, 1.3)[..., ::-1].copy(), None, 3, 8, 5, 15); cv2.imwrite(sys.argv[1], t)
