"""Esqueleto do Fiscal: ossos, pesos suaves e pose. Serve para a previa animada e para o GLB."""
from fiscal import *
import fiscal as FI
PANO = dict(F=0., E=np.pi/2, T=np.pi, D=-np.pi/2)
def ossos():
    B = {}                                         # nome: (pai, pivo, ponta)
    B['raiz'] = (None, (0, .05, 0), (0, .05, .1)); B['quadril'] = ('raiz', (0, .06, .98), (0, .12, 1.10)); B['coluna'] = ('quadril', (0, .14, 1.14), (0, .185, 1.32)); B['peito'] = ('coluna', (0, .185, 1.36), (0, .05, 1.63)); B['pescoco1'] = ('peito', (0, -.04, 1.675), (0, -.17, 1.675)); B['pescoco2'] = ('pescoco1', (0, -.20, 1.67), (.004, -.36, 1.62)); B['cabeca'] = ('pescoco2', tuple(mundo((0, .07, -.04))), tuple(mundo((0, .0, .1)))); B['mandibula'] = ('cabeca', tuple(mundo((0, .012, -.02))), tuple(mundo((0, -.1, -.18)))); B['dedosgarganta'] = ('mandibula', tuple(mundo((0, .01, -.14))), tuple(mundo((0, -.1, -.14))))
    for n, b, fr in (('E', BR_E, 0), ('D', BR_D, 1)):
        B['braco'+n] = ('peito', b[0], b[1]); B['antebraco'+n] = ('braco'+n, b[1], b[2]); w, d, palma, lat, ds = maoj(b, fr); B['mao'+n] = ('antebraco'+n, tuple(w), tuple(palma))
        for j, g in enumerate(ds): B['dedo%d%s1' % (j, n)] = ('mao'+n, tuple(g[0]), tuple(g[1])); B['dedo%d%s2' % (j, n)] = ('dedo%d%s1' % (j, n), tuple(g[1]), tuple(g[4]))
    for s, n in ((1, 'E'), (-1, 'D')): B['coxa'+n] = ('quadril', (s*.1, .04, .96), (s*.15, -.08, .56)); B['canela'+n] = ('coxa'+n, (s*.15, -.08, .55), (s*.16, .07, .06)); B['pe'+n] = ('canela'+n, (s*.16, .06, .06), (s*.17, -.18, .02))
    for n, u in PANO.items(): x, y, _ = CINT(np.float32(u)); B['pano'+n] = ('quadril', (x, y, 1.04), (x*1.2, y*1.2, .62))                                # avental: um pendulo por lado
    o = argola()[3]
    for i in range(ELO_N): z = o[2]-.010-i*ELO_P*ELOS/ELO_N; B['elo%d' % (i+1)] = ('elo%d' % i if i else 'antebracoD', (o[0], o[1], z), (o[0], o[1], z-ELO_P*ELOS/ELO_N))
    return B
def pesos(c, B):
    nm = list(B); ix = {n: i for i, n in enumerate(nm)}; W = []
    def rig(n, k): w = np.zeros((k, len(nm)), np.float32); w[:, ix[n]] = 1; return w
    for nome, V, F, N, C, m in c.p:
        if nome in ('Corpo', 'AventalPeito', 'Unhas', 'Alca'):
            W_ = np.zeros((len(V), len(nm)), np.float32); perm = [n for n in nm if n not in ('raiz', 'cabeca', 'mandibula', 'dedosgarganta') and n[:4] != 'pano' and n[:3] != 'elo' and (nome != 'Unhas' or n[:4] == 'dedo')] if nome in ('Corpo', 'Unhas') else ['quadril', 'coluna', 'peito']
            for n in perm:
                d = np.maximum(cone(V, B[n][1], B[n][2], 0, 0), 1e-3); d = d*(1.45 if n.startswith('pescoco') else .8 if n in ('peito', 'coluna') else 1); lado = V[:, 0]*(1 if n[-1] == 'E' or n[-2:-1] == 'E' else -1)
                w = d**-5.
                if ('E' in n or 'D' in n) and ('bra' in n or 'mao' in n or 'dedo' in n or 'coxa' in n or 'canela' in n or 'pe' == n[:2] and n[:3] in ('peE', 'peD')): w = w*(lado > (.02 if 'bra' in n else -.02 if n == 'antebracoD' else -.5 if n.startswith('dedo') or n.startswith('mao') else 0))
                W_[:, ix[n]] = w
            if nome == 'Corpo':                       # ossos do braco so mandam na carne do proprio braco (a mao passa rente ao quadril)
                for n, b_, fr in (('E', BR_E, 0), ('D', BR_D, 1)):
                    k = sm(.05, .008, braco(V, b_, fr))[:, None]; cb = [ix[m] for m in nm if m in ('braco'+n, 'antebraco'+n, 'mao'+n) or (m.startswith('dedo') and m[-2:-1] == n)]; W_[:, cb] *= k
                    ab = [ix[m] for m in nm if m[:4] in ('coxa', 'cane', 'quad') or m[:2] == 'pe' and len(m) == 3]; W_[:, ab] *= 1-k*(np.abs(V[:, :1]) > .26)
            t = np.sort(W_, 1)[:, -4][:, None]; W_[W_ < t] = 0; W.append(W_/W_.sum(1, keepdims=True))
        elif nome == 'Cabeca':                        # a boca e couro duro: mandibula mexe o osso, nunca o sorriso
            q = loc(V); pn = sm(.055, .125, q[:, 1]-.25*q[:, 2])*sm(.05, -.04, q[:, 2]); w = np.zeros((len(V), len(nm)), np.float32); w[:, ix['pescoco2']] = pn; w[:, ix['cabeca']] = 1-pn; W.append(w)
        elif nome in ('Dentes', 'Globo', 'Iris'): W.append(rig('cabeca', len(V)))
        elif nome == 'AventalSaia':
            w = np.zeros((len(V), len(nm)), np.float32); u, z = c.pano.T; k = sm(.02, .55, z)
            for n, a in PANO.items(): w[:, ix['pano'+n]] = np.maximum(0, np.cos(u-a))**2*k
            w[:, ix['quadril']] = 1-k; W.append(w/w.sum(1, keepdims=True))
        elif nome in ('Cos', 'Cracha'): W.append(rig('quadril', len(V)))
        elif nome == 'Algema': W.append(rig('antebracoD', len(V)))
        elif nome == 'Corrente': w = np.zeros((len(V), len(nm)), np.float32); w[np.arange(len(V)), ix['elo1']+c.osso[nome]] = 1; W.append(w)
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
