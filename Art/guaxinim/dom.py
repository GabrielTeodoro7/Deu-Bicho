"""Dom Guaxin, o chefao.  python3 dom.py saida.glb qualidade fracao_do_pelo
Esqueleto do guaxinim jogavel, com oito dedos e a latinha como ossos folha a mais. A origem dele e a da poltrona (toca.py); no jogo usa a mesma escala .85.
Nenhum clipe mexe no 'queixo': a boca fica livre para a fala."""
import sys
from guaxinim import *
import guaxinim as G, escultura as E
from exportar import mechas
from exportar_fiscal import pele
from esqueleto import matrizes, posar
from golpe import fisica
import guaxinim_vivo as GV
from guaxinim_vivo import estica, ossos_, pesos_, gira, ESC, FPS, O
CARV, VINHO, CREME, OURO, OCRE = map(srgb, ('2b2e35', '5c1620', 'e2d6bc', 'c79a3e', 'a8781f'))
# ---------------------------------------------------------------- cabeca: queixada pesada, palpebra a meio, boca fechada e torta
MATS['pelo'] = (.65, .04, 0, 0, 0); E.MI.setdefault('pelo', len(E.MI))
LIN = lambda x: .757-(x/.047)**2*.0095+x*.05                              # linha da boca: reta, com um canto que quase sorri
def cab_d(p):
    q = mir(p); d = ell(p, (0, .02, .85), (.146, .135, .118)); d = smin(d, ell(q, (.108, -.018, .768), (.092, .09, .073), rot('y', 24)), .07)
    d = smin(d, ell(p, (0, -.035, .735), (.105, .105, .062)), .05); d = smin(d, ell(p, (0, -.135, .783), (.069, .085, .051)), .05); d = smin(d, cone(p, (0, -.1, .845), (0, -.222, .806), .052, .028), .045)
    d = smin(d, ell(q, (.033, -.188, .772), (.039, .041, .033)), .025); d = smin(d, ell(p, (0, -.158, .735), (.044, .052, .024)), .02); d = smin(d, cone(p, (0, .03, .76), (0, .02, .62), .088, .1), .05)
    d = smin(d, cone(q, (.022, -.118, .886), (.104, -.086, .884), .023, .02), .035)                                                       # arcada baixa
    e = smin(ell(q, (.134, .012, .93), (.043, .024, .05), rot('y', 26)), cone(q, (.138, .014, .945), (.16, .016, .985), .024, .011), .03); e = smax(e, -ORE(q), .01); e = smax(e, -sph(p, (.181, .012, .957), .0125), .003); d = smin(d, e, .022)   # um rasgo na orelha
    d = smax(d, -sph(q, EYE, RE+.0015), .006); lid = np.abs(sph(q, EYE, RE+.0036))-.0036; o = q-A(*EYE)
    up = -(o[..., 2]-.0062-o[..., 0]*.13); lo = o[..., 2]+.0245-o[..., 0]*.12; d = smin(d, smax(lid, np.minimum(up, lo), .004), .007)
    d = smin(d, smax(cone(q, (.036, -.136, .806), (.098, -.115, .798), .009, .006), -sph(q, EYE, RE+.001), .003), .012)                      # bolsa do olho
    pm = p.copy(); pm[..., 2] = p[..., 2]-LIN(p[..., 0])+.757; return smax(d, -ell(pm, (0, -.187, .757), (.045, .07, .0092)), .006)
def fecha(V):                                      # a boca e esculpida aberta (a malha separa os labios) e fechada aqui, por cima dos dentes
    x, y, z = V.T; s = z-LIN(x); h = .0092*np.sqrt(np.clip(1-(x/.045)**2-((y+.187)/.07)**2, 0, 1)); k = np.exp(-(np.maximum(np.abs(s)-h, 0)/.012)**2); V = V.copy()
    V[:, 2] += np.where(s > 0, -(h-.0052)*(h > .0052), h+.0040*(h > .003))*k; return V
CX, CR_ = A(0, .022, .944), rot('x', 5)@rot('y', 6)
def aba(q): z = q[..., 2]-.034*np.abs(q[..., 0]/.13)**2.2+.012*(q[..., 1]/.16)**2; e = ln(q[..., :2]*A(1/.138, 1/.163)); return z, e
def copa(q): return smax(smin(ell(q, (0, 0, .018), (.105, .121, .1)), smax(ln(q[..., :2]*A(1.0, .87))-.104, np.abs(q[..., 2]-.01)-.022, .01), .02), -(q[..., 2]+.006), .003)
def chapeu(p):                                     # coco: copa redonda, aba que enrola dos lados e passa por cima das orelhas
    q = (p-CX)@CR_; z, e = aba(q); c = copa(q)
    b = smax((e-1)*.14, np.abs(z)-.0042, .002); b = smin(b, ln(np.stack([(e-.985)*.14, z-.0035], -1))-.0052, .003); return smin(c, b, .008)
def fita(p): q = (p-CX)@CR_; return smax(copa(q)-.0032, np.abs(q[..., 2]-.0235)-.0165, .002)
# ---------------------------------------------------------------- roupa: camadas em cima do mesmo tronco
def T0(p):
    q = mir(p); d = cone(p, (0, .022, .58), (0, .012, .41), .112, .15); d = smin(d, ell(p, (0, -.05, .405), (.183, .19, .137)), .07); d = smin(d, ell(p, (0, .015, .33), (.162, .137, .085)), .05)
    d = smin(d, ell(p, (0, -.035, .54), (.118, .1, .08)), .06); return smin(d, ell(q, (.09, .02, .58), (.074, .078, .058)), .05)
XO = lambda z: np.interp(z, [.26, .33, .42, .50, .60, .68], [.118, .088, .062, .050, .046, .052]).astype(np.float32)
def camisa(p): return smax(smax(T0(p)-.003, np.maximum(np.abs(p[..., 0])-.085, p[..., 1]-.02), .003), .47-p[..., 2], .003)
def colete(p): x, z = np.abs(p[..., 0]), p[..., 2]; d = smax(T0(p)-.0117, np.maximum(x-XO(z)-.03, p[..., 1]+.03), .002); return smax(smax(d, (z-.502-1.75*x)*.5, .002), (.283+.16*np.abs(x-.045)-z)*.9, .002)
def ruga(p): return .0022*noise(p*A(1, 1, .6), 15)+.001*noise(p, 40)
def paleto(p):
    x, z, y = np.abs(p[..., 0]), p[..., 2], p[..., 1]; d = T0(p)-.021-ruga(p); d = smax(d, np.where(y < 0, XO(z)-x, -.05), .003); d = smax(d, .27+.05*np.maximum(.13-x, 0)*(y < 0)-z, .003)
    return smax(smax(d, -cone(p, (0, .012, .6), (0, -.01, .72), .098, .112), .004), smax(np.abs(x)-.0016, np.maximum(-y, z-.36), .001)*-1, .003)   # fenda atras
def lapela(p):
    x, z = np.abs(p[..., 0]), p[..., 2]; u = x-XO(z); w = np.interp(z, [.385, .54, .60, .66], [0, .041, .037, .03]).astype(np.float32); d = np.abs(T0(p)-.0245)-.0032; d = smax(d, np.maximum(np.maximum(-u-.001, u-w), np.maximum(p[..., 1]-.0, z-.645)), .002)
    return smax(d, -np.maximum(np.abs(z-.576-.45*(u-.012))-.34*(u-.012), .012-u)*.9, .001)
def gola(p): return smax(smax(np.abs(cone(p, (0, .016, .61), (0, .03, .672), .125, .106))-.004, np.abs(p[..., 2]-.646)-.021, .003), -.035-p[..., 1], .004)
def casca(V, F, off): F = F[(T0(V) > off)[F].any(1)]; u, i = np.unique(F, return_inverse=True); return V[u], i.reshape(-1, 3)   # joga fora o miolo que ninguem ve
def chapa(pts, off, esp=.0016):                    # recorte de pano assentado no peito
    P = np.float32([(x, fy(x, z, off), z) for x, z in pts]); n = len(P); m = P.mean(0)+A(0, -.001, 0); V = np.r_[P, m[None], P+A(0, esp, 0)]; j = np.arange(n); k = (j+1) % n; return V, np.r_[np.stack([0*j+n, j, k], 1), np.stack([j, j+n+1, k+n+1], 1), np.stack([j, k+n+1, k], 1)]
def colarinho(p):
    x, z = np.abs(p[..., 0]), p[..., 2]; d = np.abs(cone(p, (0, .0, .61), (0, .012, .69), .112, .100))-.0032; b = .634-.045*sm(.0, .045, x)*sm(.085, .045, x)*(p[..., 1] < 0); return smax(smax(d, np.maximum(b-z, z-.672), .002), np.where(p[..., 1] < 0, .010+.55*(.665-z)-x, -.05), .002)
def fy(x, z, off):                                 # frente do tronco inflado
    y = np.linspace(-.32, .0, 500, dtype=np.float32); d = T0(np.stack([0*y+x, y, 0*y+z], -1).astype(np.float32))-off; return float(y[np.argmax(d < 0)])
def gravata(p):
    x, z = np.abs(p[..., 0]), p[..., 2]; w = np.interp(z, [.47, .52, .60, .625], [.026, .023, .013, .010]).astype(np.float32); d = smax(np.abs(T0(p)-.0055-.004*np.maximum(1-(x/.02)**2, 0))-.0035, np.maximum(x-w, np.maximum(.46-z, p[..., 1])), .003)
    no = smax(ell(p, (0, YN, .632), (.0195, .0145, .0185)), (x-.011-.5*(z-.618))*.9, .004); return smin(np.minimum(smax(d, z-.628, .002), 9), no, .004)
YN = -.112
def manga(p):
    q = mir(p); a = cone(q, (.118, .015, .578), (.212, .008, .42), .066, .057); b = cone(q, (.212, .008, .42), (.2365, -.0225, .32), .055, .046); ax = un(A(.0245, -.0305, -.1)); t = (q-A(.212, .008, .42))@ax
    d = smin(a, b, .025)-ruga(p)-.0035*np.sin(t*190+noise(p, 9)*2)*np.exp(-(t/.035)**2); return smax(smax(d, t-.094, .004), .108+.1*(.60-q[..., 2])*0-q[..., 0]+.0*t, .02)
def punho(p): q = mir(p); return smax(smax(np.abs(cone(q, (.234, -.0195, .335), (.2395, -.0265, .309), .0375, .0375))-.003, (q-A(.2395, -.0265, .309))@un(A(.0245, -.0305, -.1)), .002), .30-q[..., 2]*1.-.01, .001)
def calca(p):
    q = mir(p); d = ell(p, (0, .018, .315), (.155, .130, .092)); d = smin(d, ell(q, (.1, 0, .232), (.081, .102, .108)), .035); d = smin(d, cone(q, (.122, -.005, .16), (.138, .012, .05), .066, .056), .045)
    return smax(d-ruga(p)*1.3-.003*np.exp(-((p[..., 2]-.062)/.008)**2), .05-p[..., 2], .004)
def pes(p): return smax(corpo(p), p[..., 2]-.085, .004)
def riscas(f, cen, dr, rmax, larg=.0011, sobe=.0011):  # risca de giz: fita fina deitada no tecido (nao depende da resolucao da malha)
    cen, dr = np.float32(cen), un(np.float32(dr)); a, b = np.full(len(cen), .012), np.full(len(cen), rmax)
    for _ in range(18): m = (a+b)/2; k = f((cen+dr*m[:, None]).astype(np.float32)) < 0; a, b = np.where(k, m, a), np.where(k, b, m)
    P = (cen+dr*a[:, None]).astype(np.float32); N = grad(f, P); T = un(np.gradient(P, axis=0)); S = un(np.cross(T, N))*larg; P = P+N*sobe; n = len(P); i = np.arange(n-1); return np.r_[P-S, P+S], np.r_[np.stack([i, i+n+1, i+1], 1), np.stack([i, i+n, i+n+1], 1)], P
LATA = A(.2445, .020, .262)                        # no repouso a latinha ja esta na mao esquerda, eixo ao longo de X
def lata():
    r, h = .030, .042; pf = [(0, -h/2), (r*.95, -h/2), (r, -h/2+.0015), (r*.965, -h/2+.004), (r*.965, -h*.28), (r*.966, -h*.28), (r*.966, h*.28), (r*.965, h*.28), (r*.965, h/2-.004), (r, h/2-.0015), (r*.95, h/2), (r*.9, h/2-.001), (r*.9, h/2-.006), (r*.88, h/2-.006), (0, h/2-.0045)]
    n = 26; t = np.linspace(0, 2*np.pi, n, endpoint=False); V = np.concatenate([np.stack([a*np.cos(t), a*np.sin(t), 0*t+z], 1) for a, z in pf]).astype(np.float32); al = srgb('b59a5a'); C = np.repeat([al*.8, al*.8, al, al, al, VINHO*1.2, VINHO*1.2, al, al, al, al, al*.6, al*.4, srgb('7a3a16'), srgb('a85a22')], n, 0); F = []
    for a in range(len(pf)-1): j = np.arange(n); k = (j+1) % n; F += [np.stack([a*n+j, a*n+k, a*n+n+k], 1), np.stack([a*n+j, a*n+n+k, a*n+n+j], 1)]
    F = np.concatenate(F); tp = np.float32([(0, 0, 0)]+[(r*.88*np.cos(a), r*.88*np.sin(a), .0012*np.cos(3*a)) for a in t]); tp = tp@rot('y', 62).T+A(r*1.0, 0, h/2+r*.78); o = len(V); V = np.r_[V, tp]; j = np.arange(n); F = np.r_[F, np.stack([0*j+o, o+1+j, o+1+(j+1) % n], 1), np.stack([0*j+o, o+1+(j+1) % n, o+1+j], 1)]; C = np.r_[C, np.tile(al*1.1, (n+1, 1))]
    e = (np.abs(V[:, 2]) < .0058)[:, None]&(np.arange(len(V)) < o)[:, None]; return (V@np.float32([(0, 0, -1), (0, 1, 0), (1, 0, 0)]).T+LATA).astype(np.float32), F, np.where(e, CREME, C)
DED = [[(x := .226+.0125*k, y := -.046+.007*k, .268), (x+.003, y-.01, .238), (x+.001, y-.008, .212+abs(k-1.4)*.005)] for k in range(4)]
# ---------------------------------------------------------------- cores do pelo velho
def cor_d(p):
    q = mir(p); x, y, z = q[..., 0], q[..., 1], q[..., 2]; c = cor_cab(p); br = srgb('e9e2d6'); foc = sm(-.085, -.14, y+noise(p, 24)*.01)*sm(.85, .81, z+noise(p, 30)*.006)*sm(.082, .055, x); quei = sm(.775, .745, z)*sm(.06, -.04, y)
    sal = np.clip(noise(p, 70)*.35+.08, 0, .5)*(1-.93*sm(.075, .03, c.mean(-1)))+.02; c = mix(c, br*.8, sal); return mix(c, br, np.maximum(foc*.88, quei*.75))
CIC = [(.040, .938), (.052, .912), (.060, .884), None, (.093, .800), (.102, .776), (.106, .752)]             # cicatriz: corta a sobrancelha esquerda e volta embaixo do olho
def cicatriz(p):
    o = np.full(p.shape[:-1], 9., np.float32); q = p[..., [0, 2]]
    for a, b in zip(CIC, CIC[1:]):
        if a and b: a, b = A(*a), A(*b); e = b-a; h = np.clip(((q-a)@e)/(e@e), 0, 1); o = np.minimum(o, ln(q-a-h[..., None]*e))
    return np.where(p[..., 1] < 0, o, 9)
def raio(f, x, z): y = np.linspace(-.3, 0, 900, dtype=np.float32); p = np.stack([0*y+x, y, 0*y+z], -1).astype(np.float32); return float(y[np.argmax(f(p) < 0)])
def dom(rng, dens=.5):
    c = Cena(); V, F = sculpt(cab_d, (-.24, -.29, .6), (.24, .19, 1.03), .0037); V = fecha(V); N = normals(V, F); hV, hF = V, F; q = mir(V); col = cor_d(V)*.55; s = V[:, 2]-LIN(V[:, 0]); dentro = (ell(np.c_[V[:, 0], V[:, 1], s+.757], (0, -.187, .7605), (.047, .068, .0062)) < 0)
    col[np.abs(sph(q, EYE, RE+.0036)) < .0052] = PR*1.6; col[dentro] = srgb('3a1216'); c.add('Cabeca', V, F, col, 'pele', N)
    for s in (-1, 1):
        V, F = sculpt(lambda p: sph(p, (0, 0, 0), RE), (-.045,)*3, (.045,)*3, .0026); d = un(V); look = un(A(.11*s, -1, -.09)); a = np.degrees(np.arccos(np.clip(d@look, -1, 1))); k = mix(srgb('d3c6ab')*np.ones_like(V), srgb('b9776a'), sm(34, 75, a+noise(V, 90)*6)*.65); k = mix(k, mix(srgb('b8761c'), srgb('3a1a08'), sm(9, 23, a+noise(V, 220)*1.2)), sm(24.5, 23, a)); k = mix(k, srgb('140a05'), sm(20.5, 23, a)*sm(25.5, 24, a)); k = mix(k, 0*V+.002, sm(9.5, 8.3, a)); c.add('Olho', V+A(EYE[0]*s, EYE[1], EYE[2]), F, k, 'olho', d)
    c.add('Nariz', *sculpt(nariz, (-.04, -.28, .78), (.04, -.2, .84), .0015), srgb('1d1513'), 'nariz')
    def dentes(p):
        d = np.full(p.shape[:-1], 9., np.float32); q = mir(p)
        for up in (0, 1):
            for i in range(6): x = .0035+.0068*i; can = up and i == 3; h = .0045+.002*can; y = -.2040+x*x*19; d = np.minimum(d, ell(np.stack([q[..., 0], q[..., 1], p[..., 2]-LIN(p[..., 0])], -1), (x, y, (.0010-.0015*can if up else -.0165)), (.0036, .0042, h+.001)))
        return d
    V, F = sculpt(dentes, (-.05, -.24, .72), (.05, -.18, .775), .0015); c.add('Dentes', V, F, np.where(((np.abs(V[:, 0]-.0239) < .0035)&(V[:, 2] > LIN(V[:, 0])-.004))[:, None], OURO*1.2, srgb('d6c49a')), 'dente')
    fio = [[(x, raio(cab_d, x, z)-.0006, z) for x, z in t] for t in (CIC[:3], CIC[4:])]; c.add('Cicatriz', *join([tube([l[0]]+[tuple((A(*l[i])*(1-t)+A(*l[i+1])*t)) for i in range(2) for t in (.33, .66, 1)], [.0006, .0017, .0024, .0022, .0024, .0017, .0006], 7) for l in fio]), srgb('b98476'), 'pele')
    V, F = sculpt(chapeu, (-.2, -.2, .89), (.2, .25, 1.1), .0037); c.add('Chapeu', V, F, CARV*.72*(1+.12*noise(V, 60)[:, None]), 'tecido'); c.add('Fita', *sculpt(fita, (-.14, -.14, .92), (.14, .18, 1.01), .0046), VINHO*1.15, 'tecido')
    ch = lambda z, y=0.: (lambda x: (x[np.argmax(copa(np.stack([x, 0*x-.012+y, 0*x+z], -1).astype(np.float32)) > .0055)], -.012+y, z))(np.linspace(.03, .13, 400)); loc_ = lambda pts: [tuple(CR_@A(*p)+CX) for p in pts]   # chave de lata de sardinha espetada na fita
    c.add('Chave', *join([tube(loc_([ch(z) for z in (.004, .016, .028, .040, .050)]), .0021, 8), tube(loc_([ch(.0605+.0105*np.sin(t), .0105*np.cos(t)) for t in np.linspace(0, 2*np.pi, 15)]), .0021, 8)]), OURO, 'metal')
    # roupa
    V, F = sculpt(camisa, (-.1, -.2, .46), (.1, .03, .7), .0050); V, F = casca(V, F, -.004); c.add('Camisa', V, F, CREME, 'tecido'); V, F = sculpt(colarinho, (-.14, -.14, .57), (.14, .03, .69), .0021); c.add('Colarinho', V, F, CREME*1.08, 'tecido')
    V, F = sculpt(gravata, (-.04, -.2, .45), (.04, -.0, .66), .0018); li = np.sin((V[:, 2]+V[:, 0]*.9)*420) > .45; c.add('Gravata', V, F, np.where(li[:, None], OCRE*1.25, OCRE*.62), 'tecido')
    V, F = sculpt(colete, (-.17, -.27, .27), (.17, .01, .68), .0036); V, F = casca(V, F, .004); V, F = casca(V, F, .002); c.add('Colete', V, F, VINHO*(1+.12*noise(V, 45)[:, None]), 'tecido'); V, F = sculpt(paleto, (-.23, -.28, .25), (.23, .19, .69), .0052); V, F = casca(V, F, .008); c.add('Paleto', V, F, CARV*(1+.10*noise(V, 50)[:, None]), 'tecido')
    V, F = sculpt(lapela, (-.12, -.27, .37), (.12, .01, .67), .0023); c.add('Lapela', V, F, CARV*1.75, 'tecido'); c.add('Gola', *sculpt(gola, (-.15, -.06, .61), (.15, .17, .68), .0036), CARV*1.5, 'tecido')
    c.add('Manga', *sculpt(manga, (-.31, -.1, .3), (.31, .11, .67), .0044), CARV*1.04, 'tecido'); c.add('Punho', *sculpt(punho, (-.29, -.08, .28), (.29, .04, .345), .0032), CREME*1.1, 'tecido'); c.add('Calca', *casca(*sculpt(calca, (-.23, -.15, .03), (.23, .18, .42), .0050), -.015), CARV*1.0, 'tecido')
    cen = lambda z, t: (np.stack([0*z, 0*z, z], 1), np.tile([np.sin(t), -np.cos(t), 0], (len(z), 1))); tt = np.linspace(0, 2*np.pi, 721); g = lambda p: T0(p)-.021-ruga(p); R_ = []
    ax_, dr_ = np.zeros((721, 3), np.float32)+A(0, 0, .42), np.stack([np.sin(tt), -np.cos(tt), 0*tt], 1); _, _, P = riscas(g, ax_, dr_, .4); s = np.r_[0, np.cumsum(ln(np.diff(P, axis=0)))]; n = int(s[-1]/.0185); JAC = []
    for a in np.interp((np.arange(n)+.5)*s[-1]/n, s, tt):
        z, el = np.r_[np.linspace(.276, .52, 27), np.full(14, .52)], np.r_[np.zeros(27), np.linspace(.12, 1.18, 14)]; ce, dr = cen(z, a); V, F, P = riscas(g, ce, dr*np.cos(el)[:, None]+A(0, 0, 1)*np.sin(el)[:, None], .4); ok = (P[:, 1] > 0)|(np.abs(P[:, 0]) > XO(P[:, 2])+.003); m = len(z); F = F[ok[F % m].all(1)]; JAC.append((V, F))
    c.add('RiscaPaleto', *join(JAC), CREME*.42, 'tecido'); f = lambda p: manga(p)-.0; J = []
    for s in (-1, 1):
        for k in range(18):
            ph = 2*np.pi*k/18; p0, p1, p2 = A(.118*s, .015, .578), A(.212*s, .008, .42), A(.2365*s, -.0225, .32); t = np.linspace(.12, 1.93, 30)[:, None]; ce = np.where(t < 1, p0+(p1-p0)*t, p1+(p2-p1)*(t-1)); u = un(p2-p0); a = un(np.cross(u, A(0, 1, 0))); b = np.cross(u, a); V, F, P = riscas(f, ce, np.tile(a*np.cos(ph)+b*np.sin(ph), (30, 1)), .12); J.append((V, F))
    c.add('RiscaManga', *join(J), CREME*.42, 'tecido'); J = []
    for s in (-1, 1):
        for k in range(18):
            ph = 2*np.pi*k/18; t = np.linspace(0, 1, 18)[:, None]; ce = A(.102*s, 0, .25)*(1-t)+A(.137*s, .01, .066)*t; dr = A(np.cos(ph), np.sin(ph), 0)
            if dr[0]*s > -.6: V, F, P = riscas(calca, ce, np.tile(dr, (18, 1)), .16); J.append((V, F))
    c.add('RiscaCalca', *join(J), CREME*.42, 'tecido')
    bt = [(0, fy(0, z, .0125), z) for z in (.478, .438, .397, .355, .316)]; c.add('Botao', *join([(v+A(*b), f) for b in bt for v, f in [sculpt(lambda p: ell(p, (0, 0, 0), (.0072, .0042, .0072)), (-.01,)*3, (.01,)*3, .0014)]]), OURO, 'metal'); J = []
    for s in (-1, 1): x = np.linspace(0, .066*s, 40); z = .400+.03*np.abs(x/.066)-.034*np.sin(np.pi*np.abs(x/.066)); J.append(tube([(a, fy(a, b, .0135)-.001, b) for a, b in zip(x, z)], np.where(np.arange(40) % 3 == 1, .0011, .0025), 6))
    x = .02; J.append(tube([(x, fy(x, z, .0145)-.0012, z) for z in (.381, .374, .366)], .0012, 6)); c.add('Corrente', *join(J), OURO*1.1, 'metal'); V, F = sculpt(lambda p: ell(p, (0, 0, 0), (.0095, .0035, .0095)), (-.012,)*3, (.012,)*3, .0014); c.add('Berloque', V+A(.02, fy(.02, .357, .0145)-.002, .357), F, OURO, 'metal')
    c.add('Lenco', *join([chapa([(.095, .516), (.121, .514), (.1205, .541), (.112, .530)], .0245), chapa([(.095, .516), (.117, .515), (.106, .553), (.0965, .538)], .0262)]), srgb('efe5d0'), 'tecido')
    c.add('Bolso', *join([box_mesh((.108+x, fy(.108+x, .515, .026), .5145-x*.05), (.0032, .0016, .0036)) for x in np.linspace(-.0145, .0145, 8)]), CARV*1.7, 'tecido'); y0 = fy(0, .555, .0125); c.add('Prendedor', *box_mesh((0, y0-.002, .547), (.0215, .0016, .0026)), OURO, 'metal')
    V, F, _ = c.add('Maos', *sculpt(mao, (-.31, -.28, .19), (.31, .06, .5), .0025), srgb('39322e'), 'couro'); mV, mF = V, F; a, b = A(*DED[2][0]), A(*DED[2][1]); o = a*.45+b*.55; u = un(b-a); e1 = un(np.cross(u, A(0, 1, 0))); e2 = np.cross(u, e1); t = np.linspace(0, 2*np.pi, 19); esp = A(-1, 1, 1)
    V, F = tube([o+(e1*np.cos(k)+e2*np.sin(k))*.0112 for k in t], .0026, 8); W_, H_ = sculpt(lambda p: ell(p, (0, 0, 0), (.0068, .0048, .0085)), (-.012,)*3, (.012,)*3, .0014); c.add('Anel', V*esp, F[:, ::-1], OURO*1.15, 'metal'); c.add('AnelPedra', (W_+o+A(.001, -.0135, 0))*esp, H_[:, ::-1], srgb('8e1018'), 'olho')
    for s in (-1, 1): c.add('Abotoadura', *(lambda v, f: (v+A(.2725*s, -.034, .3185), f))(*sculpt(lambda p: ell(p, (0, 0, 0), (.0045, .006, .006)), (-.008,)*3, (.008,)*3, .0014)), OURO, 'metal')
    V, F, _ = c.add('Pes', *sculpt(pes, (-.22, -.15, -.005), (.22, .1, .1), .0046), 0, 'pele'); c.p[-1] = c.p[-1][:4]+(cor_corpo(V)*.5, 'pele'); bV, bF = V, F
    V, F, _ = c.add('Rabo', *sculpt(rabo, (-.04, .06, .07), (.6, .4, .42), .0056), 0, 'pele'); velho = lambda p: mix(cor_rabo(p), srgb('cfc6b8'), .16+.12*noise(p, 40)); c.p[-1] = c.p[-1][:4]+(velho(V)*.5, 'pele'); tV, tF = V, F
    for s in (-1, 1):
        for kx in (-1, 0, 1): x = s*(.142+kx*.026); c.add('Garra', *tube([(x, -.107, .017), (x, -.124, .012), (x, -.133, .003)], [.0058, .0042, .0008]), srgb('1c1613'), 'plastico')
    V, F, C = lata(); c.add('Lata', V, F, C, 'lata')
    # pelo (comprimentos do guaxinim, um pouco mais desgrenhado nas bochechas e curto debaixo do chapeu)
    boca = lambda p: ell(np.c_[p[:, 0], p[:, 1], p[:, 2]-LIN(p[:, 0])+.757], (0, -.187, .7605), (.0475, .07, .0058)) < .0005; skip = lambda p: (np.abs(sph(mir(p), EYE, RE)) < .0082)|(nariz(p) < .0012)|boca(p)|(chapeu(p) < .001)|(np.minimum(colarinho(p), paleto(p)) < -.002)|(cicatriz(p) < .0031)
    def Lh(p):
        q = mir(p); x, y, z = q.T; L = .008+.017*sm(-.17, -.05, y); L = L+.038*sm(.11, .17, x)*sm(.875, .82, z)+.020*sm(.77, .72, z)*sm(-.12, -.02, y); e = sm(.9, .915, z)*(x > .1); L = L*(1-e)+e*.013; L = np.where(orelha_dentro(p)&(z > .9), .013, L)+.009*sm(.012, 0, np.abs(z-.900))*sm(.02, .04, x)*sm(.0, -.03, y); D = ln(q-A(*EYE))-RE
        L = L*sm(.004, .035, D)+.004; L = L*(.5+.5*sm(.0, .03, ln(p-A(0, -.243, .813))-.02)); return np.where((x > .1)&(z > .9), L, np.minimum(L, np.maximum(chapeu(p), 0)*1.1+.003))
    def Fh(p, n):
        q = p-A(0, -.27, .815); f = un(q*A(1.25, 1, .8))+A(0, .1, -.12); x = np.abs(p[:, 0]); g = np.stack([np.sign(p[:, 0])*1.1, 0*x+.35, 0*x-.75], 1); f = f+g*sm(.08, .15, x)[:, None]*sm(.9, .85, p[:, 2])[:, None]; up = np.stack([np.sign(p[:, 0])*.35, 0*x, 0*x+1], 1); return np.where(((p[:, 2] > .905)&(x > .1))[:, None], up, f)
    tipf = lambda p, k: np.where((k.mean(-1) > .2)[:, None], k*1.1, k*.55+srgb('cfc4b4')*(np.clip(noise(p, 60)*.22+rng.random(len(k))*.8-.12, 0, .68)*sm(.014, .05, k.mean(-1)))[:, None]); baixo = lambda p, n: np.stack([np.sign(p[:, 0])*.12, 0*p[:, 0]+.12, 0*p[:, 0]-1], 1)
    c.h.append(fur(rng, hV, hF, 620000*dens, Lh, Fh, cor_d, lift=lambda p: .24+.16*sm(.1, .17, np.abs(p[:, 0])), r=.00046, tipc=tipf, bad=skip, clump=.75, csize=.008))
    c.h.append(fur(rng, bV, bF, 330000*dens, lambda p: .005+.012*sm(.03, .06, p[:, 2]), baixo, cor_corpo, lift=.4, r=.0005, tipc=tipf, bad=lambda p: calca(p) < .001, clump=.8, csize=.01))
    c.h.append(fur(rng, mV, mF, 420000*dens, lambda p: .0042+.004*sm(.27, .32, p[:, 2]), baixo, lambda p: PR*1.7+srgb('8a8078')*np.clip(noise(p, 90)*.3, 0, .3)[:, None], lift=.25, r=.0004, clump=.3, csize=.004, seg=2, bad=lambda p: punho(p) < .001))
    c.h.append(fur(rng, tV, tF, 420000*dens, lambda p: .032+.026*sm(.05, .4, rabo_s(p)[0]), lambda p, n: rabo_s(p)[1], velho, lift=.5, r=.0006, clump=.8, csize=.014, seg=5)); b = []
    for s in (-1, 1):
        for i in range(9):
            r0 = A(s*(.038+.006*(i % 3)), -.205+.012*(i % 3), .785-.009*(i//3)); d = un(A(s, .25+.1*(i % 3), -.02-.22*(i//3)+rng.normal()*.06)); L = rng.uniform(.08, .12); pp = [r0+d*L*t+A(0, 0, -.045)*t*t for t in np.linspace(0, 1, 9)]
            for j in range(8): b.append(np.r_[pp[j], pp[j+1], .00042*(1-j/8.5), .00042*(1-(j+1)/8.5), srgb('efe9e0')])
    c.h.append(np.array(b, np.float32)); return c
# ---------------------------------------------------------------- ossos e pesos
def ossos_d():
    B = ossos_(1, G.TP)
    for s, n in ((1, 'E'), (-1, 'D')):
        for k in range(4): B['dedo%d%s' % (k, n)] = ('mao'+n, tuple(A(*DED[k][0])*A(s, 1, 1)), tuple(A(*DED[k][2])*A(s, 1, 1)))
    B['lata'] = ('maoE', tuple(LATA), tuple(LATA+A(-.03, 0, 0))); return B
FIXO = {n: 'cabeca' for n in ('Olho', 'Nariz', 'Cicatriz', 'Chapeu', 'Fita', 'Chave', 'Bigodes')}; FIXO['Lata'] = 'lata'; FIXO['Anel'] = FIXO['AnelPedra'] = 'dedo2D'
def pesos_d(nome, P, B):
    nm = list(B); ix = {n: i for i, n in enumerate(nm)}; W = np.zeros((len(P), len(nm)), np.float32); z = P[:, 2]
    if nome in FIXO: W[:, ix[FIXO[nome]]] = 1; return W
    s = z-LIN(P[:, 0])-.004
    if nome == 'Dentes': k = (z-LIN(P[:, 0]) < -.0095)*1.; W[:, ix['queixo']] = k; W[:, ix['cabeca']] = 1-k; return W
    if nome == 'Cabeca': k = sm(.62, .7, z); j = sm(.0012, -.0012, s)*sm(-.085, -.13, P[:, 1])*sm(.066, .05, np.abs(P[:, 0]))*(z > .7); W[:, ix['cabeca']] = k*(1-j); W[:, ix['queixo']] = k*j; W[:, ix['peito']] = 1-k; return W
    if nome in ('Rabo', 'Garra'): w = pesos_(nome, P, ossos_(1, G.TP)); W[:, :w.shape[1]] = w; return W
    q = mir(P); lado = P[:, 0] > 0
    if nome in ('Manga', 'RiscaManga', 'Punho', 'Abotoadura', 'Maos'):
        ax = un(A(.0245, -.0305, -.1)); t = (q-A(.212, .008, .42))@ax; co = sm(-.034, .034, (q-A(.212, .008, .42))@un(ax+un(A(.092, -.007, -.158)))); om = sm(.115, .165, q[:, 0]+.45*(.578-z)); mo = sm(.098, .125, t) if nome == 'Maos' else 0*t
        dd = np.stack([path(q, D, [.0098, .0088, .0068]) for D in DED], 1); k = dd.argmin(1); pol = path(q, [(.226, -.045, .3), (.209, -.062, .28), (.205, -.067, .256)], [.012, .0095, .0075]); de = sm(.279, .260, z)*(pol > dd.min(1)-.0005)*(nome == 'Maos')
        for g, n in ((True, 'E'), (False, 'D')):
            m = lado == g; W[m, ix['peito']] = (1-om[m]); W[m, ix['braco'+n]] = (om*(1-co))[m]; W[m, ix['antebraco'+n]] = (om*co*(1-mo))[m]; W[m, ix['mao'+n]] = (om*co*mo*(1-de))[m]
            for i in range(4): W[m, ix['dedo%d%s' % (i, n)]] = (om*co*mo*de*(k == i))[m]
        return W/W.sum(1, keepdims=True)
    if nome in ('Calca', 'RiscaCalca', 'Pes'):
        cx_ = sm(.318, .222, z-.10*P[:, 1]*0); ca = sm(.185, .125, z); pe = sm(.062, .040, z)*(nome == 'Pes')
        for g, n in ((1, 'E'), (-1, 'D')): l = sm(-.022, .022, P[:, 0]*g); W[:, ix['coxa'+n]] = cx_*(1-ca)*l; W[:, ix['canela'+n]] = cx_*ca*(1-pe)*l; W[:, ix['pe'+n]] = cx_*ca*pe*l
        W[:, ix['quadril']] = 1-cx_; return W/W.sum(1, keepdims=True)
    a, b = sm(.335, .425, z), sm(.425, .515, z); W[:, ix['quadril']] = 1-a; W[:, ix['coluna']] = a*(1-b); W[:, ix['peito']] = a*b; return W   # tronco e o que esta preso nele
def modelo(q, frac, dens=.5):
    E.Q = q; rng = np.random.default_rng(1); c = dom(rng, dens); B0 = ossos_d(); pc = list(c.p); W = [pesos_d(p[0], p[1], B0) for p in pc]; i = next(i for i, p in enumerate(pc) if p[0] == 'Dentes'); k = W[i][:, list(B0).index('queixo')][pc[i][2]]; pc[i] = (*pc[i][:2], pc[i][2][np.ptp(k, 1) == 0], *pc[i][3:])
    for nome, H, seg, k in zip(('Cabeca', 'Pes', 'Maos', 'Rabo'), c.h, (4, 4, 2, 5), (1.15, .8, .45, .9)):
        if frac <= 0: break
        V, F, N, C = mechas(H, seg, frac*k, rng); m = len(V)//(2*seg+1); pc.append(('Pelo'+nome, V, F, N, C, 'pelo')); W.append(np.tile(pesos_d(nome, (V[:m]+V[m:2*m])/2, B0), (2*seg+1, 1)))
    V, F = join([tube([b[:3], b[3:6]], b[6]*1.3, 4) for b in c.h[-1]]); pc.append(('Bigodes', V, F, normals(V, F), np.broadcast_to(srgb('efe9e0'), V.shape), 'pelo')); W.append(pesos_d('Bigodes', V, B0))
    c.p = [(n, np.c_[V[:, :2], estica(V[:, 2])].astype(np.float32), F, N, np.clip(C, 0, 1)*np.ones_like(V), m) for n, V, F, N, C, m in pc]; c.h = []; e = lambda a: (*a[:2], float(estica(np.float64(a[2])))); return c, W, {n: (p, e(a), e(b)) for n, (p, a, b) in B0.items()}
# ---------------------------------------------------------------- poses: tronco por molas, maos e pes por cinematica inversa em 3D
def quadro(f, n): f, n = un(np.float64(f)), np.float64(n); n = un(n-(n@f)*f); return np.stack([np.cross(f, n), n, -f], 1)       # f = para onde vao os dedos, n = para onde olha a palma (repouso: -Z, +Y)
def ik(P, B, pai, nomes, alvo, polo, Rf):
    M = matrizes(B, P); g = M[list(B).index(pai)]; Rp = g[:3, :3]; s = (g@np.r_[B[nomes[0]][1], 1])[:3]; a, b, c = (np.array(B[k][1], float) for k in nomes); u, v = b-a, c-b; l1, l2 = np.linalg.norm(u), np.linalg.norm(v); d = np.array(alvo, float)-s; r = np.clip(np.linalg.norm(d), abs(l1-l2)+.02, (l1+l2)*.995); d = d/np.linalg.norm(d)
    x = (l1*l1+r*r-l2*l2)/(2*r); h = np.sqrt(max(l1*l1-x*x, 0)); p = np.array(polo, float); p = p-(p@d)*d; p /= np.linalg.norm(p); j = d*x+p*h; f = d*r-j; base = lambda a, n: np.stack([a/np.linalg.norm(a), n/np.linalg.norm(n), np.cross(a/np.linalg.norm(a), n/np.linalg.norm(n))], 1); n0, n1 = np.cross(u, v), np.cross(j, f)
    G1 = base(j, n1)@base(u, n0).T; G2 = base(f, n1)@base(v, n0).T; P[nomes[0]] = (Rp.T@G1, O); P[nomes[1]] = (G1.T@G2, O); P[nomes[2]] = (G2.T@Rf, O); return s+d*r
BRACO = .455                                       # altura do pulso apoiado no braco da poltrona
APOIO = (quadro((.10, -1, -.06), (0, 0, -1)), (-.243, -.105, BRACO)); PEGA = (quadro((-.18, -1, 0), (-1, .18, 0)), (.292, -.085, BRACO+.012))      # direita espalmada; esquerda em volta da latinha
def tr(l=(0, 0, 0), q=(-7, 0, 0), dq=(0, .045, -.040), co=(5, 0, 0), pe=(4, 0, 0), ca=(5, 0, 0), D=APOIO, E_=PEGA):  # pose-chave
    return dict(quadril=(gira(*q)[0], dq), coluna=gira(*co), peito=gira(*pe), cabeca=gira(*ca), bracoD=D, bracoE=E_)
def fecha_pose(B, P, f, dedD=(8, 10, 12, 16), dedE=(62, 60, 56, 54), sopro=1., passo=0.):
    w = 2*np.pi*passo; r = np.sin(w)*sopro; P = dict(P); D, E_ = P.pop('bracoD'), P.pop('bracoE'); m = lambda n, R: P.update({n: (P[n][0]@R, P[n][1])}); m('coluna', rot('x', -1.1*r)); m('peito', rot('x', -1.3*r)); m('cabeca', rot('x', 1.9*np.sin(w-.5)*sopro))
    for l, g, (R, t) in (('D', -1, D), ('E', 1, E_)): ik(P, B, 'peito', ('braco'+l, 'antebraco'+l, 'mao'+l), t, (.75*g, .35, -.55), R)
    for l, g in (('E', 1), ('D', -1)): ik(P, B, 'quadril', ('coxa'+l, 'canela'+l, 'pe'+l), (.150*g, -.135, .158), (.10*g, -.6, 1), rot('z', 14*g)@rot('x', 0))
    for k in range(4): P['dedo%dD' % k] = (rot('x', dedD[k]), O); P['dedo%dE' % k] = (rot('x', dedE[k]), O)
    cauda(P, B, 3*np.sin(w)); return P
def cauda(P, B, bal=0):                            # o rabo sobe do assento, passa por cima do braco da poltrona e pende do lado de fora
    pts = [A(.03, .165, .23), A(.135, .150, .455), A(.275, .100, .585), A(.400, .050, .510), A(.450+.002*bal, .01, .375)]; pai = 'quadril'; Mp = matrizes(B, P)
    Rp = Mp[list(B).index(pai)][:3, :3]
    for i in range(4):
        n = 'rabo%d' % (i+1); a = un(A(*B[n][2])-A(*B[n][1])); b = un(pts[i+1]-pts[i]); v = np.cross(a, b); s = np.linalg.norm(v); from_ = np.eye(3) if s < 1e-6 else __import__('scipy.spatial.transform', fromlist=['Rotation']).Rotation.from_rotvec(v/s*np.arctan2(s, a@b)).as_matrix(); P[n] = (Rp.T@from_, O); Rp = from_
def ciclo(ch, n): c2 = [(f, p) for f, p in ch if f < n]; return [p for p, _ in fisica(c2+[(f+n, p) for f, p in c2]+[(2*n, c2[0][1])], 2*n, FPS)[n:2*n]]
def laco(L): return L+[L[0]]
def sentado(B, n=120):
    R, C, L_ = (6, 0, 0), (9, -3, 24), (8, 3, -26); ch = [(0, tr(ca=R)), (22, tr(ca=R)), (34, tr(ca=C, pe=(4, 0, 5))), (62, tr(ca=(11, -4, 25), pe=(4, 0, 5))), (76, tr(ca=L_, pe=(4, 0, -5))), (104, tr(ca=(10, 4, -27), pe=(4, 0, -5))), (118, tr(ca=R))]; o = []
    bate = lambda f, k: sum(-30*np.exp(-((f-t0-3.2*(3-k)+2.2)/1.7)**2)+9*np.exp(-((f-t0-3.2*(3-k))/1.1)**2) for t0 in (14, 31, 74, 91))   # mindinho ao indicador, duas vezes, pausa, duas vezes
    for f, P in enumerate(ciclo(ch, n)): o.append((fecha_pose(B, P, f, [8+3*k+bate(f, k) for k in range(4)], passo=f/60), O))
    return laco(o)
def falar1(B, n=90):                               # "eu sei. Arroz, milho, salsicha": abre a mao, pesa a frase, deixa cair
    cima = quadro((-.35, -.85, .25), (.15, .25, 1)); leve = quadro((-.65, -.70, .12), (.2, .1, 1)); dois = quadro((-.1, -.9, .45), (.35, .5, .6))
    ch = [(0, tr(ca=(6, 0, 8))), (10, tr(ca=(4, 0, 10), D=(APOIO[0], (-.243, -.10, BRACO+.01)))), (22, tr(ca=(1, 7, 14), pe=(3, 0, -5), D=(cima, (-.262, -.135, .555)))), (38, tr(ca=(4, 8, 6), pe=(4, 0, -4), D=(cima, (-.270, -.130, .548)))), (48, tr(ca=(9, -4, -6), pe=(5, 0, 2), D=(leve, (-.300, -.095, .580)))), (62, tr(ca=(8, -6, -10), pe=(5, 0, 2), D=(leve, (-.303, -.090, .572)))), (76, tr(ca=(9, 0, 4), D=(APOIO[0], (-.244, -.105, BRACO+.016)))), (84, tr(ca=(7, 0, 8)))]
    g = lambda f: np.interp(f, [0, 10, 22, 62, 76, 90], [0, 0, 1, 1, 0, 0]); return laco([(fecha_pose(B, P, f, [8+3*k+g(f)*(6+7*k) for k in range(4)], passo=f/45, sopro=.8), O) for f, P in enumerate(ciclo(ch, n))])
def falar2(B, n=90):                               # aponta com a latinha, mostra a porta com dois dedos
    ap = quadro((-.05, -.8, .55), (.55, .45, .30)); vira = quadro((-.55, -.75, .05), (-.6, .2, -.8)); ch = [(0, tr(ca=(8, 0, -8))), (12, tr(ca=(5, -5, -14), E_=(PEGA[0], (.290, -.110, .540)))), (24, tr(ca=(9, -6, -16), pe=(6, 0, 5), E_=(quadro((-.25, -.95, -.18), (-.95, .25, 0)), (.268, -.150, .560)))), (36, tr(ca=(7, -3, -12), pe=(5, 0, 3), E_=(PEGA[0], (.290, -.115, .545)))),
        (46, tr(ca=(6, 2, 4))), (56, tr(ca=(4, 6, 26), pe=(3, 0, -7), D=(vira, (-.315, -.085, .545)))), (70, tr(ca=(7, 7, 20), pe=(3, 0, -6), D=(vira, (-.330, -.080, .535)))), (82, tr(ca=(9, 0, 0)))]; g = lambda f: np.interp(f, [0, 46, 56, 70, 80, 90], [0, 0, 1, 1, 0, 0])
    return laco([(fecha_pose(B, P, f, [8+3*k+g(f)*(0, 0, 55, 58)[k] for k in range(4)], passo=f/45, sopro=.8), O) for f, P in enumerate(ciclo(ch, n))])
NARIZ = (quadro((.35, -.93, .10), (-.93, -.35, 0)), (.305, -.130, .640))
def cheirar(B, n=75):                              # nao sente gosto de nada desde 1996: fecha a cara, aspira duas vezes, devolve
    baixo, lado = tr(ca=(6, 0, 0)), dict(ca=(16, 12, 34), pe=(9, 0, 12), co=(8, 0, 4), E_=NARIZ); ch = [(0, baixo), (6, tr(ca=(10, 2, 12))), (22, tr(**lado)), (30, tr(**{**lado, 'ca': (11, 13, 34)})), (38, tr(**{**lado, 'ca': (17, 12, 35)})), (47, tr(**{**lado, 'ca': (3, 15, 32), 'pe': (5, 0, 12)})), (54, tr(ca=(8, 9, 20), pe=(4, 0, 6), E_=(PEGA[0], (.285, -.12, .60)))), (68, baixo), (75, baixo)]
    return laco([(fecha_pose(B, P, f, passo=f/75, sopro=.6), O) for f, P in enumerate(ciclo(ch, n))])
BARRIGA = (quadro((.80, -.55, -.10), (.55, .80, -.1)), (-.205, -.150, .478))
def risada(B, n=60):                               # riso para dentro: so os ombros e a barriga
    o = []
    for f, P in enumerate(ciclo([(0, tr(ca=(6, 0, 0))), (12, tr(ca=(-7, 6, 6), pe=(0, 0, 0), q=(-10, 0, 0), D=BARRIGA)), (30, tr(ca=(12, 9, 10), pe=(8, 0, 2), D=BARRIGA)), (44, tr(ca=(8, 3, 4), pe=(6, 0, 0), D=BARRIGA)), (56, tr(ca=(6, 0, 0)))], n)):
        k = np.interp(f, [0, 8, 14, 38, 50, 60], [0, .3, 1, .8, .1, 0]); s = np.sin(2*np.pi*f/6); P['peito'] = (P['peito'][0]@rot('x', -2.6*k*s), (0, 0, .0075*k*s)); P['coluna'] = (P['coluna'][0]@rot('x', 1.6*k*s), O); P['cabeca'] = (P['cabeca'][0]@rot('x', 2.2*k*np.sin(2*np.pi*f/6-.9)), (0, 0, -.004*k*s)); R, t = P['bracoD']; P['bracoD'] = (R, (t[0], t[1]-.004*k*s, t[2]+.004*k*s)); o.append((fecha_pose(B, P, f, [14, 12, 10, 12], sopro=0), O))
    return laco(o)
CLIPES = (('Sentado', sentado), ('Falar1', falar1), ('Falar2', falar2), ('Cheirar', cheirar), ('Risada', risada))
def confere(B, L):
    """laco fecha, queixo parado, mao direita pousada nao escorrega e nenhum osso salta entre quadros"""
    for n, _, ps, _ in L:
        M = np.stack([matrizes(B, P) for P, _ in ps]); nm = list(B); pv = np.stack([np.r_[B[k][1], 1] for k in nm]); X = np.einsum('fbij,bj->fbi', M, pv)[..., :3]; v = ln(np.diff(X, axis=0)).max(); assert np.allclose(M[0], M[-1]) and all('queixo' not in P for P, _ in ps) and v < .045, (n, v)
        e = np.ptp(X[:, nm.index('maoD')], 0).max(); print(n, len(ps)-1, 'quadros; maior passo %.3f m/quadro; pulso direito anda %.3f' % (v, e)); assert n != 'Sentado' or e < .004
def em_cena(d, c, W, B, P, k=ESC, pos=(0, 0, 0), yaw=0., fora=()):   # poe o personagem posado numa Cena, em metros do jogo
    M = matrizes(B, P); R = rot('z', yaw)
    for (n, V, F, N, C, m), w in zip(c.p, W):
        if n not in fora: v, nn = posar(V, N, w, M); d.add(n, v@R.T*k+A(*pos), F, C, m, nn@R.T)
if __name__ == '__main__':
    if sys.argv[1].endswith('.glb'): c, W, B = modelo(float(sys.argv[2]), float(sys.argv[3])); L = [(n, FPS, f(B), 'LINEAR') for n, f in CLIPES]; confere(B, L); pele(sys.argv[1], 'Dom', c, W, B, L); sys.exit()
