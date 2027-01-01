"""Corredor do HappyMart: previa de direcao de arte.  python3 cena.py saida.png largura altura spp qualidade densidade"""
from guaxinim import *
import guaxinim as G, escultura as E, sys, time, cv2
def letreiro(c, t, o, larg, cor, prof=.03):
    T = texto(t, 0); T = cv2.resize(T, (420, int(420*T.shape[0]/T.shape[1]))); T = np.pad(T, 4); T = cv2.GaussianBlur(T, (0, 0), 1)
    vol = np.stack([0*T]+[T]*3+[0*T], 0); V, F, _, _ = marching_cubes(vol, .5); s = larg/T.shape[1]
    c.add('Letreiro', np.stack([(V[:, 2]-T.shape[1]/2)*s, V[:, 0]*prof/4, (T.shape[0]/2-V[:, 1])*s], 1)+A(*o), F, cor, 'luz')
def prateleira(c, x, lado, rng, y0=-1.6, y1=6.4):
    cx = [srgb(h) for h in ('b3241c', 'd98c1c', '2b4a6b', '3f6b4a', 'c9b48a', '7a2430', 'e0c24a', '4a3a5a', 'a8a29a')]; caixas = []; cores = []; latas = []; clat = []; est = []
    prof = .42; f = x-lado*prof/2
    for z in (.08, .47, .86, 1.25, 1.64, 2.03): est.append(box_mesh((x, (y0+y1)/2, z), (prof/2, (y1-y0)/2, .014)))
    est += [box_mesh((x+lado*prof/2, (y0+y1)/2, 1.05), (.012, (y1-y0)/2, 1.05))]+[box_mesh((x+lado*(prof/2-.03), y, 1.05), (.02, .02, 1.05)) for y in np.arange(y0, y1, .95)]
    c.add('Estante', *join(est), srgb('3a4048'), 'plastico')
    trilho = [box_mesh((f, (y0+y1)/2, z), (.006, (y1-y0)/2, .02)) for z in (.08, .47, .86, 1.25, 1.64)]; c.add('Trilho', *join(trilho), srgb('7c1a1c'), 'plastico')
    et = [box_mesh((f-lado*.007, y, z), (.002, .03, .015)) for z in (.08, .47, .86, 1.25, 1.64) for y in np.arange(y0+.1, y1, .27)]; c.add('Etiqueta', *join(et), srgb('d8b45a'), 'papel')
    for z in (.094, .484, .874, 1.264, 1.654):
        y = y0+.05
        while y < y1-.1:
            k = cx[rng.integers(len(cx))]; k2 = cx[rng.integers(len(cx))]
            if rng.random() < .5:                                    # latas
                rr = rng.uniform(.034, .045); h = rng.uniform(.11, .15); n = rng.integers(2, 5)
                for i in range(n):
                    if rng.random() < .13: continue
                    for e in range(rng.integers(1, 3)):
                        t = np.linspace(0, 2*np.pi, 21)[:-1]; b = A(f+lado*(rr+.02+rng.uniform(0, .02)), y+rr+i*rr*2.12, z+e*h); zs = [0, .006, .012, h*.3, h*.301, h*.7, h*.701, h-.012, h-.006, h]; rs = [.93, 1, .97, .97, .97, .97, .97, .97, 1, .93]
                        V = np.concatenate([np.stack([rr*q*np.cos(t), rr*q*np.sin(t), 0*t+zz], 1) for zz, q in zip(zs, rs)]+[A(0, 0, h-.004)[None]])+b; F = []
                        for a in range(9): j = np.arange(20); q = (j+1) % 20; F += [np.stack([a*20+j, a*20+q, a*20+20+q], 1), np.stack([a*20+j, a*20+20+q, a*20+20+j], 1)]
                        j = np.arange(20); F.append(np.stack([180+j, 180+(j+1) % 20, 0*j+200], 1)); latas.append((V, np.concatenate(F))); al = srgb('9aa0a6'); clat.append(np.concatenate([np.repeat([al, al, al, k, k2, k2, k, k, al, al], 20, 0), al[None]]))
                y += n*rr*2.12+.02
            else:                                                     # caixas e pacotes
                w = rng.uniform(.05, .09); h = rng.uniform(.18, .31); n = rng.integers(2, 6)
                for i in range(n):
                    if rng.random() < .1: continue
                    b = (f+lado*(.09+rng.uniform(0, .03)), y+w+i*w*2.03, z+h/2)
                    for cc, hh, kk in [(b, (.07, w*.985, h/2), k), ((b[0]-lado*.0008, b[1], b[2]+h*.12), (.07, w*.87, h*.17), k2), ((b[0]-lado*.0012, b[1], b[2]-h*.25), (.07, w*.6, h*.07), srgb('ddd2bd'))]: v, g = box_mesh(cc, hh); caixas.append((v, g)); cores.append(np.broadcast_to(kk, v.shape))
                y += n*w*2.03+.02
    c.add('Caixas', *join(caixas), np.concatenate(cores)*.8, 'papel'); c.add('Latas', *join(latas), np.concatenate(clat), 'lata')
def fiscal_vulto(c, o, e=2.):                                       # so a silhueta ao fundo; o modelo do Fiscal e outra tarefa
    def f(p):
        q = mir(p); d = path(p, [(0, .02, .52), (0, .03, .66), (0, -.03, .82), (0, -.1, .9)], [.075, .07, .115, .07], .05); d = smin(d, cone(q, (0, -.02, .85), (.17, -.04, .85), .07, .055), .05); d = smin(d, ell(p, (0, -.19, .91), (.05, .07, .075)), .03)
        d = smin(d, path(q, [(.17, -.04, .85), (.255, .0, .6), (.23, -.12, .34)], [.05, .034, .026], .02), .03)
        for k in range(4): d = smin(d, path(q, [(.23, -.12, .34), (.2+.022*k, -.145, .25), (.19+.026*k, -.15, .16+.012*abs(k-1))], [.022, .012, .004], .01), .012)
        d = smin(d, path(q, [(.05, .02, .53), (.09, -.05, .28), (.085, .03, .04), (.09, -.07, .015)], [.062, .04, .024, .02], .02), .04); return d-.004*noise(p, 18)
    V, F = sculpt(f, (-.36, -.32, -.02), (.36, .2, 1.03), .007); c.add('Vulto', V*e+A(*o), F, srgb('2a1a18'), 'pele')
    for s in (-1, 1): V, F = sculpt(lambda p: sph(p, (0, 0, 0), .011), (-.02,)*3, (.02,)*3, .003); c.add('OlhosVulto', V*e+(A(s*.021, -.252, .925))*e+A(*o), F, A(40, 17, 4), 'luz')
def corredor(rng):
    c = guaxinim(rng, DENS); prateleira(c, -1.12, -1, rng); prateleira(c, 1.12, 1, rng)
    c.add('Piso', np.array([(-6, -5, 0), (6, -5, 0), (6, 14, 0), (-6, 14, 0)], np.float32), np.array([(0, 1, 2), (0, 2, 3)]), srgb('3d4046'), 'piso')
    ju = [box_mesh((x, 3, .0002), (.0022, 6, .0004)) for x in np.arange(-1.5, 1.6, .5)]+[box_mesh((0, y, .0002), (1.6, .0022, .0004)) for y in np.arange(-3, 8, .5)]; c.add('Rejunte', *join(ju), srgb('15161a'), 'papel')
    c.add('Fundo', *box_mesh((0, 8.2, 1.6), (5, .05, 1.7)), srgb('2a2c33'), 'papel'); c.add('Teto', *box_mesh((0, 3, 3.1), (5, 8, .03)), srgb('16181d'), 'papel')
    tb = [box_mesh((0, y, 3.0), (.5, .03, .02)) for y in (.8, 4.6, 7)]; c.add('Tubos', *join(tb), A(1.6, 2.4, 3.6), 'luz')
    letreiro(c, 'HappyMart', (0, 5.6, 2.42), 1.45, A(9, .55, .35)); c.add('Placa', *box_mesh((0, 5.68, 2.45), (1.0, .03, .2)), srgb('2a0a0c'), 'plastico')
    fiscal_vulto(c, (.02, 4.7, 0)); return c
if __name__ == '__main__':
    G.POSE[:] = [(rot('z', -24)@rot('x', -92)).astype(np.float32), (rot('z', 4)@rot('x', -82)).astype(np.float32)]
    out, w, h, spp = sys.argv[1], *map(int, sys.argv[2:5]); E.Q, DENS = float(sys.argv[5]), float(sys.argv[6]); seed = int(sys.argv[7]); t = time.time(); c = corredor(np.random.default_rng(1)); print('cena %.0fs' % (time.time()-t), flush=True)
    # x y z raio r g b
    L = [(-1.0, -2.1, 1.55, .22, 3.6, 2.5, 1.7), (.95, .95, 1.6, .14, 17, 1.1, .75), (-.88, .95, 1.75, .14, 1.9, 4.8, 11), (.5, 6.6, 2.2, .3, 26, 3.2, 1.6), (0, 4.4, 2.5, .2, 5, .5, .3), (0, .8, 2.85, .3, 1.0, 1.6, 2.4), (.22, -.5, .4, .04, .38, .28, .16)]
    cam = [(.52, -2.35, .56), (.06, 0, .575)]
    if 'retrato' in sys.argv: cam = [(.42, -1.75, .86), (.015, -.02, .76)]
    fov = 32 if 'retrato' not in sys.argv else 24; foco = float(ln(A(*cam[0])-A(.03, -.16, .82)))
    img = render(c, w, h, spp, *cam, fov, L, sky=(.003, .004, .006, .05, .012, .012), ap=.012, foco=foco, fog=.075, depth=5, seed=seed); np.save(out+'.npy', img.astype(np.float16)); cv2.imwrite(out, tone(img, 1.25)[..., ::-1]); print('ok %.0fs' % (time.time()-t))
