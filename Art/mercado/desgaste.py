"""O gasto da loja: uma textura que repete, usada pelo mundo inteiro (Content/Python/mercado.py).  python3 desgaste.py saida.png
R sujeira e umidade em mancha; G riscos e lascas; B grao, fibra de papelao e respingo (altura)"""
import sys
import numpy as np, cv2
N = 1024; g = np.random.default_rng(7)
def ruido(beta, ax=1., ay=1.):                      # espectro 1/f^beta: por ser periodico, emenda sozinho
    fx = np.fft.fftfreq(N)[None]*N*ax; fy = np.fft.fftfreq(N)[:, None]*N*ay; r = np.hypot(fx, fy); r[0, 0] = 1; e = np.fft.ifft2(np.fft.fft2(g.normal(size=(N, N)))*r**(-beta/2)).real; return e
def faixa(x, a=.5, b=99.5): lo, hi = np.percentile(x, (a, b)); return np.clip((x-lo)/(hi-lo), 0, 1)
def emenda(des):                                    # desenha nove vezes, para o que sai de um lado entrar pelo outro
    I = np.zeros((N, N), np.float32); [des(I, dx*N, dy*N) for dx in (-1, 0, 1) for dy in (-1, 0, 1)]; return I
def riscos(n, comp, larg):
    q = [(g.uniform(0, N, 2), g.normal(0, .5)+(np.pi/2 if g.random() < .25 else 0), g.exponential(comp)+12, g.uniform(.35, 1), g.normal(0, .15)) for _ in range(n)]
    def des(I, dx, dy):
        for p, a, c, f, k in q: t = np.linspace(0, 1, 12); P = np.stack([p[0]+dx+c*t*np.cos(a+k*t), p[1]+dy+c*t*np.sin(a+k*t)], 1); cv2.polylines(I, [np.int32(P*16)], False, float(f), larg, cv2.LINE_AA, 4)
    return emenda(des)
def lascas(n):
    q = [(g.uniform(0, N, 2), g.uniform(1.5, 7), g.uniform(0, 180), g.uniform(.4, 1)) for _ in range(n)]
    return emenda(lambda I, dx, dy: [cv2.ellipse(I, (int(p[0]+dx), int(p[1]+dy)), (int(r)+1, int(r*.6)+1), a, 0, 360, float(f), -1, cv2.LINE_AA) for p, r, a, f in q])
mancha = faixa(ruido(3.2)); escorre = faixa(ruido(2.6, .18, 1.)); R = faixa(mancha*.65+escorre*.35+.10*faixa(ruido(1.4)))
G = np.clip(np.maximum(riscos(420, 70, 1), .8*riscos(60, 160, 2))*(.35+.65*faixa(ruido(2.4)))+lascas(260)*.9*(faixa(ruido(2.8)) > .55), 0, 1)
B = faixa(.55*faixa(ruido(.9))+.35*faixa(ruido(1.6, .12, 1.))+.25*faixa(ruido(2.2)))
cv2.imwrite(sys.argv[1], (np.dstack([B, G, R])*255).round().astype(np.uint8)); print(sys.argv[1], [round(float(x.mean()), 2) for x in (R, G, B)])
