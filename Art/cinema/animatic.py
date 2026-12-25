#!/usr/bin/env python3
"""ANIMATIC da Cinematica V4: toca Art/cinema/v4.json com as malhas, os clipes e as vozes de verdade, fora da Unreal. Serve para ritmo e enquadramento, nao para acabamento.
python3 animatic.py filme saida.mp4 [quadros_por_segundo]      python3 animatic.py folha saida.jpg [plano ...]
Pastas: MODELOS (GLB e WAV) e VOZES por variavel de ambiente. Metros e eixos da Unreal no JSON; aqui dentro, os do GLB: x, altura, y."""
import ctypes, json, math, os, re, struct, subprocess, sys, wave
from pathlib import Path
import cv2, numpy as np
from scipy.spatial.transform import Rotation as Ro
AQUI = Path(__file__).resolve().parent; RAIZ = AQUI.parents[1]; MOD = Path(os.environ.get('MODELOS', '/mnt/user-data/outputs/DeuBicho/Modelos')); VOZ = Path(os.environ.get('VOZES', '/tmp/s1/wav'))
QUEM = ('Bandit', 'Chonky', 'Sneaky', 'Sparky', 'Fiscal'); CORPO = [(1.05, 1.02, 1.05), (1.16, 1.18, .97), (.97, .97, 1.06), (.90, .90, .87)]; MOLETOM = [(1, .08, .06), (.95, .55, .06), (.12, .42, .16), (.42, .16, .7)]      # AMartRaccoon::Tailor
UMAVEZ = set('Joelhos Congelar OlharTras AbrirPorta MaoCentro Acenar AjustarMochila Alongar Apontar BaterLanterna Beliscar Comemorar EmpurrarMala Espiar LevantarMao Negar Sacolejo Cair Levantar Apanhar Pegar'.split())
f32 = lambda a: np.ascontiguousarray(a, np.float32); i32 = lambda a: np.ascontiguousarray(a, np.int32); p_ = lambda a: None if a is None else a.ctypes.data_as(ctypes.c_void_p)
liso = lambda a, b, t: (lambda u: u*u*(3-2*u))(min(1., max(0., (t-a)/(b-a)))) if b > a else float(t >= a)
def lib():
    so = Path('/tmp/animatic_%d.so' % os.getuid()); c = AQUI/'raster.c'
    if not so.exists() or so.stat().st_mtime < c.stat().st_mtime: subprocess.run(['gcc', '-O3', '-march=native', '-ffast-math', '-fopenmp', '-shared', '-fPIC', str(c), '-o', str(so), '-lm'], check=True)
    return ctypes.CDLL(str(so))
class Glb:
    def __init__(s, f):
        b = Path(f).read_bytes(); l = struct.unpack('<I', b[12:16])[0]; s.j = json.loads(b[20:20+l]); s.B = b[28+l:]; s.N = s.j['nodes']; s.pai = {c: i for i, n in enumerate(s.N) for c in n.get('children', [])}; s.tx = {}
    def ac(s, i):
        a = s.j['accessors'][i]; v = s.j['bufferViews'][a['bufferView']]; k = {'SCALAR': 1, 'VEC2': 2, 'VEC3': 3, 'VEC4': 4, 'MAT4': 16}[a['type']]; d = {5126: '<f4', 5123: '<u2', 5121: 'u1', 5125: '<u4'}[a['componentType']]; z = np.dtype(d).itemsize*k; o = v.get('byteOffset', 0)+a.get('byteOffset', 0); st = v.get('byteStride') or z
        r = np.lib.stride_tricks.as_strided(np.frombuffer(s.B, 'u1', st*(a['count']-1)+z, o), (a['count'], z), (st, 1)).copy().view(d).reshape(-1, k); return r.astype(np.float32)/{5123: 65535., 5121: 255.}[a['componentType']] if a.get('normalized') else r
    def textura(s, m):
        t = m.get('pbrMetallicRoughness', {}).get('baseColorTexture')
        if t is None: return None
        i = s.j['textures'][t['index']]['source']
        if i not in s.tx: v = s.j['bufferViews'][s.j['images'][i]['bufferView']]; im = cv2.imdecode(np.frombuffer(s.B, 'u1', v['byteLength'], v.get('byteOffset', 0)), 1)[..., ::-1]; s.tx[i] = np.ascontiguousarray(cv2.resize(im, None, fx=.5, fy=.5, interpolation=cv2.INTER_AREA))
        return s.tx[i]
    def peca(s, nome):                               # lista de (V, F, cor, uv, textura, brilho)
        n = next(n for n in s.N if n.get('name') == nome and 'mesh' in n); o = []
        for p in s.j['meshes'][n['mesh']]['primitives']:
            a = p['attributes']; m = s.j['materials'][p['material']]; tx = s.textura(m) if 'TEXCOORD_0' in a else None; luz = 'luz' in m['name'].lower()
            o.append((f32(s.ac(a['POSITION'])), i32(s.ac(p['indices'])).reshape(-1, 3), f32(s.ac(a['COLOR_0'])[:, :3]) if 'COLOR_0' in a else None, f32(s.ac(a['TEXCOORD_0'])) if tx is not None else None, tx, 2.6 if luz else 0.))
        return o
_g = {}
def glb(n): return _g.setdefault(n, Glb(MOD/(n+'.glb')) if n not in _g else None)
def acha(nome, onde=('Cozinha', 'Van', 'Mercado', 'Rua', 'Patio', 'Loja', 'Titulo', 'Toca')):
    for g in onde:
        if any(n.get('name') == 'SM_'+nome for n in glb(g).N): return glb(g).peca('SM_'+nome)
def giro(yaw, e=(1, 1, 1)): c, s = math.cos(math.radians(yaw)), math.sin(math.radians(yaw)); return np.float32([[c*e[0], 0, -s*e[2]], [0, e[1], 0], [s*e[0], 0, c*e[2]]])
def gl(p): return np.float32([p[0], p[2], p[1]])
# ---------------------------------------------------------------- corpo
class Clipes:
    def __init__(s): s.c = {}
    def __call__(s, nome):
        if nome not in s.c:
            g = glb('Fiscal' if nome[:2] == 'F_' else 'Guaxinim'); a = next(a for a in g.j['animations'] if a['name'] == nome.removeprefix('F_')); o = {}
            for c in a['channels']: q = a['samplers'][c['sampler']]; o[g.N[c['target']['node']]['name'], c['target']['path']] = (g.ac(q['input'])[:, 0], g.ac(q['output']))
            s.c[nome] = o, max(float(k[-1]) for k, _ in o.values())
        return s.c[nome]
CL = Clipes()
def mascaras():
    t = (RAIZ/'Source/DeuBicho/Public/MartFace.h').read_text(encoding='utf-8'); nomes = re.search(r'enum class EFace[^{]*\{([^}]*)\}', t)[1].replace(' ', '').split(',')[:-1]; b = re.search(r'Masks\[[^\]]*\]=\{\n(.*?)\n\};', t, re.S)[1]; o = {}
    for n, l in zip(nomes, b.split('\n')):
        v = eval(re.sub(r'(?<=[\d.])f', '', l.split('//')[0].strip().rstrip(',')).replace('{', '(').replace('}', ')')); o[n] = np.float32([(x if len(x) == 2 else (0, 0)) if isinstance(x, tuple) else (x, x) for x in v]).reshape(-1, 2) if v else np.zeros((7, 2), np.float32)
    return o
MASC = mascaras()                                    # brow, tilt, lid, ear, corner, jaw, down por lado
class Bicho:
    def __init__(s, h):
        s.h = h; g = s.g = glb(('Guaxinim', 'Chonky', 'Sneaky', 'Sparky', 'Fiscal')[h]); k = g.j['skins'][0]; s.jo = k['joints']; s.nm = [g.N[i]['name'] for i in s.jo]; s.ix = {n: i for i, n in enumerate(s.nm)}; s.pa = [s.jo.index(g.pai[i]) if g.pai.get(i) in s.jo else -1 for i in s.jo]; s.ib = g.ac(k['inverseBindMatrices']).reshape(-1, 4, 4).transpose(0, 2, 1); s.t0 = np.float32([g.N[i].get('translation', [0, 0, 0]) for i in s.jo]); s.P = []; s.e = tuple(np.float32(CORPO[h])*.85) if h < 4 else (1.6,)*3; s.zera()
        for m in g.j['meshes']:
            for p in m['primitives']:
                a = p['attributes']; mt = g.j['materials'][p['material']]['name']; C = f32(g.ac(a['COLOR_0'])[:, :3]).copy()
                if h < 4 and 'tecido' in mt: r = np.clip((C[:, 0]*.38-C[:, 1:].max(1))*45, 0, 1)[:, None]; C = f32(C*(1-r)+np.float32(MOLETOM[h])*C[:, :1]*1.15*r)
                if h == 4: C = C*0                      # so vulto
                s.P.append((f32(g.ac(a['POSITION'])), i32(g.ac(a['JOINTS_0'])), f32(g.ac(a['WEIGHTS_0'])), i32(g.ac(p['indices'])).reshape(-1, 3), C, 1.1 if 'olho' in mt and h < 4 else .5 if 'luz' in mt else 0.))
    def zera(s): s.giro = s.sobe = None; s.m = None; s.t = None
    def pose(s, camadas, m, alvo, dt, pisca, boca, chao, face, cola):
        """camadas: [(clipe, segundo, peso)]; m: mascara alvo; alvo: ponto do mundo ou None; pisca: 0 a 1 por lado"""
        L = None
        for n, t, w in camadas:
            c, D = CL(n); t = min(t, D) if n in UMAVEZ else t % D; A = []
            for i, b in enumerate(s.nm):
                def v(path, d):
                    k = c.get((b, path))
                    if k is None: return d
                    j = int(np.clip(np.searchsorted(k[0], t)-1, 0, len(k[0])-1)); q = min(j+1, len(k[0])-1); u = 0 if q == j else float(np.clip((t-k[0][j])/(k[0][q]-k[0][j]), 0, 1)); x, y = k[1][j], k[1][q]; y = -y if path == 'rotation' and x@y < 0 else y; return x*(1-u)+y*u
                A.append((v('translation', s.t0[i]), v('rotation', np.float32([0, 0, 0, 1]))))
            L = A if L is None else [(a[0]*(1-w)+b[0]*w, a[1]*(1-w)+(b[1] if a[1]@b[1] >= 0 else -b[1])*w) for a, b in zip(L, A)]
        L = [[np.array(a, float), Ro.from_quat(b/np.linalg.norm(b))] for a, b in L]; W = []
        for i in range(len(L)): W.append(L[i][1] if s.pa[i] < 0 else W[s.pa[i]]*L[i][1])
        EIX = dict(X=np.array([1., 0, 0]), Y=np.array([0, 0, 1.]), Z=np.array([0, 1., 0])); G = giro(face-90, s.e)
        if s.h < 4:
            def bend(n, e, d): i = s.ix[n]; Q = W[i]; L[i][1] = L[i][1]*(Q.inv()*Ro.from_rotvec(-math.radians(d)*EIX[e])*Q)
            def tw(n, e, d): i = s.ix[n]; L[i][1] = L[i][1]*Ro.from_rotvec(-math.radians(d)*EIX[e])
            def sl(n, x=0, y=0, z=0): i = s.ix[n]; L[i][0] = L[i][0]+np.array([x, z, y])/100
            s.m = m.copy() if s.m is None else s.m+(m-s.m)*(1-math.exp(-9*dt)); m = s.m; g = u = ex = ey = 0.
            if alvo is not None:
                P = [None]*len(L)
                for i in range(len(L)): P[i] = L[i][0] if s.pa[i] < 0 else P[s.pa[i]]+W[s.pa[i]].apply(L[i][0])
                cab = chao+G@np.float32(P[s.ix['cabeca']]+[0, .2, 0]); d = np.linalg.inv(giro(face-90))@(alvo-cab); nz = W[s.ix['cabeca']].apply([0, 0, 1]); a = (math.degrees(math.atan2(d[0], d[2])-math.atan2(nz[0], nz[2]))+180) % 360-180; b = math.degrees(math.atan2(d[1], math.hypot(d[0], d[2]))-math.atan2(nz[1], math.hypot(nz[0], nz[2])))
                g, u = float(np.clip(a*.72, -58, 58)), float(np.clip(b*.7, -24, 24)); s.vai = a, b
            k = 1-math.exp(-5.5*dt); s.giro = g if s.giro is None else s.giro+(g-s.giro)*k; s.sobe = u if s.sobe is None else s.sobe+(u-s.sobe)*k
            if alvo is not None: ex, ey = float(np.clip(s.vai[0]-s.giro, -28, 28)), float(np.clip(s.vai[1]-s.sobe, -16, 16))
            bend('cabeca', 'Z', -s.giro); bend('cabeca', 'X', s.sobe); bend('queixo', 'X', -26*max(boca, float(m[5, 0])*.6)); fe = 85 if s.h == 3 else 65
            for q, l, x in ((0, 'E', 1), (1, 'D', -1)):
                li = float(m[2, q]); li += (1-li)*pisca[q]; tw('olho'+l, 'Z', -ex); tw('olho'+l, 'X', ey-float(m[6, q])); tw('palp'+l, 'X', -fe*li); sl('sobr'+l, z=float(m[0, q])); tw('sobr'+l, 'Y', float(m[1, q])*x); tw('orelha'+l, 'X', float(m[3, q])); c = float(m[4, q]); sl('canto'+l, x=max(0, c)*.4*x, z=c)
        M = []
        for i in range(len(L)): q = np.eye(4); q[:3, :3] = L[i][1].as_matrix(); q[:3, 3] = L[i][0]; M.append(q if s.pa[i] < 0 else M[s.pa[i]]@q)
        T = np.eye(4); T[:3, :3] = G; T[:3, 3] = chao; s.W = [T@q for q in M]; s.M = f32([q@b for q, b in zip(s.W, s.ib)]); return s
    def olhos(s): return np.mean([s.W[s.ix[n]][:3, 3] for n in ('olhoE', 'olhoD')], 0) if s.h < 4 else s.W[s.ix['cabeca']][:3, 3]
# ---------------------------------------------------------------- lugares
def junta(l):                                        # [(peca, pos Unreal, giro, escala)] -> malhas prontas, uma por textura e brilho
    d = {}
    for pc, pos, g, e in l:
        R = giro(g, (e[0], e[2], e[1]))
        for V, F, C, U, t, b in pc or []: d.setdefault((id(t) if t is not None else 0, b, C is None), [t, b, [], [], [], [], 0]); q = d[id(t) if t is not None else 0, b, C is None]; q[2].append(V@R.T+gl(pos)); q[3].append(F+q[6]); q[4].append(C); q[5].append(U); q[6] += len(V)
    return [(f32(np.concatenate(q[2])), i32(np.concatenate(q[3])), None if q[4][0] is None else f32(np.concatenate(q[4])), f32(np.concatenate(q[5])) if q[0] is not None else None, q[0], q[1]) for q in d.values()]
def caixa(c, h, cor):
    s = np.float32([(x, y, z) for x in (-1, 1) for y in (-1, 1) for z in (-1, 1)]); F = i32([(0, 1, 3), (0, 3, 2), (4, 6, 7), (4, 7, 5), (0, 4, 5), (0, 5, 1), (2, 3, 7), (2, 7, 6), (0, 2, 6), (0, 6, 4), (1, 5, 7), (1, 7, 3)]); return [(f32(s*np.float32([h[0], h[2], h[1]])+gl(c)), F, f32(np.tile(np.float32(cor), (8, 1))), None, None, 0.)]
class Lugar:
    def __init__(s, nome):
        cz = json.loads((RAIZ/'Content/Python/cenarios.json').read_text(encoding='utf-8')); s.anda = []; s.nome = nome; s.nev = (.004, .006, .010, .02); s.amb = (.10, .11, .15); un = (1, 1, 1); s.loja = []
        if nome in ('Kitchen', 'Street'):
            c = cz['Cozinha' if nome == 'Kitchen' else 'Rua']; fixo, anda = [], []
            for p in c['pecas']:
                if p['peca'][3:] in ('Ervilha', 'Moeda', 'Calculadora'): continue
                (anda if p.get('etiqueta') == 'RuaAnda' else fixo).append((glb('Cozinha' if nome == 'Kitchen' else 'Rua').peca(p['peca']), [v/100 for v in p['pos']], p['yaw'], un))
            s.fixo, s.corre = junta(fixo), [(a[1], junta([(a[0], (a[1][0], 0, a[1][2]), a[2], un)])) for a in anda]; k = 1.15 if nome == 'Kitchen' else .55; s.luzes = [(l['nome'], *gl([v/100 for v in l['pos']]), *(np.float32(l['cor'])*l['forca_relativa']*k), .62 if nome == 'Kitchen' else 3.4) for l in c['luzes']]
            if nome == 'Kitchen': s.amb = (.16, .115, .085)
        else:                                        # Store: o mercado grande, montado pelo proprio Content/Python/mercado.py
            sys.path.insert(0, str(RAIZ/'Content/Python')); import mercado as K
            pl = K.Plano(str(RAIZ)); perto = lambda x, y, z: y > 58 and 20 < x < 100 and z > -1; l = []
            for n, x, y, z, g, sx, sy, sz in pl.pecas:
                if n in ('ChuvaBloco', 'PatioCeu', 'Alambrado', 'Carrinho') and (n != 'Carrinho' or 40 < x < 60) or not perto(x, y, z) and n[:6] not in ('PatioP', 'PatioR'): continue
                if (q := acha(n, ('Mercado', 'Loja', 'Patio', 'Rua'))) is not None: l.append((q, (x, y, z), g, (sx, sy, sz)))
            cor = dict(Teto=(.02, .022, .026), Rodape=(.10, .012, .012), Viga=(.035, .038, .042), Muro=(.05, .05, .052), Agua=(.006, .01, .01), **K.FORA)
            for n, x, y, z, a, b, c in pl.cubos:
                if n != 'Vidro' and y+b > 56 and x+a > 15 and x-a < 105 and z > -1 and z < 12: l.append((caixa((x, y, z), (a, b, c), cor.get(n, (.07, .075, .07))), (0, 0, 0), 0, un))
            s.folha = [(junta([(acha('Folha'), (0, 0, 0), 0, (w/2, 1, 1))]), x, d) for _, x, w, d in pl.folhas]; s.fixo, s.corre = junta(l), []; s.luzes = [(n, *gl((x, y, z)), *(np.float32(c)*f*.00016), 3.2) for n, x, y, z, c, f, *_ in pl.luzes if y > 58 and 20 < x < 100]; s.luzes += [('Neon', x, 5., 75.8, 1.7, .10, .07, 2.6) for x in (46, 53, 60, 67, 74)]+[('LojaDentro', x, 3., 69., .85, .80, .60, 2.4) for x in (40, 50, 60, 70, 80)]; s.nev = (.006, .008, .014, .012); s.amb = (.040, .055, .095)
VAN = [('VanCasco', (0, 0, 0), 0), ('VanPortaE', (.834, .92, .36), 0), ('VanPortaD', (-.834, .92, .36), 0), ('VanMala', (0, -1.8, 1.62), 0), ('VanVolante', (.38, .86, .845), 0), ('VanRoda', (.7, 1.3, .29), 0), ('VanRoda', (-.7, 1.3, .29), 180), ('VanRoda', (.7, -1.12, .29), 0), ('VanRoda', (-.7, -1.12, .29), 180)]
# ---------------------------------------------------------------- filme
def onde(l, t, ini):                                 # pos, face e clipe de quem anda: [{em, dura, ate, clipe, face}]
    p, f, a = list(ini['pos'])+[0]*(3-len(ini['pos'])), ini['face'], None
    for q in l:
        if t < q['em']: break
        d = q['dura']; u = min(1., (t-q['em'])/d); u = 1-(1-u)**2 if q.get('suaviza') == 'freia' else u; b = list(q['ate'])+[p[2]]*(3-len(q['ate'])); f = q.get('face', f); p = [x+(y-x)*u for x, y in zip(p, b)]; a = q if t < q['em']+d else None
        if q.get('arco'): p[2] += q['arco']*4*u*(1-u)
    return p, f, a
class Filme:
    def __init__(s, W=1280, H=720):
        s.d = json.loads((AQUI/'v4.json').read_text(encoding='utf-8')); s.lib = lib(); s.W, s.H = W, H; s.lug, s.bi = {}, {}; t = 0
        for p in s.d['planos']: p['t'] = t; t += p['dura']
        s.total = t; s.falas = [(p['t']+f['em'], f) for p in s.d['planos'] for f in p['fala']]; s.env = {}; s.pc = {}; s.ult = None
    def voz(s, som):
        if som not in s.env: w = wave.open(str(VOZ/(som+'.wav'))); x = np.frombuffer(w.readframes(w.getnframes()), '<i2')/32768.; r = w.getframerate(); h = r//50; e = np.sqrt(np.convolve(x*x, np.ones(h)/h, 'same'))[::r//100]; s.env[som] = np.clip(e/np.percentile(e, 95), 0, 1)
        return s.env[som]
    def peca(s, nome):
        if nome not in s.pc: s.pc[nome] = junta([(acha(n), p, g, (1, 1, 1)) for n, p, g in VAN]) if nome == 'Van' else junta([(acha(nome), (0, 0, 0), 0, (1, 1, 1))])
        return s.pc[nome]
    def quadro(s, t, dt=1/12, so_pose=False):
        p = [q for q in s.d['planos'] if q['t'] <= t+1e-6][-1]; T = t-p['t']; W, H = s.W, s.H
        if p['lugar'] == 'Black' and not so_pose: return np.zeros((H, W, 3), np.uint8), p
        L = None if so_pose else s.lug.setdefault(p['lugar'], None) or s.lug.__setitem__(p['lugar'], Lugar(p['lugar'])) or s.lug[p['lugar']]; novo = s.ult != p['id']; s.ult = p['id']; bi = {}; desenhos = [(*q, None) for q in L.fixo] if L else []
        for (x, y, z), m in L.corre if L else (): yy = (y/1-9*t+24) % 48-24; desenhos += [(V+np.float32([0, 0, yy]), *r, None) for V, *r in m]
        ab = next((float(np.interp(T, *zip(*z['portas']))) if z is p else z['portas'][-1][1] for z in reversed(s.d['planos'][:s.d['planos'].index(p)+1]) if 'portas' in z), 1.)
        for k, (m, x, d_) in enumerate(getattr(L, 'folha', [])): o_ = ab if k in (2, 3) else 0.; desenhos += [(V+np.float32([x+d_*(1-o_), 0, 74.17]), *r, None) for V, *r in m]
        falando = {f['quem']: (a, f) for a, f in s.falas if a <= t < a+f['dura']}; pos0 = {}
        for n, e in p['elenco'].items(): q, f, a = onde(e.get('anda', []), T, e); q[2] += .265 if p['lugar'] == 'Street' else 0; pos0[n] = q, f, a
        for n, e in p['elenco'].items():
            if 'vulto' in e and not e['vulto'][0] <= T < e['vulto'][1]: continue
            h = QUEM.index(n); b = s.bi.get(n) or s.bi.setdefault(n, Bicho(h)); q, f, a = pos0[n]; novo and b.zera()
            ge = [x for x in e['gestos'] if x['em'] <= T] or e['gestos'][:1]; x = ge[-1]; esc = lambda g: g.get('desde', 0)+(T-g['em'])*g.get('ritmo', 1); cam = [(x['clipe'], esc(x), 1)]; w = liso(0, .25, T-x['em'])
            if len(ge) > 1 and w < 1: cam = [(ge[-2]['clipe'], esc(ge[-2]), 1), (x['clipe'], esc(x), w)]
            ex = ([v for v in e['expressoes'] if v['em'] <= T] or e['expressoes'][:1])[-1]; ol = ([v for v in e['olhar'] if v[0] <= T] or e['olhar'][:1])[-1][1] if e.get('olhar') else None
            al = None if ol is None else gl(s.alvo(p, ol, pos0, bi)); pi = [0, 0]
            for v in e.get('piscadas', []): u = T-v; k = np.interp(u, [-.05, 0, .06, .17], [0, 1, 1, 0]); k2 = np.interp(u-.02, [-.05, 0, .06, .17], [0, .94, .94, 0]); pi = [max(pi[0], k), max(pi[1], k2)]
            fa = falando.get(n); v = s.voz(fa[1]['som']) if fa else None; bo = .30*float(v[min(len(v)-1, int((t-fa[0])*100))]) if fa else 0.; b.pose(cam, MASC[ex['expressao']]*ex['intensidade'], al, dt, pi, bo, gl(q), f, None); bi[n] = b
            for V, J, Wt, F, C, br in () if so_pose else b.P: o = np.empty_like(V); s.lib.pele(len(V), p_(V), p_(J), p_(Wt), p_(b.M), p_(o)); desenhos.append((o, F, C, None, None, br, None))
        if so_pose: s.bis = bi; return None, p
        for a in p['aderecos']:
            if not a['em'] <= T < a.get('some', 1e9): continue
            m = s.peca(a['peca'])
            if 'osso' in a: Q = bi[a['quem']].W[bi[a['quem']].ix[a['osso']]].copy(); Q[:3, :3] /= np.linalg.norm(Q[:3, :3], axis=0); R = Q[:3, :3]@np.float32(Ro.from_euler('XYZ', a.get('vira', (0, 0, 0)), degrees=True).as_matrix()); o = Q[:3, 3]+Q[:3, :3]@np.float32(a.get('cm', (0, 0, 0)))/100
            else: u = min(1., (T-a['em'])/a['dura']) if a.get('dura') else 1.; u = 1-(1-u)**2 if a.get('suaviza') == 'freia' else u; b_ = a.get('ate', a['de']); o = gl([x+(y-x)*u for x, y in zip(a['de'], b_)]); o[1] += a.get('arco', 0)*4*u*(1-u); g = a.get('giro', 0); R = giro(g+(a.get('giro2', g)-g)*u); r = a.get('deita'); R = R if r is None else R@np.float32(Ro.from_euler('x', r[0]+(r[1]-r[0])*u, degrees=True).as_matrix())
            desenhos += [(f32(V@R.T+o), *r_, None) for V, *r_ in m]
        c = p['camera']; u = liso(c.get('parada_ate', 0), p['dura'], T) if c.get('suaviza') != 'reta' else T/p['dura']; mi = lambda a, b: gl([x+(y-x)*u for x, y in zip(c[a], c[b])]); o, m = mi('pos', 'pos_fim'), mi('mira', 'mira_fim'); tr = c.get('treme', 0); m = m+np.float32([math.sin(T*17), math.sin(T*21), 0])*.012*tr
        f = (m-o)/np.linalg.norm(m-o); r = np.cross(f, [0, 1, 0]); r /= np.linalg.norm(r); cam = f32(np.r_[o, r, np.cross(r, f), f, W/2/math.tan(math.radians(c['fov_h']/2))]); Z = np.zeros((H, W), np.float32); Gb = np.zeros((H, W, 7), np.float32)
        lz = p.get('luz', {}); fat = lambda n: next((float(np.interp(T, *zip(*v))) if isinstance(v, list) else v for k, v in lz.items() if k != 'extra' and k in n), 1.);
        for V, F, C, U, X, br, _ in desenhos: V = f32(V); s.lib.desenha(len(F), p_(F), p_(V), p_(C), p_(U), p_(X), X.shape[1] if X is not None else 0, X.shape[0] if X is not None else 0, ctypes.c_float(br*(lz.get('emissivo', 1) if br > 2 else 1)), p_(cam), W, H, p_(Z), p_(Gb))
        li = [(*l[1:4], *(np.float32(l[4:7])*fat(l[0])), l[7]) for l in L.luzes]+[(*gl(e['pos']), *e['cor'], e['alcance']) for e in lz.get('extra', []) if e.get('de', 0) <= T < e.get('ate', 1e9)]; k = o; li = sorted(li, key=lambda l: np.linalg.norm(np.float32(l[:3])-k))[:22]; Ls = f32(li); S = f32([(*gl(q[:2]+[max(q[2]-(.265 if p['lugar'] == 'Street' else 0), 0)]), .34 if n != 'Fiscal' else .5) for n, (q, _, _) in pos0.items()] or [(0, -9, 0, 1)]); out = np.empty((H, W, 3), np.float32); am = f32(np.float32(L.amb)*lz.get('ambiente', 1)); nv = f32(L.nev); s.lib.luz(p_(cam), W, H, p_(Z), p_(Gb), len(Ls), p_(Ls), len(S), p_(S), p_(am), p_(nv), p_(out))
        im = (np.clip(1-np.exp(-out*fat('exposicao')*(1 if 'exposicao' in lz else 2.6)), 0, 1)**(1/2.2)*255).astype(np.uint8); s.bis = bi; s.cam = cam; return im, p
    def alvo(s, p, a, pos0, bi):
        if a in pos0: q = pos0[a][0]; e = CORPO[QUEM.index(a)][2] if a != 'Fiscal' else 1.6; return (q[0], q[1], q[2]+(.80 if p['lugar'] != 'Street' else .75)*e)
        if a in p.get('fora_de_quadro', {}): return (*p['fora_de_quadro'][a], .80)
        return s.d['alvos_m'][p['lugar']][a]
FT = lambda n, z: __import__('PIL.ImageFont', fromlist=['x']).truetype('/usr/share/fonts/truetype/google-fonts/'+n, z)
def veste(im, p, F, t, leg=True):                    # rotulo, legenda, cartao
    from PIL import Image, ImageDraw
    i = Image.fromarray(cv2.resize(im, (640, 360), interpolation=cv2.INTER_AREA)); d = ImageDraw.Draw(i); d.rectangle((0, 0, 640, 17), fill=(0, 0, 0)); d.text((6, 1), 'ANIMATIC  não é o acabamento', (255, 210, 60), FT('Poppins-Bold.ttf', 11)); d.text((634, 1), 'V4  %s  %05.1f s' % (p['id'], t), (200, 200, 200), FT('Poppins-Bold.ttf', 11), 'ra')
    c = p.get('cartao')
    if c and c['em'] <= t-p['t'] < c['em']+c['dura']: d.text((320, 180), c['grande'], (235, 24, 20), FT('ofl/anton/Anton-Regular.ttf', 84), 'mm')
    l = [f for a, f in F.falas if a <= t < a+max(f['dura'], .36+.043*len(f['texto']))]
    if leg and l: q = l[-1]; tx = q['quem']+': '+q['texto']; ft = FT('Poppins-Bold.ttf', 14); w = d.textlength(tx, ft); tx = tx if w < 600 else tx[:tx.rfind(' ', 0, len(tx)//2+8)]+'\n'+tx[tx.rfind(' ', 0, len(tx)//2+8)+1:]; d.multiline_text((320, 350), tx, (255, 255, 255), ft, 'md', stroke_width=2, stroke_fill=(0, 0, 0), align='center')
    return np.asarray(i)
def le(f, sr=44100): return np.frombuffer(subprocess.run(['ffmpeg', '-v', 'error', '-i', str(f), '-ac', '1', '-ar', str(sr), '-f', 'f32le', '-'], capture_output=True, check=True).stdout, '<f4').astype(np.float64)
def som(F, saida, sr=44100):
    """fala no nivel do arquivo; tudo o mais abaixa 9 dB enquanto alguem fala. Musica e cama rodam em laco, como em AMartFilm::Cues"""
    n = int((F.total+.2)*sr); voz, res = np.zeros(n), np.zeros(n)
    for a, f in F.falas: x = le(VOZ/(f['som']+'.wav')); i = int(a*sr); voz[i:i+len(x)] += x[:n-i]
    q = [(p['t']+x['em'], x, p) for p in F.d['planos'] for x in p['som']]; troca = [p['t'] for a, p in zip(F.d['planos'], F.d['planos'][1:]) if a['lugar'] != p['lugar']]+[F.total]
    for i, (t, x, p) in enumerate(q):
        if not x['som']: continue
        y = le(MOD/(x['som']+'.wav')); laco = x.get('musica') or x.get('cama')
        if laco:
            fim = next((u for u, z, _ in q[i+1:] if z.get('musica')), F.total)+.5 if x.get('musica') else next(u for u in troca if u > t); m = int((fim-t)*sr); y = np.tile(y, math.ceil(m/len(y)))[:m].copy(); k = min(len(y)//2, int(.5*sr)); y[-k:] *= np.linspace(1, 0, k); k = min(k, int(.25*sr)); y[:k] *= np.linspace(0, 1, k)
        i0 = int(t*sr); res[i0:i0+len(y)] += (y*x['volume']*.55)[:max(0, n-i0)]
    e = np.convolve(np.abs(voz) > .01, np.ones(sr//5)/(sr//5), 'same'); y = voz*1.0+res*(1-.65*np.clip(e*3, 0, 1)); y = np.tanh(y*1.05)*.93; w = wave.open(str(saida), 'wb'); w.setparams((1, 2, sr, 0, 'NONE', '')); w.writeframes((np.clip(y, -1, 1)*32767).astype('<i2').tobytes()); w.close(); return voz, res
def trecho(a):
    ids, fps, pasta = a; F = Filme()
    for p in F.d['planos']:
        if p['id'] in ids:
            for k in range(math.ceil(p['t']*fps-1e-6), math.ceil((p['t']+p['dura'])*fps-1e-6)): im, q = F.quadro(k/fps, 1/fps); cv2.imwrite('%s/%05d.jpg' % (pasta, k), veste(im, q, F, k/fps)[..., ::-1], [1, 92])
    return ids
if __name__ == '__main__':
    F = Filme() if sys.argv[1] == 'folha' else None
    if F:
        q = []
        for p in F.d['planos']:
            if len(sys.argv) > 3 and p['id'] not in sys.argv[3:]: continue
            for u in (.12, .5, .92):
                for k in range(2): F.quadro(p['t']+p['dura']*u, .3, True)
                im, _ = F.quadro(p['t']+p['dura']*u, .01)
                q.append(cv2.resize(veste(im, p, F, p['t']+p['dura']*u), (480, 270)))
        while len(q) % 6: q.append(q[0]*0)
        cv2.imwrite(sys.argv[2], np.vstack([np.hstack(q[i:i+6]) for i in range(0, len(q), 6)])[..., ::-1], [1, 86])
    else:
        import tempfile, multiprocessing as mp
        fps = int(sys.argv[3]) if len(sys.argv) > 3 else 12; pasta = tempfile.mkdtemp(); F = Filme(); ids = [p['id'] for p in F.d['planos']]; os.environ['OMP_NUM_THREADS'] = '1'
        with mp.get_context('spawn').Pool(2) as P: [print(i[0], end=' ', flush=True) for i in P.imap(trecho, [([i], fps, pasta) for i in ids] if len(ids) < 4 else [(ids[k::8], fps, pasta) for k in range(8)])]
        som(F, pasta+'/s.wav'); subprocess.run(['ffmpeg', '-v', 'error', '-y', '-r', str(fps), '-i', pasta+'/%05d.jpg', '-i', pasta+'/s.wav', '-c:v', 'libx264', '-crf', '21', '-pix_fmt', 'yuv420p', '-r', '24', '-c:a', 'aac', '-b:a', '160k', '-shortest', '-movflags', '+faststart', sys.argv[2]], check=True); print(sys.argv[2], round(F.total, 2), 's')
