"""Esqueleto do Fiscal: ossos, pesos suaves e pose. Serve para a previa animada e para o GLB."""
from fiscal import *
import fiscal as FI
def ossos():
    B = {}                                         # nome: (pai, pivo, ponta)
    B['raiz'] = (None, (0, .05, 0), (0, .05, .1)); B['quadril'] = ('raiz', (0, .06, .98), (0, .08, 1.12)); B['coluna'] = ('quadril', (0, .1, 1.14), (0, .11, 1.32)); B['peito'] = ('coluna', (0, .1, 1.34), (0, .02, 1.58)); B['pescoco1'] = ('peito', (0, .0, 1.62), (0, -.16, 1.66)); B['pescoco2'] = ('pescoco1', (0, -.16, 1.66), (.012, -.31, 1.64)); B['cabeca'] = ('pescoco2', tuple(mundo((0, .07, -.04))), tuple(mundo((0, .0, .1)))); B['mandibula'] = ('cabeca', tuple(mundo((0, .012, -.02))), tuple(mundo((0, -.1, -.18)))); B['dedosgarganta'] = ('mandibula', tuple(mundo((0, .01, -.14))), tuple(mundo((0, -.1, -.14))))
    for n, b, fr in (('E', BR_E, 0), ('D', BR_D, 1)):
        B['braco'+n] = ('peito', b[0], b[1]); B['antebraco'+n] = ('braco'+n, b[1], b[2]); w, d, palma, lat, ds = maoj(b, fr); B['mao'+n] = ('antebraco'+n, tuple(w), tuple(palma))
        for j, g in enumerate(ds): B['dedo%d%s1' % (j, n)] = ('mao'+n, tuple(g[0]), tuple(g[1])); B['dedo%d%s2' % (j, n)] = ('dedo%d%s1' % (j, n), tuple(g[1]), tuple(g[4]))
    for s, n in ((1, 'E'), (-1, 'D')): B['coxa'+n] = ('quadril', (s*.1, .04, .96), (s*.15, -.08, .56)); B['canela'+n] = ('coxa'+n, (s*.15, -.08, .55), (s*.16, .07, .06)); B['pe'+n] = ('canela'+n, (s*.16, .06, .06), (s*.17, -.18, .02))
    return B
def pesos(c, B):
    nm = list(B); ix = {n: i for i, n in enumerate(nm)}; W = []
    def rig(n, k): w = np.zeros((k, len(nm)), np.float32); w[:, ix[n]] = 1; return w
    olho = 0
    for nome, V, F, N, C, m in c.p:
        if nome in ('Corpo', 'AventalPeito', 'AventalSaia', 'Garras', 'Cracha', 'Fivela'):
            W_ = np.zeros((len(V), len(nm)), np.float32); perm = [n for n in nm if n not in ('raiz', 'cabeca', 'mandibula', 'dedosgarganta')] if nome in ('Corpo', 'Garras') else ['quadril', 'coluna', 'peito']+(['coxaE', 'coxaD'] if nome == 'AventalSaia' else [])
            for n in perm:
                d = np.maximum(cone(V, B[n][1], B[n][2], 0, 0), 1e-3); d = d*(1.45 if n.startswith('pescoco') else .8 if n in ('peito', 'coluna') else 1); lado = V[:, 0]*(1 if n[-1] == 'E' or n[-2:-1] == 'E' else -1)
                w = d**-5.
                if ('E' in n or 'D' in n) and ('bra' in n or 'mao' in n or 'dedo' in n or 'coxa' in n or 'canela' in n or 'pe' == n[:2] and n[:3] in ('peE', 'peD')): w = w*(lado > (.02 if 'bra' in n else -.02 if n == 'antebracoD' else -.5 if n.startswith('dedo') or n.startswith('mao') else 0))
                W_[:, ix[n]] = w
            if nome == 'Corpo':                       # ossos do braco so mandam na carne do proprio braco (a mao passa rente ao quadril)
                for n, b_, fr in (('E', BR_E, 0), ('D', BR_D, 1)):
                    k = sm(.05, .008, braco(V, b_, fr))[:, None]; cb = [ix[m] for m in nm if m in ('braco'+n, 'antebraco'+n, 'mao'+n) or (m.startswith('dedo') and m[-2:-1] == n)]; W_[:, cb] *= k
                    ab = [ix[m] for m in nm if m[:4] in ('coxa', 'cane', 'quad') or m[:2] == 'pe' and len(m) == 3]; W_[:, ab] *= 1-k*(np.abs(V[:, :1]) > .26)
            if nome in ('Cracha', 'Fivela'): W_[:] = W_.mean(0)
            t = np.sort(W_, 1)[:, -4][:, None]; W_[W_ < t] = 0; W.append(W_/W_.sum(1, keepdims=True))
        elif nome == 'Cabeca':
            q = loc(V); j = sm(-.04, -.115, q[:, 2]-.35*np.maximum(q[:, 1]+.02, 0))*sm(.055, .01, q[:, 1]); pn = sm(.03, .1, q[:, 1])*sm(-.03, -.09, q[:, 2]); w = np.zeros((len(V), len(nm)), np.float32); w[:, ix['mandibula']] = j; w[:, ix['pescoco2']] = pn*(1-j); w[:, ix['cabeca']] = 1-w.sum(1); W.append(w)
        elif nome == 'Dentes': w = rig('cabeca', len(V)); k = c.arcada == 0; w[k] = 0; w[k, ix['mandibula']] = 1; W.append(w)
        elif nome.endswith('Garganta'): W.append(rig('dedosgarganta', len(V)))
        elif nome == 'Globo': W.append(rig('cabeca', len(V)))
        else: W.append(rig('raiz', len(V)))
    return W
def matrizes(B, pose, raiz=(0, 0, 0)):               # pose[nome] = (R 3x3, desloc) em eixos do mundo, no pivo
    M = {}
    for n, (pai, piv, _) in B.items():
        R, t = pose.get(n, (np.eye(3), (0, 0, 0))); m = np.eye(4); m[:3, :3] = R; m[:3, 3] = A(*piv)-R@A(*piv)+A(*t); M[n] = m if pai is None else M[pai]@m
    M0 = np.eye(4); M0[:3, 3] = raiz; return np.stack([M0@M[n] for n in B])
def posar(V, N, w, M):
    T = np.einsum('vb,bij->vij', w, M.astype(np.float32), optimize=True); return np.einsum('vij,vj->vi', T[:, :3, :3], V)+T[:, :3, 3], un(np.einsum('vij,vj->vi', T[:, :3, :3], N))
def membro(P, B, pai, nomes, alvo, giro, dobra=-1):
    """cinematica inversa no plano YZ: dobra dois ossos para o terceiro chegar em alvo (y, z); dobra -1 joga a junta para -Y; giro = inclinacao final"""
    M = matrizes(B, P); Rq = M[list(B).index(pai)]; h = (Rq@np.r_[B[nomes[0]][1], 1])[1:3]; a, b, c = (np.array(B[k][1], float) for k in nomes); u, v = (b-a)[1:], (c-b)[1:]; l1, l2 = ln(u), ln(v); g = np.degrees; O = (0, 0, 0)
    d = np.array(alvo)-h; r = np.clip(ln(d), abs(l1-l2)+.01, (l1+l2)*.997); base = np.arctan2(d[1], d[0]); t1 = base+dobra*np.arccos(np.clip((l1*l1+r*r-l2*l2)/(2*l1*r), -1, 1))
    j = h+l1*np.array([np.cos(t1), np.sin(t1)]); p = h+r*np.array([np.cos(base), np.sin(base)]); t2 = np.arctan2(*(p-j)[::-1]); G1 = rot('x', g(t1-np.arctan2(u[1], u[0]))); G2 = rot('x', g(t2-np.arctan2(v[1], v[0])))
    P[nomes[0]] = (Rq[:3, :3].T@G1, O); P[nomes[1]] = (G1.T@G2, O); P[nomes[2]] = (G2.T@rot('x', giro), O)
def girocab(rx=0, ry=0, rz=0): return RH@(rot('y', ry)@rot('z', rz)@rot('x', rx))@RH.T
def cabelo(H_, M, B):                               # raiz segue o osso; o resto do fio pende pela gravidade
    ix = {n: i for i, n in enumerate(B)}; o = []; nb = 5*10; ns = 3*8; nh = len(H_)-nb-ns
    for a, b, n, osso, solto in ((0, nh, 12, 'cabeca', .75), (nh, nh+nb, 10, 'mandibula', 1.), (nh+nb, len(H_), 8, 'mandibula', 0.)):
        m = M[ix[osso]].astype(np.float32); h = H_[a:b].copy().reshape(-1, n, 11); r0 = h[:, :1, :3].copy(); R = m[:3, :3]; q = np.linspace(0, 1, n+1)[None, :, None]**.6*solto
        for c0, fatia in ((0, slice(0, n)), (3, slice(1, n+1))): d = h[..., c0:c0+3]-r0; k = q[:, fatia]; h[..., c0:c0+3] = r0@R.T+m[:3, 3]+(d@R.T)*(1-k)+d*k
        o.append(h.reshape(-1, 11))
    return np.concatenate(o)
if __name__ == '__main__':
    import cv2
    E.Q = 1.4; c = fiscal(np.random.default_rng(2)); B = ossos(); W = pesos(c, B); im = []
    for mand, cab, gar in ((-23, (0, 0, 0), (0, .06, 0)), (6, (4, 14, 0), (0, 0, 0))):
        d = Cena(); M = matrizes(B, {'mandibula': (girocab(rx=mand), (0, 0, 0)), 'cabeca': (girocab(*cab), (0, 0, 0)), 'dedosgarganta': (np.eye(3), gar)})
        for (n, V, F, N, C, m), w in zip(c.p, W):
            if mand < -10 and 'Garganta' in n: continue
            v, nn = posar(V, N, w, M); d.add(n, v, F, C, m, nn)
        d.h = [cabelo(c.h[0], M, B)]
        im.append(tone(render(d, 640, 780, 14, (.05, -1.5, 1.42), (.0, -.43, 1.6), 24, [(.28, -1.75, .85, .07, 2.6, 2.1, 1.6), (.75, .95, 2.2, .1, 13, .9, .6), (-.95, .7, 2.1, .1, 9, .6, .5), (-.7, -.9, 2.5, .15, .5, .8, 1.3)], sky=(.004, .001, .001, .03, .004, .004), fog=.05), 1.4))
    cv2.imwrite(sys.argv[1], np.hstack(im)[..., ::-1])
