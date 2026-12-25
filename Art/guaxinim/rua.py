"""A rua molhada por onde a van passa, e as pecas de cidade que o patio tambem usa.
python3 rua.py Rua.glb | previa saida.png | montagem (grava a chave Rua em cenarios.json)
Metros, frente em -Y. O modulo tem 48 m em Y e esta centrado em 0; a van fica parada em (0, 0) e as pecas com etiqueta RuaAnda correm."""
import json, sys
from pathlib import Path
import loja as L
from loja import *
from escultura import *
from toca import tr_, bl, fio, esc_, em_cena
import modos as MO
from modos import gasta, pata, cabe, ANT, COM, FIR, AM, PT, VM, PP
import titulo as TI
from van import roda as roda_van
C_.update(calc=srgb('4d4a46'), meio=srgb('6b6862'), asf=np.float32([.013, .014, .017]), tinta_b=srgb('a9a48f')*.45, tinta_a=srgb('b08a2a')*.45, mata=srgb('16241a'), mata2=srgb('22331f'), tronco=srgb('2a2018'), porta_r=srgb('5a6268'))
morno, frio = np.float32([1, .62, .26]), np.float32([.55, .75, 1])
mao = lambda d, x, y, t, tam, c, larg, s: MO.mao(d, x, y, t, tam, c, larg, abs(int(s)))
LOJAS = [('PADARIA', 'SONHO DORMIDO', (150, 60, 30), (246, 226, 170)), ('SAPATARIA', 'PÉ QUENTE', (40, 70, 60), (236, 214, 150)), ('BARBEARIA', 'DO TUTA', (60, 40, 70), (240, 230, 210)), ('FARMÁCIA', 'ALÍVIO', (220, 214, 196), (30, 110, 70)), ('LAVANDERIA', 'BOLHA', (50, 96, 130), (240, 240, 230)), ('CHAVEIRO 24H', '(fechado)', (214, 170, 40), (40, 30, 24)), ('ARMARINHO', 'DA LINDA', (170, 90, 100), (250, 236, 214)), ('DOCERIA', 'ÚLTIMA MORDIDA', (120, 60, 40), (250, 214, 160))]
UV = {**{'loja%d' % k: ((k % 2)*900, k//2*150, (k % 2)*900+890, k//2*150+145) for k in range(8)}, 'frango': (0, 610, 1100, 1180), 'vaga': (1110, 610, 1500, 1000), 'entrada': (1510, 610, 1900, 1180), 'lixo': (1110, 1010, 1500, 1180), 'fundo': (1800, 0, 2048, 600), 'ceu': (0, 1200, 2048, 2048)}
def ceu_volta(w=2048, h=848):                        # ceu dos 360 graus: emenda com o TiCeu na borda, o resto e nuvem propria. u = azimute a partir de +Y, v = elevacao de 90 a -3
    lua = TI.CENA['lua']; TI.CENA['lua'] = (900., 900.); A0 = TI.ceu(); TI.CENA['lua'] = lua; H, W = A0.shape[:2]
    az = np.radians((np.arange(w)+.5)/w*360-180)[None]; el = np.radians(90-(np.arange(h)+.5)/h*93)[:, None]; d = np.stack([np.sin(az)*np.cos(el), np.cos(az)*np.cos(el), np.sin(el)+0*az], -1).astype(np.float32)
    q = d.reshape(-1, 3)*np.float32([1, 1, 1.8]); n = (noise(q, 3.2)+.6*noise(q+5, 7)+.36*noise(q+9, 15)+.22*noise(q+2, 32)).reshape(h, w); n = n/n.std(); c = sm(-.35, 1.5, n); borda = np.exp(-((n+.1)/.42)**2)
    dy = np.maximum(d[..., 1], .02); X = 3+54*d[..., 0]/dy; Z = 1.2+54*d[..., 2]/dy; dl = np.hypot(X-lua[0], Z-lua[1]); halo = np.where(d[..., 1] > .02, np.exp(-dl/9)+.35*np.exp(-dl/24), 0)
    I = np.float32([.010, .017, .034])*(1.2-.5*np.clip(d[..., 2], 0, 1))[..., None]*(1-.55*c)[..., None]+np.float32([.055, .082, .125])*((.10+1.7*halo)*(.16+.55*c+.55*borda)*np.clip(1.15-c*.75, .2, 1))[..., None]*.62
    R = cv2.remap(A0, (((X/TI.CEU[0])+.5)*W).clip(-W*.9, W*1.9).astype(np.float32), ((1-(Z-TI.CEU[2])/TI.CEU[1])*H).clip(-H*.9, H*1.5).astype(np.float32), cv2.INTER_LINEAR, borderMode=cv2.BORDER_REFLECT); R = R+np.float32([.055, .082, .125])*(1.7*halo*.45*.62)[..., None]
    fora = np.maximum(np.maximum(np.abs(X)-42, 0), np.maximum(Z-34, 0)); k = (np.exp(-(fora/9)**2)*(d[..., 1] > .1))[..., None]; I = I*(1-k)+R*k
    g = np.random.default_rng(6); a = np.arange(w); f = lambda m, s: np.interp(a, np.linspace(0, w, m+1), np.r_[v := g.random(m), v[:1]])*s; copa = np.radians(1.2+f(90, 1.6)+f(340, .9)+f(1100, .5)+2.2*np.maximum(0, f(14, 1)-.5)); t = np.broadcast_to(sm(copa+.004, copa-.004, el), I.shape[:2]); I = I*(1-t[..., None])+np.float32([.0035, .0050, .0075])*t[..., None]
    for _ in range(70): u, v = g.uniform(0, w), g.uniform(.2, 1.7); y = (90-v)/93*h; I[int(y), int(u) % w] += np.float32([1, .62, .28])*g.uniform(.05, .35)
    return I
_t = None
def atlas_():
    global _t
    if _t is not None: return _t
    T = Image.new('RGB', (2048, 2048), (24, 24, 26))
    def cel(k, bg): x0, y0, x1, y1 = UV[k]; im = Image.new('RGB', (x1-x0, y1-y0), bg); return im, ImageDraw.Draw(im), im.size
    def cola(k, im, s=1, f=1.): T.paste(gasta(im, s, f).convert('RGB'), UV[k][:2])
    for k, (a, b, bg, c) in enumerate(LOJAS):
        im, d, (w, h) = cel('loja%d' % k, bg); d.rectangle((7, 7, w-7, h-7), outline=c, width=5)
        if k in (1, 6): mao(d, w/2, h/2, a+' '+b, 84, c, w*.9, k)
        else: d.text((w*.30, h/2), a, c, cabe(d, a, ANT, 92, w*.46), 'mm'); d.text((w*.76, h/2), b, c, cabe(d, b, COM if k % 3 else FIR, 74, w*.40), 'mm')
        cola('loja%d' % k, im, 60+k)
    im, d, (w, h) = cel('frango', (206, 60, 28)); [d.polygon([(w*.32, h*.52), (w*.32+1500*np.cos(a), h*.52+1500*np.sin(a)), (w*.32+1500*np.cos(a+.13), h*.52+1500*np.sin(a+.13))], fill=(226, 120, 34)) for a in np.arange(0, 6.28, .2618)]     # o frango assado do Chonky
    d.ellipse((60, h*.74, 640, h*.93), fill=(236, 232, 220)); d.ellipse((90, h*.76, 610, h*.90), fill=(206, 202, 190)); d.ellipse((130, 170, 570, 470), fill=(176, 92, 30)); d.ellipse((160, 180, 520, 400), fill=(206, 122, 44)); d.ellipse((230, 200, 420, 290), fill=(236, 170, 84))
    for x, s in ((520, 1), (150, -1)): d.ellipse((x-80, 300, x+80, 450), fill=(186, 100, 34)); d.line([(x+s*40, 330), (x+s*105, 220)], (240, 230, 206), 26); [d.ellipse((x+s*105+a-18, 190+b, x+s*105+a+18, 226+b), fill=(240, 230, 206)) for a, b in ((-14, 0), (14, 6))]
    [d.arc((x, 60, x+44, 150), 90, 270, (246, 232, 206), 8) for x in (230, 320, 410)]; [d.ellipse((x, y, x+34, y+18), fill=(70, 120, 50)) for x, y in ((150, 440), (520, 446), (330, 462), (420, 456))]
    for i, (t, s, c) in enumerate((('FRANGO', 150, (250, 232, 170)), ('ASSADO', 150, (250, 232, 170)), ('do Seu Nico', 80, (255, 250, 236)))): d.text((w*.81, (110, 250, 372)[i]), t, c, cabe(d, t, ANT if i < 2 else COM, s, 390), 'mm')
    d.rounded_rectangle((720, 440, 1070, 530), 20, fill=(40, 26, 20)); d.text((895, 486), 'GIRANDO DESDE 1987', (246, 200, 80), cabe(d, 'GIRANDO DESDE 1987', FIR, 46, 320), 'mm'); cola('frango', im, 70, .8)
    im, d, (w, h) = cel('vaga', (28, 70, 130)); d.rounded_rectangle((12, 12, w-12, h-12), 26, outline=(236, 232, 220), width=9); [d.text((w/2, y), t, (240, 236, 224), cabe(d, t, ANT, s, 320), 'mm') for t, y, s in (('VAGA PARA', 82, 90), ('CLIENTES', 180, 110))]; d.line((40, 246, w-40, 246), (236, 232, 220), 6); mao(d, w/2, 298, 'guaxinim não é cliente', 40, (246, 206, 90), 330, 4); d.text((w/2, 350), 'sujeito a guincho', (236, 232, 220), cabe(d, 'sujeito a guincho', FIR, 34, 300), 'mm'); cola('vaga', im, 71)
    im, d, (w, h) = cel('entrada', (150, 24, 20)); [d.text((w/2, y), t, c, cabe(d, t, ANT, s, 330), 'mm') for t, y, s, c in (('HAPPYMART', 90, 110, (250, 236, 200)), ('ENTRADA', 214, 96, (250, 206, 90)))]; d.polygon([(w/2-70, 290), (w/2+70, 290), (w/2+70, 360), (w/2+120, 360), (w/2, 470), (w/2-120, 360), (w/2-70, 360)], fill=(250, 236, 200)); d.text((w/2, 526), 'volte sempre. por favor.', (250, 236, 200), cabe(d, 'volte sempre. por favor.', COM, 40, 340), 'mm'); cola('entrada', im, 72)
    im, d, (w, h) = cel('lixo', (52, 92, 62)); mao(d, w/2, 60, 'LIXO', 90, (226, 220, 200), 200, 3); mao(d, w/2, 128, 'restaurante cinco estrelas', 40, (246, 206, 90), 350, 5); cola('lixo', im, 73)
    x0, y0, x1, y1 = UV['fundo']; h, w = y1-y0, x1-x0; a = np.linspace(-1, 1, w)[None]; b = np.linspace(0, 1, h)[:, None]; px, pz = (a-.12)*1.0, (b-.42); r = np.maximum(np.maximum(np.abs(px)/.92, np.abs(pz)/.62), .05); s = 1/r; piso = (pz/.62 >= np.abs(px)/.92)*1.; I = .010+.0*r; faixa = (np.sin(s*7) > .55)*np.exp(-s*.12); I = I+piso*.020*np.exp(-(px/.18)**2)*r+(1-piso)*(np.abs(px)/.92 > np.abs(pz)/.62)*faixa*.035*r+.05*np.exp(-((px+.0)**2+pz**2)/.004)   # corredor escuro em perspectiva
    T.paste(Image.fromarray(np.uint8(np.clip(np.float32([.8, .95, 1.1])*I[..., None], 0, 1)**(1/2.2)*255)), (x0, y0)); T.paste(Image.fromarray(np.uint8(np.clip(ceu_volta(), 0, 1)**(1/2.2)*255+.5)), (0, 1200)); _t = np.asarray(T); return _t
def placa_(p, k, x, y, z, w, h, R=None, verso=False):   # centro; frente -Y
    u0, v0, u1, v1 = (c/2048 for c in UV[k]); R = np.eye(3) if R is None else R; V = np.float32([(-w/2, 0, -h/2), (w/2, 0, -h/2), (w/2, 0, h/2), (-w/2, 0, h/2)])@R.T.astype(np.float32)+A(x, y, z); return p.add(V, [(0, 1, 2), (0, 2, 3)], m='placa', uv=np.float32([(u0, v1), (u1, v1), (u1, v0), (u0, v0)]))
# ---------------------------------------------------------------- pecas da rua
DIR, ESQ = -2.2, 5.8                                  # meios-fios: a van anda na faixa da direita (x de -2,2 a 1,8)
def trecho():
    p, g = Peca(), np.random.default_rng(1); p.cx((DIR+ESQ)/2, 0, -.10, ESQ-DIR, 12, .10, 'asf'); [p.cx(1.8, y, 0, .12, 2.0, .003, C_['tinta_a']) for y in (-4.5, -1.5, 1.5, 4.5)]; [p.cx(x, 0, 0, .09, 12, .003, C_['tinta_b']) for x in (DIR+.22, ESQ-2.05)]
    for x0, x1 in ((-6.2, DIR), (ESQ, 9.8)):
        s = 1 if x0 < 0 else -1; k = x1 if x0 < 0 else x0; [bl(p, (k-s*.07, y, .0), (.14, .985, .30), C_['meio']*.42*g.uniform(.8, 1.1), None, .02) for y in np.arange(-5.5, 6, 1)]; a, b = (x0, k-.14) if s > 0 else (k+.14, x1); p.cx((a+b)/2, 0, -.10, abs(b-a), 12, .235, C_['calc']*.16)
        for i in range(12):
            for j in range(4): w = abs(b-a)/4; g.random() > .04 and bl(p, (a+(j+.5)*w, -5.5+i, .135+g.normal()*.002), (w-.02, .98, .03), C_['calc']*.30*g.uniform(.75, 1.15), None, .004)
    for y, x in ((-3.4, DIR+.35), (3.1, ESQ-.35)): p.cx(x, y, 0, .36, .62, .004, 'preto'); [p.cx(x, y-.25+.1*i, .003, .32, .03, .004, C_['ferro']*.5) for i in range(6)]     # boca de lobo
    tr_(p, [(0, .004), (.27, .004), (.30, .006), (.31, .001)], (.9, .4, 0), 'ferro', 26); [bl(p, (g.uniform(DIR, DIR+.5) if g.random() < .7 else g.uniform(-1, 5), g.uniform(-6, 6), .006), (g.uniform(.03, .10), g.uniform(.02, .06), .006), srgb('2e2a1c')*g.uniform(.4, 1.2), rot('z', g.uniform(0, 180)), .002) for _ in range(40)]; return p
PAREDES = ['6a4a3a', '5a6058', '6e6448', '4a5262']; ALT = [5.8, 7.4, 4.4, 6.6]
def predio(k, larg=8., frango=False):                # sobrado de duas lojas fechadas, frente em y = 0
    p, g = Peca(), np.random.default_rng(20+k); h = ALT[k]; c = srgb(PAREDES[k])*.55; p.cx(0, 1.5, 0, larg, 3., h, c*.8); bl(p, (0, -.03, .25), (larg-.02, .10, .5), c*.45, None, .01); bl(p, (0, -.05, 3.15), (larg, .16, .16), c*.6, None, .02); bl(p, (0, -.03, h), (larg+.04, .22, .20), c*.7, None, .03)
    for i, s in enumerate((-1, 1)):
        x = s*larg/4; w = 2.7; z1 = 2.45; bl(p, (x, -.02, z1/2+.02), (w+.24, .10, z1+.10), c*.5, None, .01)
        porta = C_['porta_r']*(.40, .32)[i]*g.uniform(.8, 1.1); [bl(p, (x, -.075-.012*(j % 2), .10+j*.115), (w, .03, .118), porta*(1-.35*(j < 3)), None, .010) for j in range(20)]; bl(p, (x, -.10, .62), (.20, .03, .05), 'ferro', None, .006); [bl(p, (x+t*(w/2+.03), -.09, z1/2), (.07, .07, z1), 'ferro', None, .008) for t in (-1, 1)]
        placa_(p, 'loja%d' % (2*k+i), x, -.20, 2.82, 3.3, .54); bl(p, (x, -.11, 2.82), (3.38, .16, .62), 'preto', None, .012); fio(p, [(x+.9, -.12, 3.13), (x+.9, -.42, 3.25), (x+.9, -.50, 3.18)], .014, 'ferro', 5); (k+i) % 3 == 0 and p.cx(x+.9, -.50, 3.13, .16, .10, .025, morno*.5, 'luz')
        if (k+i) % 2:                                # toldo listrado, cansado
            for j in range(9): xa = x-1.6+j*.3556; V = np.float32([(xa, -.12, 2.52), (xa+.3556, -.12, 2.52), (xa+.3556, -.95, 2.16+.02*g.normal()), (xa, -.95, 2.16)]); q = C_['verm']*.35 if j % 2 else C_['creme']*.30; p.add(V, [(0, 2, 1), (0, 3, 2)], q).add(V-A(0, 0, .01), [(0, 1, 2), (0, 2, 3)], q*.4)
    for z in np.arange(3.9, h-1.0, 1.75):
        for x in np.linspace(-larg/2+1.1, larg/2-1.1, 4):
            if frango: break
            ac = g.random() < .28; p.cx(x, -.012, z, .92, .03, 1.15, (morno if g.random() < .7 else frio)*g.uniform(.035, .09), 'luz') if ac else p.cx(x, -.012, z, .92, .03, 1.15, np.float32([.010, .014, .022])); [bl(p, (x+a, -.05, z+b), d, c*1.3, None, .008) for a, b, d in ((0, -.05, (1.10, .14, .08)), (0, 1.17, (1.02, .08, .06)), (-.48, .57, (.06, .07, 1.2)), (.48, .57, (.06, .07, 1.2)), (0, .57, (.03, .05, 1.15)), (0, .62, (.92, .05, .03)))]
            if ac: V = np.float32([(x-.45, -.03, z+1.1), (x-.10, -.03, z+1.1), (x-.28, -.03, z+.05), (x-.45, -.03, z+.05)]); p.add(V, [(0, 2, 1), (0, 3, 2)], C_['creme']*.10)
            elif g.random() < .4: bl(p, (x, -.24, z-.02), (.72, .40, .42), C_['meio']*.45, None, .02); [bl(p, (x, -.445, z-.12+.05*j), (.6, .01, .012), 'preto', None, .002) for j in range(6)]
    if frango: placa_(p, 'frango', 0, -.30, 5.35, 6.2, 3.2); bl(p, (0, -.20, 5.35), (6.4, .16, 3.4), 'preto', None, .02); [(fio(p, [(x, -.2, 7.05), (x, -.85, 7.22), (x, -.95, 7.10)], .02, 'ferro', 5), p.cx(x, -.95, 7.04, .5, .16, .03, morno*.9, 'luz')) for x in (-2, 0, 2)]
    fio(p, [(larg/2-.15, -.09, h-.1), (larg/2-.15, -.09, .3), (larg/2-.18, -.22, .12)], .05, 'ferro', 7); return p
def poste(): return TI.poste()
def semaforo():
    p = Peca(); fio(p, [(0, 0, 0), (0, 0, 4.6), (0, -.3, 4.95), (0, -1.6, 5.1), (0, -2.4, 5.1)], [.085, .06, .055, .045, .045], 'escuro', 10); bl(p, (0, 0, .2), (.34, .34, .4), C_['meio']*.4, None, .02)
    for y, z in ((-2.3, 4.62), (-.16, 2.6)): bl(p, (0, y, z), (.24, .26, .84), 'preto', None, .03); [(tr_(p, [(.085, 0), (.075, .015), (0, .025)], (-.12, y, z+dz), c, 14, 'luz', R=rot('y', -90)), tr_(p, [(.10, 0), (.105, .13)], (-.12, y, z+dz), 'preto', 12, R=rot('y', -90))) for dz, c in ((.26, np.float32([1, .05, .03])*.03), (0, np.float32([1, .6, .05])*.9), (-.26, np.float32([.05, 1, .3])*.03))]     # de madrugada so o amarelo pisca
    return p
def carro(cor, alto=0.):                             # carro estacionado; nariz -Y, 3,9 x 1,6
    f = lambda q: smin(smax(box(q, (0, 0, .56), (.78, 1.93, .26), .13), -(cone(q, (-2, -1.18, .30), (2, -1.18, .30), .36, .36)), .02), smax(box(q, (0, .22, .98+alto/2), (.68, 1.12+alto*.5, .30+alto/2), .13)+.42*np.maximum(q[..., 2]-.86, 0)*np.clip(np.abs(q[..., 1]-.22)/1.1, 0, 1), np.abs(q[..., 0])-.70+.22*np.maximum(q[..., 2]-.85, 0), .04), .05); f2 = lambda q: smax(f(q), -cone(q, (-2, 1.20, .30), (2, 1.20, .30), .36, .36), .02)
    V, F = sculpt(f2, (-.95, -2.1, .2), (.95, 2.1, 1.5+alto), .066); N = grad(f2, V, 4e-3); z = V[:, 2]; y = V[:, 1]; vid = (z > .93) & (z < 1.20+alto*.9) & (np.abs(N[:, 2]) < .80) & ((np.abs(V[:, 0]) < .56) | (np.abs(np.abs(y-.22)-.42) < .36)); c = np.where(vid[:, None], np.float32([.010, .013, .018]), srgb(cor)*.42*(1-.5*sm(.55, .3, z))[:, None]*(1+.05*noise(V, 6))[:, None]); p = Peca(); p.add(V, F, c, N=N)
    for s in (-1, 1): tr_(p, [(.10, 0), (.09, .03), (0, .04)], (s*.55, -1.92, .62), srgb('a8a89c')*.5, 14, R=rot('x', 90)); bl(p, (s*.62, 1.925, .66), (.20, .03, .10), np.float32([.18, .01, .008]), None, .008); bl(p, (s*.80, -.62, .98), (.12, .08, .10), 'preto', None, .02)
    [bl(p, (0, y, .40), (1.52, .10, .12), C_['cromo']*.35, None, .03) for y in (-1.93, 1.93)]; bl(p, (0, -1.985, .44), (.36, .012, .10), 'creme', None, .003); r = roda_van()
    for x, y, g in ((.70, -1.18, 0), (.70, 1.20, 0), (-.70, -1.18, 180), (-.70, 1.20, 180)): R = rot('z', g); [p.add(V@R.T+A(x, y, .30), F, C*.6, m, u, N@R.T) for m, l in r.b.items() for V, F, N, C, u in l]
    return p
def fundo_rua():                                     # parada: fecha as duas pontas do modulo, longe da camera, com janelinhas acesas
    p, g = Peca(), np.random.default_rng(4)
    for s in (-1, 1):
        x = -16.
        while x < 20: w = g.uniform(3, 6); h = g.uniform(6, 13) if not -5 < x+w/2 < 8 else g.uniform(8, 15); p.cx(x+w/2, s*(31.5+g.uniform(0, 1)), 0, w+.05, 1.2, h, np.float32([.006, .008, .013])*g.uniform(.7, 1.6)); [p.cx(x+a, s*30.85, b, .45, .02, .6, morno*g.uniform(.02, .06), 'luz') for a in np.arange(.6, w-.3, 1.0) for b in np.arange(3, h-1, 1.6) if g.random() < .16]; x += w
    for s, x in ((-1, -9.2), (1, 12.8)): p.cx(x+s*.6, 0, 0, .3, 64, 14, np.float32([.006, .008, .012]))
    p.cx(1.8, 0, -.35, 44, 66, .2, 'preto'); return p
def pecas(): L.placas = atlas_; return dict(RuaTrecho=trecho(), Predio1=predio(0), Predio2=predio(1, frango=True), Predio3=predio(2), Predio4=predio(3), Poste=poste(), Semaforo=semaforo(), CarroA=carro('7a3a2c'), CarroB=carro('4a6a72', .22), RuaFundo=fundo_rua())
A_ = 'RuaAnda'
RUA = dict(pecas=[('RuaFundo', 0, 0, 0, 0, None)]+[('RuaTrecho', 0, y, 0, 0, A_) for y in (-18, -6, 6, 18)]+[('Predio%d' % k, -6.2, y, 0, 90, A_) for k, y in zip((1, 3, 2, 4, 1, 3), range(-20, 24, 8))]+[('Predio%d' % k, 9.8, y, 0, -90, A_) for k, y in zip((4, 3, 1, 4, 3, 1), range(-20, 24, 8))]
    +[('Poste', -2.62, y, .12, 90, A_) for y in (-16, 0, 16)]+[('Poste', 6.22, y, .12, -90, A_) for y in (-8, 8, 24)]+[('Semaforo', -2.62, 9, .12, 90, A_), ('CarroA', 4.85, -13, 0, 180, A_), ('CarroB', 4.85, -1.5, 0, 180, A_), ('CarroA', 4.85, 14, 0, 0, A_)],
    camera=((-3.0, -6.2, 1.5), (0, 0, 1.0), 40), luzes=[('PosteDireita', (-1.7, -6, 5.0), .15, (1, .60, .26), 7), ('PosteEsquerda', (5.2, 3, 5.0), .15, (1, .60, .26), 7), ('Chegando', (1.5, -13, 5.2), .3, (1, .62, .30), 6), ('Passou', (1.5, 13, 5.2), .3, (1, .62, .30), 5), ('Lua', (3, -2, 8.5), .5, (.35, .52, 1), 5), ('Vitrines', (-5.2, -1, 3.4), .3, (1, .72, .42), 1.5)])
def montagem(C):
    cm = lambda v: [round(float(a), 1)+0. for a in (v[0]*100, -v[1]*100, v[2]*100)]; e, a, f = C['camera']; d = np.array(cm(a))-np.array(cm(e))
    return dict(pecas=[dict(peca='SM_'+n, pos=cm((x, y, z)), yaw=round(-g, 1)+0, **({'etiqueta': t} if t else {})) for n, x, y, z, g, t in C['pecas']], personagens=[], camera=dict(pos=cm(e), alvo=cm(a), pitch=round(math.degrees(math.atan2(d[2], math.hypot(d[0], d[1]))), 1), yaw=round(math.degrees(math.atan2(d[1], d[0])), 1), fov_horizontal_16x9=round(2*math.degrees(math.atan(math.tan(math.radians(f)/2)*16/9)), 1)), luzes=[dict(nome=n, pos=cm(p), raio=round(r*100, 1), cor=list(k), forca_relativa=i) for n, p, r, k, i in C['luzes']])
def grava(**novas):
    arq = Path(__file__).parents[2]/'Content/Python/cenarios.json'; J = lambda m: json.dumps(m, ensure_ascii=False, separators=(',', ':')); t = arq.read_text(encoding='utf-8'); m = json.loads(t); assert t.strip() == J(m), 'formato mudou'; velho = {k: v for k, v in m.items() if k not in novas}; m.update(novas); arq.write_text(J(m)+t[len(t.rstrip()):], encoding='utf-8'); n = json.loads(arq.read_text(encoding='utf-8')); assert {k: v for k, v in n.items() if k not in novas} == velho; print(list(n))
def textura(): Cena.tex = np.ascontiguousarray(np.concatenate([cv2.resize(atlas(), (2048, 2048), interpolation=cv2.INTER_AREA), atlas_()], 1))
def lista(d): [print('SM_%-14s %6d tris  %s m' % (n, sum(len(x[1]) for l in p.b.values() for x in l), np.ptp(np.concatenate([x[0] for l in p.b.values() for x in l]), 0).round(2))) for n, p in d.items()]
if __name__ == '__main__':
    if sys.argv[1] == 'montagem': grava(Rua=montagem(RUA)); sys.exit()
    d = pecas(); lista(d)
    if sys.argv[1] == 'previa':
        from van import pecas as van_, DOBR, MALA_O, RODA_X, RODA_Y, RODA_R; im = []; c = Cena(); textura(); [em_cena(c, d[n], (x, y, z), g) for n, x, y, z, g, _ in RUA['pecas']]; v = van_(); [em_cena(c, Peca().cx(0, 0, .3, 1.7, 3.5, .8, srgb('cfc3a4')*.8), (0, 0, 0))]; c.h = []; L.placas = atlas_
        lz = [(*p, r, *(np.float32(k)*i*3)) for _, p, r, k, i in RUA['luzes']]
        for e, a, f in (((-3.3, -3.3, .9), (0, -.2, .8), 52), ((-.6, .3, 1.04), (-6, -.6, 2.2), 50), ((1.2, 7.5, 1.9), (0, -10, 1.6), 60), ((4, -21, 9), (0, 4, 1), 60)): im.append(np.ascontiguousarray(tone(render(c, 640, 360, 8, e, a, f, lz, sky=(.004, .006, .010, .008, .010, .014), depth=3), 1.8)))
        cv2.imwrite(sys.argv[2], np.vstack([np.hstack(im[:2]), np.hstack(im[2:])])[..., ::-1])
    else: glb(d, sys.argv[1])
