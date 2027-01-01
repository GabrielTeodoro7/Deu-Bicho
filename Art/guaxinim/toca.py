"""Cenarios da historia: a TOCA DA FAMILIA e o ESCRITORIO DO DOM.  python3 toca.py Toca.glb      python3 toca.py montagem     (metros, frente em -Y; mesmos materiais de loja.py)
montagem() e a unica fonte das posicoes: previa() traca exatamente o JSON que vai para a Unreal."""
import json, sys
import loja as L
from loja import *
from escultura import *
import escultura as E
C_.update({k: srgb(v) for k, v in dict(tij1='8a4630', tij2='71372a', tij3='9c5b3c', tij4='5d3a30', argam='3a2f2a', pedra='5b5249', pedra2='6a5d4e', raiz='5a4029', lata='8d8f8c', ferro='33302e', ferrug='6e3d22', louca='ded3bd', louca2='b7c4c0', couro='1c3b2e', latao='b8893a', mogno='4a2415', mogno2='341810', papel='e8dcc0', vinho='571722', feltro='1d3a2c', limao='c9b53a', caqui='7d6a45', jeans='34506b', mostarda='b98327', rosa='a8606a', verdinho='58714c', noite='101a2c').items()})
PRATOS = 7                                          # sete pratos para seis bocas: o de Beto fica sempre limpo
brasa, vela, azulado = np.float32([1, .26, .05]), np.float32([1, .62, .22]), np.float32([.32, .5, .9])
rgb = lambda c: C_[c] if isinstance(c, str) else np.float32(c)
# ---------------------------------------------------------------- formas
_s = np.array([(i, j, k) for i in (-1, 1) for j in (-1, 1) for k in (-1, 1)], np.float32); _i = lambda c, a: 3*c+a
def _topo():
    F = []; ix = {tuple(s.astype(int)): n for n, s in enumerate(_s)}; c = lambda *s: ix[tuple(int(x) for x in s)]
    def quad(q, n): V = _bl(np.float32([1, 1, 1]), .2); a, b, d, e = q; nn = np.cross(V[b]-V[a], V[d]-V[a]); F.extend([(a, b, d), (a, d, e)] if nn@n > 0 else [(a, d, b), (a, e, d)])
    for a in range(3):
        o = [x for x in range(3) if x != a]
        for s in (-1, 1):
            def p(u, v): q = [0]*3; q[a] = s; q[o[0]] = u; q[o[1]] = v; return c(*q)
            n = np.zeros(3); n[a] = s; quad([_i(p(-1, -1), a), _i(p(1, -1), a), _i(p(1, 1), a), _i(p(-1, 1), a)], n)
        for u in (-1, 1):
            for v in (-1, 1):
                def p(t): q = [0]*3; q[a] = t; q[o[0]] = u; q[o[1]] = v; return c(*q)
                n = np.zeros(3); n[o[0]] = u; n[o[1]] = v; quad([_i(p(-1), o[0]), _i(p(1), o[0]), _i(p(1), o[1]), _i(p(-1), o[1])], n)
    for k, s in enumerate(_s): F.append((3*k, 3*k+1, 3*k+2) if s.prod() > 0 else (3*k, 3*k+2, 3*k+1))
    return np.array(F)
def _bl(h, b): V = np.repeat(_s, 3, 0)*(h-b); V[np.arange(24), np.arange(24) % 3] += np.repeat(_s, 3, 0)[np.arange(24), np.arange(24) % 3]*b; return V
_F = _topo(); _N = np.zeros((24, 3), np.float32); _N[np.arange(24), np.arange(24) % 3] = np.repeat(_s, 3, 0)[np.arange(24), np.arange(24) % 3]
def bl(p, c, dim, cor, R=None, b=.006, m='cor'):   # caixa de quina arredondada (44 triangulos), centro c, escurece embaixo
    h = np.float32(dim)/2; V = _bl(h, min(b, h.min()*.6)); k = (.82+.18*(V[:, 2:]/h[2]*.5+.5)) if m == 'cor' else 1; V, N = (V, _N) if R is None else (V@R.T, _N@R.T); return p.add(V+np.float32(c), _F, rgb(cor)*k, m, N=N)
def tr_(p, perfil, c, cores, n=28, m='cor', R=None):   # torno: perfil [(r, z)], cor por anel
    V, F, _ = torno(perfil, n); K = np.repeat(np.float32([rgb(k) for k in (cores if isinstance(cores, list) else [cores]*len(perfil))]), n+1, 0); V = V if R is None else V@R.T; return p.add(V+np.float32(c), F, K, m)
def esc_(p, f, lo, hi, vox, cor, m='cor', cav=9.):  # escultura com sujeira nas dobras
    V, F = sculpt(f, lo, hi, vox); N = grad(f, V, 2e-3); k = np.clip(1-cavidade(V, F, N, 4)/vox*cav*.1, .45, 1.25)[:, None]*(1+.10*noise(V, 14)[:, None]); return p.add(V, F, (cor(V) if callable(cor) else rgb(cor))*k, m, N=N)
def fio(p, pts, r, cor, n=7, m='cor'): V, F = tube(pts, r, n); return p.add(V, F, rgb(cor), m)
def leva(p, d, c=(0, 0, 0), R=None):               # junta a peca d dentro de p
    R = np.eye(3, dtype=np.float32) if R is None else R
    for m, l in d.b.items():
        for V, F, N, C, u in l: p.add(V@R.T+np.float32(c), F, C, m, u, N@R.T)
    return p
def vira(V, F, N): F = np.asarray(F); a, b, c = V[F[0]]; return F if np.cross(b-a, c-a)@N > 0 else F[:, ::-1]   # a Unreal so desenha a face da frente
class Papel:                                       # desenho em cima de um plano (x, z) virado para -Y
    def __init__(s, p, x, z, w, h, cor, g=0., y=0.): s.p, s.o, s.R, s.y, s.w, s.h = p, A(x, 0, z), rot('y', -g), y, w, h; s.pol([(-w/2, -h/2), (w/2, -h/2), (w/2, h/2), (-w/2, h/2)], cor, 0)
    def pto(s, x, z, k): return np.stack([np.asarray(x, np.float32), 0*np.asarray(x, np.float32)+s.y-.0016-.0007*k, np.asarray(z, np.float32)], -1)@s.R.T+s.o
    def pol(s, q, cor, k=1): q = np.float32(q); V = s.pto(q[:, 0], q[:, 1], k); n = len(V); a = np.arange(1, n-1); s.p.add(V, vira(V, np.stack([0*a, a, a+1], 1), A(0, -1, 0)@s.R.T), rgb(cor), N=np.tile(np.float32([0, -1, 0]), (n, 1))); return s
    def disco(s, x, z, rx, rz, cor, k=1, g=0): t = np.linspace(0, 2*np.pi, 21)[:-1]; a, b = rx*np.cos(t), rz*np.sin(t); c, d = np.cos(np.radians(g)), np.sin(np.radians(g)); return s.pol(np.stack([x+a*c-b*d, z+a*d+b*c], 1), cor, k)
    def risco(s, q, w, cor, k=2):                   # traco de giz de cera
        q = np.float32(q); t = np.linspace(0, len(q)-1, max(4, 5*len(q))); q = np.stack([np.interp(t, range(len(q)), q[:, i]) for i in (0, 1)], 1); q += .0011*noise(np.c_[q*60, 0*t+k], 1.)[:, None]; T = un(np.gradient(q, axis=0)); n = np.stack([-T[:, 1], T[:, 0]], 1)*w/2*(1+.3*noise(np.c_[q*90, 0*t], 1.))[:, None]; m = len(q); V = s.pto(np.r_[q-n, q+n][:, 0], np.r_[q-n, q+n][:, 1], k); i = np.arange(m-1)
        s.p.add(V, np.r_[np.stack([i, i+1, i+m+1], 1), np.stack([i, i+m+1, i+m], 1)], rgb(cor), N=np.tile(np.float32([0, -1, 0]), (2*m, 1))); return s
    def letras(s, t, x, z, h, w, cor, k=3):
        LT = dict(D=[[(0, 0), (0, 1), (.4, .95), (.65, .5), (.4, .05), (0, 0)]], M=[[(0, 0), (.05, 1), (.35, .4), (.65, 1), (.7, 0)]], P=[[(0, 0), (0, 1), (.6, .95), (.6, .55), (0, .5)]], A=[[(0, 0), (.35, 1), (.7, 0)], [(.15, .4), (.55, .4)]], I=[[(.2, 0), (.2, 1)]], B=[[(0, 0), (0, 1), (.5, .9), (.45, .55), (0, .5)], [(.45, .55), (.62, .25), (.45, 0), (0, 0)]], E=[[(.6, 1), (0, 1), (0, 0), (.6, 0)], [(0, .5), (.45, .5)]], T=[[(0, 1), (.7, 1)], [(.35, 1), (.35, 0)]], O=[[(.35, 1), (0, .6), (.1, .1), (.4, 0), (.7, .4), (.6, .9), (.35, 1)]], V=[[(0, 1), (.35, 0), (.7, 1)]], S=[[(.6, .9), (.2, 1), (.05, .7), (.55, .4), (.5, .05), (0, .1)]], X=[[(0, 0), (.6, 1)], [(0, 1), (.6, 0)]])
        for c in t:
            for q in LT.get(c, []): s.risco([(x+a*h, z+b*h) for a, b in q], w, cor, k)
            x += h*(.45 if c == 'I' else .86)
        return s
    def bicho(s, x, z, r, pelo, mask, claro, bone=None, k=2):
        for g in (-1, 1): s.disco(x+g*.72*r, z+.68*r, .26*r, .34*r, pelo, k, -g*25)
        s.disco(x, z, r, .82*r, pelo, k+1).disco(x, z+.28*r, .8*r, .25*r, claro, k+2)
        for g in (-1, 1): s.disco(x+g*.42*r, z+.02*r, .38*r, .27*r, mask, k+3, g*22).disco(x+g*.38*r, z+.06*r, .13*r, .15*r, (.8, .78, .7), k+4).disco(x+g*.36*r, z+.05*r, .06*r, .08*r, (.01, .01, .01), k+5)
        s.disco(x, z-.36*r, .36*r, .28*r, claro, k+4).disco(x, z-.2*r, .12*r, .09*r, (.01, .01, .01), k+5).risco([(x-.2*r, z-.45*r), (x, z-.53*r), (x+.2*r, z-.45*r)], .05*r, (.02, .01, .01), k+5)
        if bone is not None: s.pol([(x-.75*r, z+.5*r), (x+.75*r, z+.5*r), (x+.55*r, z+1.05*r), (x, z+1.2*r), (x-.55*r, z+1.05*r)], bone, k+5).pol([(x-.85*r, z+.42*r), (x+1.15*r, z+.42*r), (x+1.05*r, z+.56*r), (x-.8*r, z+.56*r)], bone*.7, k+6)
        return s
def lat(p, x, y, z, r, h, c1, c2, n=18, tampa='lata'):  # lata de estimacao: corpo, faixa e frisos
    t = rgb(tampa); return tr_(p, [(0, 0), (r, 0), (r*1.03, .002), (r*.985, .005), (r*.985, h*.30), (r*.99, h*.30), (r*.99, h*.70), (r*.985, h*.70), (r*.985, h-.005), (r*1.03, h-.002), (r, h), (r*.93, h-.001), (r*.91, h-.004), (0, h-.004)], (x, y, z), [t*.5, t, t, c1, c1, c2, c2, c1, c1, t, t, t, t*.5, t*.8], n)
# ---------------------------------------------------------------- A TOCA
LX, RETO, SOBE, Y0, Y1 = 1.65, .55, 1.12, -1.45, 1.25   # galeria: meia largura, parede reta, flecha do arco, boca e fundo
NICHO = (.56, 1.12, .40, .98)                       # buraco da despensa na parede do fundo (x0, x1, z0, z1)
def arco(n=600):
    a = np.linspace(0, np.pi, n); Q = np.r_[np.stack([0*np.linspace(0, RETO, 80)[:-1]+LX, np.linspace(0, RETO, 80)[:-1]], 1), np.stack([LX*np.cos(a), RETO+SOBE*np.sin(a)], 1), np.stack([0*np.linspace(RETO, 0, 80)[1:]-LX, np.linspace(RETO, 0, 80)[1:]], 1)]; s = np.r_[0, np.cumsum(ln(np.diff(Q, axis=0)))]; return Q, s
def dentro_arco(x, z, f=0.): return np.abs(x) < LX-f if z < RETO else (x/(LX-f))**2+((z-RETO)/(SOBE-f))**2 < 1
def tijolo(p, g, c, u, v, n, lu, lv, prof=.05, sujo=0.):   # tijolo gasto: tampo com quina, quatro lados
    k = ('tij1', 'tij2', 'tij3', 'tij4')[int(g.choice(4, p=[.42, .27, .19, .12]))]; cor_ = C_[k]*g.uniform(.72, 1.12)*(1-.5*sujo)+C_['verdinho']*.10*sujo; j = g.normal(size=(4, 2))*.0016; Q = np.float32([(-1, -1), (1, -1), (1, 1), (-1, 1)]); q = lambda e, d: np.float32(c)+((Q[:, :1]*lu/2*(1-e/lu*2)+j[:, :1])*u+(Q[:, 1:]*lv/2*(1-e/lv*2)+j[:, 1:])*v)+n*d
    t = q(.007, prof+g.uniform(-.006, .007)); b = q(0, prof-.010); r = q(0, -.004); nl = np.float32(un(Q[:, :1]*u+Q[:, 1:]*v)); V = np.r_[t, b, r]; N = np.r_[np.tile(n, (4, 1)), un(nl*.8+n*.5), nl]; F = [(0, 1, 2), (0, 2, 3)]
    for i in range(4): m = (i+1) % 4; F += [(4+i, 4+m, m), (4+i, m, i), (8+i, 8+m, 4+m), (8+i, 4+m, 4+i)]
    F = np.array(F); F = F if np.cross(u, v)@n > 0 else F[:, ::-1]; return p.add(V, F, np.r_[np.tile(cor_, (4, 1)), np.tile(cor_*.8, (4, 1)), np.tile(cor_*.35, (4, 1))], N=N)
def toca_parede():
    p, g = Peca(), np.random.default_rng(11); Q, s = arco(); nf = int(s[-1]/.073); y = np.arange(Y0, Y1, .212)
    for i in range(nf):
        a = (i+.5)*s[-1]/nf; c = np.array([np.interp(a, s, Q[:, k]) for k in (0, 1)]); d = np.array([np.interp(a+.01, s, Q[:, k])-np.interp(a-.01, s, Q[:, k]) for k in (0, 1)]); d /= np.linalg.norm(d); u, v, n = np.float32([0, 1, 0]), np.float32([d[0], 0, d[1]]), np.float32([-d[1], 0, d[0]])
        for yy in y+(.106 if i % 2 else 0):
            yy = yy+.1; e = min(.2, 2*(Y1+.03-yy))
            if g.random() < .012 or e < .06: continue
            tijolo(p, g, (c[0], yy, c[1]), u, v, n, e, .063, .05*(1 if g.random() > .04 else .4), sujo=float(np.clip(1-c[1]/.4, 0, 1)*g.uniform(.3, 1)))
        tijolo(p, g, (c[0], Y0-.035, c[1]), n, v, np.float32([0, -1, 0]), .20, .066, .03, 0.)
    m = Q[::8]; i = np.arange(len(m)-1); n = len(m); V = np.r_[np.c_[m[:, 0], 0*m[:, 0]+Y0, m[:, 1]], np.c_[m[:, 0], 0*m[:, 0]+Y1+.05, m[:, 1]]]; p.add(V, np.r_[np.stack([i, i+n, i+n+1], 1), np.stack([i, i+n+1, i+1], 1)][:, ::-1], C_['argam']*.6)
    x0, x1, z0, z1 = NICHO                         # fundo: argamassa em volta do nicho + fiadas
    for a, b, c, d in ((-LX, x0, 0, 1.7), (x1, LX, 0, 1.7), (x0, x1, 0, z0), (x0, x1, z1, 1.7)): p.cx((a+b)/2, Y1+.03, c, b-a, .05, d-c, C_['argam']*.6)
    for r in range(24):
        for x in np.arange(-LX, LX, .212)+(.106 if r % 2 else 0):
            z = .036+r*.073; mx = x+.1
            if not dentro_arco(abs(mx)+.05, z, .02) or (x0-.03 < mx < x1+.03 and z0-.01 < z < z1+.01) or (abs(mx) < .36 and 1.28 < z < 1.48): continue
            tijolo(p, g, (mx, Y1+.01, z), np.float32([1, 0, 0]), np.float32([0, 0, 1]), np.float32([0, -1, 0]), .2, .063, .05, float(np.clip(1-z/.4, 0, 1)*g.uniform(.3, 1)))
    p.cx(0, Y1+.02, 1.285, .66, .02, .17, azulado*.55, 'luz'); [bl(p, (x, Y1-.02, 1.37), (.022, .03, .19), 'ferro') for x in np.linspace(-.27, .27, 7)]; [bl(p, (0, Y1-.035, z), (.76, .05, .035), 'pedra') for z in (1.27, 1.475)]   # boca de lobo: a luz da rua entra
    tr_(p, [(.055, 0), (.055, .0), (.055, .62), (.07, .62), (.07, .67), (.055, .67), (.055, .85)], (-1.56, .35, .0), [C_['ferrug']]*7, 14); fio(p, [(-1.56, .35, .84), (-1.555, .35, .93), (-1.53, .37, 1.0), (-1.45, .55, 1.06), (-1.42, 1.3, 1.07)], .055, 'ferrug', 12)
    def raiz(q):
        w = q+.018*np.stack([noise(q, 3.1), noise(q+3, 3.1), noise(q+7, 3.1)], -1); f = lambda pts, r: path(w, [A(*k) for k in pts], r, .03); d = f([(-.55, .95, 1.72), (-.72, .98, 1.50), (-1.02, 1.08, 1.32), (-1.22, 1.12, 1.02), (-1.33, 1.13, .62), (-1.42, 1.02, .30), (-1.46, .86, .03)], [.10, .088, .075, .062, .050, .040, .034])
        for pts, r in (([(-1.02, 1.08, 1.32), (-.92, 1.13, 1.08), (-.98, 1.15, .80), (-.86, 1.15, .60)], [.05, .036, .024, .008]), ([(-.72, .98, 1.50), (-.36, 1.10, 1.44), (-.12, 1.14, 1.53)], [.055, .034, .012]), ([(-.62, .95, 1.60), (-.70, .55, 1.52), (-.95, .15, 1.42), (-1.18, -.10, 1.20), (-1.30, -.18, .98)], [.07, .05, .037, .024, .007]), ([(-.95, .15, 1.42), (-.82, -.18, 1.46), (-.60, -.40, 1.50)], [.034, .022, .007]), ([(-1.33, 1.13, .62), (-1.14, 1.10, .44), (-1.10, 1.02, .22), (-1.0, .95, .02)], [.04, .028, .020, .012]), ([(-.36, 1.10, 1.44), (-.33, 1.12, 1.22), (-.40, 1.13, 1.08)], [.024, .014, .005])): d = smin(d, f(pts, r), .035)
        return d-.006*np.sin(noise(q, 5)*9+q[..., 2]*8)-.002*noise(q, 38)
    esc_(p, raiz, (-1.62, -.5, -.02), (-.02, 1.3, 1.8), .0155, lambda V: mix(C_['raiz']*.8, C_['raiz']*1.5, sm(-1, 1, noise(V, 9))))
    for k in range(11): x = g.uniform(-.75, .1); y = g.uniform(.2, 1.1); z = RETO+SOBE*np.sqrt(1-(x/LX)**2)-.03; h = g.uniform(.10, .28); fio(p, [(x, y, z), (x+.02, y+.01, z-h*.4), (x-.015, y, z-h*.75), (x+.01, y-.01, z-h)], [.006, .005, .003, .001], 'raiz', 5)
    return p
def toca_chao():
    p, g = Peca(), np.random.default_rng(2); p.cx(0, -.55, -.10, 3.5, 3.8, .07, 'argam'); y = -2.42
    while y < 1.22:
        h = g.uniform(.26, .36); x = -1.74
        while x < 1.7: w = min(g.uniform(.30, .55), 1.74-x); w = w if 1.74-x-w > .12 else 1.74-x; k = g.uniform(.75, 1.12); cm = C_['pedra' if g.random() < .6 else 'pedra2']*k; bl(p, (x+w/2, y+h/2, -.02+g.normal()*.0022), (w-.014, h-.014, .05), mix(cm, C_['verdinho']*.6, np.float32(.35*(g.random() < .15))), rot('x', g.normal()*.25)@rot('y', g.normal()*.25), .010); x += w
        y += h
    cs = [C_[k]*.9 for k in ('verm', 'mostarda', 'creme', 'jeans', 'verdinho', 'rosa', 'caqui')]; t = np.linspace(0, 2*np.pi, 73)   # tapete de trapo trancado
    for k in range(13):
        r = .06+k*.056; n = max(16, int(73*min(1, .35+r))); t = np.linspace(0, 2*np.pi, n); V, F = tube([((r+.003*np.sin(q*9))*np.cos(q), (r+.003*np.sin(q*9))*np.sin(q)*.82, 0) for q in t], .031, 6); c = np.where((np.sin(np.arctan2(V[:, 1], V[:, 0])*max(8, int(r*95))) > 0)[:, None], cs[k % 7], cs[(k*3+2) % 7]); p.add(V*A(1, 1, .32)+A(0, .02, .012), F, c)
    for k in range(26): a = g.uniform(0, 6.28); r = g.uniform(.45, 1.2); bl(p, (r*np.cos(a), r*np.sin(a)-.1, .008), (g.uniform(.006, .016),)*3, 'pao' if g.random() < .5 else 'pedra', rot('z', g.uniform(0, 90)), .003)
    s = np.linspace(0, 2*np.pi, 34)[:-1]; r = .21+.05*np.sin(s*2+1)+.03*np.sin(s*5); V = np.r_[np.float32([(1.25, -1.3, .0092)]), np.stack([1.25+r*np.cos(s), -1.3+.7*r*np.sin(s), 0*s+.0092], 1)]; i = np.arange(33); return p.add(V, np.stack([0*i, i+1, (i+1) % 33+1], 1), C_['noite']*.5, N=np.tile(np.float32([0, 0, 1]), (34, 1)))
def prato(p, x, y, z, c, r=.082, giro=0): c = rgb(c); return tr_(p, [(0, .004), (r*.55, .004), (r*.62, .0), (r*.98, .013), (r, .016), (r*.97, .017), (r*.66, .0065), (r*.60, .0055), (0, .0055)], (x, y, z), [c*.6, c*.6, c*.7, c*.8, c, c, c, c*.93, c], 30)
def colher(p, x, y, z, ang, c='lata'):
    R = rot('z', ang); q = lambda l: [tuple(R@A(*k)+A(x, y, z)) for k in l]; fio(p, q([(0, -.055, .003), (0, -.02, .006), (0, .028, .004)]), [.0042, .003, .0028], c, 6); V, F = sculpt(lambda w: ell(w, (0, 0, 0), (.0125, .018, .0034)), (-.016, -.022, -.007), (.016, .022, .007), .0034); return p.add(V@R.T+R@A(0, .042, .004)+A(x, y, z), F, rgb(c)*1.1)
def pao(p, x, y, z, k=1., ang=0, meio=False):
    R = rot('z', ang); f = lambda w: smax(ell(w, (0, 0, .024), (.062, .036, .030))-.003*np.exp(-((np.abs((w[..., 0]+w[..., 1]*.5) % .034-.017)-.0)/.004)**2)*(w[..., 2] > .03), w[..., 0]-(.012 if meio else 9), .003); V, F = sculpt(f, (-.07, -.045, -.01), (.07, .045, .062), .0042); c = mix(C_['pao']*1.25, C_['pao']*.55, sm(.02, .05, V[:, 2])); c = np.where((meio & (V[:, 0] > .0105))[:, None], srgb('e3c795'), c); return p.add(V*k@R.T+A(x, y, z), F, c)
def toca_mesa():
    p, g = Peca(), np.random.default_rng(6); f = C_['ferrug']; pf = [(.19, 0), (.20, .004), (.195, .012), (.193, .07), (.199, .075), (.193, .080), (.193, .135), (.199, .14), (.193, .145), (.195, .206), (.203, .212), (.203, .22), (.0, .22)]; tr_(p, pf, (0, 0, 0), [C_['lata']*k for k in (.4, .7, .7, .8, .9, .7, .8, .9, .7, .8, 1, 1, .5)], 40)
    fx = [(.1945, .084), (.1945, .132)]; tr_(p, fx, (0, 0, 0), [C_['mostarda']*.8]*2, 40); fio(p, [(-.2, 0, .19), (-.235, -.05, .12), (-.225, -.10, .05), (-.19, -.13, .02)], .004, 'ferro', 6)
    fe = C_['ferro']; tr_(p, [(0, .218), (.415, .218), (.425, .223), (.425, .243), (.418, .249), (.395, .249), (.392, .244), (0, .244)], (0, 0, 0), [fe*.5, fe*.5, fe, fe*1.3, fe*1.9, fe*1.7, fe*.8, fe*.8], 56)
    for r, n in ((.355, 30), (.19, 16), (.10, 8)): [bl(p, (r*np.cos(a), r*np.sin(a), .2445), (.045, .020, .007), fe*g.uniform(1.4, 1.9), rot('z', np.degrees(a)+(35 if k % 2 else -35)), .002) for k, a in enumerate(np.linspace(0, 2*np.pi, n+1)[:-1])]
    cp = ['louca', 'louca2', 'mostarda', 'verdinho', 'rosa', 'louca']; Z = .249
    for k in range(PRATOS):
        a = 2*np.pi*(k+.5)/PRATOS-np.pi/2; x, y = .285*np.cos(a), .285*np.sin(a); limpo = k == PRATOS-1; c = rgb(cp[k % 6])*(.72 if not limpo else 1.15)
        if limpo:                                  # o prato que ninguem usa: o unico branco, com filete dourado e guardanapo dobrado
            prato(p, x, y, Z, srgb('f2ede0'), .090); tr_(p, [(.0905, .0165), (.0905, .0172), (.0865, .0172)], (x, y, Z), 'latao', 30); R = rot('z', np.degrees(a)+90); bl(p, A(x, y, Z)+R@A(.118, 0, .004), (.046, .072, .007), 'creme', R, .003); bl(p, A(x, y, Z)+R@A(.118, 0, .0082), (.046, .012, .0012), 'verm', R, .0004); colher(p, *(A(x, y, Z)+R@A(.118, 0, .0095)), np.degrees(a)+90, C_['lata']*1.4)
        else:
            prato(p, x, y, Z, c); colher(p, x+.02*np.cos(a), y+.02*np.sin(a), Z+.012, g.uniform(0, 360)); [bl(p, (x+g.normal()*.022, y+g.normal()*.022, Z+.0095), (g.uniform(.004, .012),)*3, ('pao', 'pao', 'ferrug', 'creme')[int(g.integers(4))], rot('z', g.uniform(0, 90)), .002) for _ in range(9)]
            if k in (0, 3): pao(p, x-.012, y+.006, Z+.006, .42, g.uniform(0, 180))
    bl(p, (.02, .035, Z+.006), (.20, .12, .012), 'madeira', rot('z', 8), .004); pao(p, -.02, .04, Z+.012, 1.0, 14, True); V, F = sculpt(lambda w: smin(ell(w, (0, 0, .02), (.026, .021, .021)), ell(w, (.026, 0, .02), (.008, .007, .007)), .008), (-.03, -.025, -.004), (.04, .025, .045), .004); p.add(V@rot('z', 50).T+A(.080, .035, Z+.012), F, C_['limao']*(1-.35*np.clip(noise(V, 40), 0, 1))[:, None])   # meio pao e o limao que ja desistiu
    tr_(p, [(0, 0), (.045, 0), (.046, .022), (.043, .022), (.042, .008), (0, .008)], (-.045, -.075, Z), 'lata', 24); tr_(p, [(.030, .006), (.030, .040), (.026, .044), (.006, .041), (0, .040)], (-.045, -.075, Z), srgb('e9d9b0'), 18); tr_(p, [(0, .042), (.0075, .053), (.0085, .062), (.005, .076), (0, .092)], (-.045, -.075, Z), vela, 10, 'luz')
    return p
def toca_panela():
    p, g = Peca(), np.random.default_rng(8); f = C_['ferrug']; tr_(p, [(.125, 0), (.135, .005), (.132, .02), (.132, .155), (.14, .16), (.13, .165), (.122, .155), (.118, .10), (0, .10)], (0, 0, 0), [f*.5, f*.8, f, f*.8, C_['ferro']*1.5, C_['ferro'], C_['ferro']*.6, C_['ferro']*.4, C_['preto']], 32)
    for k in range(12): a = 2*np.pi*k/12; n = A(np.cos(a), np.sin(a), 0); bl(p, n*.1325+A(0, 0, .055+.03*(k % 2)), (.004, .020, .020), brasa*(.75+.25*(k % 3)), rot('z', np.degrees(a)), .002, 'luz')
    for k in range(34): a, r = g.uniform(0, 6.28), .108*np.sqrt(g.random()); quente_ = g.random() < .55; bl(p, (r*np.cos(a), r*np.sin(a), .108+g.uniform(0, .014)), g.uniform(.016, .034, 3), brasa*g.uniform(.5, 1) if quente_ else 'preto', rot('z', g.uniform(0, 90))@rot('x', g.uniform(-30, 30)), .004, 'luz' if quente_ else 'cor')
    for k in range(3): a = 2*np.pi*k/3+.5; bl(p, (.12*np.cos(a), .12*np.sin(a), .178), (.05, .014, .036), 'ferro', rot('z', np.degrees(a)), .003)
    al = C_['lata']; tr_(p, [(0, .196), (.135, .196), (.150, .204), (.156, .222), (.158, .325), (.166, .330), (.166, .335), (.152, .335), (.150, .300), (0, .300)], (0, 0, 0), [C_['preto'], C_['preto']*2, C_['ferro'], al*.35, al*.75, al, al, al*.7, al*.4, C_['ferrug']], 36); tr_(p, [(.151, .302), (0, .302)], (0, 0, 0), [srgb('7c3c14'), srgb('a5561c')], 36)
    for k in range(9): a, r = g.uniform(0, 6.28), g.uniform(.02, .12); V, F = sculpt(lambda w: ell(w, (0, 0, 0), (.013, .010, .007)), (-.016,)*3, (.016,)*3, .005); p.add(V@rot('z', g.uniform(0, 180)).T+A(r*np.cos(a), r*np.sin(a), .303), F, C_[('limao', 'verdinho', 'papel')[k % 3]])
    for s in (-1, 1): fio(p, [(s*.155, -.035, .30), (s*.185, -.030, .305), (s*.192, 0, .306), (s*.185, .030, .305), (s*.155, .035, .30)], .006, 'ferro', 7)
    fio(p, [(.03, .02, .302), (.075, .06, .36), (.115, .095, .425), (.128, .106, .445)], [.0065, .0055, .006, .007], 'madeira', 8); return p
def meia(p, x, z, c1, c2, g=0, k=1.):
    c1, c2 = rgb(c1), rgb(c2); f = lambda w: smin(cone(w*A(1, 1.9, 1), (0, 0, -.02), (0, 0, -.115), .027, .026), cone(w*A(1, 1.9, 1), (0, 0, -.125), (.055, 0, -.142), .027, .024), .02)-.0012*noise(w, 45); V, F = sculpt(lambda w: smax(f(w), w[..., 2]+.004, .003), (-.045, -.03, -.18), (.09, .03, .01), .0058); s = np.sin(V[:, 2]*260+V[:, 0]*30) > .2; C = np.where((V[:, 2] > -.024)[:, None] | ((V[:, 0] > .052) | ((V[:, 0] < -.008)&(V[:, 2] < -.125)))[:, None], c2, np.where(s[:, None], c1, c1*.72)); R = rot('y', g); p.add(V*k@R.T+A(x, 0, z), F, C)
    return bl(p, (x, -.004, z+.004), (.008, .018, .034), 'madeira', None, .002)
VAO, ALT = 1.36, 1.24
def toca_varal():
    p = Peca(); cat = lambda x: ALT-.17*(1-(x/VAO)**2); xs = np.linspace(-VAO, VAO, 40); fio(p, [(x, 0, cat(x)) for x in xs], .0045, 'preto', 5)
    for s in (-1, 1): bl(p, (s*(VAO+.01), 0, ALT), (.05, .05, .09), 'madeira', None, .006); fio(p, [(s*VAO, -.02, ALT), (s*VAO, -.05, ALT-.012), (s*VAO, -.05, ALT+.02)], .005, 'ferro', 6)
    for k, x in enumerate(np.linspace(-1.22, 1.22, 15)):
        z = cat(x); tr_(p, [(.0, 0), (.009, 0), (.010, -.022), (0, -.022)][::-1], (x, 0, z), 'ferro', 10); c = (np.float32([1, .60, .20]), np.float32([1, .42, .12]), np.float32([1, .72, .32]))[k % 3]; tr_(p, [(0, -.072), (.012, -.066), (.0185, -.050), (.016, -.034), (.009, -.022)], (x, 0, z), c, 12, 'luz')
    for x, a, b, g in ((-1.03, 'verm', 'creme', 5), (-.70, 'jeans', 'mostarda', -4), (.17, 'verdinho', 'creme', 6), (.52, 'mostarda', 'verm', -3), (1.04, 'creme', 'rosa', 4)): meia(p, x, cat(x)-.004, a, b, g)
    q = [(-.085, 0), (.085, 0), (.135, -.055), (.105, -.085), (.082, -.066), (.086, -.20), (-.086, -.20), (-.082, -.066), (-.105, -.085), (-.135, -.055)]; o = Peca(); Papel(o, 0, 0, .001, .001, 'rosa').pol(q, C_['jeans']*1.5, 1).pol([(-.03, -.09), (.02, -.085), (.024, -.135), (-.026, -.14)], 'mostarda', 3); [Papel(o, 0, 0, .001, .001, 'rosa').risco([(-.032+.012*k, -.082-(k % 2)*.004), (-.032+.012*k, -.092)], .0022, 'creme', 5) for k in range(5)]
    c = -.27; leva(p, o, (c, .004, cat(c)-.002)); oo = Peca(); Papel(oo, 0, 0, .001, .001, 'rosa').pol([(-a, b) for a, b in q], C_['jeans']*1.2, 1); leva(p, oo, (c, .010, cat(c)-.002), rot('z', 180)); return p   # camisetinha remendada
def toca_cama():
    p, g = Peca(), np.random.default_rng(4); w, d, h = 1.06, .62, .19; [bl(p, (0, s*d/2, h/2), (w, .014, h), C_['papelao']*k, None, .004) for s, k in ((-1, 1), (1, .8))]; [bl(p, (s*w/2, 0, h/2), (.014, d, h), C_['papelao']*.9, None, .004) for s in (-1, 1)]; p.cx(0, 0, .0, w, d, .01, 'papelao2')
    bl(p, (0, -d/2-.016, h-.064), (w-.03, .010, .125), C_['papelao']*1.12, rot('x', -4), .003); bl(p, (w/2+.05, 0, h-.03), (.010, d-.04, .12), C_['papelao']*1.05, rot('y', 60), .003); Papel(p, -.30, .125, .14, .07, C_['papelao']*.72, 0, -d/2-.028).letras('BETO', -.045, -.025, .03, .004, 'preto')
    esc_(p, lambda q: box(q, (0, 0, .13), (.505, .285, .055), .045)-.008*noise(q, 6), (-.54, -.32, .05), (.54, .32, .21), .022, C_['creme']*.8)
    nx, ny, m = 9, 6, 7; cs = [C_[k] for k in ('verm', 'mostarda', 'jeans', 'verdinho', 'creme', 'rosa', 'caqui', 'vinho', 'louca2')]; H = lambda x, y: .198+.030*np.exp(-((y+.0)/.22)**2)+.018*noise(np.stack([x, y, 0*x], -1).astype(np.float32), 4)+.035*np.exp(-((x-.10)/.16)**2-((y-.02)/.13)**2); ult = None
    for i in range(nx):                            # colcha de retalhos: cada quadrado estufa e o pesponto afunda
        for j in range(ny):
            u, v = np.meshgrid(np.linspace(0, 1, m), np.linspace(0, 1, m)); x = -.19+(i+u)*.082; y = -.33+(j+v)*.11; z = H(x, y)+.013*(np.clip(1-np.abs(2*u-1)**3, 0, 1)*np.clip(1-np.abs(2*v-1)**3, 0, 1))**.5; cai = np.maximum(np.abs(y)-.27, 0); z = z-1.5*cai; z = z-1.2*np.maximum(x-.50, 0); V = np.stack([x, y, z], -1).reshape(-1, 3); a = (np.arange(m-1)[:, None]*m+np.arange(m-1)).ravel(); c = cs[int(g.integers(9))]*g.uniform(.8, 1.05); e = np.maximum(np.abs(2*u-1), np.abs(2*v-1)).ravel()[:, None]; pt = (int(g.integers(3)) == 0)*(np.sin(x*150)*np.sin(y*150) > .35).ravel()[:, None]
            p.add(V, np.r_[np.stack([a, a+1, a+m+1], 1), np.stack([a, a+m+1, a+m], 1)], np.where(pt, C_['creme'], c)*(1-.45*sm(.8, 1, e)))
    esc_(p, lambda q: smax(ell(q, (-.36, 0, .215), (.125, .22, .058), rot('y', 8))-.004*noise(q, 11), -(q[..., 2]-.15), .01), (-.52, -.26, .13), (-.2, .26, .31), .013, lambda V: np.where((np.sin(V[:, 1]*120) > .5)[:, None], C_['jeans']*1.3, C_['louca'])); return p
def toca_despensa():                                # encaixa no NICHO da parede do fundo; origem no chao, no plano da parede
    p, g = Peca(), np.random.default_rng(13); x0, x1, z0, z1 = NICHO; w, h = x1-x0, z1-z0; pr = C_['argam']*.55; p.cx(0, .33, z0, w+.04, .02, h, pr).cx(-w/2-.01, .17, z0, .02, .34, h, pr).cx(w/2+.01, .17, z0, .02, .34, h, pr).cx(0, .17, z0-.02, w, .34, .02, pr).cx(0, .17, z1, w, .34, .02, pr)
    for k in range(9): zz = z0+(k+.5)*h/9; [tijolo(p, g, (s*(w/2+.022+g.uniform(0, .03)), .0, zz), np.float32([1, 0, 0]), np.float32([0, 0, 1]), np.float32([0, -1, 0]), g.uniform(.07, .12), h/9-.008, g.uniform(.035, .075)) for s in (-1, 1)]
    bl(p, (0, -.03, z1+.03), (w+.14, .08, .05), 'madeira', rot('y', 1.5), .006)
    for z in (z0+.012, z0+.29):                   # caixote virado estante
        for y in (.05, .13, .21): bl(p, (0, y, z), (w-.05, .072, .014), C_['madeira']*g.uniform(1., 1.5), rot('y', g.normal()*.5), .003)
    for s in (-1, 1): [bl(p, (s*(w/2-.03), y, z0+.17), (.014, .06, .33), C_['madeira']*1.2, None, .003) for y in (.05, .20)]
    p.prod(5, -.10, .10, z0+.019, 12).prod(5, -.09, .10, z0+.019+.043, -8); pao(p, .12, .10, z0+.019, 1.15, 200, True); tr_(p, [(0, 0), (.042, 0), (.045, .01), (.045, .075), (.036, .09), (.036, .10), (.039, .10), (.039, .112), (0, .112)], (-.13, .13, z0+.297), [srgb('7d9490')*k for k in (.3, .3, .5, .6, .6, .7)]+[C_['ferrug']]*3, 20); V, F = sculpt(lambda q: ell(q, (0, 0, .02), (.026, .021, .021)), (-.03, -.025, -.004), (.03, .025, .045), .005); p.add(V+A(.08, .11, z0+.297), F, C_['limao']*.8)
    fio(p, [(.10, .2, z0+.55), (.10, .2, z0+.50), (.09, .19, z0+.47)], .002, 'ferro', 5); u, v = np.meshgrid(np.linspace(0, 1, 30), np.linspace(0, 1, 9)); x = -w/2-.02+u*.17; y = -.062+.014*np.sin(u*19)*(.4+.6*v); z = z1+.012-v*(h*.80+.02*np.sin(u*5)); V = np.stack([x, y, z], -1).reshape(-1, 3); a = (np.arange(8)[:, None]*30+np.arange(29)).ravel(); C = np.where(((u*17).astype(int) % 3 == 0).ravel()[:, None], C_['creme'], C_['verm']*.8); F = np.r_[np.stack([a+30, a+31, a+1], 1), np.stack([a+30, a+1, a], 1)]; p.add(V, F, C); p.add(V+A(0, .003, 0), F[:, ::-1], C*.6); return p   # cortina de pano de prato
def toca_quadro():
    p, g = Peca(), np.random.default_rng(21)
    for k in range(5): bl(p, (g.normal()*.006, .012, .075+k*.136), (1.06+g.normal()*.012, .022, .130), C_['madeira']*g.uniform(1.1, 1.7), rot('y', g.normal()*.35), .004)
    for s in (-1, 1): bl(p, (s*.44, .03, .35), (.05, .02, .66), C_['madeira']*.8, None, .004)
    def fita(x, z, a): bl(p, (x, -.0045, z), (.045, .0012, .014), srgb('d9c98e'), rot('y', a), .0004)
    q = Papel(p, -.36, .50, .26, .19, 'papel', 4, 0); K = [srgb(c) for c in ('b3241c', '2b5a8b', '2f7a3a', 'd98c1c', '6b3a8a', '3a2a20')]         # a familia inteira, sete bonecos
    for k, (x, h, c) in enumerate(((-.105, .055, 5), (-.070, .066, 0), (-.033, .062, 4), (.002, .040, 1), (.032, .035, 2), (.060, .028, 3), (.098, .068, 1))): z = -.075; q.risco([(x, z+h*.35), (x, z+h*.85)], .007, K[c]).risco([(x-.012, z), (x, z+h*.35), (x+.012, z)], .0035, K[c]).risco([(x-.014, z+h*.55), (x, z+h*.72), (x+.014, z+h*.55)], .003, K[c]).disco(x, z+h, .0115, .0095, (.12, .10, .09), 3).disco(x-.004, z+h, .002, .002, (.8, .8, .8), 4).disco(x+.004, z+h, .002, .002, (.8, .8, .8), 4)
    q.disco(.098, .055, .018, .018, K[3], 2); [q.risco([(.098+.022*np.cos(a), .055+.022*np.sin(a)), (.098+.033*np.cos(a), .055+.033*np.sin(a))], .003, K[3]) for a in np.linspace(0, 6.28, 9)[:-1]]; q.risco([(.086, -.02), (.110, -.025)], .0022, K[0]); fita(-.36, .592, 3)
    q = Papel(p, -.02, .545, .20, .15, srgb('dfe3d6'), -5, 0); q.bicho(-.0, -.01, .042, srgb('6b5d52'), srgb('120e0e'), srgb('cdbfab'), srgb('2b2f38')); [q.risco([(s*.022, .038), (s*.036, .062), (s*.050, .058)], .006, K[0], 9) for s in (-1, 1)]; q.letras('DOM', -.092, -.066, .026, .0042, K[0]); fita(-.02, .618, -8)        # o Dom com chifre
    q = Papel(p, -.34, .20, .24, .17, srgb('e9d7b8'), -3, 0); q.risco([(-.09, -.05), (-.085, .03), (.05, .035), (.06, -.05), (-.09, -.05)], .004, K[0]).risco([(-.10, .035), (-.02, .068), (.07, .035)], .005, K[0]); [q.risco([(x, -.045), (x, .0), (x+.022, .0), (x+.022, -.045)], .003, K[1]) for x in (-.07, -.03, .01)]; q.risco([(.085, -.05), (.082, -.01)], .004, K[2]).disco(.082, .005, .017, .02, K[2], 3).risco([(-.11, -.055), (.11, -.056)], .004, K[2]); [q.risco([(x, .055), (x+.008, .06), (x+.016, .055)], .002, K[1]) for x in (.04, .07)]; fita(-.34, .283, 5)
    q = Papel(p, .02, .235, .17, .235, srgb('f0e6cf'), 3, 0); q.pol([(-.085, .075), (.085, .075), (.085, .1175), (-.085, .1175)], K[0], 1).letras('PAI', -.052, .0785, .033, .0062, srgb('fff3d8'), 3).bicho(0, -.005, .038, srgb('6b5d52'), srgb('120e0e'), srgb('cdbfab'), srgb('1d232d'), 2); [q.risco([(-.062, z), (.062-.02*(k == 2), z+.001)], .003, K[1]) for k, z in enumerate((-.066, -.082, -.098))]; bl(p, (.027, -.004, .358), (.024, .004, .012), 'inox', None, .002)
    fio(p, [(.018, -.006, .36), (-.03, -.008, .43), (.02, -.012, .475), (.075, -.008, .43), (.036, -.006, .36)], .004, 'verm', 6)                 # cracha de papel: PAI
    x, z = .345, .40; [bl(p, (x+a, -.010, z+b), (w, .022, h), 'mogno', None, .005) for a, b, w, h in ((0, .135, .25, .026), (0, -.135, .25, .026), (-.112, 0, .026, .29), (.112, 0, .026, .29))]; q = Papel(p, x, z, .21, .26, srgb('b39a72'), 0, -.004); sp = srgb('4a3722')                   # foto do Beto, sepia
    q.pol([(-.105, -.13), (.105, -.13), (.105, -.055), (-.105, -.07)], sp*1.5, 1).pol([(-.062, -.13), (.062, -.13), (.052, -.062), (.0, -.045), (-.052, -.062)], sp*.7, 2).bicho(0, .015, .060, sp*1.7, sp*.35, srgb('cdb58a'), sp*.55, 3); q = Papel(p, x, z-.172, .12, .032, 'papel', 1, -.002); q.letras('BETO', -.040, -.0105, .021, .003, 'preto'); fio(p, [(x-.06, -.024, z+.115), (x, -.026, z+.150), (x+.06, -.024, z+.115)], .0035, 'preto', 5); [tr_(p, [(0, 0), (.006, .003), (.009, .009), (0, .012)], (x-.075+.013*k, -.025, z-.128+.004*(k % 2)), 'papel', 7) for k in range(4)]
    for k, c in enumerate((0, 1, 3)): zz = .05+k*.055+.02; Papel(p, .50, zz, .03, .0001, 'madeira', 0, 0).risco([(-.02, 0), (.014, 0)], .004, 'papel', 1).risco([(.0, .012), (.012, .012)], .002, K[c], 1)           # a altura da Pipoca
    return p
def toca_balde():
    p = Peca(); a = C_['lata']; tr_(p, [(.10, 0), (.108, .004), (.112, .02), (.128, .115), (.134, .118), (.130, .122), (.146, .215), (.153, .218), (.153, .224), (.143, .222), (.134, .165), (0, .165)], (0, 0, 0), [a*.4, C_['ferrug'], C_['ferrug']*1.1, a*.75, a, a*.7, a*.9, a*1.1, a*1.1, a*.6, a*.3, C_['noite']], 34); tr_(p, [(.135, .1672), (.087, .1672), (.081, .1685), (.075, .1672), (.042, .1672), (.036, .169), (.030, .1672), (0, .167)], (0, 0, 0), [C_['noite']*k for k in (1.2, 1.4, 3, 1.4, 1.5, 4, 1.5, 1.6)], 34)
    for s in (-1, 1): bl(p, (s*.150, 0, .200), (.012, .035, .03), 'ferro', None, .003)
    t = np.linspace(0, np.pi, 15); fio(p, [(.156*np.cos(k), -.045-.10*np.sin(k), .20+.03*np.sin(k)) for k in t], .0042, 'ferro', 6); return p
def toca_caixote():
    p, g = Peca(), np.random.default_rng(15); w, d, h = .44, .32, .25; [bl(p, (0, s*(d/2), .045+k*.082), (w, .013, .070), C_['madeira']*g.uniform(1.2, 1.9), rot('y', g.normal()*.6), .003) for s in (-1, 1) for k in range(3)]; [bl(p, (s*(w/2), 0, .045+k*.082), (.013, d, .070), C_['madeira']*g.uniform(1.1, 1.8), rot('x', g.normal()*.6), .003) for s in (-1, 1) for k in range(3)]
    [bl(p, (s*(w/2-.02), t*(d/2-.02), h/2), (.03, .03, h), C_['madeira']*.9, None, .003) for s in (-1, 1) for t in (-1, 1)]; [bl(p, (0, -d/2+.04+k*.080, h+.004), (w+.01, .072, .014), C_['madeira']*g.uniform(1.3, 1.9), rot('z', g.normal()*.5), .003) for k in range(4)]; p.placa(9, 0, -d/2+.004, .09, .24, .07)
    for x in (-.2, .2): [tr_(p, [(0, 0), (.004, 0), (.004, .002), (0, .0025)], (x, -d/2+.04+k*.08, h+.011), 'ferro', 7) for k in range(4)]
    return p
# ---------------------------------------------------------------- O ESCRITORIO DO DOM
def dom_poltrona():                                 # assento, bracos e pedestal batem com as poses de dom.py na escala .85
    p = Peca(); BT = [(x, z) for j, z in enumerate((.36, .47, .58, .69, .80)) for x in ((-.12, 0, .12) if j % 2 else (-.18, -.06, .06, .18))]; Rb = rot('x', -9)
    def f(q):
        m = mir(q); c = box(q, (0, .085, .125), (.215, .175, .042), .02); c = smin(c, box(m, (.228, .020, .225), (.044, .200, .115), .03), .012); c = np.minimum(c, smin(cone(m, (.226, -.165, .313), (.226, .19, .313), .052, .052), box(m, (.226, .02, .27), (.040, .195, .05), .02), .02))
        w = (q-A(0, .235, .20))@Rb; b = box(w, (0, .055, .33), (.262, .058, .42), .05); cr = .650+.075*np.cos(np.clip(w[..., 0]/.262, -1.1, 1.1)*1.35); b = smax(b, w[..., 2]-cr, .04); b = smin(b, cone(np.stack([w[..., 0], w[..., 1], w[..., 2]-cr+.70], -1), (-.225, .062, .70), (.225, .062, .70), .040, .040), .02); mw = mir(w); b = smin(b, box(mw, (.258, -.020, .485), (.024, .072, .15), .022, rot('z', -9)), .025)
        t = 9.
        for x, z in BT: t = np.minimum(t, ln(np.stack([w[..., 0]-x, w[..., 2]-z+.2], -1)))
        b = b+.020*np.exp(-(t/.019)**2)*(w[..., 1] < .03)-.006*sm(.0, .06, t)*(w[..., 1] < .03); return np.minimum(c, b)
    esc_(p, f, (-.34, -.29, .07), (.34, .56, 1.03), .0138, lambda V: C_['couro']*(1.15+.25*noise(V, 5)[:, None])); esc_(p, lambda q: box(q, (0, .052, .148), (.172, .165, .036), .03)-.004*np.exp(-((q[..., 2]-.148)/.006)**2)+.008*np.exp(-(ln(q[..., :2]-A(0, .07))/.11)**2)*(q[..., 2] > .15), (-.19, -.13, .10), (.19, .24, .20), .009, C_['couro']*1.35)
    for x, z in BT: w = Rb@A(x, .0165, z-.2)+A(0, .235, .20); tr_(p, [(0, -.004), (.0085, -.002), (.0085, .002), (0, .005)], w, 'latao', 9, R=rot('x', 81))
    for s in (-1, 1):
        for k in range(18): a = 2*np.pi*k/18; tr_(p, [(0, 0), (.0042, .0), (.003, .003), (0, .004)], (s*.226+.043*np.cos(a), -.218, .313+.043*np.sin(a)), 'latao', 7, R=rot('x', 90))
        tr_(p, [(0, 0), (.020, 0), (.022, .004), (.012, .008), (.010, .012), (0, .014)], (s*.226, -.214, .313), 'mogno', 18, R=rot('x', 90))
    [tr_(p, [(0, 0), (.0042, .0), (.003, .003), (0, .004)], (x, -.092, .098), 'latao', 7, R=rot('x', 90)) for x in np.arange(-.17, .18, .02)]
    bl(p, (0, .04, .056), (.60, .52, .030), 'mogno', None, .010); bl(p, (0, -.24, .0585), (.50, .30, .030), C_['mogno']*1.2, None, .010); bl(p, (0, -.235, .0765), (.42, .25, .008), 'vinho', None, .003); bl(p, (0, -.03, .024), (.56, .64, .036), 'mogno2', None, .006)       # pedestal com apoio de pe: ele olha de cima
    [tr_(p, [(0, 0), (.030, 0), (.036, .010), (.036, .024), (.026, .034), (0, .034)], (s*.255, y, 0), 'latao', 16) for s in (-1, 1) for y in (-.34, .26)]; return p
def balanca(p, x, y, z, R):
    d = Peca(); esc_(d, lambda q: smin(box(q, (0, 0, .012), (.075, .055, .012), .008), smax(box(q, (0, 0, .085), (.058, .036, .075), .02), np.abs(q[..., 0])-.066+.16*np.maximum(q[..., 2]-.02, 0), .01), .012), (-.085, -.065, -.005), (.085, .065, .18), .0068, srgb('8e2a22')); tr_(d, [(0, 0), (.044, 0), (.046, .004), (.042, .007), (.041, .003), (0, .003)], (0, -.037, .088), ['papel', 'latao', 'latao', 'latao', 'papel', 'papel'], 28, R=rot('x', 90)); q = Papel(d, 0, .088, .002, .002, 'preto', 0, -.0405)
    [q.risco([(.031*np.sin(a), .031*np.cos(a)), (.037*np.sin(a), .037*np.cos(a))], .0016, 'preto', 1) for a in np.linspace(-2.4, 2.4, 17)]; q.risco([(-.006, -.008), (.018, .024)], .0026, 'verm', 2).disco(0, 0, .004, .004, 'latao', 3); tr_(d, [(.012, .155), (.012, .178), (.05, .180), (.082, .196), (.086, .197), (.084, .199), (.05, .184), (0, .184)], (0, 0, 0), 'latao', 30)
    esc_(d, lambda q: smin(ell(q, (0, 0, .228), (.046, .046, .046)), cone(q, (0, 0, .262), (0, 0, .292), .022, .015), .015)-.0018*np.cos(np.arctan2(q[..., 1], q[..., 0])*8)*(q[..., 2] < .27), (-.06, -.06, .175), (.06, .06, .315), .0062, srgb('d9a441')); fio(d, [(.017*np.cos(a), .017*np.sin(a), .270) for a in np.linspace(0, 6.3, 12)], .003, 'creme', 5); return leva(p, d, (x, y, z), R)   # o provolone, sentado no lugar dele
def cinza(p, x, y, z, r=.034, h=.052): g = srgb('74777a'); return lat(p, x, y, z, r, h, g, g*1.02, 24, srgb('8b8f92'))    # a lata sem rotulo
def dom_mesa():
    p, g = Peca(), np.random.default_rng(17); w, d, H = 1.24, .50, .335; mg, m2 = C_['mogno'], C_['mogno2']; bl(p, (0, 0, H-.014), (w, d, .028), mg*1.25, None, .010); bl(p, (0, 0, H-.036), (w-.05, d-.05, .018), m2, None, .006); bl(p, (0, 0, H+.0008), (w-.12, d-.10, .003), 'feltro', None, .001)
    for a, b, c, e in ((0, -1, w-.10, .004), (0, 1, w-.10, .004), (1, 0, .004, d-.08), (-1, 0, .004, d-.08)): bl(p, (a*(w/2-.055), b*(d/2-.045), H+.0015), (c, e, .0022), 'latao', None, .0008)
    bl(p, (0, .02, .155), (w-.10, d-.10, .24), mg*.9, None, .008); bl(p, (0, 0, .020), (w-.04, d-.04, .040), m2*1.1, None, .008); bl(p, (0, 0, .047), (w-.06, d-.06, .014), mg*1.2, None, .006)
    for k in range(4):                             # almofadas da frente, com moldura
        x = -.415+k*.277; yy = -d/2+.066; bl(p, (x, yy, .170), (.235, .012, .190), m2, None, .004); bl(p, (x, yy-.007, .170), (.195, .014, .150), mg*1.15, None, .012); [bl(p, (x+a, yy-.008, .170+b), (c, .010, e), mg*1.5, None, .004) for a, b, c, e in ((0, .088, .22, .012), (0, -.088, .22, .012), (-.105, 0, .012, .185), (.105, 0, .012, .185))]
    for s in (-1, 1):
        for t in (-1, 1): tr_(p, [(.030, .052), (.034, .058), (.026, .070), (.022, .10), (.027, .17), (.022, .235), (.027, .262), (.034, .272), (.034, .290)], (s*(w/2-.05), t*(d/2-.05), 0), mg*1.35, 16)
        for j in range(2): bl(p, (s*(w/2-.052), .02, .115+j*.115), (.012, .30, .095), mg*1.15, None, .006)
    Z = H+.002; b = Peca(); bl(b, (0, 0, .006), (.300, .205, .012), 'vinho', None, .004)                                                     # livro-caixa aberto
    for s in (-1, 1):
        u = np.linspace(0, 1, 9); x = s*(.004+u*.140); zc = .013+.016*np.sin(np.pi*np.minimum(u*1.15+.10, 1))**.7; V = np.r_[np.stack([x, 0*u-.095, zc], 1), np.stack([x, 0*u+.095, zc], 1), np.stack([x, 0*u-.095, 0*u+.011], 1)]; i = np.arange(8); F = np.r_[np.stack([i, i+1, i+10], 1), np.stack([i, i+10, i+9], 1), np.stack([i+18, i+19, i+1], 1), np.stack([i+18, i+1, i], 1)]; b.add(V, F if s > 0 else F[:, ::-1], C_['papel'])
        for k in range(9):
            yy = .075-k*.018; a, e = .10, g.uniform(.55, .92); uu = np.linspace(a, e, 7); xx = s*(.004+uu*.140); zz = .0138+.016*np.sin(np.pi*np.minimum(uu*1.15+.10, 1))**.7; V = np.r_[np.stack([xx, 0*uu+yy, zz], 1), np.stack([xx, 0*uu+yy+.0042, zz], 1)]; i = np.arange(6); F = np.r_[np.stack([i, i+1, i+8], 1), np.stack([i, i+8, i+7], 1)]; b.add(V, F if s > 0 else F[:, ::-1], C_['verm'] if k in (3, 8) else C_['azul'])
    bl(b, (0, -.02, .030), (.008, .25, .0015), 'verm', None, .0006); leva(p, b, (.02, .085, Z), rot('z', 176)); fio(p, [(-.155, .15, Z+.006), (-.165, .06, Z+.007), (-.168, .02, Z+.006)], [.0045, .0055, .0012], 'preto', 8)
    balanca(p, .47, -.05, Z, rot('z', 16)); tr_(p, [(0, 0), (.042, 0), (.044, .005), (.034, .011), (.034, .014), (.032, .028), (.022, .040), (.005, .045), (.004, .050), (.0065, .054), (0, .058)], (-.40, -.15, Z), ['mogno2', 'mogno2', 'mogno', 'mogno']+['latao']*7, 26)                                             # provolone na balanca, sineta
    T = [('vinho', 'latao'), ('feltro', 'creme'), ('azul', 'latao'), ('mostarda', 'verm'), ('creme', 'vinho'), ('verdinho', 'latao')]; k = 0
    for n in range(3):
        for j in range(3-n): lat(p, .285+(j-(2-n)/2)*.076, -.13, Z+.0015+n*.0585, .036, .057, C_[T[k][0]], C_[T[k][1]]); k += 1
    cinza(p, .10, -.155, Z+.0015); bl(p, (.10, -.155, Z+.001), (.09, .09, .003), 'vinho', rot('z', 45), .001); prato(p, -.22, -.09, Z, srgb('f0ead8'), .078); bl(p, (-.225, -.085, Z+.022), (.062, .036, .030), srgb('e2bb55'), rot('z', 25), .006); bl(p, (-.20, -.118, Z+.013), (.030, .022, .012), srgb('e2bb55'), rot('z', -20), .004); colher(p, -.15, -.02, Z+.002, 100, 'latao'); return p   # a comida que ele so olha
def dom_luminaria():
    p = Peca(); la = C_['latao']; tr_(p, [(0, 0), (.062, 0), (.066, .006), (.058, .013), (.030, .018), (.012, .026), (.008, .05), (.011, .10), (.007, .13), (.0065, .225), (.012, .232), (.010, .245), (0, .250)], (0, 0, 0), [la*.5]+[la*k for k in (.8, 1, 1.1, 1, .9, 1, 1.2, 1, 1, 1.2, 1.1, 1)], 26); fio(p, [(0, 0, .232), (0, -.02, .244), (0, -.045, .238)], .005, la, 8)
    a = np.linspace(-1.25, 1.62, 17); cp, r = A(0, -.045, .195), .050; pf = np.stack([0*a, -np.sin(a)*r*1.0, np.cos(a)*r], 1)+cp; W_ = .115; ve = srgb('0f6b3d')
    for sg, rr, c in ((1, 1., ve), (-1, .93, srgb('bfe6c8')*.9)):
        q = (pf-cp)*rr+cp; V = np.r_[q-A(W_*(1 if sg > 0 else .985), 0, 0), q+A(W_*(1 if sg > 0 else .985), 0, 0)]; n = len(a); i = np.arange(n-1); F = np.r_[np.stack([i, i+n, i+n+1], 1), np.stack([i, i+n+1, i+1], 1)]; N = un(np.tile(q-cp, (2, 1)))*sg; t = np.cross(V[F[0, 1]]-V[F[0, 0]], V[F[0, 2]]-V[F[0, 0]])@N[0]; p.add(V, F if t > 0 else F[:, ::-1], c, N=N)
    for s in (-1, 1):
        q = np.r_[cp[None]+A(s*W_, 0, 0), pf+A(s*W_, 0, 0)]; i = np.arange(1, len(a)); F = np.stack([0*i, i, i+1], 1); p.add(q, vira(q, F, A(s, 0, 0)), ve*.9, N=np.tile(A(s, 0, 0), (len(q), 1))); p.add(q-A(s*.001, 0, 0), vira(q, F, A(-s, 0, 0)), ve*.9, N=np.tile(A(-s, 0, 0), (len(q), 1))); e = pf[[0, -1]]; fio(p, [pf[0]+A(s*W_, 0, 0), pf[4]+A(s*W_, 0, 0)*1.0, pf[8]+A(s*W_, 0, 0), pf[12]+A(s*W_, 0, 0), pf[16]+A(s*W_, 0, 0)], .0025, la, 6)
    for k in (0, -1): fio(p, [pf[k]-A(W_, 0, 0), pf[k]+A(W_, 0, 0)], .0028, la, 6)
    p.rolo(cp+A(-.09, 0, .008), cp+A(.09, 0, .008), .013, np.float32([1, .78, .42]), 'luz', n=12); fio(p, [(.05, -.045, .19), (.05, -.046, .15), (.05, -.045, .125)], .0015, la, 5); tr_(p, [(0, 0), (.004, .003), (.003, .012), (0, .013)], (.05, -.045, .112), la, 8); return p
def vidro(p, x, y, z, r, h, c, seed=0):              # conserva: conteudo escuro, luz na borda, tampa de latao e rotulo creme
    c = rgb(c); tr_(p, [(0, 0), (r*.92, 0), (r, .006), (r, h*.70), (r*.99, h*.72), (r*.82, h*.84), (r*.80, h*.86)], (x, y, z), [c*.4, c*.5, c*.8, c*1.1, srgb('9db3ac')*.8, srgb('c4d6cf')*.9, srgb('9db3ac')*.6], 15); tr_(p, [(r*.86, h*.85), (r*.88, h*.86), (r*.88, h*.97), (r*.84, h), (0, h)], (x, y, z), 'latao', 15); t = np.linspace(-.7, .7, 7); V = np.r_[np.stack([x+r*1.012*np.sin(t), y-r*1.012*np.cos(t), 0*t+z+h*.22], 1), np.stack([x+r*1.012*np.sin(t), y-r*1.012*np.cos(t), 0*t+z+h*.52], 1)]; i = np.arange(6); p.add(V, np.r_[np.stack([i, i+1, i+8], 1), np.stack([i, i+8, i+7], 1)], C_['papel'])
    for k in range(3): V = np.r_[np.stack([x+r*1.03*np.sin(t[1:6]), y-r*1.03*np.cos(t[1:6]), 0*t[1:6]+z+h*(.28+k*.07)], 1), np.stack([x+r*1.03*np.sin(t[1:6]), y-r*1.03*np.cos(t[1:6]), 0*t[1:6]+z+h*(.30+k*.07)], 1)]; i = np.arange(4); p.add(V, np.r_[np.stack([i, i+1, i+6], 1), np.stack([i, i+6, i+5], 1)], C_['mogno'])
    return p
def dom_estante():
    p, g = Peca(), np.random.default_rng(23); w, d, H = 1.16, .28, 1.52; mg, m2 = C_['mogno'], C_['mogno2']; bl(p, (0, d/2-.012, H/2), (w-.03, .02, H-.04), m2*.8, None, .003); [bl(p, (s*(w/2-.018), 0, H/2), (.036, d, H-.02), mg*1.1, None, .006) for s in (-1, 1)]; bl(p, (0, 0, .05), (w+.02, d+.02, .10), mg, None, .008); bl(p, (0, -.005, H), (w+.06, d+.05, .035), mg*1.25, None, .012); bl(p, (0, -.002, H-.032), (w+.02, d+.02, .03), m2, None, .010); [tr_(p, [(.014, .10), (.017, .11), (.012, .13), (.012, 1.42), (.017, 1.44), (.014, 1.46)], (s*(w/2-.018), -d/2-.004, 0), mg*1.4, 12) for s in (-1, 1)]
    zs = (.11, .45, .79, 1.13); C1 = ['vinho', 'feltro', 'azul', 'mostarda', 'creme', 'verdinho', 'verm', 'jeans']; CV = [srgb(k) for k in ('7a4a14', '5a1a14', '6b7a2a', '8a5a1c', '3c4a24', '94501c', '4a1420')]
    for n, z in enumerate(zs):
        bl(p, (0, 0, z-.012), (w-.05, d-.02, .024), mg*1.3, None, .006); bl(p, (0, -d/2+.012, z-.012), (w-.05, .012, .032), mg*1.5, None, .004); p.cx(0, -.10, z+.312-.012, w-.12, .012, .006, np.float32([1, .62, .26])*.22, 'luz'); x = -w/2+.09
        if n == 2:                                  # a peca do museu: lata cinza, sozinha, em almofada
            for k in range(4): vidro(p, -.45+k*.092, .01, z, .036, .125+.02*(k % 2), CV[k])
            esc_(p, lambda q: box(q, (0, 0, z+.018), (.075, .065, .018), .016), (-.09, -.08, z-.002), (.09, .08, z+.05), .0075, 'vinho'); cinza(p, 0, 0, z+.036, .044, .072); bl(p, (0, -.105, z+.010), (.10, .006, .020), 'latao', rot('x', -20), .002); [lat(p, .20+k*.10, .0, z, .040, .066+.02*(k == 1), C_[C1[k]], C_['latao']) for k in range(4)]; continue
        while x < w/2-.07:
            if g.random() < .5: r = g.uniform(.033, .046); vidro(p, x+r, g.uniform(-.02, .02), z, r, g.uniform(.11, .20), CV[int(g.integers(7))]*g.uniform(.8, 1.2)); x += 2*r+.018
            else:
                r = g.uniform(.030, .042); h = g.uniform(.05, .085); c1, c2 = g.choice(8, 2, replace=False); [lat(p, x+r, .0, z+e*(h+.001), r, h, C_[C1[c1]], C_[C1[c2]] if g.random() < .5 else C_['latao']) for e in range(int(g.integers(1, 4)))]; bl(p, (x+r, -.112, z+.007), (.045, .005, .014), 'latao', rot('x', -20), .0015); x += 2*r+.022
    return p
def dom_tapete():
    p = Peca(); W_, D_ = 2.5, 1.8; k = [0]
    def re(w, d, c): k[0] += 1; bl(p, (0, 0, .004+k[0]*.0016), (w, d, .008), c, None, .002)
    for i, c in ((0, 'vinho'), (.05, 'latao'), (.062, 'noite'), (.20, 'latao'), (.212, C_['vinho']*1.25), (.30, C_['mostarda']*.7), (.31, C_['vinho']*.85)): re(W_-2*i, D_-2*i, c)
    Z = .004+k[0]*.0016+.004
    def los(x, y, a, b, c, h=.0012): V = np.float32([(x-a, y, Z+h), (x, y-b, Z+h), (x+a, y, Z+h), (x, y+b, Z+h)]); p.add(V, [(0, 1, 2), (0, 2, 3)], rgb(c), N=np.tile(np.float32([0, 0, 1]), (4, 1)))
    for a, b, c, h in ((.70, .44, 'latao', .0012), (.68, .425, 'noite', .0024), (.50, .31, 'latao', .0036), (.485, .30, C_['verm']*.8, .0048), (.26, .16, 'latao', .0060), (.245, .15, 'noite', .0072)): los(0, 0, a, b, c, h)
    for s in (-1, 1):
        for t in (-1, 1): los(s*.72, t*.42, .13, .09, 'latao'); los(s*.72, t*.42, .115, .078, 'feltro', .0024); los(s*.72, t*.42, .05, .035, 'latao', .0036)
        for x in np.arange(-1.05, 1.06, .15): Q_ = Z; Z = .004+3*.0016+.0044; los(x, s*(D_/2-.131), .055, .045, 'latao'); los(x, s*(D_/2-.131), .038, .030, 'verm', .0024); Z = Q_
        for y in np.arange(-.60, .61, .15): Q_ = Z; Z = .004+3*.0016+.0044; los(s*(W_/2-.131), y, .045, .055, 'latao'); los(s*(W_/2-.131), y, .030, .038, 'verm', .0024); Z = Q_
        for y in np.arange(-D_/2+.015, D_/2, .026): fio(p, [(s*W_/2, y, .006), (s*(W_/2+.03), y+.003, .005), (s*(W_/2+.055), y-.002, .002)], [.004, .0045, .002], 'creme', 4)
    return p
def dom_parede():                                    # modulo de 2,0 x 1,9 m; repita lado a lado
    p = Peca(); mg, m2 = C_['mogno'], C_['mogno2']; p.cx(0, .03, 0, 2, .04, 1.9, m2); bl(p, (0, -.006, .055), (2, .05, .11), mg*1.1, None, .010); bl(p, (0, -.012, .80), (2, .062, .040), mg*1.35, None, .012); bl(p, (0, -.003, .765), (2, .036, .024), mg, None, .008); bl(p, (0, -.018, 1.865), (2, .075, .07), mg*1.2, None, .016); bl(p, (0, -.005, 1.80), (2, .042, .05), mg, None, .012)
    for k in range(4):
        x = -.75+k*.5; bl(p, (x-.25+.0, .002, .44), (.075, .026, .64), mg*1.05, None, .006) if k else None; bl(p, (x, .004, .44), (.40, .014, .60), m2*1.25, None, .003); bl(p, (x, -.004, .44), (.32, .022, .52), mg*1.12, None, .016); [bl(p, (x+a, -.004, .44+b), (c, .020, e), mg*1.5, None, .006) for a, b, c, e in ((0, .285, .40, .016), (0, -.285, .40, .016), (-.193, 0, .016, .586), (.193, 0, .016, .586))]
    [bl(p, (s*.982, .002, .44), (.036, .026, .64), mg*1.05, None, .006) for s in (-1, 1)]
    for k in range(20):                             # papel de parede: listras largas com losango dourado
        x = -.95+k*.1; bl(p, (x, .008, 1.30), (.1, .006, .97), srgb('3a1218') if k % 2 else srgb('4a1a20'), None, .0005)
        if k % 2:
            for j in range(6): z = .90+j*.155+.0; Papel(p, x, z, .0002, .0002, 'latao', 0, .005).pol([(-.017, 0), (0, -.030), (.017, 0), (0, .030)], C_['latao']*.55, 1).pol([(-.009, 0), (0, -.016), (.009, 0), (0, .016)], srgb('3a1218'), 2)
    return p
def dom_radio():
    p = Peca(); mg = C_['mogno']; f = lambda q: smax(smax(box(q, (0, 0, .13), (.13, .078, .25), .012), np.where(q[..., 2] > .20, ln(np.stack([q[..., 0], q[..., 2]-.20], -1))-.13, -1.), .012), -q[..., 2]+.012, .003); g_ = lambda q: smax(ln(np.stack([q[..., 0], q[..., 2]-.205], -1))-.085, np.abs(q[..., 1]+.08)-.010, .003)
    esc_(p, lambda q: smax(f(q), -g_(q), .004), (-.15, -.10, .0), (.15, .10, .35), .0088, lambda V: mg*(1.5+.35*np.sin(V[:, 0]*70+noise(V, 8)*4)[:, None])); bl(p, (0, 0, .010), (.29, .18, .020), mg*.9, None, .007); t = np.linspace(0, 2*np.pi, 29)[:-1]; V = np.r_[np.float32([(0, -.0715, .205)]), np.stack([.083*np.cos(t), 0*t-.0715, .205+.083*np.sin(t)], 1)]; i = np.arange(28); p.add(V, np.stack([0*i, i+1, (i+1) % 28+1], 1), srgb('b0935a')*.8, N=np.tile(np.float32([0, -1, 0]), (29, 1)))
    for a in (-.5, 0, .5): bl(p, (a*.085, -.078, .205), (.010, .010, 2*np.sqrt(.084**2-(a*.085)**2)), mg*1.3, None, .003)
    bl(p, (0, -.078, .205), (.166, .010, .010), mg*1.3, None, .003); fio(p, [(.086*np.cos(k), -.080, .205+.086*np.sin(k)) for k in np.linspace(0, 2*np.pi, 33)], .0045, 'latao', 6); bl(p, (0, -.079, .088), (.120, .006, .034), np.float32([1, .60, .22])*.75, None, .003, 'luz'); [bl(p, (a, -.081, .088+b), (c, .008, e), 'latao', None, .002) for a, b, c, e in ((0, .020, .130, .006), (0, -.020, .130, .006), (-.063, 0, .006, .04), (.063, 0, .006, .04))]; [bl(p, (-.05+k*.0125, -.0832, .092), (.0014, .001, .012 if k % 2 else .018), 'preto', None, .0003) for k in range(9)]; bl(p, (.017, -.0845, .088), (.0022, .0015, .032), 'verm', None, .0005)
    for x in (-.075, 0, .075): tr_(p, [(0, .0), (.0165, 0), (.0165, .010), (.014, .016), (0, .017)], (x, -.077, .047), ['preto', 'preto', 'escuro', 'latao', 'latao'], 16, R=rot('x', 90))
    return p
def pecas():
    return dict(TocaChao=toca_chao(), TocaParede=toca_parede(), TocaMesa=toca_mesa(), TocaPanela=toca_panela(), TocaVaral=toca_varal(), TocaCama=toca_cama(), TocaDespensa=toca_despensa(), TocaQuadro=toca_quadro(), TocaBalde=toca_balde(), TocaCaixote=toca_caixote(),
                DomPoltrona=dom_poltrona(), DomMesa=dom_mesa(), DomLuminaria=dom_luminaria(), DomEstante=dom_estante(), DomTapete=dom_tapete(), DomParede=dom_parede(), DomRadio=dom_radio())
def em_cena(d, p, pos=(0, 0, 0), yaw=0., k=1.):     # peca -> Cena do tracador; os dois atlas viram um so, lado a lado
    if Cena.tex is None: Cena.tex = np.ascontiguousarray(np.concatenate([atlas(), placas()], 1))
    R = rot('z', yaw)*np.float32(k)
    for m, l in p.b.items():
        for V, F, N, C, u in l: d.add(m, V@R.T+np.float32(pos), F, np.asarray(C)*(5 if m == 'luz' else 1), 'luz' if m == 'luz' else 'papel' if u is not None else 'plastico', N@rot('z', yaw).T, None if u is None else u*np.float32([.5, 1])+np.float32([.5*(m == 'placa'), 0]))
# ---------------------------------------------------------------- montagem: em metros do modelo aqui dentro, em centimetros da Unreal na saida
# peca, x, y, z, giro (0 = olha para a camera, -Y do modelo)
TOCA = dict(pecas=[('TocaChao', 0, 0, 0, 0), ('TocaParede', 0, 0, 0, 0), ('TocaMesa', 0, .05, 0, 0), ('TocaPanela', .98, .74, 0, -20), ('TocaVaral', 0, .80, 0, 0), ('TocaCama', -1.02, .62, 0, 0), ('TocaDespensa', .84, 1.21, 0, 0), ('TocaQuadro', -.22, 1.185, .40, 0), ('TocaBalde', -1.30, -.52, 0, 20), ('TocaCaixote', 1.40, .30, 0, -84), ('TocaCaixote', -1.36, -.02, 0, 80)],
    gente=[('Filhote1', -.40, .44, 0, 20, .5), ('Filhote2', .10, .60, 0, -4, .5), ('Filhote3', -.60, .02, 0, 62, .5), ('Avo', -.80, .22, 0, 48, .80), ('Parceiro', .50, .62, 0, -22, .85), ('Protagonista1', .84, .12, 0, -56, .85), ('Protagonista2', 1.12, -.40, 0, -62, .85)],
    camera=((-.18, -2.75, .92), (.06, .20, .48), 34.), luzes=[('Varal', (-.80, .62, 1.02), .10, (1, .55, .22), 1.5), ('Varal', (0, .62, .98), .10, (1, .55, .22), 1.5), ('Varal', (.80, .62, 1.02), .10, (1, .55, .22), 1.5), ('Vela', (-.045, -.03, .40), .03, (1, .52, .18), .55), ('Brasa', (.95, .53, .14), .06, (1, .25, .06), .5), ('RuaBocaDeLobo', (0, 1.05, 1.42), .12, (.30, .48, 1), .9), ('PreenchimentoCamera', (-.9, -2.2, 1.55), .30, (1, .70, .46), 4.2)])
DOM = dict(pecas=[('DomTapete', 0, -.55, 0, 0), ('DomPoltrona', 0, .42, 0, 0), ('DomMesa', 0, -.26, 0, 0), ('DomLuminaria', -.45, -.17, .337, 10), ('TocaCaixote', .93, .12, 0, -8), ('DomRadio', .93, .12, .262, -14), ('DomEstante', -1.42, .95, 0, 0), ('DomEstante', 1.42, .95, 0, 0), ('DomParede', -2, 1.14, 0, 0), ('DomParede', 0, 1.14, 0, 0), ('DomParede', 2, 1.14, 0, 0), ('DomParede', -2.2, .14, 0, 90), ('DomParede', 2.2, .14, 0, -90)],
    gente=[('Dom', 0, .42, 0, 0, .85), ('Protagonista1', -.62, -.98, 0, 156, .85), ('Protagonista2', .66, -1.02, 0, 206, .85)],
    camera=((.06, -2.55, 1.06), (0, .20, .56), 28.), luzes=[('Luminaria', (-.44, -.215, .50), .03, (1, .72, .36), .42), ('ChaveDom', (-.75, -.95, 1.55), .16, (1, .76, .50), 5.6), ('ContraEsq', (-.95, .75, 1.55), .12, (1, .50, .22), 1.9), ('ContraDir', (.95, .70, 1.45), .12, (.35, .60, .52), 1.5), ('Estante', (-1.42, .55, 1.0), .15, (1, .58, .24), .8), ('Estante', (1.42, .55, 1.0), .15, (1, .58, .24), .8)])
def montagem():
    """posicoes em cm da Unreal: modelo (x, y, z) m vira (x, -y, z)*100 e o giro troca de sinal; giro 0 = a malha olha para +Y, onde esta a camera"""
    cm = lambda v: [round(float(a), 1) for a in (v[0]*100, -v[1]*100, v[2]*100)]; o = {}
    for nome, c in (('Toca', TOCA), ('Dom', DOM)):
        e, a, f = c['camera']; d = np.array(cm(a))-np.array(cm(e)); o[nome] = dict(pecas=[dict(peca='SM_'+n, pos=cm((x, y, z)), yaw=round(-g, 1)) for n, x, y, z, g in c['pecas']], personagens=[dict(quem=n, pos=cm((x, y, z)), yaw=round(-g, 1), escala=k) for n, x, y, z, g, k in c['gente']],
            camera=dict(pos=cm(e), alvo=cm(a), pitch=round(math.degrees(math.atan2(d[2], math.hypot(d[0], d[1]))), 1), yaw=round(math.degrees(math.atan2(d[1], d[0])), 1), fov_horizontal_16x9=round(2*math.degrees(math.atan(math.tan(math.radians(f)/2)*16/9)), 1)), luzes=[dict(nome=n, pos=cm(p), raio=round(r*100, 1), cor=list(k), forca_relativa=i) for n, p, r, k, i in c['luzes']])
    print(json.dumps(o, ensure_ascii=False)); return o
def previa(saida, m, cena, larg, alt, spp, gente, cam=None, sky=(.012, .010, .010, .010, .007, .006), ex=1.3):   # le o JSON de montagem e traca; gente(d, quem, pos em m, giro, escala) poe os bichos
    d, ps, q = Cena(), pecas(), m[cena]; me = lambda p: (p[0]/100, -p[1]/100, p[2]/100); [em_cena(d, ps[p['peca'][3:]], me(p['pos']), -p['yaw']) for p in q['pecas']]; [gente(d, g['quem'], me(g['pos']), -g['yaw'], g['escala']) for g in q['personagens']]
    if cena == 'Dom': d.add('Assoalho', *join([box_mesh((x, -.6, -.02), (.0585, 2.6, .02)) for x in np.arange(-2.4, 2.5, .12)]), C_['mogno']*.7, 'piso')
    f = math.degrees(2*math.atan(math.tan(math.radians(q['camera']['fov_horizontal_16x9'])/2)*9/16)); eye, at, f = cam or (me(q['camera']['pos']), me(q['camera']['alvo']), f); d.h = []
    img = render(d, larg, alt, spp, eye, at, f, [(*me(l['pos']), l['raio']/100, *(np.float32(l['cor'])*l['forca_relativa'])) for l in q['luzes']], sky=sky, fog=.02); b = cv2.medianBlur(img, 3); img = np.where((img.max(-1) > 1.8*b.max(-1)+.04)[..., None], b, img); cv2.imwrite(saida, tone(img, ex)[..., ::-1]); return img
if __name__ == '__main__':
    if sys.argv[1] == 'montagem': montagem()
    else: d = pecas(); [print('%-13s %6d tris  %s m' % (n, sum(len(x[1]) for l in p.b.values() for x in l), np.ptp(np.concatenate([x[0] for l in p.b.values() for x in l]), 0).round(2))) for n, p in d.items()]; assert sum(len(x[1]) for p in d.values() for l in p.b.values() for x in l) < 250e3; glb(d, sys.argv[1])
