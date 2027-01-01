"""Base de escultura: campos de distancia -> malha (marching cubes), pelo fio a fio, ponte com o tracador em C."""
import numpy as np, ctypes, os, subprocess
from pathlib import Path
from scipy.ndimage import gaussian_filter, map_coordinates
from scipy.spatial import cKDTree
from skimage.measure import marching_cubes
A = lambda *x: np.array(x, np.float32)
def srgb(h, k=1.): return (np.array([int(h[i:i+2], 16) for i in (0, 2, 4)], np.float32)/255)**2.2*k
def ln(v): return np.sqrt((v*v).sum(-1))
def un(v): return v/(ln(v)[..., None]+1e-12)
def rot(ax, deg):
    a = np.radians(deg); c, s = np.cos(a), np.sin(a); i, j = {'x': (1, 2), 'y': (2, 0), 'z': (0, 1)}[ax]
    m = np.eye(3, dtype=np.float32); m[i, i] = m[j, j] = c; m[i, j] = -s; m[j, i] = s; return m
def ell(p, c, r, R=None):
    q = p-A(*c); q = q if R is None else q@R; r = A(*r); a = ln(q/r); return a*(a-1)/(ln(q/(r*r))+1e-6)
def sph(p, c, r): return ln(p-A(*c))-r
def cone(p, a, b, ra, rb):
    a, b = A(*a), A(*b); e = b-a; h = np.clip(((p-a)@e)/(e@e), 0, 1); return ln(p-a-h[..., None]*e)-(ra+(rb-ra)*h)
def path(p, pts, rs, k=.01):
    d = None
    for i in range(len(pts)-1):
        c = cone(p, pts[i], pts[i+1], rs[i], rs[i+1]); d = c if d is None else smin(d, c, k)
    return d
def box(p, c, h, r=.01, R=None):
    q = p-A(*c); q = q if R is None else q@R; q = np.abs(q)-A(*h)+r; return ln(np.maximum(q, 0))+np.minimum(q.max(-1), 0)-r
def smin(a, b, k): h = np.maximum(k-np.abs(a-b), 0)/k; return np.minimum(a, b)-h*h*k*.25
def smax(a, b, k): return -smin(-a, -b, k)
def mir(p): q = p.copy(); q[..., 0] = np.abs(q[..., 0]); return q
_n = np.random.default_rng(5).normal(size=(64, 64, 64)).astype(np.float32); _n = gaussian_filter(_n, 1.2, mode='wrap'); _n /= _n.std()
def noise(p, f): return map_coordinates(_n, np.moveaxis(p*f, -1, 0), order=1, mode='grid-wrap')
def sm(a, b, x): t = np.clip((x-a)/(b-a), 0, 1); return t*t*(3-2*t)
def mix(a, b, t): return a+(b-a)*np.asarray(t)[..., None]
Q = 1.
def sculpt(f, lo, hi, vox):
    vox *= Q; lo, hi = A(*lo), A(*hi); n = np.ceil((hi-lo)/vox).astype(int)+1
    out = np.empty(n, np.float32); y, z = np.meshgrid(lo[1]+vox*np.arange(n[1]), lo[2]+vox*np.arange(n[2]), indexing='ij')
    for i in range(0, n[0], 8):
        xs = lo[0]+vox*np.arange(i, min(i+8, n[0])); p = np.empty((len(xs),)+y.shape+(3,), np.float32)
        p[..., 0] = xs[:, None, None]; p[..., 1] = y; p[..., 2] = z; out[i:i+len(xs)] = f(p)
    V, F, _, _ = marching_cubes(out, 0, allow_degenerate=False); return (V*vox+lo).astype(np.float32), F.astype(np.int32)
def normals(V, F):
    n = np.cross(V[F[:, 1]]-V[F[:, 0]], V[F[:, 2]]-V[F[:, 0]]); N = np.zeros_like(V)
    for k in range(3): 
        for a in range(3): N[:, a] += np.bincount(F[:, k], n[:, a], len(V))
    return un(N).astype(np.float32)
def grad(f, p, e=1e-3): return un(np.stack([f(p+e*np.eye(3, dtype=np.float32)[i])-f(p-e*np.eye(3, dtype=np.float32)[i]) for i in range(3)], -1))
MATS = dict(pele=(.7, .03, 0, 0, 0), tecido=(.95, .02, 0, 0, 2), olho=(.06, .045, 0, 0, 0), nariz=(.24, .05, 0, 0, 3), boca=(.3, .04, 0, 0, 0), dente=(.22, .05, 0, 0, 0),
    couro=(.5, .045, 0, 0, 3), metal=(.38, .3, .55, 0, 0), luz=(1, 0, 0, 1, 0), piso=(.3, .05, 0, 0, 1), plastico=(.35, .045, 0, 0, 0), papel=(.75, .03, 0, 0, 0), lata=(.2, .08, 0, 0, 0), carne=(.36, .045, 0, 0, 4), molhado=(.12, .05, 0, 0, 0))
MI = {k: i for i, k in enumerate(MATS)}
def cavidade(V, F, N, it=3):                       # >0 em dobras, <0 em saliencias; medida em varias escalas
    from scipy.sparse import coo_matrix
    n = len(V); e = np.concatenate([F[:, [0, 1]], F[:, [1, 2]], F[:, [2, 0]]]); M_ = coo_matrix((np.ones(len(e)*2), (np.r_[e[:, 0], e[:, 1]], np.r_[e[:, 1], e[:, 0]])), (n, n)).tocsr(); g = np.asarray(M_.sum(1)).ravel()[:, None]+1e-9
    P = V.astype(np.float64)
    for _ in range(it): P = M_@P/g
    return ((P-V)*N).sum(1).astype(np.float32)
class Cena:
    tex = None                                         # atlas RGB uint8 usado pelas pecas com uv
    def __init__(s): s.p = []; s.h = []; s.uv = {}
    def add(s, nome, V, F, cor, mat, N=None, uv=None):
        if uv is not None: s.uv[len(s.p)] = np.asarray(uv, np.float32)
        N = normals(V, F) if N is None else N; cor = np.broadcast_to(np.asarray(cor, np.float32), V.shape).copy(); s.p.append((nome, V.astype(np.float32), F.astype(np.int32), N.astype(np.float32), cor, mat)); return V, F, N
    def pack(s):
        o = 0; V = []; F = []; N = []; C = []; M = []
        for _, v, f, n, c, m in s.p: V.append(v); F.append(f+o); N.append(n); C.append(np.asarray(c, np.float32)); M.append(np.full(len(f), MI[m], np.int32)); o += len(v)
        H = np.concatenate(s.h) if s.h else np.zeros((0, 11), np.float32)
        return [np.ascontiguousarray(np.concatenate(x)) for x in (V, N, C, F, M)]+[np.ascontiguousarray(H.astype(np.float32))]
def fur(rng, V, F, dens, length, flow, color, lift=.35, r=.0006, clump=.45, csize=.012, seg=4, frizz=.12, tipc=None, bad=None):
    """dens: fios/m2 (array por vertice ou escalar). length/flow/color: funcoes de ponto."""
    a, b, c = V[F[:, 0]], V[F[:, 1]], V[F[:, 2]]; ar = .5*ln(np.cross(b-a, c-a)); n = int(ar.sum()*dens)
    i = rng.choice(len(F), n, p=ar/ar.sum()); u = np.sqrt(rng.random(n))[:, None]; w = rng.random(n)[:, None]
    P = ((1-u)*a[i]+u*(1-w)*b[i]+u*w*c[i]).astype(np.float32); NN = normals(V, F); Nn = un((1-u)*NN[F[i, 0]]+u*(1-w)*NN[F[i, 1]]+u*w*NN[F[i, 2]]).astype(np.float32)
    L = length(P)*rng.uniform(.62, 1.12, n); ok = L > 5e-4
    if bad is not None: ok &= ~bad(P)
    P, Nn, L = P[ok], Nn[ok], L[ok]; n = len(P); T = flow(P, Nn); T = un(T-(T*Nn).sum(-1, keepdims=True)*Nn)
    lf = lift(P)[:, None] if callable(lift) else lift
    d = un(T*(1-lf)+Nn*lf+rng.normal(size=(n, 3))*frizz); end = un(T*(1-lf*.3)+Nn*lf*.45+A(0, 0, -.16)+rng.normal(size=(n, 3))*frizz)
    cc = P[rng.choice(n, max(8, int(n/40)), replace=False)]; _, ci = cKDTree(cc).query(P); off = cc[ci]-P; off = off*np.minimum(1, csize*2/(ln(off)+1e-6))[:, None]
    kr = (np.random.default_rng(3).random(len(cc))[ci]*.5+.5)*clump; t = np.linspace(0, 1, seg+1)[:, None, None]
    pts = P+L[:, None]*(d*(t-.5*t*t)+end*.5*t*t)*1.0+off*(kr[:, None]*t**1.6); pts = pts-Nn*0.0008
    col = color(P)*rng.uniform(.72, 1.25, n)[:, None]; tip = col if tipc is None else tipc(P, col)
    out = []
    for k in range(seg):
        t0, t1 = k/seg, (k+1)/seg; r0, r1 = r*(1-t0**2*.85), r*(1-t1**2*.85); q = .5*(t0+t1)
        out.append(np.concatenate([pts[k], pts[k+1], np.full((n, 1), r0), np.full((n, 1), r1), col*(1-q)*(.55+.45*q)+tip*q], 1))
    return np.concatenate(out).astype(np.float32)
_so = None
def lib():
    global _so
    if _so is None:
        src = Path(__file__).with_name('trace.c'); so = Path(os.environ.get('TRACE_SO', '/tmp/deubicho_trace.so'))
        if not so.exists() or so.stat().st_mtime < src.stat().st_mtime: subprocess.run(['gcc', '-O3', '-march=native', '-ffast-math', '-fopenmp', '-shared', '-fPIC', str(src), '-o', str(so), '-lm'], check=True)
        _so = ctypes.CDLL(str(so))
    return _so
def render(cena, w, h, spp, eye, at, fov, luzes, sky=(.004, .005, .009, .01, .01, .02), ap=0, foco=1., fog=0., depth=5, seed=1):
    V, N, C, F, M, H = cena.pack(); mt = np.array(list(MATS.values()), np.float32); p = lambda a: a.ctypes.data_as(ctypes.c_void_p)
    U = np.concatenate([c.uv[i] if i in c.uv else np.full((len(q[1]), 2), -1, np.float32) for c in [cena] for i, q in enumerate(c.p)]); U = np.ascontiguousarray(U.astype(np.float32)); X = None if cena.tex is None else np.ascontiguousarray(cena.tex)
    l = lib(); l.textura(p(U), None if X is None else p(X), *((0, 0) if X is None else X.shape[1::-1])); l.setup(p(V), p(N), p(C), p(F), p(M), len(F), p(H), len(H), p(mt)); img = np.zeros((h, w, 3), np.float32)
    cam = A(*eye, *at, np.tan(np.radians(fov)/2), ap, foco, fog); lz = np.array(luzes, np.float32); sk = A(*sky)
    l.render(p(img), w, h, spp, p(cam), p(lz), len(lz), p(sk), depth, seed); print('tris', len(F), 'segmentos de pelo', len(H), flush=True); return np.clip(np.nan_to_num(img, posinf=0), 0, 50)
def tone(img, ex=1., bloom=.06):
    import cv2
    x = np.maximum(img*ex, 0); b = cv2.GaussianBlur(np.minimum(np.maximum(x-1, 0), 6), (0, 0), max(x.shape)/70); x = x+bloom*b*4
    x = (x*(2.51*x+.03))/(x*(2.43*x+.59)+.14); x = np.clip(x, 0, 1)**(1/2.2); return (x*255+.5).astype(np.uint8)
