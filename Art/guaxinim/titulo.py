"""Cena do titulo: estacionamento do HappyMart de madrugada, segundo a arte do Gabriel.
python3 titulo.py Modelos/Titulo.glb              pecas da cena e MenuCeu.png
python3 titulo.py clipes Guaxinim.glb saida.glb   acrescenta Titulo0..3 ao GLB que ja existe (malha, pele e clipes antigos ficam byte a byte)
python3 titulo.py icones pasta
python3 titulo.py confere pasta_dos_GLB          mede e exige: rosto do Fiscal inteiro na tela, nada na frente, pes no chao; grava titulo_medidas.json
python3 titulo.py previa saida.png larg alt spp pasta_dos_GLB [quadro]
CENA e o patio onde se anda, MENU e a tela inicial. As posicoes moram em Content/Python/titulo.py, que e o que a Unreal monta; a previa traca exatamente isso."""
import ast, re, sys
from pathlib import Path
import loja as L
from loja import *
from toca import bl, fio, tr_, rgb, em_cena
from escultura import *
import escultura as E
import guaxinim as G
import guaxinim_vivo as GV
from esqueleto import matrizes, posar
CENA, MENU = (ast.literal_eval(re.search(r'^%s = (\{.*?^\})' % n, (Path(__file__).parents[2]/'Content/Python/titulo.py').read_text(encoding='utf-8'), re.S | re.M).group(1)) for n in ('CENA', 'MENU'))
CEU = (84., 42., -8.)                              # largura, altura e base do ceu, em metros
rosa, neon, morno = np.float32([1, .30, .24]), np.float32([1, .035, .03]), np.float32([1, .56, .22])
# ---------------------------------------------------------------- atlas proprio: ceu em cima, cartaz embaixo
def nuvem(h, w, seed, base):
    g = np.random.default_rng(seed); o = np.zeros((h, w), np.float32)
    for k in range(7): a = g.normal(size=(max(2, int(base*2**k*h/w)+2), int(base*2**k)+2)).astype(np.float32); o += cv2.resize(a, (w, h), interpolation=cv2.INTER_CUBIC)*.56**k
    return o/o.std()
def ceu(w=2048, h=1024, CENA=CENA, claro=0):
    y, x = np.mgrid[:h, :w].astype(np.float32); X = (x/w-.5)*CEU[0]; Z = CEU[2]+(1-y/h)*CEU[1]; mx_, mz = CENA['lua']; d = np.hypot(X-mx_, Z-mz); dx = nuvem(h, w, 5, 3)*60; n = cv2.remap(nuvem(h, w, 2, 4), x+dx, y*1.7+dx*.4, cv2.INTER_LINEAR, borderMode=cv2.BORDER_REFLECT)
    c = sm(-.35, 1.5, n); borda = np.exp(-((n+.1)/.42)**2); halo = np.exp(-d/9)+.35*np.exp(-d/24); I = np.float32([.010, .017, .034])*(1.2-.5*Z/34)[..., None]*(1-.55*c)[..., None]
    I = I+np.float32([.055, .082, .125])*((.10+1.7*halo)*(.16+.55*c+.55*borda)*np.clip(1.15-c*.75, .2, 1))[..., None]*.62
    R = 2.05; m = sm(R+.06, R-.06, d); u, v = (X-mx_)/R, (Z-mz)/R; q = np.stack([u*1.7, v*1.7, 0*u+.3], -1).reshape(-1, 3).astype(np.float32); mar = noise(q, 1.6).reshape(h, w)*.6+noise(q+7, 4.).reshape(h, w)*.3+noise(q+3, 11.).reshape(h, w)*.12
    lua = np.float32([.80, .88, 1.])*(.72-.30*sm(.0, .55, mar)+.07*mar)[..., None]*(1-.35*np.clip(u*u+v*v, 0, 1)**3)[..., None]; veu = 1-.5*sm(.4, 1.6, n)*sm(.6, -.9, v); I = I*(1-m[..., None])+lua*(m*veu)[..., None]
    g = np.random.default_rng(4); ar = np.interp(x[0], np.arange(0, w+16, 16), .6+1.6*g.random(w//16+1))+1.1*np.interp(x[0], np.arange(0, w+90, 90), 2.2*g.random(w//90+2)[:len(np.arange(0, w+90, 90))])+.5*g.random(w); t = sm(ar[None]+.12, ar[None]-.12, Z); I = I*(1-t[..., None])+np.float32([.0035, .0050, .0075])*t[..., None]   # copas
    for _ in range(26): a, b = g.uniform(-40, 6), g.uniform(-.2, 1.2); I += np.exp(-((X-a)**2+(Z-b)**2)/.012)[..., None]*np.float32([1, .62, .28])*g.uniform(.05, .3)
    if claro: I = (I*np.float32([.42, .66, .92])*(1-m*.95)[..., None])**1.45*3.4+I*m[..., None]*1.25+np.float32([.0004, .002, .005])*(1-m)[..., None]*(.5+2.*np.exp(-d/7))[..., None]
    return I
def cartaz(s=1024):
    c = Image.new('RGB', (s, s), (150, 138, 124)); d = ImageDraw.Draw(c); v = (92, 14, 14); d.rectangle((34, 34, s-34, s-34), outline=v, width=12)
    for t, y in (('PROMOÇÃO DA', 190), ('MADRUGADA', 372)): d.text((s/2, y), t, v, cabe(d, t, 'Anton-Regular.ttf', 210, 860), 'mm')
    d.ellipse((s/2-125, 690, s/2+125, 900), fill=v); [d.ellipse((s/2+a-52, b-70, s/2+a+52, b+70), fill=v) for a, b in ((-190, 700), (-72, 590), (72, 590), (190, 700))]
    a = np.asarray(c).astype(np.float32)/255; n = nuvem(s, s, 9, 5); f = nuvem(s, s, 3, 60); r = nuvem(s, s, 8, 3); a = a*(1-.42*sm(.1, 1.8, n))[..., None]*(1-.16*np.clip(f, -1, 1))[..., None]; g = np.random.default_rng(1)
    raspa = sm(1.25, 1.5, f*.75+r*.6); a = a*(1-raspa[..., None])+np.float32([.40, .37, .33])*raspa[..., None]; esc = np.zeros((s, s), np.float32)
    for _ in range(26): x = g.uniform(0, s); cv2.line(esc, (int(x), 0), (int(x+g.normal()*20), int(g.uniform(150, s))), float(g.uniform(.1, .4)), int(g.integers(2, 12)))
    return a*(1-.5*cv2.GaussianBlur(esc, (0, 0), 3))[..., None]*np.float32([1, .95, .88])
_tx = None
def placas_():
    global _tx
    if _tx is None: T = np.zeros((2048, 2048, 3), np.float32); T[:1024] = np.clip(ceu(), 0, 1)**(1/2.2); T[1024:, :1024] = cartaz(); _tx = (np.clip(T, 0, 1)*255+.5).astype(np.uint8)
    return _tx
L.placas = placas_                                 # glb() de loja.py grava este atlas no lugar do dela
def ceu_menu():                                      # imagem propria (MenuCeu.png): no atlas, um projeto com a textura velha esticava a lua
    w, h = 4096, 2048; assert abs(w/h-CEU[0]/CEU[1]) < 1e-6, 'lua oval'; return (np.clip(ceu(w, h, MENU, 1), 0, 1)**(1/2.2)*255+.5).astype(np.uint8)
def quadro_(p, w, h, uv, y=0, z=0, n=1):           # retangulo de frente para -Y com a textura
    a, b = np.meshgrid(np.linspace(0, 1, n+1), np.linspace(0, 1, n+1)); i = (np.arange(n)[:, None]*(n+1)+np.arange(n)).ravel(); u0, v0, u1, v1 = uv
    return p.add(np.stack([(a-.5)*w, 0*a+y, z+b*h], -1).reshape(-1, 3), np.r_[np.stack([i, i+1, i+n+2], 1), np.stack([i, i+n+2, i+n+1], 1)], m='placa', uv=np.float32(np.stack([u0+(u1-u0)*a, v1+(v0-v1)*b], -1).reshape(-1, 2)), N=np.tile(np.float32([0, -1, 0]), ((n+1)**2, 1)))
# ---------------------------------------------------------------- cenario
def letra3d(p, t, larg, z, y, prof, cor_, m='luz', f='Anton-Regular.ttf'):
    im = Image.new('L', (1800, 420)); ImageDraw.Draw(im).text((900, 210), t, 255, fonte(f, 250), 'mm'); T = np.asarray(im.crop(im.getbbox())).astype(np.float32)/255; T = cv2.resize(T, (520, int(520*T.shape[0]/T.shape[1])), interpolation=cv2.INTER_AREA); T = cv2.GaussianBlur(np.pad(T, 5), (0, 0), .8)
    from skimage.measure import marching_cubes
    V, F, _, _ = marching_cubes(np.stack([0*T]+[T]*2+[0*T]), .5); s = larg/T.shape[1]; V = np.stack([(V[:, 2]-T.shape[1]/2)*s, y+(V[:, 0]-1.5)/2*prof, z+(T.shape[0]/2-V[:, 1])*s], 1).astype(np.float32); N = normals(V, F); c = (V-V.mean(0))
    if (N[:, 1]*np.sign(V[:, 1]-y)).mean() < 0: F = F[:, ::-1]
    return p.add(V, F, cor_, m)
def fachada(x1=9., painel=None):
    p, g = Peca(), np.random.default_rng(3); x0 = -12.; w = x1-x0; cx = (x0+x1)/2; conc = srgb('4b5058')
    p.cx(cx, .05, 0, w, .5, .32, conc*.5); p.cx(cx, .1, 3.3, w, 1.0, 2.9, conc*.42 if painel is None else painel); p.cx(cx, .0, 6.2, w+.3, 1.4, .18, conc*.3); p.cx(cx, -.42, 3.18, w, .35, .16, conc*.25)
    for x in np.arange(x0, x1, 2.1): p.cx(x, -.415, 3.4, .03, .02, 2.75, 'preto')                       # juntas dos paineis
    for x in np.arange(x0, x1+.1, 1.5): p.cx(x, -.05, .3, .09, .14, 2.95, 'preto')                       # montantes
    p.cx(cx, -.05, 2.35, w, .10, .06, 'preto'); p.cx(x0+.2, .0, 0, .5, 1.1, 6.2, conc*.45); p.cx(x0, 5, 0, .3, 10, 6.2, conc*.22); p.cx(x1, 5, 0, .3, 10, 6.2, conc*.22)
    p.cx(cx, 4.6, .26, w, 9, .06, morno*.16, 'luz'); p.cx(cx, 8.6, .3, w, .1, 3., morno*.42, 'luz'); p.cx(cx, 4.6, 3.28, w, 9, .05, morno*.09, 'luz')
    for y in (1.6, 4.0, 6.6): [p.cx(x, y, 3.12, 1.5, .16, .05, np.float32([1, .84, .58])*.95, 'luz') for x in np.arange(x0+1.3, x1, 2.7)]
    K = [srgb(k)*.9 for k in ('b3241c', 'd98c1c', '2b4a6b', '3f6b4a', 'c9b48a', '7a2430', 'e0c24a', 'a8a29a')]
    for y, hh in ((1.8, .95), (4.2, 1.35), (6.6, 1.7)):                                                 # gondolas contra a luz
        for x in np.arange(x0+1.6, x1-.8, 3.1):
            p.cx(x, y, .3, 2.2, .5, .1, 'preto').cx(x, y+.2, .3, 2.2, .04, hh, 'preto')
            for z in np.arange(.4, hh+.1, .45):
                p.cx(x, y, z, 2.2, .5, .03, 'aco'); q = x-1.05
                while q < x+.95: b = g.uniform(.09, .26); p.cx(q+b/2, y-.05, z+.03, b*.92, .36, g.uniform(.14, .36), K[int(g.integers(8))]*g.uniform(.6, 1.2)); q += b
    for x in (-10.2, -7.2, -4.2, 4.8, 7.8): p.rolo((x, -.5, 3.62), (x, -.72, 3.58), .03, 'preto').cx(x, -.78, 3.44, .22, .2, .12, 'preto').cx(x, -.78, 3.43, .15, .14, .012, morno, 'luz')
    for x in (-8.7, -1.2, 3.3): p.cx(x, -.13, 1.1, .8, .01, 1.05, srgb('b9ab8c')*.6).cx(x, -.137, 1.75, .66, .006, .28, 'verm')                    # ofertas coladas no vidro
    return p
def letreiro_(t='HAPPYMART', larg=6.2, f='Anton-Regular.ttf', fundo=True):
    p = Peca(); y = -.62; letra3d(p, t, larg, 4.15, y, .12 if fundo else .06, neon, f=f); fundo and letra3d(p, t, larg, 4.15, y+.11, .08, C_['preto'], 'cor', f)   # sem fundo as letras nao se colam de lado
    r = .045; e = lambda l: [(a, y, 5.62+b) for a, b in l]
    fio(p, e([(-1.0, .80), (-.72, .80), (-.42, -.42), (.62, -.42)]), r, neon, 10, 'luz'); fio(p, e([(-.64, .52), (.86, .52), (.66, -.16), (-.48, -.16)]), r, neon, 10, 'luz')
    [fio(p, e([(a, .52), (b, -.16)]), r*.7, neon, 8, 'luz') for a, b in ((-.27, -.20), (.10, .09), (.47, .38))]; fio(p, e([(-.56, .18), (.76, .18)]), r*.7, neon, 8, 'luz')
    for a in (-.22, .44): t = np.linspace(0, 2*np.pi, 19); fio(p, [(a+.13*np.cos(k), y, 5.62-.66+.13*np.sin(k)) for k in t], r, neon, 8, 'luz')
    [p.rolo((x, y, z), (x, -.4, z), .015, 'preto', n=5) for x in (-2.6, -1.3, 0, 1.3, 2.6) for z in (3.9, 4.4)]; return p
def poste():
    p = Peca(); fio(p, [(0, 0, 0), (0, 0, 4.9), (.05, -.1, 5.2), (.25, -.5, 5.36), (.4, -.8, 5.36)], [.075, .05, .045, .04, .04], 'escuro', 10); p.cx(0, 0, 0, .4, .4, .35, srgb('4b5058')*.5); bl(p, (.46, -.95, 5.34), (.26, .5, .1), 'escuro'); return p.cx(.46, -.95, 5.275, .2, .4, .015, np.float32([1, .62, .28]), 'luz')
def muro():                                          # chapa de zinco enferrujada, com o cartaz
    p, g = Peca(), np.random.default_rng(6); n, m = 320, 60; u, v = np.meshgrid(np.linspace(-1.3, 1.3, n), np.linspace(0, 3.6, m)); q = np.stack([u, 0*u, v], -1).reshape(-1, 3).astype(np.float32); y = .028*np.tanh(2.2*np.sin(u*2*np.pi/.19)).ravel()+.010*noise(q, 3); V = q.copy(); V[:, 1] = y
    i = (np.arange(m-1)[:, None]*n+np.arange(n-1)).ravel(); f = sm(.0, 1.2, noise(q*A(1, 1, .35), 5)+.7*noise(q, 17)-.3*np.sin(u*2*np.pi/.19).ravel()); c = mix(srgb('39424a')*.62, srgb('4a2415')*.8, f)*(1-.25*np.clip(noise(q*A(3, 1, .25), 9), -1, 1))[:, None]
    p.add(V, np.r_[np.stack([i, i+1, i+n+1], 1), np.stack([i, i+n+1, i+n], 1)], c)
    for x in (-1.32, 1.32): bl(p, (x, -.02, 1.8), (.11, .12, 3.7), srgb('2b2d30'), None, .012)
    bl(p, (0, -.05, 2.62), (2.6, .05, .10), srgb('33251c')); [tr_(p, [(0, 0), (.018, 0), (.014, .010), (0, .012)], (x, -.076, 2.62), 'ferro', 8, R=rot('x', 90)) for x in np.arange(-1.15, 1.2, .38)]; return p
def cartaz_():
    p = Peca(); quadro_(p, .72, .72, (0, .5, .5, 1), 0, -.36, 6); V = p.b['placa'][0][0]; V[:, 1] = -.004-.05*np.clip((V[:, 0]-.18)*(-V[:, 2]-.1)*6, 0, 1); [p.cx(a, -.012, b, .012, .012, .012, 'inox') for a, b in ((-.33, .32), (.33, .32), (-.33, -.34))]; return p.cx(0, .012, -.37, .74, .006, .74, 'preto')
def chao_():
    p, g = Peca(), np.random.default_rng(8); p.cx(4, 22, -.06, 70, 52, .06, np.float32([.014, .015, .018])); return p
def faixas():                                        # vagas gastas, tampa de bueiro e sujeira
    p, g = Peca(), np.random.default_rng(12); b = srgb('a9a48f')*.30
    for k in range(6):
        x = -1.0+k*2.7; y = 7.6
        while y < 12.6: d = g.uniform(.10, .5); (p.cx(x+(y-7.6)*.28, y+d/2, .001, .10*g.uniform(.6, 1), d*.93, .002, b*g.uniform(.5, 1)) if g.random() < .85 else 0); y += d
    tr_(p, [(0, .004), (.27, .004), (.30, .006), (.31, .001)], (1.35, 4.6, 0), 'ferro', 30); [p.cx(1.35, 4.6+a, .0045, .42*np.sqrt(1-(a/.27)**2)+.05, .02, .004, C_['ferro']*.4) for a in np.arange(-.21, .22, .06)]
    for _ in range(90): a, r = g.uniform(-2, 7), g.uniform(3.2, 14); bl(p, (a, r, .008), (g.uniform(.02, .09), g.uniform(.015, .05), .008), srgb('2e2a1c')*g.uniform(.3, 1.1), rot('z', g.uniform(0, 180)), .002)
    return p
def engradado():                                     # pilha de caixas pretas de hortifruti no palete
    p, g = Peca(), np.random.default_rng(9); [p.cx(0, y, .1, 1.3, .14, .025, 'madeira') for y in np.arange(-.45, .5, .18)]; [p.cx(x, 0, 0, .1, 1, .1, 'madeira') for x in (-.55, 0, .55)]; k = srgb('2a2f38')
    for z in range(3):
        for x in (-.33, .33):
            if z == 2 and x < 0: continue
            o = .13+z*.30; q = x+g.normal()*.015; [bl(p, (q, s*.40, o+.035+j*.075), (.60, .022, .055), k, None, .005) for s in (-1, 1) for j in range(4)]; [bl(p, (q+s*.29, 0, o+.035+j*.075), (.022, .80, .055), k, None, .005) for s in (-1, 1) for j in range(4)]; [bl(p, (q+s*.29, t*.40, o+.14), (.035, .035, .29), k*1.3, None, .006) for s in (-1, 1) for t in (-1, 1)]
            [bl(p, (q+g.uniform(-.2, .2), g.uniform(-.28, .28), o+.17), g.uniform(.10, .2, 3), g.choice(['verm', 'papelao', 'verde', 'mostarda']), rot('z', g.uniform(0, 90)), .01) for _ in range(7)]
    return p
def caixote():
    p = Peca(); bl(p, (0, 0, .22), (.62, .5, .44), C_['papelao']*.8, None, .008); bl(p, (0, -.0, .4415), (.06, .502, .003), C_['creme']*.7); bl(p, (0, -.2505, .36), (.06, .003, .16), C_['creme']*.7); [bl(p, (x, -.2505, .1), (.09, .003, .012), 'preto') for x in (-.2, -.08)]; return p
# ---------------------------------------------------------------- pecas da tela inicial
def gotas(p, V, N, n, r=.0045, seed=1, cima=-.1):    # agua parada em cima do que ja existe: meia bolha achatada, uma malha so por peca
    g = np.random.default_rng(seed); o = Peca(); k = np.flatnonzero(N[:, 2] > cima); i = g.choice(k, min(n, len(k)), replace=False); t = np.linspace(0, 2*np.pi, 6)[:5]; F = np.array([(a, (a+1) % 5, 5) for a in range(5)])
    for q in i:
        a = N[q]; u = un(np.cross(a, (.3, 1, .2))[None])[0]; w = np.cross(a, u); s = r*g.uniform(.45, 1.5); X = np.r_[V[q]+s*(np.cos(t)[:, None]*u+np.sin(t)[:, None]*w), [V[q]+a*s*.8]]; o.add(X, F, srgb('a9c4d8')*g.uniform(.5, 1.1), N=un(np.r_[np.cos(t)[:, None]*u+np.sin(t)[:, None]*w+a*.4, [a]]))
    return o
def pontos(p, n, seed=1):                            # pontos sorteados por area nas faces de uma peca
    g = np.random.default_rng(seed); T = np.concatenate([V[F] for l in p.b.values() for V, F, *_ in l]); c = np.cross(T[:, 1]-T[:, 0], T[:, 2]-T[:, 0]); a = ln(c); i = g.choice(len(T), n, p=a/a.sum()); u, v = g.random((2, n, 1)); f = u+v > 1; u, v = np.where(f, 1-u, u), np.where(f, 1-v, v); return (T[i, 0]+(T[i, 1]-T[i, 0])*u+(T[i, 2]-T[i, 0])*v).astype(np.float32), un(c[i])
def com_gotas(d, n, quanto, r=.0045, cima=-.1): P, N = pontos(d[n], quanto*3); d[n+'Gotas'] = gotas(None, P, N, quanto, r, cima=cima)
def loja_menu(): return fachada(9., srgb('5a0c10')*.42)
def balizas():
    p = Peca()
    for x in np.arange(-10.8, 9, 2.1): fio(p, [(x, -2.4, 0), (x, -2.4, .95), (x, -2.4, 1.02), (x, -2.4, 1.05)], [.10, .10, .07, .01], srgb('d99a10'), 12)
    return p
def chapa():                                         # chapa trapezoidal escura: a faixa onde o menu escreve; a quina direita pega a lua
    p = Peca(); n, m = 460, 40; u, v = np.meshgrid(np.linspace(-1.75, 1.75, n), np.linspace(0, 3.4, m)); q = np.stack([u, 0*u, v], -1).reshape(-1, 3).astype(np.float32); w = np.tanh(3.2*np.sin(u*2*np.pi/.20)).ravel(); V = q.copy(); V[:, 1] = .026*w; e = noise(q*A(6, 1, .7), 7)
    i = (np.arange(m-1)[:, None]*n+np.arange(n-1)).ravel(); c = srgb('30353c')*(.52-.20*w+.10*np.clip(e, -1, 1))[:, None]; p.add(V, np.r_[np.stack([i, i+1, i+n+1], 1), np.stack([i, i+n+1, i+n], 1)], c); bl(p, (1.76, -.01, 1.7), (.05, .09, 3.4), srgb('3a4048')*.7, None, .01); return p
def carro():                                         # o carrinho da loja com mais arame e o puxador gordo da arte
    p = L.carrinho(); B = np.float32([(-.24, -.42), (.24, -.42), (.29, .42), (-.29, .42)]); ferro_ = srgb('7d7f82')
    for i in range(4): a, b = B[i], B[(i+1) % 4]; [p.rolo((*(a+(b-a)*t)*.85, .45), (*(a+(b-a)*t), .95), .0045, ferro_, n=5) for t in np.linspace(0, 1, 13)]; p.rolo((*a, .95), (*b, .95), .0165, ferro_, n=9); [p.rolo((*a*k, z), (*b*k, z), .006, ferro_, n=5) for z, k in ((.57, .888), (.82, .96))]
    v = srgb('b3161c'); p.rolo((-.27, .5, 1.02), (.27, .5, 1.02), .030, v, n=14); [fio(p, [(s*.255, .5, 1.02), (s*.29, .5, 1.02), (s*.325, .5, 1.02), (s*.33, .5, 1.02)], [.036, .044, .042, .02], v, 14) for s in (-1, 1)]; [fio(p, [(s*.29, .42, .95), (s*.30, .47, .99), (s*.30, .5, 1.02)], .017, ferro_, 9) for s in (-1, 1)]; return p
def caixa_():                                        # papelao molhado, aberta em cima, quina da frente rasgada
    p, g = Peca(), np.random.default_rng(4); w, d, h, e = .56, .40, .33, .011; n = 34
    for a, b, eixo in ((-1, 0, 0), (1, 0, 0), (-1, 0, 1), (1, 0, 1)):
        L_ = w if eixo == 0 else d; rasgo = np.interp(np.arange(n), np.linspace(0, n-1, 9), g.uniform(-.016, .004, 9))+g.uniform(-.004, .003, n)
        for k in range(n):
            t = (k+.5)/n-.5; perto = np.exp(-((t-.5)/.09)**2) if (eixo == 0 and a < 0) else np.exp(-((t+.5)/.10)**2) if (eixo == 1 and a > 0) else 0; z = h+rasgo[k]-.055*perto*g.uniform(.5, 1.1); f = dict(w=L_/n+.0004, p=e, h=z, c=C_['papelao']*.62) if eixo == 0 else dict(w=e, p=L_/n+.0004, h=z, c=C_['papelao']*.62)
            p.cx(*((t*L_, a*d/2) if eixo == 0 else (a*w/2, t*L_)), 0, **f)
    p.cx(0, 0, .004, w, d, .012, C_['papelao2']*.5); l = p.b['cor']; nv = []
    for V, F, N, C, u in l: s_ = noise(V*A(26, 26, 1.4), 3); z = V[:, 2]/h; nv.append((V, F, N, C*(1.05+.28*np.clip(s_, -1, 1)-.50*sm(.45, 0, z+.12*s_))[:, None]*np.where(np.abs(V[:, 0]+V[:, 1]*.2) < .02, .8, 1)[:, None], u))
    p.b['cor'] = nv; return p
def lata_(): p = Peca(); q = Peca().prod(1, 0, 0, 0); V = np.concatenate([x[0] for l in q.b.values() for x in l]); r = np.ptp(V[:, 0])/2; k = 1.35; R = rot('z', 90)@rot('x', 90)@rot('z', 200); return leva_(p, q, (0, 0, r*k), R, k, V[:, 2].max()/2)
def leva_(p, d, c, R, k, meio=0.):                   # junta d em p, girada em torno do proprio meio
    for m, l in d.b.items(): [p.add((V-A(0, 0, meio))@R.T*k+A(*c), F, C, m, u, N@R.T) for V, F, N, C, u in l]
    return p
def ervilha(): p = Peca(); V, F = sculpt(lambda q: sph(q, (0, 0, 0), .019), (-.021,)*3, (.021,)*3, .0014); return p.add(V, F, mix(srgb('6fb01c'), srgb('4d8a10'), sm(-1, 1, noise(V, 90))), N=un(V))
def biscoito():
    def f(q): a = A(.075, 0, .045); d = ell(q, (0, 0, 0), (.070, .0165, .070)); d = d-.0022*noise(q, 60)-.0010*noise(q, 150); return smax(d, -np.minimum(sph(q, (.050, 0, .066), .027), np.minimum(sph(q, (.076, 0, .040), .024), sph(q, (.022, 0, .080), .021))), .003)
    p = Peca(); V, F = sculpt(f, (-.08, -.025, -.08), (.08, .025, .08), .0022); N = grad(f, V, 1e-3); miolo = sm(.012, .0, np.minimum(sph(V, (.050, 0, .066), .027), np.minimum(sph(V, (.076, 0, .040), .024), sph(V, (.022, 0, .080), .021)))); p.add(V, F, mix(mix(srgb('c98a45'), srgb('a96a2c'), sm(-.6, 1.2, noise(V, 45))), srgb('dfb274'), miolo*.7), N=N)
    [bl(p, (x, -.0150, z), (.017, .010, .016), srgb('2a130a'), rot('y', a), .004) for x, z, a in ((-.035, .030, 10), (.004, .010, 40), (-.018, -.030, 70), (.036, -.020, 25), (-.050, -.008, 60), (.012, -.052, 5), (.002, .044, 30))]
    for m, l in p.b.items(): l[:] = [(V@R_BIS.T+c_bis(), F, N@R_BIS.T, C, u) for V, F, N, C, u in l]
    return na_mao(p, 1, 'maoD')
R_BIS = rot('x', -8)@rot('y', -14)
def c_bis(): a, b = pata(1, 'maoE')[0], pata(1, 'maoD')[0]; return np.float32((a+b)/2+(0, -.058, .030))
def curva_corrente():                                # a do punho e do Fiscal; esta e a sobra largada no chao, que vai embora para a direita
    P = np.float32([(0, .05, .012), (.05, -.03, .012), (.14, -.05, .014), (.22, .02, .012), (.30, .06, .012), (.40, -.02, .012), (.52, -.05, .012), (.66, .03, .012), (.80, .05, .012), (.98, -.04, .012), (1.2, .02, .012), (1.5, -.03, .012)]); t = np.linspace(0, len(P)-1, 400); return np.stack([np.interp(t, np.arange(len(P)), np.convolve(np.r_[P[:1, a], P[:, a], P[-1:, a]], (.2, .6, .2), 'valid')) for a in range(3)], 1)
def corrente_():
    import corrente as K; p = Peca(); C = curva_corrente(); s = np.r_[0, np.cumsum(ln(np.diff(C, axis=0)))]; k = 1.75; n = int(s[-1]/(K.PASSO*k)); X = np.stack([np.interp(np.linspace(0, s[-1], n+1), s, C[:, a]) for a in range(3)], 1); g = np.random.default_rng(2)
    for i in range(n): a, b = X[i], X[i+1]; x = un((b-a)[None])[0]; y = un(np.cross((0, 0, 1) if abs(x[2]) < .9 else (0, 1, 0), x)[None])[0]; R = np.stack([x, y, np.cross(x, y)], 1)@rot('x', 90*(i % 2)+22+g.normal()*8); V, F, N, c = K.elo(14, 6, i, k); p.add(V@R.T+(a+b)/2, F, c*1.5, N=N@R.T)
    return p
def ribanceira(seed, camada, n, y0, y1, larg, alto): # riscos de chuva: cada risco leva a propria semente em uv.x e o comprimento em uv.y; o material faz cair
    g = np.random.default_rng(seed); p = Peca(); H, T, dx, sorte, _ = MENU['chuva'][camada]; V, U, F, C = [], [], [], []
    for i in range(n):
        s = (i+.5)/n; y = np.sqrt(g.uniform(y0*y0, y1*y1)); x = g.uniform(-.62, .62)*y; h = g.uniform(.5, 1)*alto; q = 1-s; b = A(x+dx*(1-q), y, H*q); d = A(-dx/H*h, 0, h); w = larg*y*g.uniform(.6, 1.2)
        V += [b-(w, 0, 0), b+(w, 0, 0), b+d+(w*.6, 0, 0), b+d-(w*.6, 0, 0)]; U += [(s, 0), (s, 0), (s, 1), (s, 1)]; F += [(4*i, 4*i+1, 4*i+2), (4*i, 4*i+2, 4*i+3)]; C += [[g.uniform(.35, 1)]*3]*4
    return p.add(np.float32(V), np.array(F), np.float32(C), 'rotulo', np.float32(U), np.tile(np.float32([0, -1, 0]), (len(V), 1)))
def respingo():                                      # coroas no chao: a semente vai na cor do vertice, o desenho e do material
    g = np.random.default_rng(6); V, U, F, C = [], [], [], []; n = 260
    for i in range(n):
        y = 1.25+(g.random()**1.8)*9; x = g.uniform(-.6, .6)*y; r = g.uniform(.020, .042); s = (i+.5)/n; V += [(x-r, y, 0), (x+r, y, 0), (x+r, y, 1.5*r), (x-r, y, 1.5*r)]; U += [(0, 1), (1, 1), (1, 0), (0, 0)]; F += [(4*i, 4*i+1, 4*i+2), (4*i, 4*i+2, 4*i+3)]; C += [[s]*3]*4
    return Peca().add(np.float32(V), np.array(F), np.float32(C), 'rotulo', np.float32(U), np.tile(np.float32([0, -1, 0]), (len(V), 1)))
def latas(l):                                         # latas da propria loja: (produto, x, y, z, giro)
    p = Peca(); [p.prod(*k) for k in l]; return p
# ---------------------------------------------------------------- o que cada um veste e segura (espaco do modelo parado; o que vai na mao e levado para la)
DZ = .25*(GV.AL-1); B_ = GV.ossos_(); B_ = {n: (p, (*a[:2], float(GV.estica(np.float64(a[2])))), (*b[:2], float(GV.estica(np.float64(b[2]))))) for n, (p, a, b) in B_.items()}
def sobe(p):
    for l in p.b.values(): l[:] = [(V+np.float32([0, 0, DZ]), *r) for V, *r in l]
    return p
def MC():
    import menu_clipes; return menu_clipes              # so quando precisa: ele importa este arquivo
def na_mao(p, quem, osso):                         # peca desenhada na pose do quadro 0 -> espaco parado do osso
    M = np.linalg.inv(MC().pose0(quem)[list(B_).index(osso)])
    for l in p.b.values(): l[:] = [((V@M[:3, :3].T+M[:3, 3]).astype(np.float32), F, (N@M[:3, :3].T).astype(np.float32), C, u) for V, F, N, C, u in l]
    return p
def pata(quem, osso, frente=.0):                   # onde a palma esta na pose do quadro 0
    M = MC().pose0(quem)[list(B_).index(osso)]; a, b = (M@np.r_[B_[osso][k], 1] for k in (1, 2)); return ((a+b)/2)[:3], M[:3, :3]
def olhos(yaw, k=1.):                                # arregalados, iris pequena, virados para o Fiscal
    p = Peca(); R = G.RE+.0011
    for s in (-1, 1):
        V, F = sculpt(lambda q: sph(q, (0, 0, 0), R), (-.047,)*3, (.047,)*3, .0022); d = un(V); a = np.degrees(np.arccos(np.clip(d@un(A(np.sin(np.radians(yaw)), -np.cos(np.radians(yaw)), .03)), -1, 1))); c = srgb('f4efe6')*np.ones_like(V); c = mix(c, srgb('d9a596'), sm(55, 95, a)*.5)
        c = mix(c, srgb('9a5418'), sm(21.5*k, 20*k, a)); c = mix(c, srgb('2a1206'), sm(16.5*k, 21*k, a)*sm(22*k, 21*k, a)); c = mix(c, 0*V+.002, sm(11.5*k, 10.5*k, a)); p.add(V+A(G.EYE[0]*s, G.EYE[1], G.EYE[2]), F, c, N=d)
    return sobe(p)
def bone_():
    f = lambda q: G.bone(q)-.0042; V, F = sculpt(f, (-.2, -.16, .75), (.2, .32, 1.05), .0048); N = grad(f, V, 2e-3); p = Peca(); p.add(V, F, mix(srgb('d99a1c'), srgb('b97c10'), sm(-1, 1, noise(V, 20))), N=N); return sobe(p)
def oculos():
    p = Peca(); y = lambda x: -.158+.55*max(abs(x)-.03, 0)
    for s in (-1, 1):
        t = np.linspace(0, 2*np.pi, 29); q = [(s*.068+.056*np.sign(np.cos(k))*abs(np.cos(k))**.75, 0, .838+.050*np.sign(np.sin(k))*abs(np.sin(k))**.75) for k in t]; fio(p, [(a, y(a), b) for a, _, b in q], .0075, 'preto', 9); fio(p, [(s*.122, y(.122), .855), (s*.158, -.06, .862), (s*.165, .03, .855)], .0055, 'preto', 7)
    return sobe(fio(p, [(-.016, y(.016), .846), (0, -.168, .853), (.016, y(.016), .846)], .007, 'preto', 8) or p)
def fones():
    p = Peca(); r = srgb('6a2fa8'); t = np.linspace(-.12, np.pi+.12, 40); c = lambda k, a, b: (a*np.cos(k), .012, .862+b*np.sin(k)); fio(p, [c(k, .178, .186) for k in t], .0125, r, 10); fio(p, [c(k, .167, .174) for k in t[6:-6]], .010, srgb('2a1a38'), 8)
    for s in (-1, 1):
        R = rot('y', 90*s); tr_(p, [(0, -.030), (.052, -.030), (.060, -.018), (.060, .004), (.050, .016), (0, .020)], (s*.176, .008, .822), [r*.6, r*.7, r, r*1.15, r*1.2, r*.9], 30, R=R); tr_(p, [(.030, .018), (.036, .024), (.030, .027), (0, .024)], (s*.176, .008, .822), srgb('c9a8f0'), 24, R=R); tr_(p, [(.056, -.040), (.064, -.030), (.050, -.020)], (s*.176, .008, .822), srgb('1c1424'), 26, R=R)
    return sobe(p)
def lanterna_():                                     # cabeca larga da prancha 04, cabo curto; aponta para FACHO na pose do quadro 0
    c, _ = pata(0, 'maoD'); d = un(FACHO()[None])[0]; R = np.linalg.svd(np.outer([0, 0, 1], d))[0]; q = np.cross([0, 0, 1], d); w = float(d[2]); K = np.array([[0, -q[2], q[1]], [q[2], 0, -q[0]], [-q[1], q[0], 0]]); R = np.eye(3)+K+K@K/(1+w); a, e, z = C_['aco'], C_['escuro'], srgb('9a7a4c')
    p = Peca(); tr_(p, [(0, -.105), (.024, -.105), (.028, -.098), (.028, -.080), (.0245, -.078), (.0245, .030), (.032, .040), (.036, .052), (.058, .078), (.064, .084), (.064, .092), (.061, .094), (.061, .104), (.070, .108), (.070, .124), (.064, .128), (.058, .124), (.052, .112)], c+d*.02, [e, e*2, z, z, e*2, e*2, a, a, a*1.2, z, z, a, a, a*2, a*2, a*1.6, z, z*.6], 36, R=R)
    for l in ([(0, .112), (.057, .112)], [(.057, .1122), (0, .1122)]): tr_(p, l, c+d*.02, np.float32([1, .86, .58]), 36, 'luz', R=R)   # dos dois lados: a lente nunca some
    [tr_(p, [(.0247, -.07+k*.013), (.0270, -.067+k*.013), (.0247, -.064+k*.013)], c+d*.02, 'preto', 18, R=R) for k in range(8)]; return na_mao(p, 0, 'maoD')
def FACHO(): x, y, z, g, k, _ = MENU['bichos'][0]; return rot('z', -g)@A(*MENU['lanterna'][1])   # direcao no espaco do Bandit
def escala(q): return le_medidas().get('escala', [.9]*4)[q]
def boca_lanterna(): x, y, z, g, _, _ = MENU['bichos'][0]; k = escala(0); return rot('z', g)@((pata(0, 'maoD')[0]+un(FACHO()[None])[0]*.145)*k)+A(x, y, z)
def dedo():                                          # o indicador do silencio, por cima da pata que nao tem osso de dedo
    c, M = pata(0, 'maoE'); u = un(A(*(M@(np.float64(B_['maoE'][2])-B_['maoE'][1])))[None])[0]; c = c+u*.030; f = A(.004, -.004, 0); return na_mao(fio(Peca(), [c, c+u*.030, c+u*.058+f, c+u*.080+f*2, c+u*.090+f*2.4], [.0135, .0128, .0118, .0100, .003], srgb('1d1715'), 12), 0, 'maoE')
VESTE = dict(TiDedo=('maoE', 0, dedo), TiOlhos0=('cabeca', 0, lambda: olhos(-20)), TiOlhos1=('cabeca', 1, lambda: olhos(-8, .85)), TiOlhos2=('cabeca', 2, lambda: olhos(-22, .9)), TiOlhos3=('cabeca', 3, lambda: olhos(-8, .8)), TiOculos=('cabeca', 2, oculos), TiBone=('cabeca', 1, bone_), TiFones=('cabeca', 3, fones), TiLanterna=('maoD', 0, lanterna_), TiBiscoito=('maoD', 1, biscoito))
def pecas(so=None):                                  # so = nomes, para a previa nao esculpir o que nao aparece
    d = dict(TiCeu=lambda: quadro_(Peca(), CEU[0], CEU[1], (0, 0, 1, .5), 0, CEU[2]), TiChao=chao_, TiFaixas=faixas, TiFachada=fachada, TiLetreiro=letreiro_, TiPoste=poste, TiMuro=muro, TiCartaz=cartaz_, TiEngradado=engradado, TiCaixote=caixote, TiCarrinho=L.carrinho, TiPilha=lambda: latas([(2, -.02, 0, 0, 200), (1, .0, .01, .122, 30), (5, .10, .03, 0, 0)]), TiChaoLatas=lambda: latas([(1, 0, 0, 0, 40), (2, .5, .3, 0, 0)]),
        TiCeuMenu=lambda: quadro_(Peca(), CEU[0], CEU[1], (0, 0, 1, 1), 0, CEU[2]), TiLoja=loja_menu, TiLetreiroMenu=lambda: letreiro_('H\u2009a\u2009p\u2009p\u2009y\u2009M\u2009a\u2009r\u2009t', 4.9, 'Poppins-Bold.ttf', False), TiBalizas=balizas, TiChapa=chapa, TiCarro=carro, TiCaixa=caixa_, TiLata=lata_, TiErvilha=ervilha, TiCorrente=corrente_,
        TiChuva0=lambda: ribanceira(1, 0, 130, .55, 1.7, .0010, .10), TiChuva1=lambda: ribanceira(2, 1, 620, 1.7, 5.5, .0008, .20), TiChuva2=lambda: ribanceira(3, 2, 1100, 6, 24, .0007, .75), TiRespingo=respingo)
    d.update({n: f for n, (_, _, f) in VESTE.items()}); d = {n: f() for n, f in d.items() if so is None or n in so}
    [com_gotas(d, *k) for k in (('TiCarro', 1500, .0042, .1), ('TiCaixa', 420, .0040, -.2), ('TiLata', 130, .0036, -.1), ('TiChapa', 900, .0045, -1), ('TiCorrente', 260, .0036, 0), ('TiBone', 260, .0034, 0), ('TiFones', 120, .0032, 0)) if k[0] in d]; return d
# ---------------------------------------------------------------- GLB: ler e acrescentar clipes
def ler(arq):
    d = open(arq, 'rb').read(); n = struct.unpack('<I', d[12:16])[0]; return json.loads(d[20:20+n]), d[28+n:]
def clipes_no_glb(entra, sai):
    j, b = ler(entra); b = bytearray(b); nm = [j['nodes'][k]['name'] for k in j['skins'][0]['joints']]; assert nm == list(B_), 'esqueleto diferente'; rep = {n: np.float32(j['nodes'][k]['translation']) for n, k in zip(nm, j['skins'][0]['joints'])}; X = np.float32([(1, 0, 0), (0, 0, 1), (0, -1, 0)])
    for n in nm: pai = B_[n][0]; assert np.abs(rep[n]-X@np.float32(np.subtract(B_[n][1], B_[pai][1] if pai else (0, 0, 0)))).max() < 1e-4, 'repouso diferente: '+n
    tmp = sai+'.tmp'; c = Cena(); c.add('v', np.eye(3, dtype=np.float32), np.array([(0, 1, 2)]), 0, 'pele'); GV.pele(tmp, 'x', c, [np.eye(3, len(nm))], B_, GV.clipes_titulo(B_)); k, e = ler(tmp); Path(tmp).unlink()
    j['animations'] = [a for a in j['animations'] if not a['name'].startswith('Titulo')]; m = {}
    def leva(i):
        if i not in m:
            a = dict(k['accessors'][i]); v = k['bufferViews'][a['bufferView']]
            while len(b) % 4: b.append(0)
            j['bufferViews'].append(dict(buffer=0, byteOffset=len(b), byteLength=v['byteLength'])); b.extend(e[v['byteOffset']:v['byteOffset']+v['byteLength']]); a['bufferView'] = len(j['bufferViews'])-1; j['accessors'].append(a); m[i] = len(j['accessors'])-1
        return m[i]
    for a in k['animations']:
        for s in a['samplers']: s['input'], s['output'] = leva(s['input']), leva(s['output'])
        j['animations'].append(a)
    while len(b) % 4: b.append(0)
    j['buffers'][0]['byteLength'] = len(b); t = json.dumps(j).encode(); t += b' '*(-len(t) % 4); open(sai, 'wb').write(struct.pack('<III', 0x46546C67, 2, 28+len(t)+len(b))+struct.pack('<II', len(t), 0x4E4F534A)+t+struct.pack('<II', len(b), 0x004E4942)+bytes(b))
    a, x = ler(entra); y, z = ler(sai); assert a['meshes'] == y['meshes'] and a['skins'] == y['skins'] and z[:len(x)] == x and [q['name'] for q in y['animations']][-4:] == ['Titulo%d' % q for q in range(4)]; print(sai, [q['name'] for q in y['animations']])
def acc(j, b, i): a = j['accessors'][i]; v = j['bufferViews'][a['bufferView']]; t = {5126: '<f4', 5123: '<u2', 5125: '<u4'}[a['componentType']]; k = dict(SCALAR=1, VEC2=2, VEC3=3, VEC4=4, MAT4=16)[a['type']]; o = np.frombuffer(b, t, a['count']*k, v['byteOffset']+a.get('byteOffset', 0)); return o.reshape(-1, k) if k > 1 else o
def boneco(arq, clipe, f):
    """malha do GLB posada no quadro f do clipe: exatamente o que a Unreal recebe"""
    from scipy.spatial.transform import Rotation as R_
    j, b = ler(arq); X = np.float32([(1, 0, 0), (0, 0, 1), (0, -1, 0)]); nd = j['nodes']; Q = {k: np.eye(3) for k in range(len(nd))}; T = {k: np.float32(n.get('translation', (0, 0, 0))) for k, n in enumerate(nd)}; an = next(a for a in j['animations'] if a['name'] == clipe)
    for c in an['channels']:
        o = acc(j, b, an['samplers'][c['sampler']]['output']); v = o[f % len(o)]
        if c['target']['path'] == 'rotation': Q[c['target']['node']] = R_.from_quat(v).as_matrix()
        else: T[c['target']['node']] = v
    W = {}
    def anda(k, M): m = np.eye(4); m[:3, :3] = Q[k]; m[:3, 3] = T[k]; W[k] = M@m; [anda(c, W[k]) for c in nd[k].get('children', [])]
    sk = j['skins'][0]; anda(sk['joints'][0], np.eye(4)); ib = acc(j, b, sk['inverseBindMatrices']).reshape(-1, 4, 4).transpose(0, 2, 1); M = np.stack([W[k]@ib[i] for i, k in enumerate(sk['joints'])]).astype(np.float32); o = []
    for p in j['meshes'][0]['primitives']:
        a = p['attributes']; V, N, C, J, w = (acc(j, b, a[k]) for k in ('POSITION', 'NORMAL', 'COLOR_0', 'JOINTS_0', 'WEIGHTS_0')); K = np.einsum('vk,vkij->vij', w, M[J]); v = np.einsum('vij,vj->vi', K[:, :3, :3], V)+K[:, :3, 3]; n = un(np.einsum('vij,vj->vi', K[:, :3, :3], N)); o.append((v@X, acc(j, b, p['indices']).reshape(-1, 3), C[:, :3]/65535., n@X, j['materials'][p['material']]['name'].split('_')[-1]))
    S = X.T; mats = {nd[k]['name']: np.block([[S@M[i][:3, :3]@S.T, (S@M[i][:3, 3])[:, None]], [np.zeros((1, 3)), np.ones((1, 1))]]) for i, k in enumerate(sk['joints'])}; return o, mats
def previa(saida, w, h, spp, pasta, f=0, so=None):    # a cena de MENU com os GLB da pasta, posados por menu_clipes no quadro f (30 por segundo)
    import fiscal_clipes as FC; m_ = MC(); d = Cena(); tx = ceu_menu().astype(np.float32)/255; m_.usa_esqueleto('%s/Guaxinim.glb' % pasta, B_); ME = le_medidas(); ps = pecas({n for n, *_ in MENU['pecas']} | {n for l in MENU['veste'] for n, _ in l}); J = lambda n: '%s/%s.glb' % (pasta, n)
    Cena.tex = np.ascontiguousarray(np.concatenate([atlas() if atlas().shape[0] == 2048 else cv2.resize(atlas(), (2048, 2048), interpolation=cv2.INTER_AREA), placas_()], 1)); MATS_ = dict(TiCarro='molhado', TiChapa='molhado', TiCorrente='molhado', TiErvilha='molhado', TiCaixa='pele')
    for n, x, y, z, yaw, k in MENU['pecas']:
        if n == 'TiCeuMenu':                     # o tracador nao tem textura que brilha: ceu vira malha fina de cor de vertice
            m, r = 900, 450; a, b = np.meshgrid(np.linspace(0, 1, m+1), np.linspace(0, 1, r+1)); c = cv2.remap(tx, (a*4095).astype(np.float32), ((1-b)*2047).astype(np.float32), cv2.INTER_AREA)**2.2; i = (np.arange(r)[:, None]*(m+1)+np.arange(m)).ravel(); d.add('Ceu', np.stack([x+(a-.5)*CEU[0], 0*a+y, CEU[2]+b*CEU[1]], -1).reshape(-1, 3), np.r_[np.stack([i, i+1, i+m+2], 1), np.stack([i, i+m+2, i+m+1], 1)], c.reshape(-1, 3), 'luz'); continue
        if n.startswith('TiChuva'):              # aqui o risco nao tem transparencia: fica fino e apagado
            V, F, N, C, u = ps[n].b['rotulo'][0]; d.add('chuva', V, F, C*np.float32([.55, .72, 1.])*MENU['chuva'][int(n[-1])][4]*.42, 'luz', N); continue
        if n == 'TiRespingo':
            V, F, N, C, u = ps[n].b['rotulo'][0]; q = V.reshape(-1, 4, 3); s_ = C.reshape(-1, 4, 3)[:, 0, 0]; o = Peca(); g = np.random.default_rng(3)
            for (a, b, c, e), s0 in zip(q, s_):
                t = (s0*7.3) % 1; r = (b[0]-a[0])/2; m = (a+b)/2
                for j in (-.8, -.25, .3, .85): X = m+A(r*j*t, 0, r*1.6*(t*3-t*t*3)*(.6+.4*g.random())); o.cx(X[0], X[1], X[2], r*.10, r*.10, r*.10, np.float32([.6, .75, 1])*.5*(1-t), 'luz')
                if g.random() < .30: rr = r*(1+3*t); th = np.linspace(0, 2*np.pi, 25)[:-1]; e_ = rr*.05; X = np.concatenate([np.stack([m[0]+(rr+k_*e_)*np.cos(th), m[1]+(rr+k_*e_)*np.sin(th), 0*th+.0015], 1) for k_ in (-1, 1)]); i = np.arange(24); o.add(X, np.r_[np.stack([i, i+24, (i+1) % 24], 1), np.stack([(i+1) % 24, i+24, (i+1) % 24+24], 1)], np.float32([.35, .5, .8])*.18*(1-t), 'luz')
            for V, F, N, C, u in o.b['luz']: d.add('r', V, F, C, 'luz', N)
            continue
        for a in (n, n+'Gotas'):
            if a not in ps: continue
            for m, l in ps[a].b.items():
                for V, F, N, C, u in l: d.add(a, V@(rot('z', yaw)*np.float32(k)).T+A(x, y, z), F, np.asarray(C)*(5 if m == 'luz' and 'Letreiro' not in n else 1.6 if m == 'luz' else 1), 'luz' if m == 'luz' else 'piso' if n == 'TiChao' else 'molhado' if 'Gotas' in a else 'papel' if m == 'placa' else 'lata' if m == 'rotulo' else MATS_.get(n, 'plastico'), N@rot('z', yaw).T, None if u is None else u*np.float32([.5, 1])+np.float32([.5*(m == 'placa'), 0]))
    def veste(n, Mo, R, t, yaw):
        for a in (n, n+'Gotas'):
            for m, l in (ps[a].b.items() if a in ps else ()):
                for V, F, N, C, u in l: d.add(a, (V@Mo[:3, :3].T+Mo[:3, 3])@R.T+t, F, np.asarray(C)*(7 if m == 'luz' else 1), 'luz' if m == 'luz' else 'olho' if 'Olhos' in a else 'molhado' if 'Gotas' in a else 'pele' if a == 'TiBiscoito' else 'plastico', N@Mo[:3, :3].T@rot('z', yaw).T)
    for q, (x, y, z, yaw, _, cor_) in enumerate(MENU['bichos']):
        k = escala(q)
        import atuacao as AT; g_ = J(('Guaxinim', 'Chonky', 'Sneaky', 'Sparky')[q]); novo = any(n_.get('name') == 'olhoE' for n_ in ler(g_)[0]['nodes']); m_.usa_esqueleto(g_, B_, m_.B); FC.B = B_; co = FC.corpo_glb(g_); M = m_.quadro(q, f); R, t = rot('z', yaw)*np.float32(k), A(x, y, z+ME.get('sobe', [0]*4)[q]); ti = np.float32(cor_)
        for V, N, C, F, W, m in co: V, N = posar(V, N, W, M); r = np.clip((C[:, 0]*.38-C[:, 1:].max(1))*45, 0, 1)[:, None]*(not novo or m == 'tecido'); C = C*(1-r)+ti*C[:, :1]*1.15*r; d.add('b', V@R.T+t, F, C, 'pele' if m == 'pelo' else m, N@rot('z', yaw).T)
        for n, osso in MENU['veste'][q]:
            if novo and ('Olhos' in n or n == 'TiOculos'): continue   # a malha nova ja traz globo, pupila e oculos
            veste(n, M[list(B_).index(osso)], R, t, yaw)
    x, y, z, yaw, k, _ = MENU['fiscal']; FC.B = BF = m_.BF; m_.usa_esqueleto(J('Fiscal'), BF); co = FC.corpo_glb(J('Fiscal')); M = m_.quadro(4, f); R, t = rot('z', yaw)*np.float32(k), A(x, y, z)
    for V, N, C, F, W, m in co: V, N = posar(V, N, W, M); d.add('f', V@R.T+t, F, C, m if m in E.MATS else 'pele', N@rot('z', yaw).T)
    L_, _, i_ = ME['rosto']; lz_ = [(*L_, .06, *(np.float32((1., .80, .60))*i_*MENU['rosto']*ME['queda'][f]))]      # aqui o alcance curto vira forca por quadro
    r, _, c, i = MENU['mao']; boca = boca_lanterna(); lz = [(*p, r_, *(np.float32(c_)*i_)) for _, p, r_, c_, i_ in MENU['luzes']]+[(*(boca+un(A(*MENU['lanterna'][1])[None])[0]*.03), r, *(np.float32(c)*i))]+lz_
    punho = (M[list(BF).index('maoD')]@np.r_[BF['maoD'][1], 1])[:3]@R.T+t; print('boca da lanterna', boca.round(3), 'punho do Fiscal', punho.round(3))
    c = MENU['camera']; e = A(*c['pos']); g = np.radians(c['sobe']); at = e+A(0, np.cos(g), np.sin(g)); fv = 2*np.degrees(np.arctan(np.tan(np.radians(c['fov'])/2)*h/w))
    img = render(d, w, h, spp, e, at, fv, lz, sky=(0, 0, 0, .012, .022, .040), ap=.004, foco=c['foco'], fog=.003, depth=4); m = cv2.medianBlur(img, 3); img = np.where((img.max(-1) > 2.5*m.max(-1)+.25)[..., None], m, img); cv2.imwrite(saida, tone(img, 1.3)[..., ::-1])
# ---------------------------------------------------------------- medidas: tudo sai dos GLB da pasta; modelo novo so pede rodar de novo
MEDIDAS = Path(__file__).parents[2]/'Content/Python/titulo_medidas.json'
def le_medidas(): return json.loads(MEDIDAS.read_text()) if MEDIDAS.exists() else {}
def tela(V, asp=16/9):                              # x, y de 0 a 1 e profundidade. A altura da vista e fixa: tela larga so mostra mais dos lados
    c = MENU['camera']; g = np.radians(c['sobe']); p = V-A(*c['pos']); d = p[..., 1]*np.cos(g)+p[..., 2]*np.sin(g); u = -p[..., 1]*np.sin(g)+p[..., 2]*np.cos(g); t = np.tan(np.radians(c['fov'])/2)*9/16; return np.stack([.5+p[..., 0]/d/t/asp/2, .5-u/d/t/2, d], -1)
FAIXA, MARGEM = .285, .04                            # largura da lista do menu em 16:9 e folga do rosto ate a borda
def confere_cena(pasta):
    import fiscal_clipes as FC; m_ = MC(); J = lambda n: '%s/%s.glb' % (pasta, n); QUEM = ('Guaxinim', 'Chonky', 'Sneaky', 'Sparky'); o = dict(escala=[], sobe=[]); perto = {}
    for q, (x, y, z, yaw, alto, _) in enumerate(MENU['bichos']):              # altura, solas e assento no asfalto, medidos na malha
        m_.usa_esqueleto(J(QUEM[q]), B_, m_.B); FC.B = m_.B; co = [c for c in FC.corpo_glb(J(QUEM[q])) if c[5] != 'pelo']; V, N, W = (np.concatenate([c[i][::2] for c in co]) for i in (0, 1, 4)); nm = list(m_.B); rb = W[:, [i for i, n in enumerate(nm) if n[:4] == 'rabo']].sum(1) > .5; pe = W[:, [i for i, n in enumerate(nm) if n in ('peE', 'peD', 'quadril') or n[:4] in ('coxa', 'cane')]].sum(1) > .7; z_ = posar(V, N, W, m_.quadro(q, 0))[0][:, 2]; k = float(alto/(np.percentile(z_[~rb], 99.9)-np.percentile(z_[pe], .3))); o['escala'].append(round(k, 4)); R = rot('z', yaw)*np.float32(k); z0 = []; rz = []
        for f in range(0, 600, 20): P = posar(V, N, W, m_.quadro(q, f or 1))[0]@R.T+A(x, y, z); z0.append(np.percentile(P[pe, 2], .3)); rz.append(np.percentile(P[rb, 2], 1)); perto.setdefault(f, []).append(P[::3])
        s_ = -float(np.median(z0)); o['sobe'].append(round(s_, 4)); print('%-9s escala %.3f, rabo a %.1f cm, sola e assento %+.1f..%+.1f cm, sobe %+.1f cm, sobra %.1f cm' % (QUEM[q], k, (min(rz)+s_)*100, min(z0)*100, max(z0)*100, s_*100, max(abs(np.array(z0)+s_))*100)); assert max(abs(np.array(z0)+s_)) < .02, QUEM[q]+' levanta do chao'
        for f in perto: perto[f][-1] = perto[f][-1]+A(0, 0, s_)
        if q == 0: M = np.linalg.inv(m_.pose0(0)[list(B_).index('maoD')]); d = un(FACHO()[None])[0]; p = pata(0, 'maoD')[0]+d*.16; o['boca'] = [(M@np.r_[p, 1])[:3].round(4).tolist(), (M[:3, :3]@d).round(4).tolist()]
    fixo = [V@(rot('z', g)*np.float32(k)).T+A(x, y, z) for n, x, y, z, g, k in MENU['pecas'] if n in ('TiCarro', 'TiCaixa', 'TiLata', 'TiChapa') for l in pecas({n})[n].b.values() for V, *_ in l]
    m_.usa_esqueleto(J('Fiscal'), m_.BF); FC.B = BF = m_.BF; nm = list(BF); co = FC.corpo_glb(J('Fiscal')); V, N, W = (np.concatenate([c[i] for c in co]) for i in (0, 1, 4)); cab = W[:, [nm.index(n) for n in ('cabeca', 'mandibula')]].sum(1) > .6; mao = W[:, [i for i, n in enumerate(nm) if n == 'maoD' or n[:4] == 'dedo' and n[5] == 'D']].sum(1) > .5
    x, y, z, yaw, k, _ = MENU['fiscal']; R = rot('z', yaw)*np.float32(k); t = A(x, y, z); cx, hx, olhar, chao, centro = [], [], [], [], []; olho = A(*MENU['camera']['pos'])
    for f in range(600):
        M = m_.quadro(4, f or 600); P = [posar(V[i][::2], N[i][::2], W[i][::2], M)[0]@R.T+t for i in (cab, mao)]; T = [tela(p) for p in P]; cx.append(np.r_[T[0].min(0), T[0].max(0)]); hx.append(np.r_[T[1].min(0), T[1].max(0)]); chao.append(P[1][:, 2].min())
        H = M[nm.index('cabeca')]; c0 = (H@np.r_[FC.mundo((0, 0, 0)), 1])[:3]@R.T+t; centro.append(c0); olhar.append(np.degrees(np.arccos(np.clip(un((rot('z', yaw)@H[:3, :3]@FC.RH@A(0, -1, 0))[None])[0]@un((olho-c0)[None])[0], -1, 1))))
        if f % 20 == 0:
            a, b = T[0].min(0), T[0].max(0); at = np.concatenate([tela(p) for p in perto[f]+fixo]); s_ = (at[:, 2] < b[2]) & (at[:, 2] > .1) & (at[:, :2] > a[:2]).all(1) & (at[:, :2] < b[:2]).all(1); assert not s_.any(), 'quadro %d: algo na frente do rosto (%d pontos)' % (f, s_.sum())
    c, h = np.array(cx), np.array(hx); larg = lambda a, asp: .5+(a-.5)*(16/9)/asp
    for nome, asp in (('16:9', 16/9), ('21:9', 21/9)):
        e, d_, cima, baixo = larg(c[:, 0].min(), asp), larg(c[:, 3].max(), asp), c[:, 1].min(), c[:, 4].max(); print('%s rosto: x %.3f..%.3f  y %.3f..%.3f | mao: x %.3f..%.3f  y %.3f..%.3f' % (nome, e, d_, cima, baixo, larg(h[:, 0].min(), asp), larg(h[:, 3].max(), asp), h[:, 1].min(), h[:, 4].max()))
        assert min(e, 1-d_, cima, 1-baixo) >= MARGEM, nome+': o rosto passa da borda'; assert e*asp >= FAIXA*16/9, nome+': rosto atras do menu'; assert larg(h[:, 0].min(), asp) > 0 and larg(h[:, 3].max(), asp) < 1 and h[:, 4].max() < 1, nome+': mao cortada'
    e = np.array(olhar) < 6; print('encara a camera do quadro %d ao %d; mao no chao a %.1f..%.1f mm; altura do rosto na tela %.2f..%.2f' % (np.flatnonzero(e)[0], np.flatnonzero(e)[-1], min(chao)*1000, max(chao[:180])*1000, (c[:, 4]-c[:, 1]).min(), (c[:, 4]-c[:, 1]).max())); assert e.any() and np.diff(np.flatnonzero(e)).max() == 1, 'tem de encarar uma vez so'
    # o rosto sai do escuro por distancia: a luz dele tem alcance curto, e no comeco da volta ele esta quase fora dela
    z = np.array(centro); c0, c1 = z[:60].mean(0), z[180:420].mean(0); u = un((c1-c0)[None])[0]+A(-.35, -.30, -.45); L_ = c1+.62*un(u[None])[0]; r = float(ln(L_-c0))*1.05; queda = lambda p: (1-min(ln(L_-p)/r, 1)**4)**2/ln(L_-p)**2; o['rosto'] = [np.round(L_, 3).tolist(), round(r, 3), round(float(1/queda(c1)), 3)]; print('luz do rosto: no meio da volta %.0f vezes mais forte que no comeco' % (queda(c1)/queda(c0))); assert queda(c1) > 5*queda(c0)
    o['queda'] = [round(float(queda(p)/queda(c1)), 3) for p in z]
    MEDIDAS.write_text(json.dumps(o)); print(MEDIDAS)
def icones(pasta, S=1024):
    """brancos em fundo transparente: jogar, parceiros, criar sala, entrar na sala, ajustes, sair"""
    def novo(): im = Image.new('L', (S, S)); return im, ImageDraw.Draw(im)
    def bicho(d, x, y, r, c=255, f=0):
        for s in (-1, 1): d.polygon([(x+s*.98*r, y-1.08*r), (x+s*.22*r, y-.66*r), (x+s*1.0*r, y-.05*r)], fill=c); d.polygon([(x+s*.60*r, y+.55*r), (x+s*1.30*r, y+.34*r), (x+s*.98*r, y-.10*r)], fill=c)
        d.ellipse((x-1.05*r, y-.72*r, x+1.05*r, y+.86*r), fill=c); [d.polygon([(x+s*.10*r, y-.02*r), (x+s*.55*r, y-.30*r), (x+s*1.02*r, y+.24*r), (x+s*.50*r, y+.34*r)], fill=f) for s in (-1, 1)]; [d.ellipse((x+s*.50*r-.11*r, y-.10*r, x+s*.50*r+.11*r, y+.12*r), fill=c) for s in (-1, 1)]; d.ellipse((x-.17*r, y+.36*r, x+.17*r, y+.60*r), fill=f)
    o = []; im, d = novo(); bicho(d, 512, 540, 370); o.append(im)
    im, d = novo(); bicho(d, 250, 600, 175); bicho(d, 774, 600, 175); d.ellipse((512-275, 330, 512+275, 860), fill=0); bicho(d, 512, 600, 240); o.append(im)
    def porta(d): d.rounded_rectangle((300, 130, 760, 900), 30, outline=255, width=62); d.rectangle((180, 838, 880, 900), fill=255)
    im, d = novo(); porta(d); d.rectangle((495, 390, 565, 670), fill=255); d.rectangle((390, 495, 670, 565), fill=255); o.append(im)
    im, d = novo(); d.arc((120, 70, 904, 854), 200, 340, fill=255, width=72); d.arc((270, 230, 754, 714), 205, 335, fill=255, width=72); d.ellipse((432, 470, 592, 630), fill=255); d.polygon([(512, 960), (372, 780), (652, 780)], fill=255); d.rectangle((470, 660, 554, 800), fill=255); o.append(im)
    im, d = novo(); [(d.rounded_rectangle((120, y-26, 904, y+26), 26, fill=255), d.ellipse((x-104, y-104, x+104, y+104), fill=0), d.ellipse((x-76, y-76, x+76, y+76), fill=255)) for y, x in ((270, 680), (520, 340), (770, 590))]; o.append(im)
    im, d = novo(); d.rounded_rectangle((150, 150, 600, 880), 30, outline=255, width=62); d.rectangle((520, 380, 640, 650), fill=0); d.rectangle((370, 480, 760, 550), fill=255); d.polygon([(900, 515), (720, 360), (720, 670)], fill=255); o.append(im)
    for k, m in enumerate(o): m = m.resize((256, 256), Image.LANCZOS); i = Image.new('RGBA', m.size, (255, 255, 255, 0)); i.putalpha(m); i.save('%s/MenuIcone%d.png' % (pasta, k))
if __name__ == '__main__':
    a = sys.argv
    if a[1] == 'clipes': clipes_no_glb(a[2], a[3])
    elif a[1] == 'icones': icones(a[2])
    elif a[1] == 'confere': confere_cena(a[2])
    elif a[1] == 'previa': previa(a[2], *map(int, a[3:6]), a[6], int(a[7]) if len(a) > 7 else 0)
    else:                                            # as pecas da mao saem do Bandit que estiver na mesma pasta
        p = Path(a[1]).resolve().parent; (p/'Guaxinim.glb').exists() and MC().usa_esqueleto(str(p/'Guaxinim.glb'), B_, MC().B); glb(pecas(), a[1]); cv2.imwrite(str(p/'MenuCeu.png'), ceu_menu()[..., ::-1])
