"""A equipe: quatro guaxinins, um de cada jeito, todos no mesmo esqueleto (os 54 clipes servem nos quatro).
python3 bichos.py Chonky|Sneaky|Sparky saida.glb qualidade fracao_do_pelo
python3 bichos.py ficha saida.png amostras Guaxinim.glb Chonky.glb Sneaky.glb Sparky.glb [giro]
Bandit e o Guaxinim.glb. Pelo so com G/R acima de .38 linear: abaixo disso M_Equipe pinta o pelo como moletom."""
import sys
import guaxinim as G, guaxinim_vivo as GV, escultura as E
from escultura import *
S_ = srgb
def cabeca(bochecha, crista, ore, concha, papo=1., caixa=False):
    def f(p):
        q = mir(p); d = ell(p, (0, .02, .85), (.146, .135, .118)); d = smin(d, ell(q, (.112*bochecha**.5, -.012, .785), (.088*bochecha, .088, .066*bochecha**.5), rot('y', 18)), .07)
        d = smin(d, ell(p, (0, -.03, .755), (.1*papo, .1, .058*papo)), .05); d = smin(d, ell(p, (0, -.135, .783), (.066, .085, .05)), .05); d = smin(d, cone(p, (0, -.1, .845), (0, -.222, .806), .05, .026), .045)
        d = smin(d, ell(q, (.03, -.19, .776), (.036, .04, .031)), .025); d = smin(d, ell(p, (0, -.158, .738), (.041, .05, .021)), .02); d = smin(d, box(p, (0, -.185, .785), (.047, .042, .036), .03), .03) if caixa else d; d = smin(d, cone(p, (0, .03, .76), (0, .02, .62), .088*papo**.5, .1), .05)
        d = smin(d, cone(q, (.022, -.112, .884+crista), (.1, -.082, .892+crista), .02, .018), .035); d = smin(d, smax(ore(q), -concha(q), .008), .02); d = smax(d, -sph(q, G.EYE, G.RE+.0015), .006)
        lid = np.abs(sph(q, G.EYE, G.RE+.0032))-.0032; o = q-A(*G.EYE); up = -(o[..., 2]-.0235+o[..., 0]*.22+PALPEBRA); lo = o[..., 2]+.026-o[..., 0]*.12; d = smin(d, smax(lid, np.minimum(up, lo), .004), .007)
        pm = p.copy(); pm[..., 2] = p[..., 2]+(np.abs(p[..., 0])/.047)**2*.013; return smax(d, -ell(pm, (0, -.187, .757), (.043, .07, .0092)), .006)
    return f
PALPEBRA = 0.
def bico(L, larg, alt, dz=0., y0=-.137):             # estica, alarga ou afina o que passa da linha dos olhos
    def f(V):
        V = V.copy(); k = np.maximum(y0-V[:, 1], 0); t = sm(0, .07, k); V[:, 1] -= k*(L-1); V[:, 0] *= 1+(larg-1)*t; V[:, 2] = .785+(V[:, 2]-.785)*(1+(alt-1)*t)+dz*t; return V
    return f
def tronco(gordo):                          # barriga ou magreza em volta da coluna; os bracos acompanham de lado
    def f(V):
        V = V.copy(); x, y, z = V.T; b = sm(.16, .33, z)*sm(.66, .50, z); c = sm(.70, .60, z)*sm(.10, .2, z); V[:, 0] += np.sign(x)*np.minimum(np.abs(x), .15)*gordo*b*c; V[:, 1] += np.clip(y-.02, -.17, .17)*gordo*1.15*b*c; return V
    return f
NA_CARA = ('Cabeca', 'PeloCabeca', 'Nariz', 'Dentes', 'Bigodes', 'Incisivos')
def molda_(bc, tr, extra=None, tira=()):
    def f(pecas, W):
        o = []
        for i, (n, V, F, N, C, m) in enumerate(pecas):
            if n in NA_CARA: U = bc(V)
            elif n in ('Rabo', 'PeloRabo', 'Garra', 'Bone', 'Fivela', 'Olho'): U = V
            else: U = tr(V)
            o.append((n, U, F, N if m == 'pelo' else normals(U, F) if n != 'Olho' else N, C, m))
        if extra: extra(o, W)
        if tira:
            for i in reversed([i for i, p in enumerate(o) if p[0] in tira]): del o[i], W[i]
        return o
    return f
def olho_pinta(p): q = mir(p); return ln(q-A(*G.EYE))
# ---------------------------------------------------------------- a cor troca na paleta do proprio guaxinim: mascara, focinho claro e aneis do rabo ficam em todos
def cor_cara(extra=None):
    def f(p):
        c = G.cor_cab_(p); q = mir(p); c = np.where((CONCHA(q) < .005)[:, None]&(p[:, 2] > .9)[:, None], S_('8f6d5c')*(.6+.4*(G.BR.mean() > .3)), c); return extra(p, q, c) if extra else c
    return f
def cor_rabo(p): s, _ = G.rabo_s(p); k = np.sin(s*np.pi*2*ANEIS-.4+noise(p, 14)*.18); return mix(G.BR*.8, G.PR*1.2, np.maximum(sm(-.18, .18, k), sm(.93, .96, s)))
# Chonky: bola de pelo ruiva, bochecha caindo, olho de sono, dentes da frente
def dentoes(o, W):
    V, F = sculpt(lambda p: np.minimum(box(p, (.0085, 0, 0), (.0076, .0042, .0125), .0032), box(p, (-.0085, 0, 0), (.0076, .0042, .0125), .0032)), (-.025, -.01, -.02), (.025, .01, .02), .0016)
    d = next(q for q in o if q[0] == 'Dentes')[1]; V = V+A(0, d[:, 1].min()-.003, .7485); o.append(('Incisivos', V, F, normals(V, F), np.broadcast_to(S_('f0dfae'), V.shape).copy(), 'dente')); w = np.zeros((len(V), W[0].shape[1]), np.float32); w[:, list(GV.ossos_()).index('cabeca')] = 1; W.append(w)
def cara_chonky(p, q, c): return mix(c, G.BR, sm(.030, .012, ln((q-A(.112, -.085, .775))*A(1, .6, 1.2)))*.55)      # bochecha clara e fofa
# Sneaky: chumbo quase preto, magra, focinho de agulha, orelha pontuda, mascara puxada em gatinho ate a orelha
def cara_sneaky(p, q, c):
    x, y, z = q.T; t = np.clip((x-.085)/.075, 0, 1); c = mix(c, G.PR*.7, sm(.013, .006, np.abs(z-(.846+.075*t*t))-.010*(1-t))*sm(.080, .092, x)*sm(.06, .02, y)); return mix(c, G.BR*1.05, sm(.008, .004, np.abs(z-(.893+.02*t)))*sm(.03, .045, x)*sm(.125, .10, x)*sm(.02, -.03, y))
# Sparky: filhotao creme, olho enorme, orelhao redondo, topete, mancha clara so num olho e uma orelha escura
def cara_sparky(p, q, c):
    x, y, z = p.T; r = ln((p-A(-.070, -.10, .838))*A(1, .35, 1)); c = mix(c, G.BR, sm(.078, .066, r)*(x < -.012)*sm(.02, -.03, y)); c = mix(c, G.PR, sm(.0555, .0515, ln(p-A(-G.EYE[0], *G.EYE[1:])))); e = (z > .935)&(np.abs(x) > .07); return np.where((e&(x > 0)&(CONCHA(q) >= .005))[:, None], G.PR*1.3, c)
redonda = (lambda q: ell(q, (.137, .0, .925), (.035, .020, .037), rot('y', 28)), lambda q: ell(q, (.141, -.017, .928), (.022, .013, .024), rot('y', 28)))
pontuda = (lambda q: smin(ell(q, (.112, .012, .955), (.046, .022, .062), rot('y', 24)), cone(q, (.130, .012, .985), (.163, .014, 1.058), .022, .003), .03), lambda q: smin(ell(q, (.114, -.010, .958), (.030, .018, .050), rot('y', 24)), cone(q, (.130, -.004, .985), (.156, .003, 1.036), .011, .003), .02))
orelhao = (lambda q: smin(ell(q, (.132, -.004, .982), (.062, .015, .064), rot('y', 24)), cone(q, (.112, .0, .92), (.122, -.002, .95), .022, .016), .02), lambda q: ell(q, (.133, -.019, .982), (.050, .014, .052), rot('y', 24)))
BICHOS = dict(
    Chonky=dict(cab=cabeca(1.34, -.010, *redonda, 1.45, True), concha=redonda[1], cara=cara_chonky, CORES=('9a6440', '5e3a24', 'ecd2a8', '1d100b'), ANEIS=3.3, bico=bico(.92, 1.42, 1.22, -.004), tronco=tronco(.34), IRIS=('6b3f1c', '2a1508'), FUCA='1c1210', RABO=1.15, CARA=1.15, TR=[.040, .072, .100, .112, .100, .046], PALPEBRA=.012, extra=dentoes, tira=('Bone', 'Fivela')),     # o bone amarelo e TiBone; o de baixo so abre a clareira no pelo
    Sneaky=dict(cab=cabeca(.80, .005, *pontuda, .80), concha=pontuda[1], cara=cara_sneaky, CORES=('4a4e58', '24262d', 'c3c8d0', '0a0a0d'), ANEIS=6.2, bico=bico(1.42, .66, .76, -.004), tronco=tronco(-.16), IRIS=('9fb02c', '3f5a10'), FUCA='0c0b0c', RABO=.8, CARA=.75, TR=[.030, .046, .058, .062, .054, .024], BONE=False, CAB_HI=1.09, PALPEBRA=.010),
    Sparky=dict(cab=cabeca(.98, .012, *orelhao, .84), concha=orelhao[1], cara=cara_sparky, CORES=('b9a07c', '8b7355', 'f4e9d2', '24160e'), ANEIS=4.3, bico=bico(.80, .84, .86, .002), tronco=tronco(-.14), IRIS=('3f86a8', '123a52'), FUCA='2a1d1b', RABO=.85, CARA=.95, TR=[.030, .048, .062, .070, .064, .028], BONE=False, CAB_HI=1.08, RE=.0475, PALPEBRA=-.006))
CONCHA, ANEIS = redonda[1], 4.3
G.cor_cab_ = G.cor_cab
def cria(nome, q, frac, dens=.5):
    global PALPEBRA, CONCHA, ANEIS
    b = BICHOS[nome]; PALPEBRA, CONCHA, ANEIS = b['PALPEBRA'], b['concha'], b['ANEIS']; G.CI, G.CC, G.BR, G.PR = map(S_, b['CORES']); G.cab, G.cor_cab, G.cor_rabo = b['cab'], cor_cara(b['cara']), cor_rabo; G.TR = b['TR']; G.MAOS = b['CORES'][3]
    G.orelha_dentro = lambda p: CONCHA(mir(p)) < .004
    for k in ('IRIS', 'FUCA', 'RABO', 'BONE', 'CAB_HI', 'CARA', 'RE'):
        if k in b: setattr(G, k, b[k])
    return GV.modelo(q, frac, dens, molda_(b['bico'], b['tronco'], b.get('extra'), b.get('tira', ())))
def ficha(saida, spp, arqs, giro=0):                        # os quatro lado a lado, vestidos, na pose de respirar: a malha que a Unreal recebe
    import titulo as T, cv2
    d, ps = Cena(), T.pecas(); d.add('Chao', *box_mesh_(), S_('3a3e46'), 'piso'); TIN = [(1, .08, .06), (.95, .55, .06), (.12, .42, .16), (.42, .16, .7)]; EXT = [None, 'TiBone', 'TiOculos', 'TiFones']; ESC = [(1.05, 1.02, 1.05), (1.16, 1.18, .97), (.97, .97, 1.08), (.88, .88, .84)]
    for q, a in enumerate(arqs):
        o, M = T.boneco(a, 'Parado', 0) if q == 0 else veste(arqs[0], a); k = np.float32(ESC[q]); t = A((q-1.5)*.92, 0, 0); R = rot('z', [14, 8, -8, -14][q]+giro)
        for V, F, C, N, m in o: r = np.clip((C[:, 0]*.38-C[:, 1:].max(1))*45, 0, 1)[:, None]; C = C*(1-r)+np.float32(TIN[q])*C[:, :1]*1.15*r; d.add('b', (V*k)@R.T+t, F, C, 'pele' if m == 'pelo' else m, N@R.T)
        if EXT[q]:
            for m, l in ps[EXT[q]].b.items():
                for V, F, N, C, u in l: V = V@M['cabeca'][:3, :3].T+M['cabeca'][:3, 3]; d.add('v', (V*k)@R.T+t, F, C, 'plastico', (N@M['cabeca'][:3, :3].T)@R.T)
    im = render(d, 1600, 900 if not giro else 620, spp, A(0, -5.6, .95 if not giro else 1.15), A(0, 0, .58 if not giro else .86), 24, [(-2.4, -3.2, 3.0, .5, 40, 36, 30), (3, -1.5, 2.2, .4, 12, 16, 26), (0, 2.6, 2.4, .4, 26, 22, 18)], sky=(.03, .035, .05, .10, .11, .14), depth=4); cv2.imwrite(saida, tone(im, 1.3)[..., ::-1])
def box_mesh_(): return np.array([(-9, -9, 0), (9, -9, 0), (9, 9, 0), (-9, 9, 0)], np.float32), np.array([(0, 1, 2), (0, 2, 3)])
def veste(base, arq):                              # malha de um, clipe do outro: confere tambem que o esqueleto e o mesmo
    import titulo as T, json, struct, tempfile, os
    (j, b), (k, e) = T.ler(arq), T.ler(base); nj, nk = ([x['nodes'][i]['name'] for i in x['skins'][0]['joints']] for x in (j, k)); assert nj == nk, 'esqueleto diferente'
    n = len(j['accessors']); v = len(j['bufferViews']); of = len(b)+(-len(b) % 4); an = json.loads(json.dumps(next(a for a in k['animations'] if a['name'] == 'Parado')))
    j['bufferViews'] += [dict(x, byteOffset=x['byteOffset']+of) for x in k['bufferViews']]; j['accessors'] += [dict(x, bufferView=x['bufferView']+v) for x in k['accessors']]
    for s in an['samplers']: s['input'] += n; s['output'] += n
    j['animations'] = [an]; bb = b+b'\0'*(-len(b) % 4)+e; t = json.dumps(j).encode(); t += b' '*(-len(t) % 4); f = tempfile.mktemp('.glb'); open(f, 'wb').write(struct.pack('<III', 0x46546C67, 2, 28+len(t)+len(bb))+struct.pack('<II', len(t), 0x4E4F534A)+t+struct.pack('<II', len(bb), 0x004E4942)+bytes(bb)); o = T.boneco(f, 'Parado', 0); os.unlink(f); return o
if __name__ == '__main__':
    a = sys.argv
    if a[1] == 'ficha': ficha(a[2], int(a[3]), a[4:8], float(a[8]) if len(a) > 8 else 0)
    else: E.MATS['pelo'] = (.65, .04, 0, 0, 0); c, W, B = cria(a[1], float(a[3]), float(a[4])); GV.pele(a[2], a[1], c, W, B, [])
