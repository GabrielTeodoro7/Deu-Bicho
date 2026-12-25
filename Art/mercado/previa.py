"""Traca um canto da loja grande como mercado.py a monta.  python3 previa.py saida.jpg larg alt amostras x,y,z,giro,mira,alcance ...   (metros do mercado; giro 0 = leste, 90 = sul)"""
import sys
from pathlib import Path
a = sys.argv; sys.argv = a[:1]; sys.path[:0] = [str(Path(__file__).parent), str(Path(__file__).resolve().parents[2]/'Content/Python')]
import pecas as PC, mercado as K
from pecas import *
pl = K.Plano(str(Path(__file__).resolve().parents[2])); print(pl.confere()); cru = L.placas; P0 = L.pecas(); P1 = pecas(); at = np.ascontiguousarray(np.concatenate([cv2.resize(atlas(), (2048, 4096)), cv2.resize(placas(), (2048, 4096))], 1)); im = []
CORES = dict(Teto=(.014, .016, .018), Parede0=(.060, .066, .062), Parede1=(.050, .060, .064), Parede2=(.045, .060, .058), Rodape=(.10, .012, .012), Viga=(.035, .038, .042), Muro=(.05, .05, .052), Agua=(.006, .01, .01), **K.FORA)
for v in a[5:]:
    x, y, z, g, mira, r = map(float, v.split(',')); d = np.radians(g); e = A(x, -y, z); f = A(np.cos(d)*np.cos(np.radians(mira)), -np.sin(d)*np.cos(np.radians(mira)), np.sin(np.radians(mira))); c = Cena(); Cena.tex = at
    ve = lambda X, Y, Z, s=0: ln(A(X, -Y, Z)-e) < r+s and (A(X, -Y, Z)-e)@f > -3-s
    for n, X, Y, Z, G, sx, sy, sz in [*pl.pecas, ('Planeta', 60, 40, 4.62, 0, 1, 1, 1), ('PlanetaAnel', 60, 40, 4.62, 0, 1, 1, 1)]:
        if n in ('ChuvaBloco', 'PatioCeu') or n not in P1 and n not in P0 or not ve(X, Y, Z, 30 if n == 'Testeira' else 4): continue
        p = P1.get(n) or P0.get(n); R = rot('z', -G)@np.diag([sx, sy, sz]); loja_ = n not in P1
        for m, l in p.b.items():
            for V, F, N, C, u in l: c.add('p', V@R.T+A(X, -Y, Z), F, np.asarray(C)*(5 if m == 'luz' else 1), 'luz' if m == 'luz' else 'papel' if u is not None and not (loja_ and m == 'placa') else 'plastico', N@rot('z', -G).T, u*np.float32([.5, 1])+np.float32([.5*(m == 'placa'), 0]) if u is not None and not (loja_ and m == 'placa') else None)
    for n, X, Y, Z, h, i, j in pl.cubos:
        if n == 'Vidro': continue
        if max(abs(X-x)-h, 0) > r or max(abs(Y-y)-i, 0) > r or max(abs(Z-z)-j, 0) > 14: continue
        cor_ = CORES.get(n) or tuple(.030+.055*((pl.d['S'][int(n[4:])][6] >> k & 255)/255)**2.2 for k in (16, 8, 0)); V, F = box_mesh((X, -Y, Z), (h, i, j)); c.add(n, V, F, np.float32(cor_), 'piso' if n[:4] == 'Piso' or n in ('Agua', 'Asfalto') else 'plastico')
    lz = [(X, -Y, Z, .2, *(np.float32(cor_)*F_*(.012 if N_ not in pl.cones else .004))) for N_, X, Y, Z, cor_, F_, R_, *_ in pl.luzes if ln(A(X, -Y, Z)-e) < R_/100+r]; c.h = []
    im.append(tone(render(c, int(a[2]), int(a[3]), int(a[4]), e, e+f, 58, lz, sky=(.002, .004, .010, .010, .016, .022), fog=.012, depth=3), 1.5))
im += [im[0]*0]*(len(im) % 2); cv2.imwrite(a[1], np.vstack([np.hstack(im[k:k+2]) for k in range(0, len(im), 2)])[..., ::-1])
