"""O segredo do cracha: cinco fotos, da cara do Fiscal ate quem ele era.  python3 cracha.py pasta"""
import cv2, numpy as np, sys, glob
from pathlib import Path
from PIL import Image, ImageDraw, ImageFont
from scipy.spatial import Delaunay
AQ = Path(__file__).parent/'previa'; F, G = (cv2.imread(str(AQ/('retrato_%s.png' % n))).astype(np.float32)/255 for n in ('fiscal', 'guaxinim')); H, W = F.shape[:2]
BORDA = [(0, 0), (W-1, 0), (0, H-1), (W-1, H-1), (W//2, 0), (W//2, H-1), (0, H//2), (W-1, H//2)]
PF = np.float32([(256, 255), (347, 278), (290, 300), (195, 335), (365, 385), (280, 378), (272, 465), (325, 98), (218, 180), (412, 190), (162, 372), (392, 402)]+BORDA)
PG = np.float32([(186, 323), (350, 330), (257, 360), (210, 440), (320, 440), (262, 440), (262, 495), (287, 118), (110, 190), (455, 190), (28, 400), (532, 400)]+BORDA)
def deforma(im, a, b, tri):                        # leva os pontos a para b, triangulo a triangulo
    o = np.zeros_like(im)
    for t in tri: m = np.zeros((H, W), np.uint8); cv2.fillConvexPoly(m, np.int32(np.round(b[t])), 1); q = cv2.warpAffine(im, cv2.getAffineTransform(a[t], b[t]), (W, H), borderMode=cv2.BORDER_REFLECT); o[m > 0] = q[m > 0]
    return o
def foto(k): p = PF*(1-k)+PG*k; tri = Delaunay(p).simplices; return deforma(F, PF, p, tri)*(1-k)+deforma(G, PG, p, tri)*k
fonte = lambda n, s: ImageFont.truetype(next(f for f in sorted(glob.glob('/usr/share/fonts/truetype/**/*.ttf', recursive=True)) if n in f), s)
def cracha(i, k, nome, bilhete, rng):
    im = foto(k); im = im.mean(-1, keepdims=True)*np.float32([.80, .93, 1.0])*.55+im*.45; y, x = np.mgrid[:H, :W]; im = im*(1-.45*np.clip(np.hypot((x-W/2)/W, (y-H/2)/H)*1.5-.25, 0, 1))[..., None]+rng.normal(size=(H, W, 1))*.035
    im = Image.fromarray((np.clip(im, 0, 1)[..., ::-1]*255).astype(np.uint8)).resize((430, 522), Image.LANCZOS)
    c = Image.new('RGB', (640, 1000), '#e9dfc6'); d = ImageDraw.Draw(c); d.rectangle((0, 0, 640, 150), '#a3141a'); d.rounded_rectangle((260, 22, 380, 42), 10, '#2a2420'); d.text((320, 98), 'HAPPYMART', '#f6e9c8', fonte('LiberationSans-Bold.ttf', 66), 'mm'); d.rectangle((99, 176, 541, 710), '#2a2420'); c.paste(im, (105, 182))
    t = fonte('LiberationSans-Bold.ttf', 30); p = fonte('LiberationSans-Regular.ttf', 22); d.text((105, 730), 'FISCAL DE LOJA', '#a3141a', t); d.text((105, 772), 'NOME', '#7a6a55', p); d.text((180, 767), nome, '#201a16', t); d.text((105, 808), 'ADMISSÃO  ??/??/1996     TURNO  23H–06H', '#7a6a55', p)
    papel = Image.new('RGBA', (500, 118), '#f7e27a'); e = ImageDraw.Draw(papel); e.multiline_text((250, 59), bilhete, '#1b2a55', fonte('Kalam-Regular' if glob.glob('/usr/share/fonts/truetype/**/Kalam-Regular*', recursive=True) else 'LiberationSans-Italic.ttf', 31), 'mm', align='center', spacing=2); papel = papel.rotate((-2.4, 1.6, -1.2, 2.2, -2.8)[i], expand=True, resample=Image.BICUBIC); c.paste(papel, (66, 850), papel)
    a = np.asarray(c).astype(np.float32); n = cv2.GaussianBlur(rng.normal(size=(1000, 640)).astype(np.float32), (0, 0), 38); n /= np.abs(n).max(); suja = np.clip(n*2-.45, 0, 1)*.4; a = a*(1-suja[..., None]*np.float32([.35, .6, .75])); r = np.zeros((1000, 640), np.float32)
    for _ in range(26): q = rng.integers(0, (640, 1000)); an = rng.uniform(-.5, .5)+1.2; l = rng.uniform(30, 260); cv2.line(r, tuple(int(v) for v in q), (int(q[0]+np.cos(an)*l), int(q[1]+np.sin(an)*l)), float(rng.uniform(.1, .5)), 1, cv2.LINE_AA)
    a = a+(255-a)*r[..., None]*.6; m = Image.new('L', (640, 1000), 0); ImageDraw.Draw(m).rounded_rectangle((0, 0, 639, 999), 34, 255); o = Image.fromarray(np.clip(a, 0, 255).astype(np.uint8)); o.putalpha(m); return o
if __name__ == '__main__':
    rng = np.random.default_rng(23); L = [(0, '████ ██████', 'funcionário do mês.\ntodo mês.'), (.3, 'B███ ██████', 'por que a foto\nmudou?'), (.52, 'BE██ ██████', 'ele nunca sai\nàs 6h.'), (.76, 'BETO ██████', 'ele também\ntinha fome.'), (1, 'BETO, DA TOCA', 'não deixa ele te pegar\nde novo.')]
    for i, (k, n, b) in enumerate(L): cracha(i, k, n, b, rng).save('%s/Cracha%d.png' % (sys.argv[1], i+1))
