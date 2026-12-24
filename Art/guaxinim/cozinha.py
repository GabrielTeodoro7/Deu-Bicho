"""A cozinha da abertura: uma ervilha, contas e um plano.  python3 cozinha.py Cozinha.glb | previa saida.png | montagem (acrescenta em cenarios.json)
Metros, frente em -Y (a camera fica em -Y). Posicoes combinadas com a linha do tempo do filme."""
import json, sys
from pathlib import Path
import loja as L
from loja import *
from escultura import *
from toca import tr_, bl, fio, esc_, em_cena, vira
from modos import gasta, pata, cabe, nuvem, ANT, COM, FIR, AM, PT, VM, PP
from van import guaxi
import modos as MO
mao = lambda d, x, y, t, tam, c, larg, s: MO.mao(d, x, y, t, tam, c, larg, abs(int(s)))
C_.update(menta=srgb('9fb8a4'), menta2=srgb('6d8a78'), gelo=srgb('c9d3d0'), azul_t=srgb('3f5f73'), azul_c=srgb('8fa7a8'), pinho=srgb('7a5432'), pinho2=srgb('5c3d24'), ferrug=srgb('6e3d22'), cromo=srgb('8b9299'), latao=srgb('a8782c'), lona=srgb('5c5a3a'), teia=srgb('a8a8a0'), casca=srgb('4f7a2a'), tv=srgb('6a3f22'))
S = 2048; UV = dict(papel=(0, 0, 512, 512), plano=(512, 0, 1536, 730), verso=(512, 740, 1536, 1470), lista=(1700, 0, 2048, 2048), calend=(0, 520, 380, 1020), **{'conta%d' % k: (k*260, 1480, k*260+250, 1830) for k in range(4)}, **{'ret%d' % k: (k*250, 1040, k*250+240, 1300) for k in range(2)}, ret2=(0, 1310, 240, 1475), ret3=(250, 1310, 490, 1475), ret4=(1040, 1480, 1280, 1830), ima=(1290, 1480, 1690, 1600), ima2=(1290, 1610, 1690, 1730), tela=(1290, 1740, 1690, 2040), bis=(0, 1840, 200, 2040))
ITENS = 'ARROZ|FEIJÃO|MACARRÃO|MAIS MACARRÃO|PÃO|PÃO (reserva)|QUEIJO|LEITE|OVOS|OVOS (os meus caem)|SALGADO|SALGADO - Chonky|SALGADO - Chonky|SALGADO - CHONKY!!|FRANGO ASSADO|FRANGO ASSADO (sonho)|BISCOITO|PILHA|MAIS PILHA|MEL|GELATINA|SABÃO|TALCO DA VOVÓ|FITA CREPE|PACIÊNCIA|1 ERVILHA (repor)|BANANA|BATATA|BATATA FRITA|CATCHUP|CHÁ|CAFÉ (forte)|AÇÚCAR|SONHOS|SONHO (de padaria)|SARDINHA|ATUM|O GATO NÃO|SALSICHA|PIPOCA|GUARDANAPO|BOLO|OUTRO BOLO|VELA|FÓSFORO|CORAGEM|NÃO SER VISTO|SAÍDA|ASSINADO: a família'.split('|')
_t = None
def atlas_():
    global _t
    if _t is not None: return _t
    T = Image.new('RGB', (S, S), (200, 190, 160))
    def cel(k, bg): x0, y0, x1, y1 = UV[k]; im = Image.new('RGB', (x1-x0, y1-y0), bg); return im, ImageDraw.Draw(im), im.size
    def cola(k, im, s=1, f=1.): T.paste(gasta(im, s, f).convert('RGB'), UV[k][:2])
    im, d, (w, h) = cel('papel', (150, 132, 92)); [d.rectangle((x, 0, x+20, h), fill=(138, 118, 80)) for x in range(0, w, 64)]
    for i in range(4):
        for j in range(4): x, y = 32+i*128+(64 if j % 2 else 0), 64+j*128; [d.ellipse((x+a-11, y+b-11, x+a+11, y+b+11), fill=(150, 78, 48)) for a, b in ((-13, -6), (13, -6), (0, 12))]; d.ellipse((x-7, y-7, x+7, y+7), fill=(196, 160, 80)); d.line((x, y+16, x+6, y+44), (84, 96, 56), 5)
    a = np.asarray(im).astype(np.float32); n = nuvem(512, 512, 4, 3); n = (n+n[:, ::-1]+n[::-1]+n[::-1, ::-1])/2; T.paste(Image.fromarray(np.uint8(np.clip(a*(1-.10*np.clip(n, -1, 2))[..., None], 0, 255))), (0, 0))
    im, d, (w, h) = cel('plano', (222, 208, 172)); az, vm, pt = (34, 60, 130), (180, 34, 26), (40, 36, 34)                                    # o plano: um guardanapo com fe
    for q in ([(70, 120), (950, 96), (968, 640), (52, 652), (70, 120)], [(70, 480), (260, 470)], [(820, 500), (962, 495)]): d.line(q, az, 9, 'curve')
    mao(d, 500, 52, 'PLANO INFALÍVEL (versão 14)', 58, vm, 860, 2); [d.rectangle((x, y, x+150, y+34), outline=az, width=7) for x, y in ((300, 190), (330, 270), (560, 180), (590, 262))]
    mao(d, 470, 236, 'comida', 40, az, 150, 4); mao(d, 660, 236, 'comida!!', 40, az, 170, -4); d.rectangle((800, 180, 930, 400), outline=az, width=8); mao(d, 866, 290, 'FRIO', 44, az, 120, 6); mao(d, 150, 610, 'porta', 44, az, 150, -3); mao(d, 884, 606, 'sai aqui', 38, vm, 150, 4)
    for x, y, r, t in ((150, 340, 44, 'eu'), (290, 380, 42, 'Sneaky'), (640, 440, 104, 'Chonky'), (440, 380, 40, 'Sparky')): guaxi(d, x, y, r, roupa=dict(eu=vm, Sneaky=(40, 110, 60), Chonky=(220, 150, 30), Sparky=(110, 60, 150))[t] if t != 'Chonky' else None); mao(d, x, y+(126 if r < 90 else 104), t, 46, pt, 190, 3)
    d.line([(190, 360), (260, 300), (420, 316), (560, 316), (770, 400), (800, 540), (860, 545)], vm, 9, 'curve'); d.polygon([(860, 520), (905, 546), (858, 570)], fill=vm); mao(d, 500, 606, 'guarda = dormindo (tomara)', 44, pt, 500, -2); [d.line(q, vm, 10) for q in ([(780, 590), (815, 625)], [(815, 590), (780, 625)])]; cola('plano', im, 5)
    im, d, (w, h) = cel('verso', (222, 208, 172)); mao(d, w/2, h*.48, 'CORRER.', 320, vm, w*.84, 5); d.line([(130, 560), (420, 545), (880, 566)], vm, 16, 'curve'); cola('verso', im, 6)
    im, d, (w, h) = cel('lista', (232, 226, 206)); mao(d, w/2, 46, 'LISTA', 62, vm, 300, 2); [(mao(d, w/2, 104+i*39.6, t, 32, pt if i % 7 else az, 316, (i*37 % 5)-2), 'CHONKY!!' in t and d.line((24, 122+i*39.6, w-24, 120+i*39.6), vm, 4)) for i, t in enumerate(ITENS)]; cola('lista', im, 7, .5)
    im, d, (w, h) = cel('calend', (226, 216, 190)); d.rectangle((0, 0, w, 96), fill=(150, 34, 26)); d.text((w/2, 50), 'DEZEMBRO', (240, 226, 190), fonte(ANT, 66), 'mm')
    for k in range(31): x, y = 34+(k % 7)*52, 140+(k//7)*68; d.text((x, y), str(k+1), pt, fonte(FIR, 26), 'mm'); k < 22 and [d.line(q, vm, 5) for q in ([(x-18, y-18), (x+18, y+18)], [(x+18, y-18), (x-18, y+18)])]
    mao(d, w/2, 478, 'dias sem jantar', 34, vm, 330, 3); cola('calend', im, 8)
    for k, (a, b, c, cor) in enumerate((('LUZ', 'VENCIDA', 'há 3 meses', (196, 40, 30)), ('ÁGUA', 'ÚLTIMO', 'AVISO', (30, 80, 140)), ('ALUGUEL', 'AMANHÃ', 'sem falta', (120, 50, 110)), ('GÁS', 'JÁ CORTADO', '(obrigado)', (60, 60, 60)))):
        im, d, (w, h) = cel('conta%d' % k, (228, 222, 206)); d.rectangle((0, 0, w, 74), fill=cor); d.text((w/2, 38), a, (244, 236, 216), cabe(d, a, ANT, 56, 220), 'mm'); [d.line((22, 104+i*24, 22+(200, 150, 180, 120)[i], 104+i*24), (120, 114, 104), 5) for i in range(4)]; d.text((w/2, 238), b, cor, cabe(d, b, ANT, 60, 220), 'mm'); d.text((w/2, 298), c, cor, cabe(d, c, FIR, 38, 200), 'mm'); d.rectangle((10, 204, w-10, 328), outline=cor, width=7); cola('conta%d' % k, im, 20+k)
    for k, (bg, l) in enumerate((((150, 170, 160), ((120, 110, 46, (150, 40, 36)),)), ((190, 160, 110), ((74, 110, 36, (60, 90, 140)), (166, 106, 38, (170, 90, 50)), (120, 180, 22, (90, 140, 70)))), ((140, 160, 180), ((60, 76, 26, (190, 60, 40)), (118, 84, 22, (60, 120, 80)), (176, 74, 28, (200, 150, 50)))), ((170, 140, 130), ((120, 74, 44, (110, 60, 130)),)), ((110, 130, 110), ((120, 150, 56, (130, 96, 60)),)))):
        im, d, (w, h) = cel('ret%d' % k, bg); [guaxi(d, x, y, r, roupa=c) for x, y, r, c in l]; k == 4 and [d.arc((x-25, 124, x+25, 172), 0, 360, (36, 32, 32), 5) for x in (96, 144)]; k == 3 and d.ellipse((60, 118, 180, 190), outline=(230, 220, 190), width=4); cola('ret%d' % k, im, 40+k, .8)
    for k, t, cor in (('ima', 'NÃO ABRE. DÁ TRISTEZA.', (236, 214, 90)), ('ima2', 'A ERVILHA É DE TODOS', (190, 214, 190))): im, d, (w, h) = cel(k, cor); mao(d, w/2, h/2, t, 64, pt, w*.88, -2); cola(k, im, 50)
    im, d, (w, h) = cel('tela', (22, 60, 74)); d.rectangle((0, 210, w, h), fill=(170, 40, 28)); d.text((w/2, 254), 'HAPPYMART', (246, 226, 150), fonte(ANT, 70), 'mm'); d.text((w/2, 104), 'TUDO CHEIO', (240, 236, 216), cabe(d, 'TUDO CHEIO', ANT, 100, 340), 'mm'); T.paste(im, UV['tela'][:2])
    im, d, (w, h) = cel('bis', (46, 58, 44)); d.text((w-14, h/2), '-0.03', (170, 210, 150), fonte(FIR, 74), 'rm'); T.paste(im, UV['bis'][:2]); _t = np.asarray(T); return _t
def pano(p, k, pts, verso=False):                    # folha: pts [h, w, 3] de cima para baixo, da esquerda para a direita de quem le
    u0, v0, u1, v1 = (c/S for c in UV[k]) if isinstance(k, str) else k; h, w = pts.shape[:2]; a, b = np.meshgrid(np.linspace(0, 1, w), np.linspace(0, 1, h)); i = np.arange(h*w).reshape(h, w); q = np.stack([i[:-1, :-1], i[1:, :-1], i[1:, 1:], i[:-1, 1:]], -1).reshape(-1, 4); F = np.r_[q[:, [0, 1, 2]], q[:, [0, 2, 3]]]; P = pts.reshape(-1, 3).astype(np.float32)
    p.add(P, F, m='placa', uv=np.float32(np.stack([u0+(u1-u0)*a, v0+(v1-v0)*b], -1).reshape(-1, 2)))
    if verso is not False: p.add(P-normals(P, F)*.0012, F[:, ::-1], np.float32(verso))
    return p
def folha(p, k, c, w, h, R, onda=.0, n=6, verso=False):   # deitada ou em pe: R leva o plano xz (frente -Y)
    a, b = np.meshgrid(np.linspace(-.5, .5, n), np.linspace(.5, -.5, n)); q = np.stack([a*w, onda*(np.sin(a*5+b*3)+(2*b)**2), b*h], -1); return pano(p, k, q@R.T+A(*c), verso)
DEITA = lambda g: rot('z', g)@rot('x', -90)
def chao():
    p, g = Peca(), np.random.default_rng(3); p.cx(0, -.4, -.06, 3.44, 3.24, .045, 'preto')
    for i in range(17):
        for j in range(16): x, y = -1.6+i*.2, -1.9+j*.2; c = (C_['azul_c'] if (i+j) % 2 else C_['creme']*.75)*g.uniform(.62, .95)*(1-.35*np.exp(-((x-.45)**2+(y-.1)**2)/.5)); g.random() > .015 and bl(p, (x, y, -.010+g.normal()*.0008), (.195, .195, .02), c, None, .003)
    return p
def parede():
    p, g = Peca(), np.random.default_rng(8); X, Y0, Y1, Z = 1.70, -2.0, 1.20, 2.30; uv = tuple(c/S for c in UV['papel'])
    for o, u, comp in ((A(-X, Y1, 0), A(1, 0, 0), 2*X), (A(-X, Y0, 0), A(0, 1, 0), Y1-Y0), (A(X, Y1, 0), A(0, -1, 0), Y1-Y0), (A(X, Y0, 0), A(-1, 0, 0), 2*X)):
        n = np.cross(u, A(0, 0, 1)); m = round(comp/.6)
        for i in range(m):
            for j in range(3): a, b = i*comp/m, (i+1)*comp/m; z0, z1 = .66+j*.55, .66+(j+1)*.55; pano(p, uv, np.float32([[o+u*a+A(0, 0, z1), o+u*b+A(0, 0, z1)], [o+u*a+A(0, 0, z0), o+u*b+A(0, 0, z0)]]))
        R = np.stack([u, -n, A(0, 0, 1)], 1); q = int(comp/.165)
        for i in range(q):
            for j in range(4): z = .08+.155*j; k = g.random(); k > .02 and bl(p, o+u*((i+.5)*comp/q)+n*.004+A(0, 0, z), (comp/q-.006, .02, .149), (C_['azul_t'] if j == 3 else C_['gelo']*.62)*g.uniform(.75, 1.05), R, .004)
        Q = np.float32([o, o+u*comp, o+u*comp+A(0, 0, .67), o+A(0, 0, .67)])-n*.004; p.add(Q, vira(Q, np.array([(0, 1, 2), (0, 2, 3)]), n), C_['preto']); bl(p, o+u*comp/2+n*.012+A(0, 0, .655), (comp, .03, .025), 'pinho2', R, .005)
    p.add(np.float32([(-X, Y0, Z), (X, Y0, Z), (X, Y1, Z), (-X, Y1, Z)]), [(2, 1, 0), (3, 2, 0)], C_['preto']*2)
    # janela com a noite la fora, cano que pinga, fio da lampada, calendario
    p.cx(-.16, Y1-.012, 1.16, .44, .01, .46, np.float32([.10, .20, .42])*.13, 'luz'); [bl(p, (-.16+x, Y1-.03, 1.39), (w, .05, h), 'pinho2', None, .006) for x, w, h in ((-.235, .04, .54), (.235, .04, .54), (0, .022, .48))]; [bl(p, (-.16, Y1-.03, z), (.50, .05, .04), 'pinho2', None, .006) for z in (1.14, 1.40, 1.64)]; bl(p, (-.16, Y1-.06, 1.115), (.56, .12, .03), 'pinho', None, .006)
    fio(p, [(-.42, Y1-.05, 1.70), (-.16, Y1-.06, 1.69), (.12, Y1-.05, 1.70)], .008, 'latao', 6)                                             # cortina que ja foi um pano de prato
    for s in (-1, 1): a, b = np.meshgrid(np.linspace(0, 1, 13), np.linspace(0, 1, 6)); q = np.stack([-.16+s*(.25-a*.15*(1-.35*np.sin(b*3))), Y1-.055+.016*np.sin(a*22), 1.695-b*(.42+.03*np.sin(a*9))], -1); V = q.reshape(-1, 3).astype(np.float32); i = np.arange(78).reshape(6, 13); k = np.stack([i[:-1, :-1], i[1:, :-1], i[1:, 1:], i[:-1, 1:]], -1).reshape(-1, 4); F = np.r_[k[:, [0, 1, 2]], k[:, [0, 2, 3]]]; c = np.where((b.reshape(-1, 1)*6 % 2) < 1, C_['verm']*.6, C_['creme']*.7); p.add(V, F, c); p.add(V, F[:, ::-1], c)
    fio(p, [(-1.62, Y1-.05, 2.3), (-1.62, Y1-.05, 1.72), (-1.55, Y1-.05, 1.66), (-1.25, Y1-.05, 1.65)], .022, 'ferrug', 9); fio(p, [(.45, .15, 2.30), (.46, .15, 2.02), (.45, .15, 1.80)], .005, 'preto', 5); tr_(p, [(0, 0), (.020, 0), (.022, -.045), (.012, -.05)][::-1], (.45, .15, 1.80), 'latao', 12); tr_(p, [(0, -.075), (.022, -.065), (.032, -.040), (.024, -.012), (.013, 0)], (.45, .15, 1.752), np.float32([1, .74, .36]), 16, 'luz')
    folha(p, 'calend', (1.25, Y1-.006, 1.36), .25, .33, rot('y', 2), .004); return p
def rr(w, h, r, n=7):                                # retangulo arredondado (x, z), base reta quase toda
    q = []; [q.extend([(cx+k*np.cos(a), cz+k*np.sin(a)) for a in np.linspace(a0, a0+np.pi/2, n)]) for cx, cz, k, a0 in ((w/2-r, h-r, r, 0), (-w/2+r, h-r, r, np.pi/2), (-w/2+.02, .02, .02, np.pi), (w/2-.02, .02, .02, 1.5*np.pi))]; return np.float32(q)
def aneis(p, l, cor, fecha=True, o=(0, 0, 0), ref=None):   # liga contornos (x, z) em y diferentes; fecha no centro do ultimo
    n = len(l[0][0]); V = np.concatenate([np.c_[q[:, 0], 0*q[:, 0]+y, q[:, 1]] for q, y in l]); i = np.arange(n); j = (i+1) % n; F = np.concatenate([np.r_[np.stack([k*n+i, k*n+j, k*n+n+j], 1), np.stack([k*n+i, k*n+n+j, k*n+n+i], 1)] for k in range(len(l)-1)])
    if fecha: V = np.r_[V, V[-n:].mean(0)[None]]; m = len(V)-1; F = np.r_[F, np.stack([m-n+i, m-n+j, 0*i+m], 1)]
    V = V.astype(np.float32); r = ref(V) if ref else V-V.mean(0); nn = normals(V, F)
    if (nn*r).sum() < 0: F = F[:, ::-1]
    c = cor(V) if callable(cor) else cor; return p.add(V-A(*o), F, c)
GX, GP, GH, GDOB = .62, .54, 1.50, (-.31, -.20, 0.)  # geladeira: largura, fundo, altura, dobradica no espaco dela
def velha(c): return lambda V: mix(C_[c]*(1+.05*noise(V, 6)[:, None]), C_['ferrug'], np.clip(sm(.22, .02, V[:, 2]+.05*noise(V, 12))*.8+sm(1.5, 1.9, noise(V+3, 9))*.8, 0, 1))
def geladeira():
    p = Peca(); e = rr(GX, GH-.05, .13)+[0, .05]; d = rr(GX-.10, GH-.19, .09)+[0, .13]; aneis(p, [(e, -.20), (e, .24), (e*[.96, .99]+[0, .01], .27)], velha('menta')); aneis(p, [(e, -.20), (d, -.20)], C_['gelo']*.8, False, ref=lambda V: np.tile(A(0, -1, 0), (len(V), 1))); aneis(p, [(d, -.20), (d, .22)], lambda V: C_['gelo']*(.55+.35*sm(.2, -.2, V[:, 1:2]))*(1-.25*sm(.35, .1, V[:, 2:])), True, ref=lambda V: -(V-A(0, 0, .75))*[1, 1, 1])
    [bl(p, (s*.24, y, .026), (.05, .05, .055), 'preto', None, .008) for s in (-1, 1) for y in (-.14, .20)]; fio(p, [(k, -.202, z) for k, z in np.r_[d, d[:1]]*[1.03, 1]+[0, 0]], .007, 'cromo', 5)
    for z in (.50, .88, 1.18): bl(p, (0, .01, z-.005), (GX-.105, .42, .010), srgb('9fb4b0')*.75, None, .003); fio(p, [(-GX/2+.055, -.195, z-.004), (GX/2-.055, -.195, z-.004)], .007, 'cromo', 6)
    p.cx(0, .12, 1.335, .20, .10, .018, np.float32([1, .93, .74])*.30, 'luz'); bl(p, (0, .02, .20), (GX-.13, .36, .13), srgb('a8bab4')*.5, None, .012); bl(p, (0, -.165, .235), (.12, .012, .014), 'cromo', None, .004)                           # gaveta vazia
    fio(p, [(.02, .20, 1.34), (.06, .17, 1.28), (.05, .16, 1.24)], [.012, .006, .001], 'gelo', 6); return p
def geladeira_porta():
    p = Peca(); e = rr(GX, GH-.05, .13)+[0, .05]; c = e.mean(0); f = lambda k: (e-[0, .76])*k+[0, .76]; aneis(p, [(e, -.205), (e, -.245), (f(.985), -.262), (f(.93), -.275), (f(.6), -.287), (f(.2), -.291)], velha('menta'), o=GDOB, ref=lambda V: np.tile(A(0, -1, 0), (len(V), 1)))
    aneis(p, [(e, -.205), (f(.90), -.200), (f(.86), -.190), (f(.5), -.190)], C_['gelo']*.8, o=GDOB, ref=lambda V: np.tile(A(0, 1, 0), (len(V), 1))); L_ = lambda x, y, z: A(x, y, z)-A(*GDOB)
    fio(p, [L_(.235, -.27, .70), L_(.24, -.325, .74), L_(.24, -.33, .84), L_(.24, -.325, .94), L_(.235, -.27, .98)], [.010, .013, .015, .013, .010], 'cromo', 9); bl(p, L_(0, -.288, 1.30), (.20, .010, .05), 'cromo', None, .004)
    folha(p, 'ima', L_(-.04, -.300, 1.08), .28, .084, rot('y', 4), .002); folha(p, 'ima2', L_(.02, -.300, .56), .25, .075, rot('y', -6), .002); [tr_(p, [(.016, 0), (.014, .010), (0, .013)], L_(x, -.302, z), c, 12, R=rot('x', 90)) for x, z, c in ((-.13, 1.11, 'verm'), (.10, .585, 'azul_t'))]
    for z in (.40, .80, 1.12): bl(p, L_(0, -.160, z), (.40, .07, .010), C_['gelo']*.8, None, .003); bl(p, L_(0, -.128, z+.03), (.40, .008, .05), C_['gelo']*.75, None, .003)
    [tr_(p, [(.024, 0), (.024, .010), (.017, .008), (.012, 0)], L_(x, -.16, 1.126), C_['gelo'], 12) for x in (-.13, -.065, 0, .065, .13)]; return p            # porta-ovos sem ovo
def bola(r, cor, k=0): p = Peca(); f = lambda q: ell(q, (0, 0, 0), (r, r*.97, r*.98))-r*.03*noise(q/r, 1.6); V, F = sculpt(f, (-r*1.3,)*3, (r*1.3,)*3, r*.16); return p.add(V, F, C_[cor]*(1+.12*noise(V/r, 2)[:, None]), N=grad(f, V, r*.02))
def mesa():
    p, g = Peca(), np.random.default_rng(4)
    for i in range(5): bl(p, (0, -.28+i*.14, .445), (1.10+g.uniform(-.02, .01), .134, .030), C_['pinho']*g.uniform(.75, 1.05), None, .005)
    [bl(p, (0, y, .405), (1.0, .03, .05), 'pinho2', None, .004) for y in (-.27, .27)]; [bl(p, (x, y, .20), (.055, .055, .40), 'pinho2', rot('y', 3*np.sign(x)), .006) for x in (-.47, .47) for y in (-.27, .27)]; bl(p, (.47, -.27, .008), (.11, .09, .016), 'papelao', rot('z', 14), .003)          # calco de papelao
    for k, x, y, r in ((0, -.30, -.12, 12), (1, -.12, .10, -24), (2, .14, -.06, 7), (3, .32, .12, -13), (1, .40, -.16, 38), (0, .02, .22, 80)): folha(p, 'conta%d' % k, (x, y, .4635+.001*(k+x)), .135, .19, DEITA(r), .0016)
    tr_(p, [(0, 0), (.030, 0), (.034, .004), (.034, .070), (.031, .070), (.030, .008), (0, .008)], (.46, .20, .460), srgb('b04a22'), 20); fio(p, [(.494, .20, .515), (.512, .20, .505), (.510, .20, .482), (.494, .20, .475)], .005, srgb('b04a22'), 6); return p
def moeda(): p = Peca(); tr_(p, [(0, 0), (.0135, 0), (.0142, .0008), (.0142, .0022), (.0135, .003), (.0118, .0024), (0, .0026)], (0, 0, 0), 'latao', 28); bl(p, (0, 0, .0028), (.004, .012, .0010), C_['latao']*1.4, None, .0004); return p
def calculadora():
    p = Peca(); bl(p, (0, 0, .009), (.078, .120, .018), srgb('4a4640'), None, .005); folha(p, 'bis', (0, .038, .0186), .062, .026, DEITA(0)); [bl(p, (-.0255+i*.017, .010-j*.016, .0195), (.013, .011, .006), 'verm' if (i, j) == (3, 3) else 'creme', None, .002) for i in range(4) for j in range(4) if (i, j) != (1, 2)]; bl(p, (.02, -.058, .013), (.03, .012, .012), srgb('b0b0a8'), rot('z', 9), .002); return p
TELA_O = (0., -.214, .62)                            # centro do vidro no espaco da TV
def tv():
    p = Peca(); [bl(p, (0, y, z), (.50, .016, .085), C_['pinho']*k, None, .003) for y in (-.19, .19) for z, k in ((.05, .8), (.16, .95), (.29, .85))]; [bl(p, (x, 0, z), (.016, .38, .085), C_['pinho']*.85, None, .003) for x in (-.245, .245) for z in (.05, .16, .29)]; bl(p, (0, 0, .345), (.50, .40, .016), 'pinho2', None, .003); [bl(p, (x, y, .17), (.03, .03, .33), 'pinho2', None, .003) for x in (-.23, .23) for y in (-.175, .175)]
    f = lambda q: smax(smin(box(q, (0, -.02, .62), (.255, .165, .215), .035), box(q, (0, .17, .62), (.16, .07, .14), .04), .05), -box(q, (-.0, -.22, .62), (.212, .045, .162), .03), .012); V, F = sculpt(f, (-.28, -.24, .38), (.28, .27, .86), .016); p.add(V, F, C_['tv']*(1+.25*np.sin(V[:, 2:]*160+4*noise(V, 4)[:, None])*.5), N=grad(f, V, 2e-3))
    bl(p, (0, -.178, .62), (.42, .012, .32), 'preto', None, .004); [tr_(p, [(.015, 0), (.013, .014), (0, .016)], (.232, -.184, z), 'latao', 12, R=rot('x', 90)) for z in (.70, .64)]; [bl(p, (.232, -.187, .50+i*.014), (.026, .004, .006), 'preto', None, .001) for i in range(5)]
    [fio(p, [(s*.02, .02, .835), (s*.13, .04, 1.03+.03*s), (s*.19, .05, 1.13+.05*s)], .004, 'cromo', 5) for s in (-1, 1)]; bl(p, (.19, .05, 1.185), (.05, .006, .06), 'cromo', rot('y', 20), .002); tr_(p, [(.035, 0), (.03, .02), (0, .025)], (0, .02, .832), 'preto', 16); return p      # bombril virou papel aluminio na antena
def tela(): p = Peca(); a, b = np.meshgrid(np.linspace(-.5, .5, 2), np.linspace(.5, -.5, 2)); return pano(p, 'tela', np.stack([a*.40, 0*a, b*.30], -1))
def despensa():
    p = Peca(); w, h, e = .40, .50, .16; M = C_['pinho']*.8; bl(p, (0, .075, .25), (w, .012, h), M*.55, None, .002); [bl(p, (s*w/2, 0, .25), (.018, e, h), M, None, .004) for s in (-1, 1)]; [bl(p, (0, 0, z), (w+.02 if z in (.0, .5) else w-.02, e, .016), M, None, .004) for z in (.0, .25, .5)]
    [leva_(p, (s*w/2, -e/2, .25), s) for s in (-1, 1)]
    c = A(.075, -.065, .385)                         # a unica moradora
    for k in range(9): a = 2*np.pi*k/9+.2; r = .115 if k % 2 else .105; fio(p, [c, (np.clip(c[0]+r*1.5*np.cos(a), -.185, .185), c[1]+.01, np.clip(c[2]+r*np.sin(a), .262, .488))], .0008, 'teia', 3)
    for r in (.025, .045, .068, .09): fio(p, [(np.clip(c[0]+r*1.25*np.cos(a), -.185, .185), c[1]+.004+.004*abs(np.sin(4.5*a)), np.clip(c[2]+r*np.sin(a)*(1-.06*np.cos(9*a)), .262, .488)) for a in np.linspace(0, 2*np.pi, 28)], .0007, 'teia', 3)
    q = c+A(-.04, -.006, -.03); tr_(p, [(0, -.010), (.007, -.007), (.010, 0), (.007, .008), (0, .010)], q, 'preto', 10); tr_(p, [(0, -.005), (.005, 0), (0, .006)], q+A(0, -.002, .013), 'preto', 8); [fio(p, [q+A(0, 0, .008), q+A(s*.016, -.010, .012+.006*k), q+A(s*.026, -.002, -.006+.011*k)], .0011, 'preto', 4) for s in (-1, 1) for k in range(4)]; [bl(p, q+A(s*.003, -.007, .015), (.003, .002, .003), 'branco', None, .001) for s in (-1, 1)]; bl(p, (-.08, -.02, .013), (.05, .035, .004), 'papelao', rot('z', 24), .001); return p
def leva_(p, c, s):                               # portinha aberta do armario
    R = rot('z', s*66); m = lambda x, y, z: R@A(-s*x, y, z)+A(*c); bl(p, m(.095, -.004, 0), (.19, .014, .48), C_['pinho']*.95, R, .004); bl(p, m(.095, -.013, 0), (.12, .006, .38), C_['pinho']*.7, R, .003); tr_(p, [(.012, 0), (.012, .012), (0, .016)], m(.165, -.014, 0), 'latao', 10, R=R@rot('x', 90))
def retratos():                                      # origem no meio do grupo, colado na parede (y = 0)
    p = Peca()
    for k, x, z, w, h, g in ((1, -.20, .08, .17, .185, -3), (0, .02, .14, .14, .152, 5), (2, .21, .12, .18, .124, -2), (3, -.02, -.07, .17, .117, 2), (4, .20, -.08, .13, .19, 6)):
        R = rot('y', g); M = C_[('pinho', 'latao', 'pinho2', 'latao', 'pinho')[k]]*.9; folha(p, 'ret%d' % k, (x, -.012, z), w, h, R, 0, 2); [bl(p, A(x, -.012, z)+R@A(a, 0, b), d, M, R, .004) for a, b, d in ((0, h/2, (w+.03, .024, .018)), (0, -h/2, (w+.03, .024, .018)), (w/2, 0, (.018, .024, h)), (-w/2, 0, (.018, .024, h)))]
    return p
def papel(k): 
    p = Peca(); a, b = np.meshgrid(np.linspace(-.5, .5, 13), np.linspace(.5, -.5, 9)); y = .010*np.sin(a*4+1)+.012*(2*b)**2*np.sign(b)*.6+.004*np.abs(a); q = np.stack([a*.42, y, b*.30], -1); q = q if k == 'plano' else q[:, ::-1]+[0, .0008, 0]; return pano(p, k, q)
def lista():                                         # origem na mao: 48 cm de queda e 1,5 m pelo chao, na direcao da camera
    p = Peca(); t = np.linspace(0, 2.02, 80); y = np.where(t < .44, .01*np.sin(t*9), -(t-.44)*.93); z = np.where(t < .44, -t, -.48+.012+.020*np.abs(np.sin((t-.44)*7.5))*np.exp(-(t-.44)*.4)); k = sm(.40, .52, t); y = -np.maximum(0, t-.46)*.93+(1-k)*.012*np.sin(t*9); z = (1-k)*-t+k*z; f = t > 1.85; a = (t-1.85)/.03; y = np.where(f, y[~f][-1]-.030*np.sin(a), y); z = np.where(f, z[~f][-1]+.030*(1-np.cos(a)), z)
    x = np.linspace(-.085, .085, 5); s = .05*np.sin(np.maximum(0, t-.5)*2.4); q = np.stack([x[None]+s[:, None], y[:, None]+0*x[None]-.012*(x[None]/.085)**2*(1-k[:, None]), z[:, None]+0*x[None]], -1); return pano(p, 'lista', q, C_['creme']*.75)
def frigideira():                                    # deitada, origem embaixo do fundo; cabo para +Y
    p = Peca(); fe = C_['preto']*2.2; tr_(p, [(0, 0), (.095, 0), (.125, .032), (.130, .034), (.128, .037), (.098, .008), (0, .006)], (0, 0, 0), [fe, fe, fe*1.4, fe*1.8, fe*1.5, fe*.9, fe*.8], 36); fio(p, [(0, .122, .030), (0, .17, .040), (0, .29, .052)], [.009, .010, .013], 'pinho2', 9); fio(p, [(0, .116, .028), (0, .175, .041)], .011, 'cromo', 8); return p
def mochila():
    p = Peca(); f = lambda q: smin(smin(box(q, (0, 0, .15), (.115, .065, .145), .045), box(q, (0, -.075, .09), (.080, .030, .065), .025), .015), path(q, [A(-.02, .03, .29), A(0, .035, .325), A(.02, .03, .29)], [.008]*3, .004), .01)-.004*noise(q, 14); esc_(p, f, (-.16, -.13, -.02), (.16, .11, .36), .010, lambda V: C_['lona']*(1+.12*noise(V, 30)[:, None]))
    [fio(p, [(s*.07, .06, .27), (s*.085, .115, .20), (s*.085, .115, .10), (s*.07, .06, .03)], .013, 'pinho2', 7) for s in (-1, 1)]; bl(p, (0, -.078, .215), (.20, .014, .11), C_['lona']*.75, rot('x', -14), .006); bl(p, (.0, -.100, .172), (.026, .012, .030), 'latao', None, .003); bl(p, (.065, -.108, .085), (.05, .006, .045), srgb('8a3a2a'), rot('y', 14), .002); folha(p, 'ima', (-.03, -.1085, .095), .085, .026, rot('y', -5)); return p
def biscoito():
    p = Peca(); f = lambda q: smax(smax(ell(q, (0, 0, .006), (.036, .036, .0085)), .0-q[..., 2], .002), -(ln(q-A(.034, -.016, .006))-.016), .002)-.0012*noise(q, 90); V, F = sculpt(f, (-.042, -.042, -.004), (.042, .042, .020), .0022); N = grad(f, V, 4e-4); p.add(V, F, srgb('a8743a')*(1+.15*noise(V, 60)[:, None]), N=N); [bl(p, (x, y, .0135), (.007, .006, .004), srgb('2a160c'), rot('z', 40*k), .001) for k, (x, y) in enumerate(((-.016, .010), (.006, .020), (-.004, -.012), (.012, .000), (-.022, -.010)))]; return p
def banquinho(): p = Peca(); tr_(p, [(0, .250), (.125, .250), (.138, .258), (.138, .272), (.128, .280), (0, .278)], (0, 0, 0), ['pinho2', 'pinho2', 'pinho', 'pinho', 'pinho', 'pinho'], 28); [p.rolo((.085*np.cos(a), .085*np.sin(a), .255), (.125*np.cos(a), .125*np.sin(a), 0), .015, 'pinho2', n=8) for a in (.6, 2.7, 4.8)]; fio(p, [(.108*np.cos(a), .108*np.sin(a), .10) for a in (.6, 2.7, 4.8, .6)], .008, 'pinho', 6); return p
def pecas(): L.placas = atlas_; return dict(CozChao=chao(), CozParede=parede(), Geladeira=geladeira(), GeladeiraPorta=geladeira_porta(), Ervilha=bola(.019, 'casca'), CozMesa=mesa(), Moeda=moeda(), Calculadora=calculadora(), TvVelha=tv(), TvTela=tela(), CozDespensa=despensa(), Retratos=retratos(), Plano=papel('plano'), PlanoVerso=papel('verso'), Lista=lista(), Frigideira=frigideira(), Mochila=mochila(), Biscoito=biscoito(), Banquinho=banquinho())
_g = lambda o, c, yaw: tuple(float(v) for v in rot('z', yaw)@A(*o)+A(*c))
COZ = dict(pecas=[('CozChao', 0, 0, 0, 0), ('CozParede', 0, 0, 0, 0), ('Geladeira', -.80, .92, 0, 0), ('GeladeiraPorta', *_g(GDOB, (-.80, .92, 0), 0), 0), ('Ervilha', -.80, .86, .90, 0), ('CozMesa', .45, .15, 0, 0), ('Moeda', .36, .02, .465, 0), ('Calculadora', .56, .04, .463, -12), ('TvVelha', 1.28, .70, 0, -40), ('TvTela', *_g(TELA_O, (1.28, .70, 0), -40), -40), ('CozDespensa', .25, 1.12, .70, 0), ('Retratos', .80, 1.195, .95, 0), *[('Banquinho', x, y, 0, g) for x, y, g in ((.45, .68, 0), (.45, -.40, 30), (-.25, .15, 60), (1.15, .15, 10))]],
    camera=((.12, -1.92, 1.12), (.08, .55, .60), 47), luzes=[('Lampada', (.45, .15, 1.66), .03, (1, .72, .38), 2.4), ('Geladeira', (-.80, .72, 1.30), .06, (1, .93, .76), .5), ('Tv', (.92, .28, .80), .10, (.45, .75, 1), .16), ('Janela', (-.16, 1.05, 1.40), .15, (.3, .46, 1), .6), ('PreenchimentoCamera', (-.8, -1.7, 1.8), .30, (1, .74, .5), 1.6)])
def montagem():
    cm = lambda v: [round(float(a), 1)+0. for a in (v[0]*100, -v[1]*100, v[2]*100)]; e, a, f = COZ['camera']; d = np.array(cm(a))-np.array(cm(e))
    return dict(pecas=[dict(peca='SM_'+n, pos=cm((x, y, z)), yaw=round(-g, 1)+0) for n, x, y, z, g in COZ['pecas']], personagens=[], camera=dict(pos=cm(e), alvo=cm(a), pitch=round(math.degrees(math.atan2(d[2], math.hypot(d[0], d[1]))), 1), yaw=round(math.degrees(math.atan2(d[1], d[0])), 1), fov_horizontal_16x9=round(2*math.degrees(math.atan(math.tan(math.radians(f)/2)*16/9)), 1)), luzes=[dict(nome=n, pos=cm(p), raio=round(r*100, 1), cor=list(k), forca_relativa=i) for n, p, r, k, i in COZ['luzes']])
def cena(d): c = Cena(); T = atlas_().copy(); Cena.tex = np.ascontiguousarray(np.concatenate([cv2.resize(atlas(), (2048, 2048), interpolation=cv2.INTER_AREA), T], 1)); return c
if __name__ == '__main__':
    if sys.argv[1] == 'montagem':
        arq = Path(__file__).parents[2]/'Content/Python/cenarios.json'; t = arq.read_text(encoding='utf-8'); m = json.loads(t); velho = {k: v for k, v in m.items() if k != 'Cozinha'}; assert t.strip() == json.dumps(m, ensure_ascii=False, separators=(',', ':')), 'formato mudou'; m['Cozinha'] = montagem(); arq.write_text(json.dumps(m, ensure_ascii=False, separators=(',', ':'))+t[len(t.rstrip()):], encoding='utf-8'); n = json.loads(arq.read_text(encoding='utf-8')); assert {k: v for k, v in n.items() if k != 'Cozinha'} == velho; print(list(n)); sys.exit()
    d = pecas(); [print('SM_%-15s %6d tris  %s m' % (n, sum(len(x[1]) for l in p.b.values() for x in l), np.ptp(np.concatenate([x[0] for l in p.b.values() for x in l]), 0).round(3))) for n, p in d.items()]
    if sys.argv[1] == 'previa':
        me = lambda p: (p[0]/100, -p[1]/100, p[2]/100); q = montagem(); c = cena(d); porta = float(sys.argv[3]) if len(sys.argv) > 3 else 0
        for x in q['pecas']: x['peca'] != 'SM_TvTela' and em_cena(c, d[x['peca'][3:]], me(x['pos']), -x['yaw']-(porta if 'Porta' in x['peca'] else 0))
        t = Peca(); folha(t, 'tela', _g(TELA_O, (1.28, .70, 0), -40), .40, .30, rot('z', -40)); em_cena(c, t); f = COZ['camera'][2]; c.h = []; lz = [(*me(l['pos']), l['raio']/100, *(np.float32(l['cor'])*l['forca_relativa'])) for l in q['luzes']]
        im = render(c, 960, 540, 20, me(q['camera']['pos']), me(q['camera']['alvo']), f, lz, sky=(.004,)*6, depth=4)
        c2 = cena(d); em_cena(c2, Peca().cx(0, 0, -.05, 8, 8, .05, C_['concreto']*.6)); [em_cena(c2, d[n], o, g) for n, o, g in (('Plano', (-.62, 0, .55), 0), ('PlanoVerso', (-.13, 0, .55), 180), ('Lista', (.30, .1, .52), 0), ('Frigideira', (.62, -.1, 0), 40), ('Mochila', (.62, .30, 0), -20), ('Banquinho', (-.5, .4, 0), 0), ('Biscoito', (-.45, -.55, .001), 0), ('Moeda', (-.36, -.55, .001), 0), ('Ervilha', (-.30, -.55, .02), 0), ('Calculadora', (-.18, -.55, .001), 0), ('CozDespensa', (1.05, .3, .3), 0), ('Retratos', (1.05, .3, 1.02), 0))]; c2.h = []
        im2 = render(c2, 960, 540, 12, (.1, -1.75, .95), (.18, .1, .48), 40, [(1.5, -2, 2.5, .3, 14, 13, 11), (-2, -1, 2, .3, 7, 7, 8)], sky=(.10, .11, .13, .16, .16, .17), depth=3); cv2.imwrite(sys.argv[2], np.vstack([np.ascontiguousarray(tone(im, 1.5)), np.ascontiguousarray(tone(im2, 1.2))])[..., ::-1])
    else: glb(d, sys.argv[1])
