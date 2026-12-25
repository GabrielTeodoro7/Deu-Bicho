"""Oficina das criaturas do HappyMart: malha, pesos, cinematica, molas, conferencia e GLB. Cada criatura mora em m_<nome>.py.
python3 m_vigia.py saida.glb 1        o numero e o voxel: 1 e o final, 2 e rascunho.  Slots iguais aos do Fiscal: carne dente olho luz molhado tecido couro papel"""
import sys, bisect
from fiscal import *
from esqueleto import matrizes
from exportar_fiscal import pele as grava
from golpe import fisica
from titulo import ler
O = (0, 0, 0); FPS = 30; LADOS = ((1, 'E'), (-1, 'D')); SLOTS = ('carne', 'dente', 'olho', 'luz', 'molhado', 'tecido', 'couro', 'papel')
def R(x=0, y=0, z=0): return rot('z', z)@rot('y', y)@rot('x', x)
def t3(v): return tuple(float(x) for x in v)
def suave(k): k = np.clip(k, 0, 1); return k*k*(3-2*k)
# ---- malha barata
def cxr(c, h, r=.004, Q=None):                      # caixa chanfrada, 44 triangulos, faces retas
    h = A(*h); r = min(r, float(h.min())*.6); P = {}; s = [(i, j, k) for i in (-1, 1) for j in (-1, 1) for k in (-1, 1)]; T = []
    for q in s:
        for a in range(3): v = A(*q)*(h-r); v[a] = q[a]*h[a]; P[q, a] = v
    fl = lambda q, a: tuple(-x if i == a else x for i, x in enumerate(q))
    for a in range(3):
        b, c_ = (a+1) % 3, (a+2) % 3
        for e in (-1, 1): q = [None]*3; q[a] = e; L = [tuple(e if i == a else (u if i == b else w) for i in range(3)) for u, w in ((-1, -1), (1, -1), (1, 1), (-1, 1))]; T.append([P[k, a] for k in L])
    for q in s:
        T.append([P[q, 0], P[q, 1], P[q, 2]])
        for a in range(3):
            if q[a] < 0: b, c_ = (a+1) % 3, (a+2) % 3; w = fl(q, a); T.append([P[q, b], P[w, b], P[w, c_], P[q, c_]])
    V = []; F = []
    for t in T:
        t = np.array(t); n = np.cross(t[1]-t[0], t[2]-t[0]); t = t if n@t.mean(0) > 0 else t[::-1]; k = len(V); V += list(t); F += [(k, k+i, k+i+1) for i in range(1, len(t)-1)]
    V = np.array(V, np.float32); V = V if Q is None else V@np.asarray(Q, np.float32).T; return V+A(*c), np.array(F)
def torno(perfil, n=24, Q=None, o=O):                # solido de revolucao em volta de Z: [(raio, altura)]
    t = np.linspace(0, 2*np.pi, n, endpoint=False); V = np.concatenate([np.stack([r*np.cos(t), r*np.sin(t), 0*t+z], 1) for r, z in perfil]); i = (np.arange(len(perfil)-1)[:, None]*n+np.arange(n)).ravel(); j = (np.arange(len(perfil)-1)[:, None]*n+(np.arange(n)+1) % n).ravel(); F = np.r_[np.c_[i, j, j+n], np.c_[i, j+n, i+n]]
    V = V if Q is None else V@np.asarray(Q).T; return (V+A(*o)).astype(np.float32), F
def bola(o, r, Q=None, n=14, m=9): a = np.linspace(0, np.pi, m); V, F = torno([(max(np.sin(x), 1e-4), -np.cos(x)) for x in a], n); V = V*A(*(r if np.ndim(r) else (r,)*3)); return (V if Q is None else V@np.asarray(Q, np.float32).T)+A(*o), F
def curva(pts, n): pts = np.float64(pts); s = np.r_[0, np.cumsum(ln(np.diff(pts, axis=0)))]; return CubicSpline(s, pts)(np.linspace(0, s[-1], n)).astype(np.float32)
def fita(P, N, larg, esp=.0012):                     # papel, correia, esteira: faixa com verso
    T = un(np.gradient(P, axis=0)); S = un(np.cross(T, N)); w = np.broadcast_to(larg, len(P))[:, None]; V = np.stack([P-S*w, P+S*w], 1).reshape(-1, 3); i = np.arange(len(P)-1)*2; F = np.r_[np.c_[i, i+1, i+3], np.c_[i, i+3, i+2]]; n = np.repeat(N, 2, 0)
    if (np.cross(V[F[:, 1]]-V[F[:, 0]], V[F[:, 2]]-V[F[:, 0]])*n[F[:, 0]]).sum() < 0: F = F[:, ::-1]
    return np.r_[V+n*esp, V-n*esp].astype(np.float32), np.r_[F, F[:, ::-1]+len(V)], np.r_[n, -n].astype(np.float32)
def letras(t, L, alt=26, fonte='Anton'):              # palavra em retangulos, no plano XZ virada para -Y, largura L, centro na origem
    from PIL import Image, ImageDraw, ImageFont; import glob
    fs = sorted(glob.glob('/usr/share/fonts/**/*.[ot]tf', recursive=True), key=lambda x: (fonte not in x, 'Bold' not in x, 'Condensed' not in x, 'Italic' in x, len(x))); f = ImageFont.truetype(fs[0], alt*4); x0, y0, x1, y1 = f.getbbox(t); im = Image.new('L', (x1-x0+8, y1-y0+8)); ImageDraw.Draw(im).text((4-x0, 4-y0), t, fill=255, font=f); w, h = im.width//4+1, im.height//4+1; m = np.array(im.resize((w, h), Image.LANCZOS)) > 110; ret = []; vivo = {}
    for y in range(h+1):
        r = np.flatnonzero(np.diff(np.r_[0, m[y].astype(int), 0])) if y < h else np.zeros(0, int); novo = {}
        for a, b in r.reshape(-1, 2): novo[(a, b)] = vivo.pop((a, b), y)
        ret += [(a, b, q, y) for (a, b), q in vivo.items()]; vivo = novo
    s = L/w; V, F = join([(np.float32([(a*s-L/2, 0, (h/2-d)*s), (b*s-L/2, 0, (h/2-d)*s), (b*s-L/2, 0, (h/2-c)*s), (a*s-L/2, 0, (h/2-c)*s)]), np.array([(0, 1, 2), (0, 2, 3)])) for a, b, c, d in ret]); return V, F
# ---- cor
def tinta(a, b, f=9, suj='120f0f', q=.6):             # duas tintas em mancha e sujeira escorrida
    a, b, suj = srgb(a), srgb(b), srgb(suj); return lambda V, N: mix(mix(a, b, sm(-.7, 1.2, noise(V, f)+.4*noise(V, f*4))), suj, q*sm(.3, 1.6, noise(V*A(1, 1, .3)+3, f*1.6)))
FERRO = tinta('5a5f66', '3a3432', 12, '4a2414', .75); CROMO = tinta('9a9fa4', '6b6c70', 14, '4a2a1a', .5); PRETO = tinta('17181b', '0c0c0e', 20, '2a2622', .3); PELE_ = tinta('8a7a6e', '6a5f5e', 9, '3c2f33', .5); DENTE = tinta('b09a62', '86703c', 60, '2c1a10', .7)
class Bicho:
    def __init__(s, nome): s.nome, s.c, s.W, s.B = nome, Cena(), [], {}; s.polo = {}; s.limpo = set()
    def osso(s, n, pai, piv, ponta): assert pai is None or pai in s.B, pai; s.B[n] = (pai, t3(piv), t3(ponta)); return s
    def add(s, V, F, cor, mat, peso, N=None):         # peso: nome do osso, lista de ossos (distancia) ou funcao V -> {osso: peso}
        assert mat in SLOTS, mat; V = np.asarray(V, np.float32); F = np.asarray(F); N = normals(V, F) if N is None else N; k = cor(V, N) if callable(cor) else srgb(cor) if isinstance(cor, str) else cor; s.c.add(mat, V, F, k, mat, N); s.W.append((peso, len(V))); return s
    def sdf(s, f, lo, hi, vox, tris, cor, mat, peso, fundo=0.): V, F, N = esculpir(f, lo, hi, vox, tris); k = cor(V, N); k = mix(k, k*.12, fundo*sm(.1, .9, np.clip(oco(f, V, N, .012)*.7+oco(f, V, N, .03)*.4, 0, 1.2))) if fundo else k; return s.add(V, F, k, mat, peso, N)
    def pesos(s):
        nm = list(s.B); ix = {n: i for i, n in enumerate(nm)}; o = []
        for (peso, k), p in zip(s.W, s.c.p):
            V = p[1]; W = np.zeros((k, len(nm)), np.float32)
            if isinstance(peso, str): W[:, ix[peso]] = 1
            elif callable(peso):
                for n, w in peso(V).items(): W[:, ix[n]] += w
            else:
                for n in peso: W[:, ix[n]] = np.maximum(cone(V, s.B[n][1], s.B[n][2], 0, 0), 2e-3)**-5.
            W = np.maximum(W, 0); W[W.sum(1) < 1e-9, 0] = 1; W[W < np.sort(W, 1)[:, -4][:, None]] = 0; o.append(W/W.sum(1, keepdims=True))
        return o
    def sombra(s, raio=.07, forca=.75):               # escurece onde ha outra coisa perto na frente do ponto: dobra, fundo, encontro de pecas
        P = np.concatenate([p[1] for p in s.c.p if p[5] != 'luz']); T = cKDTree(P); i = 0
        for j, (n, V, F, N, C, m) in enumerate(s.c.p):
            if m == 'luz' or j in s.limpo: continue
            d, q = T.query(V+N*raio*.35, 24, distance_upper_bound=raio, workers=-1); ok = np.isfinite(d); r = P[np.where(ok, q, 0)]-V[:, None]; e = ln(r)+1e-6; c = np.where(ok, np.clip((r*N[:, None]).sum(-1)/e, 0, 1)*np.clip(1-e/raio, 0, 1)*(e > .003), 0); a = np.clip(c.sum(1)/5, 0, 1); s.c.p[j] = (n, V, F, N, (C*(1-forca*a)[:, None]).astype(np.float32), m)
    # ---- pose
    def onde(s, P, n, p=None): M = matrizes(s.B, P)[list(s.B).index(n)]; return (M@np.r_[np.float64(s.B[n][1] if p is None else p), 1])[:3]
    def giro(s, P, n): return matrizes(s.B, P)[list(s.B).index(n)][:3, :3]
    def ik(s, P, nomes, alvo, polo, fim=None):        # dois ossos no espaco; polo = para onde a junta aponta; fim = giro do terceiro osso no mundo
        B = s.B; a, b, c = (np.float64(B[n][1]) for n in nomes); pai = B[nomes[0]][0]; M = matrizes(B, P)[list(B).index(pai)]; G = M[:3, :3]; h = (M@np.r_[a, 1])[:3]; u, v = b-a, c-b; l1, l2 = ln(u), ln(v); d = np.float64(alvo)-h; r = np.clip(ln(d), abs(l1-l2)+.01, (l1+l2)*.998); d = d/(ln(d)+1e-9); f = np.float64(polo); f = f-(f@d)*d; f = f/(ln(f)+1e-9)
        x = (l1*l1+r*r-l2*l2)/(2*l1*r); j = l1*(x*d+np.sqrt(max(1-x*x, 0))*f); e = r*d; p0 = np.float64(s.polo.get(nomes[0], (0, -1, 0))); q = lambda y, w: (lambda i: np.stack([i, (g := un((w-(w@i)*i)[None])[0]), np.cross(i, g)], 1))(un(y[None])[0])
        G1 = q(j, f)@q(u, p0).T; G2 = q(e-j, f)@q(v, p0).T; P[nomes[0]] = (G.T@G1, O); P[nomes[1]] = (G1.T@G2, O); P[nomes[2]] = (G2.T@fim if fim is not None else np.eye(3), P.get(nomes[2], (0, O))[1])
    def mundo_(s, P, n, G, k=1.): P[n] = (s.giro(P, s.B[n][0]).T@G, P.get(n, (0, O))[1])   # orienta um osso no mundo
def passada(t, L, ap, alto, bico=24, planta=-8):       # pe de um ciclo: (y, z, giro). L = metros percorridos no apoio
    q = t % 1
    if q < ap: k = q/ap; return L*(k-.5), 0., float(np.interp(k, [0, .15, .65, 1], [planta, 0, 0, bico]))
    k = (q-ap)/(1-ap); return L*(.5-suave(k)), alto*np.sin(np.pi*k**.85), float(np.interp(k, [0, .5, 1], [bico, bico*.4, planta]))
def molas(ks, n, laco=False):                         # chaves [(quadro, pose)] -> n+1 poses com atraso e sobra; laco roda tres voltas e devolve a ultima
    if not laco: return fisica(ks, n, FPS)
    L = [(f+n*v, p) for v in range(3) for f, p in ks if f < n]+[(3*n, ks[0][1])]; o = fisica(L+[(4*n, ks[0][1])], 3*n, FPS)[2*n:]; o[-1] = o[0]; return o
def escala(ps, d):                                    # {osso: [(quadro, escala)]}; some em .002
    for f, (P, _) in enumerate(ps): P['_esc'] = {n: max(.002, float(trilho(f, [(q, (v,)) for q, v in ks])[0])) for n, ks in d.items()}
    return ps
def dente(b, lat, nr, s, w, h, esp=.35, n=12, ponta=.55):   # dente de gente: aneis superelipticos. s = +1 cresce para +Z
    an = np.linspace(0, 2*np.pi, n+1)[:-1]; b, lat, nr = A(*b), A(*lat), A(*nr); pf = ((-.25, .70, .9), (.08, .86, 1), (.45, 1., 1), (.80, .55+.45*ponta, .72), (.95, .30+.60*ponta, .45), (1, .12+.5*ponta, .2)); V = np.concatenate([b+A(0, 0, s*h*q)+lat*(w*a*np.sign(np.cos(an))*np.abs(np.cos(an))**.7)[:, None]+nr*(w*esp*2*d*np.sign(np.sin(an))*np.abs(np.sin(an))**.8)[:, None] for q, a, d in pf]+[(b+A(0, 0, s*h))[None]]); q = np.arange(n); z = (q+1) % n
    F = np.concatenate([np.r_[np.c_[a*n+q, a*n+z, a*n+n+z], np.c_[a*n+q, a*n+n+z, a*n+n+q]] for a in range(5)]+[np.c_[5*n+q, 5*n+z, 0*q+6*n]]); f = V[F].astype(np.float64); return V.astype(np.float32), F if np.einsum('ij,ij->i', f[:, 0]-b, np.cross(f[:, 1]-b, f[:, 2]-b)).sum() > 0 else F[:, ::-1]
def mira(de, para):                                   # menor giro que leva uma direcao na outra
    a, b = (un(np.float64(v)[None])[0] for v in (de, para)); e = np.cross(a, b); s = ln(e)
    if s < 1e-6: return np.eye(3) if a@b > 0 else rodr(un(np.cross(a, (.3, .9, .1))[None])[0], np.pi)
    return rodr(e/s, np.arctan2(s, a@b))
class Mao:                                           # d = para onde os dedos vao, lat = do dedo minimo para o polegar, cur = para onde a palma olha
    def __init__(s, w, d, lat, cur, k=1., L=.105, r=.0125, larg=.026, n=4, garra=0.):
        s.w, s.d, s.lat, s.cur, s.k, s.r = A(*w), un(A(*d)), un(A(*lat)), un(A(*cur)), k, r*k; s.D = []; s.palma = s.w+s.d*.10*k
        for i in range(n): o = (n-1)/2-i; a = s.palma+s.lat*o*larg*k-s.d*.010*abs(o)*k; e = un(s.d+s.lat*o*.09); l = L*k*(1.12-.10*abs(o-.3)); m = a+e*l*.55+s.cur*.004*k; s.D.append((a, m, m+un(e+s.cur*.18)*l*.62))
        a = s.w+s.d*.030*k+s.lat*.028*k; m = a+un(s.d*.7+s.lat*.8+s.cur*.25)*.062*k; s.D.append((a, m, m+un(s.d+s.lat*.25+s.cur*.25)*.055*k)); s.garra = garra
    def ossos(s, b, pai, l): [b.osso('dedo%d%s1' % (i, l), pai, a, m).osso('dedo%d%s2' % (i, l), 'dedo%d%s1' % (i, l), m, t) for i, (a, m, t) in enumerate(s.D)]; return s.nomes(l)
    def nomes(s, l): return ['dedo%d%s%d' % (i, l, k) for i in range(len(s.D)) for k in (1, 2)]
    def sdf(s, p):
        k, r = s.k, s.r; d = path(p, [s.w-s.d*.01*k, s.w+s.d*.03*k, s.palma-s.d*.02*k], [.020*k, .024*k, .027*k], .02)
        for i, (a, m, t) in enumerate(s.D[:-1]): d = smin(d, cone(p, s.w+(a-s.palma)*.45, a, r*1.0, r*1.25), .014*k); d = smin(d, sph(p, a-s.cur*.003*k, r*1.32), .008*k); d = smin(d, path(p, [a, m, t], [r, r*.92, r*.72], .004), .006*k); d = smin(d, sph(p, m-s.cur*.002*k, r*1.16), .006*k)
        a, m, t = s.D[-1]; d = smin(d, path(p, [s.w+s.d*.01*k, a, m, t], [r*1.3, r*1.45, r*1.1, r*.8], .008), .012*k); return d
    def unhas(s): return join([tube([t-un(t-m)*s.r*.9-s.cur*s.r*.35, t-s.cur*s.r*.30+un(t-m)*s.r*.4, t+un(t-m)*(s.r*1.1+s.garra)+s.cur*s.garra*.35], [s.r*.55, s.r*.60, s.r*.12], 7) for a, m, t in s.D])
    def fecha(s, P, l, g, g2=None, leque=0):          # positivo fecha
        ax = np.cross(s.d, s.cur); n = len(s.D)-1
        for i in range(n+1): h = g*(1-.07*i) if i < n else g*.55; P['dedo%d%s1' % (i, l)] = (rodr(ax, np.radians(h))@rodr(s.cur, np.radians(leque*(i-(n-1)/2)*(i < n))), O); P['dedo%d%s2' % (i, l)] = (rodr(ax, np.radians(h if g2 is None else g2)), O)
        return P
def trilho(f, ks):                                    # caminho de um pe: [(quadro, valor)], suaviza e levanta no meio do passo
    x = [k for k, _ in ks]; i = min(max(bisect.bisect_right(x, f)-1, 0), len(x)-2); k = suave((f-x[i])/(x[i+1]-x[i])); a, b = np.float64(ks[i][1]), np.float64(ks[i+1][1]); v = a*(1-k)+b*k
    if len(v) > 2: v[2] += min(.12, .45*ln((b-a)[:2]))*np.sin(np.pi*k)
    return v
def cadeia(ps, B, nomes, rig=60., am=5., peso=.6, grav=(0, 0, -1), voltas=1):
    """pendulos em fila (gravata, fios, franja): cada osso persegue o balanco do pai e a gravidade, com inercia. Roda depois da pose pronta."""
    ix = list(B).index; n = len(ps); fecha = all(np.abs(np.float64(ps[0][0].get(k, (np.eye(3),))[0])-ps[-1][0].get(k, (np.eye(3),))[0]).max() < 1e-6 for k in ps[0][0]); W = [matrizes(B, P, r) for P, r in ps]; g = np.float64(grav); rep = [un((np.float64(B[k][2])-B[k][1])[None])[0] for k in nomes]; pai0 = ix(B[nomes[0]][0]); d = [W[0][pai0][:3, :3]@r for r in rep]; v = [np.zeros(3) for _ in nomes]; ant = (W[0][pai0]@np.r_[np.float64(B[nomes[0]][1]), 1])[:3]; va = np.zeros(3); ordem = list(range(n-1))*3+[n-1] if fecha and n > 2 else [0]*20+list(range(n)); S = []
    for f in ordem:
        G = W[f][pai0][:3, :3]; p = (W[f][pai0]@np.r_[np.float64(B[nomes[0]][1]), 1])[:3]; vel = (p-ant)*FPS; ac = np.clip((vel-va)*FPS, -40, 40); ant, va = p, vel; Gp = G
        for i, k in enumerate(nomes):
            dur = Gp@rep[i]; al = un((dur*(1-peso)+g*peso-ac*.018*(i+1)**.5)[None])[0]; h = 1/FPS/4
            for _ in range(4): v[i] += ((al-d[i])*rig/(1+.35*i)-v[i]*am)*h; d[i] = un((d[i]+v[i]*h)[None])[0]
            e = np.cross(dur, d[i]); s_ = ln(e); Q = np.eye(3) if s_ < 1e-7 else rodr(e/s_, np.arctan2(s_, dur@d[i])); Gn = Q@Gp; S.append((f, k, Gp.T@Gn)); Gp = Gn
    for f, k, m in S[-n*len(nomes):]: ps[f][0][k] = (m, ps[f][0].get(k, (0, O))[1])
    if fecha and n > 2:                               # o fim encosta no comeco sem estalo
        for k in nomes: ps[-1][0][k] = ps[0][0][k]
        for j in range(1, 5):
            for k in nomes: a, b = ps[-1-j][0][k][0], ps[0][0][k][0]; m = a*(1-.5/j)+b*(.5/j); u, _, w = np.linalg.svd(m); ps[-1-j][0][k] = (u@w, ps[-1-j][0][k][1])
    return ps
def rodr(e, a): K = np.array([(0, -e[2], e[1]), (e[2], 0, -e[0]), (-e[1], e[0], 0)]); return np.eye(3)+np.sin(a)*K+(1-np.cos(a))*K@K
NOMES = ('Parado', 'Andar', 'Correr', 'Aviso', 'Susto', 'Pegar', 'Procurar'); LACOS = ('Parado', 'Andar', 'Correr', 'Procurar')
def fecha(b, clipes, saida, limite=60000):            # confere e grava
    assert [n for n, _ in clipes] == list(NOMES); b.sombra(); W = b.pesos(); d = Cena(); w = []; esp = {}
    for m in dict.fromkeys(p[5] for p in b.c.p): g = [i for i, p in enumerate(b.c.p) if p[5] == m]; V, F = join([b.c.p[i][1:3] for i in g]); d.add(m, V, F, np.concatenate([b.c.p[i][4] for i in g]), m, np.concatenate([b.c.p[i][3] for i in g])); w.append(np.concatenate([W[i] for i in g]))
    tris = sum(len(p[2]) for p in d.p); assert tris <= limite, tris
    for p, x in zip(d.p, w): assert p[2].min() >= 0 and p[2].max() < len(p[1]) and np.abs(x.sum(1)-1).max() < 1e-4 and np.isfinite(p[1]).all() and np.isfinite(p[3]).all()
    VS = np.concatenate([p[1][::9] for p in d.p]); WS = np.concatenate([x[::9] for x in w])
    for n, ps in clipes:
        M = np.stack([matrizes(b.B, P, r) for P, r in ps]); z = np.stack([(np.einsum('vb,bij->vij', WS, m, optimize=True)[:, :3]*np.c_[VS, np.ones(len(VS))][:, None]).sum(-1) for m in M]); v = ln(np.diff(z, axis=0)).max(1); nn = list(b.B); pior = int(np.argmax(v)); volta = np.abs(z[0]-z[-1]).max(); print('%-9s %3d q  chao %.3f  alto %.2f  frente %.2f  maior passo %.2f m/quadro @%d  volta %.4f' % (n, len(ps), z[..., 2].min(), z[..., 2].max(), z[..., 1].min(), v[pior], pior, volta)); assert n not in LACOS or volta < 1e-3, (n, volta)
    for n, ps in clipes:                              # pele esticada = peso errado
        for f in range(0, len(ps), 6):
            M = np.stack(matrizes(b.B, *ps[f]))
            for p, x in zip(d.p, w):
                v = (np.einsum('vb,bij->vij', x, M, optimize=True)[:, :3]*np.c_[p[1], np.ones(len(p[1]))][:, None]).sum(-1); e = p[2][:, :2]; l1, l0 = ln(v[e[:, 0]]-v[e[:, 1]]), ln(p[1][e[:, 0]]-p[1][e[:, 1]]); r = l1 > .06+2.5*l0
                if r.any(): print('ESTICA', n, f, p[5], int(r.sum()), 'max %.2f' % l1.max(), p[1][e[r]].reshape(-1, 3).mean(0).round(2))
    grava(saida, b.nome, d, w, b.B, [(n, FPS, ps, 'LINEAR') for n, ps in clipes])
