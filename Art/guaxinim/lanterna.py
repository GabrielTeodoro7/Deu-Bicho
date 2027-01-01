"""A pata que segura a lanterna em primeira pessoa.  python3 lanterna.py saida.glb previa.png   (metros; aponta para -Y)"""
import loja as L
from loja import *
from escultura import *
def dedo(p, a): return path(p, [A(*k) for k in a], [.0115, .0105, .009, .0075], .006)
DEDOS = [[(-.021, y, .004), (-.036, y-.003, -.022), (-.018, y-.004, -.044), (.010, y-.003, -.040)] for y in (-.034, -.011, .012, .034)]
def pata(p):                                       # palma por cima, quatro dedos em volta do cabo, polegar do outro lado
    d = ell(p, (.004, .012, .024), (.031, .05, .02))
    for a in DEDOS: d = smin(d, dedo(p, a), .012)
    d = smin(d, dedo(p, [(.022, .008, .014), (.037, -.014, 0), (.034, -.034, -.018), (.016, -.042, -.031)]), .014)
    return smin(d, cone(p, A(.004, .045, .02), A(.016, .15, -.018), .026, .031), .03)-.0009*noise(p, 60)
def manga(p):
    q = p-A(.018, .165, -.026); y = q[..., 1]; r = np.sqrt(q[..., 0]**2+(q[..., 2]+y*.25)**2); return np.maximum(np.abs(r-.041-.0016*np.sin(y*260)*(y < .035)-.004*sm(.03, .06, y)*(1+noise(p, 14)))-.004, np.maximum(-y-.03, y-.22))
def garra(a, b): return tube([A(*a), (A(*a)+A(*b))/2+A(0, 0, -.002), A(*b)], [.0052, .0038, .0006], 8)
def peca():
    p = Peca(); V, F = sculpt(pata, (-.07, -.08, -.08), (.09, .2, .07), .0022); n = noise(V, 90); f = sm(.06, .13, V[:, 1]); p.add(V, F, mix(srgb('1b1614')*(1+.35*n[:, None]), srgb('6f6459')*(1+.4*n[:, None]), f), N=normals(V, F))
    V, F = sculpt(manga, (-.06, .12, -.14), (.1, .4, .06), .003); p.add(V, F, srgb('8c1b1d')*(1-.2*np.clip(noise(V, 40), -1, 1)[:, None]), N=normals(V, F))
    for a in DEDOS: p.add(*garra(a[-1], A(*a[-1])+A(.019, -.004, .002)), srgb('2a2320'))
    p.rolo((0, .075, -.018), (0, -.07, -.018), .0165, 'preto', n=28).rolo((0, -.07, -.018), (0, -.1, -.018), .0165, 'escuro', n=28, r2=.028).rolo((0, -.1, -.018), (0, -.132, -.018), .028, 'escuro', n=28).rolo((0, -.1325, -.018), (0, -.134, -.018), .0235, (1, .93, .74), 'luz', n=28).rolo((0, .075, -.018), (0, .084, -.018), .014, 'verm', n=20)
    for k in range(9): p.rolo((0, -.062+k*.014, -.018), (0, -.057+k*.014, -.018), .0178, 'escuro', n=28)
    p.rolo((0, -.112, -.018), (0, -.117, -.018), .0292, 'inox', n=28)
    p.b = {m: [(V*np.float32([-1, 1, 1]), F[:, ::-1], N*np.float32([-1, 1, 1]), C, u) for V, F, N, C, u in l] for m, l in p.b.items()}; return p   # mao direita
if __name__ == '__main__':
    p = peca(); glb({'Lanterna': p}, sys.argv[1]); d = Cena()
    for m, l in p.b.items():
        for V, F, N, C, _ in l: d.add(m, V, F, C, 'plastico', N)
    d.h = []; cv2.imwrite(sys.argv[2], tone(render(d, 900, 520, 24, (-.17, .40, .15), (0, -.35, .02), 60, [(-.5, .4, .7, .1, 2, 1.9, 1.7), (.6, -.4, .3, .1, .6, .8, 1.2)], sky=(.03, .03, .04, .05, .05, .07)), 1.6)[..., ::-1])
