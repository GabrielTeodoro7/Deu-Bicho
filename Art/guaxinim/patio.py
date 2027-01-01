"""O estacionamento do titulo em 360 graus: porta automatica, cerca, arvores, entrada, rua de tras e ceu.
python3 patio.py Patio.glb | previa saida.png | montagem (chave Patio de cenarios.json e linhas COLISAO em MEDIDAS.txt)
Metros, origem do patio (0, 0). O que ja existe mora em Content/Python/titulo.py (CENA) e nao e repetido aqui."""
import rua as RU
from rua import *
FX, FY, FG = 8.3, 21.5, -60.5                        # origem e giro da fachada do titulo
def fac(lx, ly=0.): q = rot('z', FG)@A(lx, ly, 0)+A(FX, FY, 0); return float(q[0]), float(q[1])
PORTA_L, PORTA_Y = .747, -.445; VAN = (3.3, 10.1); LP, HP, MEIA = .92, 2.30, .46
OESTE, LESTE, SUL, NORTE = -9.4, 16.0, -5.6, 33.4; VAO = (2.6, 10.0)   # cerca e entrada dos carros
def vidro(lado):                                     # folha: origem na base, no meio; o vao do vidro e so moldura (o vidro e PortaAutVidro)
    p = Peca(); a = C_['aco']*.55; [bl(p, (s*(LP/2-.035), 0, HP/2), (.07, .045, HP), a, None, .008) for s in (-1, 1)]; [bl(p, (0, 0, z), (LP-.02, .045, h), a, None, .008) for z, h in ((.06, .12), (HP-.04, .08))]; s = -lado
    p.rolo((s*(LP/2-.10), -.035, .85), (s*(LP/2-.10), -.035, 1.25), .012, 'cromo', n=8); p.cx(0, -.004, 1.02, LP-.14, .003, .05, srgb('c8ccc8')*.35); p.cx(0, -.004, 1.12, LP-.14, .003, .015, C_['verm']*.6)     # tarja de seguranca no vidro
    V = np.float32([(-LP/2+.07, 0, .12), (LP/2-.07, 0, .12), (LP/2-.07, 0, HP-.08), (-LP/2+.07, 0, HP-.08)]); k = 9
    for i in range(k):                               # reflexo riscado em diagonal: le como vidro mesmo com material opaco comum
        if i % 3 == 1: x = -.30+i*.07; p.add(np.float32([(x, -.003, .5+i*.05), (x+.035, -.003, .5+i*.05), (x+.235, -.003, 1.0+i*.10), (x+.20, -.003, 1.0+i*.10)]), [(0, 1, 2), (0, 2, 3)], frio*.012, 'luz')
    return p
def lamina(): p = Peca(); w, a, b = LP/2-.07, .12, HP-.08; V = np.float32([(-w, 0, a), (w, 0, a), (w, 0, b), (-w, 0, b)]); return p.add(V, [(0, 1, 2), (0, 2, 3)], srgb('9ab4bc')*.4)
def moldura():                                       # origem no meio do vao, no plano das folhas; atras, um corredor escuro que engana a vista
    p = Peca(); a = C_['escuro']*.9; w = LP; bl(p, (0, .02, HP+.19), (4.0, .22, .34), a, None, .02); bl(p, (0, -.10, HP+.19), (1.5, .03, .20), 'preto', None, .01); placa_(p, 'entrada', 0, -.118, HP+.19, .001, .001)
    [bl(p, (s*(w+.05), .13, HP/2+.02), (.10, .18, HP+.04), a, None, .012) for s in (-1, 1)]; [bl(p, (s*1.93, .02, HP/2), (.09, .16, HP), a, None, .012) for s in (-1, 1)]; bl(p, (0, 0, .006), (3.95, .10, .012), C_['cromo']*.5, None, .004); bl(p, (0, -.42, .008), (1.9, .72, .016), srgb('241c18'), None, .006)
    placa_(p, 'fundo', 0, .225, HP/2, 2*w+.02, HP); p.cx(0, .13, -.001, 2*w, .19, .02, 'preto'); [p.cx(s*(w+.002), .13, 0, .01, .19, HP, 'preto') for s in (-1, 1)]; p.cx(0, .13, HP-.005, 2*w, .19, .01, 'preto')
    bl(p, (0, -.13, HP+.36), (.22, .10, .08), 'preto', None, .012); p.cx(.05, -.185, HP+.345, .022, .006, .022, np.float32([1, .05, .03])*.8, 'luz'); return p                                                                                                                                                  # sensor
def chao_volta():                                    # por baixo do TiChao (1 cm): so aparece onde ele nao chega
    t = np.linspace(0, 2*np.pi, 65); V = np.r_[np.float32([(0, 10, -.01)]), np.stack([66*np.cos(t), 10+66*np.sin(t), 0*t-.01], 1)]; i = np.arange(1, 65); return Peca().add(V, np.stack([0*i, i, i+1], 1), C_['asf'])
def ceu(): 
    p = Peca(); az = np.radians(np.linspace(-180, 180, 97)); el = np.radians(np.r_[-2.5, 0, 2, 5, 10, 17, 26, 37, 50, 65, 80, 90]); a, e = np.meshgrid(az, el); O_ = A(3, 6, 1.2); D = np.stack([np.sin(a)*np.cos(e), np.cos(a)*np.cos(e), np.sin(e)], -1); C = A(0, 10, 0); o = O_-C; b = (D*o).sum(-1); r = -b+np.sqrt(b*b-(o@o)+66.**2); V = (O_+D*r[..., None]).reshape(-1, 3)
    u0, v0, u1, v1 = (k/2048 for k in UV['ceu']); h, w = a.shape; i = np.arange(h*w).reshape(h, w); q = np.stack([i[:-1, :-1], i[:-1, 1:], i[1:, 1:], i[1:, :-1]], -1).reshape(-1, 4); F = np.r_[q[:, [0, 2, 1]], q[:, [0, 3, 2]]]; g = np.cross(V[F[:, 1]]-V[F[:, 0]], V[F[:, 2]]-V[F[:, 0]]); F = F if (g*(O_-V[F[:, 0]])).sum(1).mean() > 0 else F[:, ::-1]
    return p.add(V, F, m='placa', uv=np.float32(np.stack([u0+(u1-u0)*((np.degrees(a)+180)/360*.998+.001), v0+(v1-v0)*((90-np.degrees(e))/93)*.998], -1).reshape(-1, 2)), N=un(O_-V))
def vagas(): 
    p, g = Peca(), np.random.default_rng(3); b = srgb('a9a48f')*.30
    def linha(x0, x1, y):
        x = x0
        while x < x1: d = g.uniform(.12, .55); g.random() < .88 and p.cx(x+d/2, y, .001, d*.94, .10*g.uniform(.6, 1), .002, b*g.uniform(.5, 1)); x += d
    [linha(-8.6, -4.0, y) for y in np.arange(-1.6, 21, 2.7)]; [linha(11.0, 15.4, y) for y in (-4.6, -1.9)]
    for x, y, s in ((6.3, -2.6, 1), (6.3, -9.9, 1)): p.cx(x, y, .001, .16, 1.5, .002, b*.8); V = np.float32([(x-.42, y+.6, .003), (x+.42, y+.6, .003), (x, y+1.5, .003)]); p.add(V, [(0, 1, 2)], b*.8)      # setas de quem entra
    [bl(p, (-8.75, y, .06), (.16, 1.6, .12), C_['meio']*.35, None, .03) for y in np.arange(-.25, 20, 2.7)]
    for _ in range(140): a, r = g.uniform(-9, 15.5), g.uniform(-5.4, 28); (a-VAN[0])**2+(r-VAN[1])**2 > 9 and bl(p, (a, r, .006), (g.uniform(.02, .08), g.uniform(.015, .05), .006), srgb('2e2a1c')*g.uniform(.3, 1.1), rot('z', g.uniform(0, 180)), .002)
    return p
def alambrado():                                     # painel de 3 m, corre em X; origem no meio
    p = Peca(); H = 2.1; f = C_['aco']*.30; [p.rolo((x, 0, 0), (x, 0, H+.15), .030, f, n=7) for x in (-1.5, 1.5)]; [p.rolo((-1.5, 0, z), (1.5, 0, z), .018, f, n=5) for z in (.08, H)]; d = .115
    for s in (-1, 1):
        for c in np.arange(-1.5-H, 1.5+H, d):
            a = np.array([[c, .08], [c+s*(H-.08), H]]); x = np.sort(a[:, 0])
            t = np.clip(((np.float32([-1.5, 1.5])-c)/(s*(H-.08))), 0, 1); t0, t1 = min(t), max(t)
            if t1-t0 < .02: continue
            q = lambda k: (c+s*(H-.08)*k, .08+(H-.08)*k); (xa, za), (xb, zb) = q(t0), q(t1); w = .0045; V = np.float32([(xa-w, s*.003, za), (xa+w, s*.003, za), (xb+w, s*.003, zb), (xb-w, s*.003, zb)]); p.add(V, [(0, 1, 2), (0, 2, 3), (2, 1, 0), (3, 2, 0)], f*1.3)
    [fio(p, [(-1.5, 0, H+z), (0, .02, H+z-.03), (1.5, 0, H+z)], .004, f, 3) for z in (.08, .14)]; return p
def folhas(p, g, pts, nn, tam, n):
    k = g.integers(0, len(pts), n); c = pts[k]+nn[k]*.03; a = un(g.normal(size=(n, 3))).astype(np.float32); b = un(np.cross(a, nn[k])).astype(np.float32); s = tam*g.uniform(.6, 1.4, (n, 1)).astype(np.float32); V = np.stack([c-a*s, c+b*s*.45, c+a*s, c-b*s*.45], 1).reshape(-1, 3); i = np.arange(n)*4; F = np.r_[np.stack([i, i+1, i+2], 1), np.stack([i, i+2, i+3], 1)]; cor = np.repeat(mix(C_['mata'], C_['mata2'], g.random(n))*g.uniform(.25, .7, (n, 1)), 4, 0); p.add(V, np.r_[F, F[:, ::-1]], cor)
def moita():                                         # 3 m de moita, para encostar na cerca
    p, g = Peca(), np.random.default_rng(5); B_ = [(x, g.uniform(-.1, .1), g.uniform(.25, .55), g.uniform(.34, .52)) for x in np.arange(-1.4, 1.5, .4)]
    def f(q):
        d = 9.
        for x, y, z, r in B_: d = smin(d, ell(q, (x, y, z), (r, r*.8, r*1.1)), .12)
        return smax(d-.05*noise(q, 5), -q[..., 2]-.02, .02)
    V, F = sculpt(f, (-2.1, -.7, -.05), (2.1, .7, 1.3), .085); N = grad(f, V, 5e-3); p.add(V, F, C_["mata"]*.22*(1+.4*noise(V, 7)[:, None]), N=N); folhas(p, g, V, N, .075, 1500); return p
def arvore(s):
    p, g = Peca(), np.random.default_rng(30+s); h = (3.1, 3.9)[s]; topo = [(0, 0, h), (g.uniform(-.6, .6), .3, h+1.2), (-1.0, .1, h+.5), (1.0, -.2, h+.6), (.1, -.9, h+.4)]; fio(p, [(0, 0, 0), (.06, .02, 1.2), (-.05, .05, h-.6), (0, 0, h+.4)], [.20, .13, .11, .06], C_['tronco']*.5, 8); [fio(p, [(0, .03, h-.9), tuple(A(*t)*.55+A(0, 0, h*.42)), t], [.07, .05, .02], C_['tronco']*.45, 6) for t in topo[1:]]
    def f(q):
        d = 9.
        for i, t in enumerate(topo): d = smin(d, ell(q, t, ((1.25, 1.0, .9, .95, .85)[i], 1.0, .85)), .3)
        return d-.16*noise(q, 2.2)-.05*noise(q, 6)
    V, F = sculpt(f, (-2.6, -2.4, h-1.4), (2.6, 2.4, h+2.7), .19); N = grad(f, V, 8e-3); p.add(V, F, C_["mata"]*.20*(1+.4*noise(V, 4)[:, None]), N=N); folhas(p, g, V, N, .17, 2600); return p
def abrigo():                                        # abrigo de carrinhos: 3,2 x 2,2, aberto para -Y, com carrinhos encaixados
    p = Peca(); a = C_['escuro']; [p.rolo((x, y, 0), (x, y, 2.05+.12*(y < 0)), .035, a, n=8) for x in (-1.55, 1.55) for y in (-1.0, 1.0)]; [p.rolo((x, -1.0, .9), (x, 1.0, .9), .022, a, n=6) for x in (-1.55, 0, 1.55)]; p.rolo((-1.55, 1.0, .9), (1.55, 1.0, .9), .022, a, n=6)
    t = np.linspace(-1.75, 1.75, 57); z = .018*np.sin(t*2*np.pi/.125*.5); V = np.r_[np.stack([t, 0*t-1.2, 2.20+z], 1), np.stack([t, 0*t+1.2, 2.04+z], 1)]; i = np.arange(56); F = np.r_[np.stack([i, i+1, i+58], 1), np.stack([i, i+58, i+57], 1)]; p.add(V, F, C_['azul']*.35).add(V-A(0, 0, .012), F[:, ::-1], C_['azul']*.18); placa_(p, 'vaga', 0, -1.215, 1.98, .001, .001)
    bl(p, (0, -1.2, 2.10), (3.4, .04, .22), C_['azul']*.5, None, .006); c = L.carrinho()
    for x, n in ((-.78, 3), (.78, 2)): [p.add(V+A(x, .55-.30*k, 0), F, C*.6, m, u, N) for k in range(n) for m, l in c.b.items() for V, F, N, C, u in l]
    return p
def banco(): p = Peca(); [bl(p, (0, y, z), (1.7, .10, .035), C_['pinho'] if 'pinho' in C_ else C_['madeira']*.6, None, .008) for y, z in ((-.17, .44), (-.05, .445), (.07, .45), (.20, .62), (.22, .76))]; [(bl(p, (x, .0, .21), (.06, .44, .42), C_['meio']*.4, None, .015), bl(p, (x, .22, .60), (.05, .05, .45), C_['meio']*.4, None, .01)) for x in (-.66, .66)]; return p
def lixeira():                                       # cacamba com tampa entreaberta
    p = Peca(); v = srgb('2f5a3c')*.55; bl(p, (0, 0, .66), (1.9, 1.05, 1.02), v, None, .03); [bl(p, (x, -.535, .66), (.07, .05, .96), v*.8, None, .01) for x in (-.9, -.32, .32, .9)]; bl(p, (0, 0, 1.16), (2.0, 1.14, .07), v*.8, None, .015); placa_(p, 'lixo', 0, -.566, .80, .56, .244)
    for s in (-1, 1): bl(p, (s*.49, .02, 1.25+.05*(s > 0)), (.95, 1.12, .035), C_['preto']*2, rot('x', -3-9*(s > 0)), .012); [tr_(p, [(0, -.03), (.08, -.03), (.08, .03), (0, .03)], (s*.75, y, .08), 'preto', 14, R=rot('y', 90)) for y in (-.38, .38)]
    for x, y, r in ((.55, -.28, .22), (1.25, -.1, .27), (1.32, .38, .20)): f = lambda q, c=A(x, y, (1.28 if x < 1 else r*.8)), r=r: ell(q, c, (r, r*.9, r*.85))-.02*noise(q, 12); V, F = sculpt(f, (x-.4, y-.4, -.02 if x > 1 else 1.0), (x+.4, y+.4, .6 if x > 1 else 1.6), .03); p.add(V, F, C_['preto']*2.5, N=grad(f, V, 3e-3))
    return p
def canteiro():                                      # canteiro de meio-fio com moita e guimba
    p, g = Peca(), np.random.default_rng(8); m = moita(); [p.add(V*A(.95, .8, .75)+A(0, 0, .12), F, C, q, u, N) for q, l in m.b.items() for V, F, N, C, u in l]; [bl(p, (0, y, .09), (3.4, .14, .22), C_['meio']*.40, None, .025) for y in (-.62, .62)]; [bl(p, (x, 0, .09), (.14, 1.24, .22), C_['meio']*.40, None, .025) for x in (-1.63, 1.63)]; p.cx(0, 0, .0, 3.2, 1.2, .13, srgb('1e1712')); return p
def placa_vaga(): p = Peca(); p.rolo((0, .03, 0), (0, .03, 2.35), .028, 'cromo', n=8); bl(p, (0, 0, 1.95), (.74, .02, .74), 'preto', None, .006); placa_(p, 'vaga', 0, -.012, 1.95, .70, .70); return p
def entrada():                                       # guarita, cancela baixada e totem; origem no meio do vao (7,4 m), dentro = +Y
    p = Peca(); m = (VAO[1]-VAO[0])/2; c = srgb('6e6a5c')*.40; x = -m-.95; bl(p, (x, -1.0, .55), (1.5, 1.5, 1.1), c, None, .02); [bl(p, (x+a*.71, -1.0+b*.71, 1.65), (.08, .08, 1.1), 'escuro', None, .008) for a in (-1, 1) for b in (-1, 1)]; bl(p, (x, -1.0, 2.26), (1.9, 1.9, .14), c*.7, None, .03); p.cx(x, -1.0, 2.17, .5, .10, .02, morno*.35, 'luz'); bl(p, (x+.1, -.75, 1.15), (1.1, .4, .05), 'madeira', None, .01); bl(p, (x-.1, -1.05, .95), (.42, .42, .10), 'courino' if 'courino' in C_ else 'verm', None, .03)
    bl(p, (-m+.30, -.1, .50), (.28, .34, 1.0), C_['amarelo']*.40, None, .03); n = 12; l = 2*m-.75; [bl(p, (-m+.42+(k+.5)*l/n, -.1, .96), (l/n, .05, .09), (C_['verm'] if k % 2 else C_['creme'])*.55, None, .004) for k in range(n)]; p.rolo((m-.33, -.1, 0), (m-.33, -.1, .92), .035, 'escuro', n=8); p.cx(-m+.30, -.28, .86, .06, .01, .06, np.float32([1, .1, .05])*.6, 'luz')
    x = m+1.0; [bl(p, (x+a, -1.2, 1.5), (.12, .14, 3.0), 'escuro', None, .01) for a in (-.72, .72)]; bl(p, (x, -1.2, 2.55), (1.5, .16, 2.1), 'preto', None, .02); [placa_(p, 'entrada', x, -1.2+s*.09, 2.55, 1.36, 1.98, rot('z', 0 if s < 0 else 180)) for s in (-1, 1)]; return p
def rua_tras():                                      # a rua atras da cerca: calcadas, asfalto ja e do chao; 60 m em X, origem no meio-fio de ca
    p, g = Peca(), np.random.default_rng(9)
    for y0, y1 in ((-2.0, 0), (-11.0, -8.6)): p.cx(0, (y0+y1)/2, -.05, 64, y1-y0, .17, C_['calc']*.20); [bl(p, (x, y0+.07 if y0 > -5 else y1-.07, .05), (1.98, .14, .19), C_['meio']*.42*g.uniform(.8, 1.1), None, .02) for x in np.arange(-31, 32, 2)]
    [p.cx(x, -5.3, 0, 2.2, .12, .004, C_['tinta_a']) for x in np.arange(-30, 31, 4)]; return p
def muro_doca():                                     # fecha do canto da fachada ate a cerca do leste, no espaco da fachada
    p = Peca(); c = srgb('4b5058')*.5; x0, x1 = 9.05, 15.7; m = (x0+x1)/2; p.cx(m, .25, 0, x1-x0, .5, 3.6, c*.8); bl(p, (m, .25, 3.64), (x1-x0+.1, .62, .14), c*.6, None, .02); bl(p, (10.9, -.03, 1.35), (2.5, .08, 2.7), C_['porta_r']*.25, None, .01); [bl(p, (10.9, -.08, .1+k*.13), (2.3, .03, .12), C_['porta_r']*(.34 if k % 7 else .22), None, .008) for k in range(20)]; bl(p, (10.9, -.10, 2.84), (.5, .16, .09), 'preto', None, .01); p.cx(10.9, -.12, 2.78, .4, .10, .012, morno*.6, 'luz'); [bl(p, (x, -.10, .28), (.22, .18, .5), 'preto', None, .03) for x in (9.75, 12.05)]; return p
def pecas():
    L.placas = atlas_; g = rua_tras(); d = dict(PortaAut0=vidro(1), PortaAut1=vidro(-1), PortaAutVidro=lamina(), PortaMoldura=moldura(), PatioChao=chao_volta(), PatioCeu=ceu(), PatioVagas=vagas(), Alambrado=alambrado(), Moita=moita(), ArvoreA=arvore(0), ArvoreB=arvore(1), AbrigoCarrinhos=abrigo(), Banco=banco(), Lixeira=lixeira(), Canteiro=canteiro(), PlacaVaga=placa_vaga(), PatioEntrada=entrada(), PatioRua=g, MuroDoca=muro_doca())
    d.update(PatioPredioA=predio(0), PatioPredioB=predio(2), PatioPredioC=predio(3), PatioPoste=TI.poste()); return d
_e = (VAO[0]+VAO[1])/2; _p = lambda lx, ly, n, g=0, t=None: (n, *fac(lx, ly), 0, FG+g, t)
CERCA = [(OESTE, SUL+1.5+3*k, 90) for k in range(13)]+[(OESTE+1.5+3*k, NORTE, 0) for k in range(4)]+[(LESTE, SUL+1.5+3*k, 90) for k in range(5)]+[(OESTE+1.5+3*k, SUL, 0) for k in range(4)]+[(VAO[1]+1.5+3*k, SUL, 0) for k in range(2)]
_f = lambda x, y, g: (x-.75*(x == OESTE)+.75*(x == LESTE), y+.75*(y == NORTE)-.75*(y == SUL))    # a moita fica do lado de fora
PATIO = dict(pecas=[('PatioCeu', 0, 0, 0, 0, None), ('PatioChao', 0, 0, 0, 0, None), ('PatioVagas', 0, 0, 0, 0, None), _p(PORTA_L-MEIA, PORTA_Y, 'PortaAut0', 0, 'PortaAut0'), _p(PORTA_L+MEIA, PORTA_Y, 'PortaAut1', 0, 'PortaAut1'), _p(PORTA_L, PORTA_Y, 'PortaMoldura'), _p(0, 0, 'MuroDoca')]
    +[('Alambrado', x, y, 0, g, None) for x, y, g in CERCA]+[('Moita', *_f(x, y, g), 0, g+180*(i % 2), None) for i, (x, y, g) in enumerate(CERCA)]
    +[('Arvore'+'AB'[i % 2], x, y, 0, i*67 % 360, None) for i, (x, y) in enumerate(((-12, -3), (-12.6, 3.5), (-11.8, 9), (-13, 15.5), (-12, 22), (-12.5, 29), (-8, 36.5), (18.6, -4), (19.4, 2.4), (18.5, 8.5), (-6.5, -7.0), (13.6, -7.0)))]
    +[('AbrigoCarrinhos', 13.6, 3.4, 0, -90, None), _p(6.6, -.75, 'Banco'), _p(13.9, -.95, 'Lixeira', 4), ('Canteiro', -6.6, 23.6, 0, 8, None), ('Canteiro', 12.6, -4.75, 0, 0, None), ('PlacaVaga', -8.9, 5.2, 0, 78, None), ('PlacaVaga', 9.6, 2.2, 0, -28, None), ('PatioEntrada', _e, SUL, 0, 0, None), ('PatioRua', 0, SUL-3.0, 0, 0, None), ('PatioPoste', 1.4, SUL-3.3, .12, 0, None), ('PatioPoste', 14.5, SUL-3.3, .12, 0, None)]
    +[('PatioPredio'+k, x, SUL-14.0, 0, 180, None) for k, x in zip('CABCAB', (-20, -12, -4, 4, 12, 20))],
    camera=((3.0, 16.0, 1.7), (5.2, -6, 1.3), 46), luzes=[('PosteRua1', (1.8, -9.7, 5.0), .15, (1, .60, .26), 16), ('PosteRua2', (15, -9.7, 5.0), .15, (1, .60, .26), 12), ('Guarita', (1.65, -6.6, 2.05), .08, (1, .72, .4), 1.2), ('Doca', (*fac(10.9, -.5), 2.6), .08, (1, .66, .34), 2.5), ('Abrigo', (13.2, 3.4, 1.9), .10, (.7, .85, 1), 1.6), ('PortaAut', (*fac(PORTA_L, -1.0), 2.5), .10, (1, .80, .55), 1.4), ('LuarOeste', (-7, 9, 7), .5, (.35, .52, 1), 7), ('LuarFundo', (5, -2, 7), .5, (.35, .52, 1), 6)])
def colisoes(d):                                     # caixa de cada peca solida, em cm da Unreal
    o = []; D_ = TI.pecas(); cx = lambda p: (lambda V: (V.min(0), V.max(0)))(np.concatenate([x[0] for l in p.b.values() for x in l]))
    def poe(n, x, y, z, g, a, b, k=1): a, b = np.float64(a)*k, np.float64(b)*k; c = rot('z', g)@((a+b)/2)+A(x, y, z); h = (b-a)/2; o.append('COLISAO %s %.0f %.0f %.0f %.0f %.0f %.0f %.1f' % (n, c[0]*100, -c[1]*100, c[2]*100, *(h*100), -g))
    e0, e1 = PORTA_L-LP, PORTA_L+LP; [poe(n, FX, FY, 0, FG, (a, y0, 0), (b, 1.0, 6.2)) for n, a, b, y0 in (('FachadaE', -12.15, e0-.15, -.25), ('FachadaPorta', e0-.15, e1+.15, -.50), ('FachadaD', e1+.15, 9.15, -.25))]
    for n, x, y, z, g, k in TI.CENA['pecas']:
        if n in ('TiMuro', 'TiEngradado', 'TiCaixote', 'TiCarrinho'): poe(n, x, y, z, g, *cx(D_[n]), k)
        if n == 'TiPoste': poe(n, x, y, z, g, (-.2, -.2, 0), (.2, .2, 5.4), k)
    H = 2.4; poe('CercaO', OESTE, 0, 0, 0, (-.1, SUL, 0), (.1, NORTE, H)); poe('CercaN', 0, NORTE, 0, 0, (OESTE, -.1, 0), (fac(-12.15, 0)[0]+.4, .1, H)); poe('CercaL', LESTE, 0, 0, 0, (-.1, SUL, 0), (.1, 9.4, H)); poe('CercaS1', 0, SUL, 0, 0, (OESTE, -.1, 0), (VAO[0], .1, H)); poe('CercaS2', 0, SUL, 0, 0, (VAO[1], -.1, 0), (LESTE, .1, H)); poe('Cancela', 0, SUL, 0, 0, (VAO[0], -.25, 0), (VAO[1], .1, H))
    for n, x, y, z, g, _ in PATIO['pecas']:
        if n in ('AbrigoCarrinhos', 'Banco', 'Lixeira', 'Canteiro', 'MuroDoca'): poe(n, x, y, z, g, *cx(d[n]))
        if n == 'PlacaVaga': poe(n, x, y, z, g, (-.1, -.05, 0), (.1, .1, 2.4))
    return o
if __name__ == '__main__':
    d = pecas(); lista(d)
    if sys.argv[1] == 'montagem':
        grava(Patio=montagem(PATIO), Rua=montagem(RUA)); arq = Path('/mnt/user-data/outputs/DeuBicho/Modelos/MEDIDAS.txt'); t = arq.read_text(encoding='utf-8').split('PATIO (')[0].rstrip(); c = colisoes(d); print('\n'.join(c)); f0, f1 = (fac(PORTA_L+s*MEIA, PORTA_Y) for s in (-1, 1))
        arq.write_text(t+'''

PATIO (cm da Unreal, origem do patio; chave Patio)
PortaAut0 (%.0f,%.0f) e PortaAut1 (%.0f,%.0f), yaw %.1f, folha 92x230, vao 184. Curso 88 cm no X proprio: PortaAut0 vai para -X, PortaAut1 para +X. Origem na base, no meio da folha
SM_PortaAutVidro: a lamina de vidro de uma folha, mesma origem; prenda uma em cada folha com material translucido. Nao esta em cenarios.json
SM_PatioCeu: material sem luz igual ao do TiCeu (textura placa do Patio x 9), sem sombra, sem colisao. SM_PatioChao: use M_TI_Asfalto (fica 1 cm abaixo do TiChao)
RUA (chave Rua): modulo 4800 cm em Y, de -2400 a 2400; RuaTrecho tem 1200, predios 800. A van fica em (0,0). SM_RuaFundo e as luzes nao correm. Meio-fio da direita x -220, da esquerda x 580
COLISAO nome x y z meiaX meiaY meiaZ yaw
''' % (f0[0]*100, -f0[1]*100, f1[0]*100, -f1[1]*100, -FG)+'\n'.join(c)+'\n', encoding='utf-8')
    elif sys.argv[1] == 'previa':
        c = Cena(); textura(); fic = Peca(); [em_cena(c, d[n], (x, y, z), g) for n, x, y, z, g, _ in PATIO['pecas'] if n not in ('PatioCeu', 'PatioChao')]; T_ = TI.pecas(); [em_cena(c, T_[n], (x, y, z), g) for n, x, y, z, g, k in TI.CENA['pecas'] if n not in ('TiCeu', 'TiCartaz', 'TiPilha', 'TiChaoLatas', 'TiChao')]; em_cena(c, Peca().cx(0, 10, -.07, 130, 130, .06, C_['asf'])); em_cena(c, Peca().cx(0, 0, .3, 1.7, 3.5, 1.5, srgb('cfc3a4')*.6), (*VAN, 0), 15); c.h = []; im = []; L.placas = atlas_
        lz = [(*p, r, *(np.float32(k)*i*3)) for _, p, r, k, i in PATIO['luzes']]+[(6.2, 19.6, 4.6, .5, 60, 3, 2), (4., 15.9, 5., .15, 26, 16, 7), (6, 14, 11, .5, 66, 104, 190)]
        for e, a, f in (((0, 0, .7), (0, 10, 1.35), 36), ((6, 1, 1.5), (-9, 9, 1.6), 56), ((8, 9, 1.5), (5.5, -6, 1.4), 60), ((5.2, 17.6, 1.3), (*fac(PORTA_L, 0), 1.4), 54)): im.append(np.ascontiguousarray(tone(render(c, 640, 360, 8, e, a, f, lz, sky=(.010, .016, .030, .010, .014, .022), depth=2), 1.6)))
        cv2.imwrite(sys.argv[2], np.vstack([np.hstack(im[:2]), np.hstack(im[2:])])[..., ::-1]); x0, y0, x1, y1 = UV['ceu']; cv2.imwrite('/tmp/f/mo/ceu.png', cv2.resize(np.clip(atlas_()[y0:y1]*2.5, 0, 255).astype(np.uint8), (1024, 424))[..., ::-1])
    else: glb(d, sys.argv[1])
