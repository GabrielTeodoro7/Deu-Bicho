"""Os quatro modos de dificuldade: enfeites da loja e cartoes do menu.
python3 modos.py Modos.glb        python3 modos.py cartoes pasta        python3 modos.py previa saida.png larg alt spp
0 Turno do estagiario   1 Hora extra   2 Balanco de estoque   3 Black Friday"""
import sys
from pathlib import Path
import loja as L
from loja import *
from toca import tr_, em_cena
from escultura import Cena, render, tone
ANT, COM, FIR = 'Anton-Regular.ttf', 'ComicRelief-Bold.ttf', 'FiraSans-Bold.ttf'; rgb = lambda c: C_[c] if c in C_ else srgb(c); AM, PT, VM, PP = (236, 184, 24), (16, 14, 13), (176, 24, 22), (214, 202, 172)
# ---------------------------------------------------------------- papel e tinta
def nuvem(h, w, seed, base):
    g = np.random.default_rng(seed); o = np.zeros((h, w), np.float32)
    for k in range(6): a = g.normal(size=(int(base*2**k*h/w)+2, int(base*2**k)+2)).astype(np.float32); o += cv2.resize(a, (w, h), interpolation=cv2.INTER_CUBIC)*.56**k
    return o/o.std()
def gasta(im, seed, k=1.):                          # sujeira, dobra e tinta falhada por cima do desenho
    a = np.asarray(im).astype(np.float32); h, w = a.shape[:2]; n, f = nuvem(h, w, seed, 4), nuvem(h, w, seed+50, 70); m = 1-k*(.30*np.clip((n-.2)/1.8, 0, 1)+.07*np.clip(f, -1, 1.5)); a[..., :3] *= m[..., None]
    r = np.clip((f*.75+n*.5-1.75)*3, 0, 1)*k*.6; a[..., :3] = a[..., :3]*(1-r[..., None])+np.float32([150, 138, 118])*r[..., None]; return Image.fromarray(np.clip(a, 0, 255).astype(np.uint8), im.mode)
def mao(d, x, y, t, tam, c, larg, seed=1):           # letra de mao: cada letra um pouco torta
    f = cabe(d, t, COM, tam, larg); g = np.random.default_rng(seed); x -= d.textlength(t, f)/2
    for l in t: d.text((x, y+g.normal()*f.size*.045), l, c, f, 'lm', stroke_width=max(1, f.size//40), stroke_fill=c); x += d.textlength(l, f)
def pata(d, x, y, r, c): d.ellipse((x-.5*r, y-.12*r, x+.5*r, y+.72*r), fill=c); [d.ellipse((x+a*r-.19*r, y+b*r-.26*r, x+a*r+.19*r, y+b*r+.26*r), fill=c) for a, b in ((-.62, -.15), (-.23, -.55), (.23, -.55), (.62, -.15))]
def folha(s, linhas=9, cerca=5):                     # contagem em pauzinhos; a linha cercada e a que nao bateu
    w, h = s; im = Image.new('RGB', s, PP); d = ImageDraw.Draw(im); g = np.random.default_rng(6); q = h/(linhas+2.2); d.rectangle((0, 0, w, q*1.1), fill=(60, 54, 48))
    for k in range(linhas):
        y = q*(1.7+k); d.line((w*.05, y+q*.5, w*.95, y+q*.5), (150, 138, 118), max(1, w//200)); d.rectangle((w*.06, y-q*.18, w*(.06+g.uniform(.16, .28)), y+q*.08), fill=(96, 88, 78)); n = 11-int(g.integers(0, 5)) if k != cerca else 3; x = w*.42
        for i in range(n):
            if i % 5 == 4: d.line((x-w*.135, y+q*.28, x+w*.005, y-q*.30), (38, 34, 60), max(2, w//90)); x += w*.035
            else: d.line((x+g.normal()*w*.004, y-q*.32, x+g.normal()*w*.006, y+q*.3), (38, 34, 60), max(2, w//90)); x += w*.032
    y = q*(1.7+cerca)
    for k in range(2): e = .012*k; d.arc((w*(.02+e), y-q*(.68+k*.12), w*(.97-e), y+q*(.70-k*.1)), 8+20*k, 370, VM, max(3, w//52))
    return im
def cartao_ponto(s, relogio=True):
    w, h = s; im = Image.new('RGB', s, (206, 186, 138)); d = ImageDraw.Draw(im); d.rectangle((0, 0, w, h*.06), fill=VM); y0 = .46 if relogio else .1
    if relogio:
        x, y, r = w*.5, h*.265, w*.31; d.ellipse((x-r*1.1, y-r*1.1, x+r*1.1, y+r*1.1), fill=PT); d.ellipse((x-r, y-r, x+r, y+r), fill=(226, 216, 188))
        for k in range(12): a = k*math.pi/6; q = .74 if k % 3 == 0 else .84; d.line((x+math.sin(a)*r*q, y-math.cos(a)*r*q, x+math.sin(a)*r*.94, y-math.cos(a)*r*.94), PT, int(w*(.022 if k % 3 == 0 else .012)))
        d.pieslice((x-r*.7, y-r*.7, x+r*.7, y+r*.7), 240, 270, fill=(176, 24, 22)); a = -math.pi/6; d.line((x, y, x+math.sin(a)*r*.5, y-math.cos(a)*r*.5), PT, int(w*.035)); d.line((x, y, x, y-r*.8), PT, int(w*.02)); d.ellipse((x-r*.08, y-r*.08, x+r*.08, y+r*.08), fill=VM)
    f = cabe(d, '23:00', ANT, int(h*.085), w*.24)
    for k in range(6):
        y = h*(y0+.02+k*(.93-y0)/6); d.line((w*.05, y, w*.95, y), (120, 92, 58), max(2, w//160)); [d.line((w*x, y, w*x, y+h*(.93-y0)/6), (120, 92, 58), max(2, w//160)) for x in (.05, .37, .69, .95)]; yy = y+h*(.93-y0)/12
        d.text((w*.53, yy+(k % 3-1)*2), '23:00', (52, 40, 84), f, 'mm')
        if k < 5: d.text((w*.82, yy+(k*7 % 5-2)*2), '06:00', (52, 40, 84), f, 'mm')
        else: d.text((w*.82, yy), '??:??', VM, f, 'mm')
        d.text((w*.21, yy), ('SEG', 'TER', 'QUA', 'QUI', 'SEX', 'SAB')[k], (110, 40, 34), f, 'mm')
    return im
def estouro(s, garra=True):                          # etiqueta de liquidacao, estrela amarela e preta
    im = Image.new('RGBA', (s, s)); d = ImageDraw.Draw(im); c = s/2
    def est(r, cor_): d.polygon([(c+math.cos(a)*r*(1 if i % 2 else .84), c+math.sin(a)*r*(1 if i % 2 else .84)) for i, a in enumerate(np.linspace(0, 2*np.pi, 37)[:-1]+.06)], fill=cor_)
    est(s*.49, PT); est(s*.455, AM); d.ellipse((s*.13, s*.13, s*.87, s*.87), outline=PT, width=int(s*.018)); t = Image.new('RGBA', (s, s)); q = ImageDraw.Draw(t); q.text((c, c), '-50%', PT, cabe(q, '-50%', ANT, int(s*.42), s*.68), 'mm'); im.alpha_composite(t.rotate(9, Image.BICUBIC))
    if garra:
        m = Image.new('L', (s, s)); q = ImageDraw.Draw(m)
        for k in range(3):
            t_ = np.linspace(0, 1, 30); x = s*(.60+.115*k-.20*t_+.05*np.sin(t_*3)); y = s*(-.02+.06*k+(.98-.09*k)*t_); w = s*.022*np.sin(np.pi*np.clip(t_, 0, 1))**.8*(1+.25*np.sin(t_*37+k)); q.polygon(list(zip(x-w, y))+list(zip((x+w)[::-1], y[::-1])), fill=255)
        b = cv2.dilate(np.asarray(m), np.ones((3, 3), np.uint8), iterations=max(1, s//130)); a = np.array(im); e = (b > 0) & (np.asarray(m) == 0) & (a[..., 3] > 0); a[e] = (*VM, 255); a[np.asarray(m) > 128, 3] = 0; im = Image.fromarray(a)
    return im
# ---------------------------------------------------------------- atlas proprio, no lugar do atlas de placas da loja
UV = dict(bemvindo=(0, 0, 2048, 256), metade=(0, 256, 2048, 512), extra=(0, 512, 1024, 768), inventario=(1024, 512, 2048, 768), acidentes=(0, 768, 1024, 1024), fila=(1024, 768, 2048, 1024), menos50=(0, 1024, 512, 1536), folha=(512, 1024, 896, 1536), ponto=(896, 1024, 1152, 1536), **{'n%d' % k: (k*256, 1536, k*256+256, 1792) for k in range(8)})
_t = None
def atlas_modos():
    global _t
    if _t is not None: return _t
    T = Image.new('RGB', (2048, 2048), PP)
    def faixa(k, bg): x0, y0, x1, y1 = UV[k]; im = Image.new('RGB', (x1-x0, y1-y0), bg); return im, ImageDraw.Draw(im), im.size
    def cola(k, im, s=1): T.paste(gasta(im, s).convert('RGB'), UV[k][:2])
    im, d, (w, h) = faixa('bemvindo', (222, 214, 190)); mao(d, w/2-10, h*.5, 'SEJA BEM-VINDO, ESTAGIÁRIO', 190, (34, 66, 140), w*.74, 4); pata(d, 120, 128, 74, VM); x = w-150; d.ellipse((x-74, 54, x+74, 202), outline=(34, 66, 140), width=12); [d.ellipse((x+s*28-9, 98, x+s*28+9, 126), fill=(34, 66, 140)) for s in (-1, 1)]; d.line([(x-44, 158), (x-15, 150), (x+15, 150), (x+44, 158)], (34, 66, 140), 11); cola('bemvindo', im, 1)
    im, d, (w, h) = faixa('metade', PT); d.rectangle((0, 0, w, 20), fill=AM); d.rectangle((0, h-20, w, h), fill=AM); d.text((w/2, h/2), 'TUDO PELA METADE', AM, cabe(d, 'TUDO PELA METADE', ANT, 185, w*.62), 'mm'); [d.polygon([(x, 20), (x+80, 20), (x+30, h-20), (x-50, h-20)], fill=AM) for x in (70, 210, 1790, 1930)]; cola('metade', im, 2)
    im, d, (w, h) = faixa('extra', VM); d.rectangle((14, 14, w-14, h-14), outline=(236, 224, 196), width=8); d.text((w/2, 94), 'HORA EXTRA', (246, 236, 208), cabe(d, 'HORA EXTRA', ANT, 130, w*.8), 'mm'); d.text((w/2, 196), 'OBRIGATÓRIA', AM, cabe(d, 'OBRIGATÓRIA', ANT, 76, w*.8), 'mm'); cola('extra', im, 3)
    im, d, (w, h) = faixa('inventario', AM); d.rectangle((14, 14, w-14, h-14), outline=PT, width=8); d.text((w/2, 90), 'INVENTÁRIO', PT, cabe(d, 'INVENTÁRIO', ANT, 122, w*.8), 'mm'); d.text((w/2, 192), 'NÃO TOQUE', VM, cabe(d, 'NÃO TOQUE', ANT, 84, w*.8), 'mm'); cola('inventario', im, 4)
    im, d, (w, h) = faixa('acidentes', (28, 92, 60)); d.text((w*.56, 70), 'ESTAMOS HÁ', (236, 230, 206), fonte(FIR, 62), 'mm'); d.text((w*.56, 186), 'DIAS SEM ACIDENTES', (236, 230, 206), cabe(d, 'DIAS SEM ACIDENTES', FIR, 74, w*.68), 'mm'); d.rectangle((36, 34, 206, 222), fill=(236, 230, 206)); mao(d, 121, 128, '0', 170, VM, 150, 2); cola('acidentes', im, 5)
    im, d, (w, h) = faixa('fila', PT); d.text((w/2, 92), 'FILA ÚNICA', AM, cabe(d, 'FILA ÚNICA', ANT, 120, w*.8), 'mm'); d.text((w/2, 194), 'não corra. ele gosta.', (236, 230, 206), cabe(d, 'não corra. ele gosta.', FIR, 64, w*.8), 'mm'); cola('fila', im, 6)
    im = Image.new('RGBA', (512, 512), (*PT, 255)); im.alpha_composite(estouro(512, False)); cola('menos50', im.convert('RGB'), 7); cola('folha', folha((384, 512)), 8); cola('ponto', cartao_ponto((256, 512), False), 9)
    for k in range(8): im, d, _ = faixa('n%d' % k, AM); d.rectangle((10, 10, 246, 246), outline=PT, width=8); d.text((128, 128), str((7, 12, 3, 28, 41, 16, 0, 99)[k]), VM if k == 6 else PT, cabe(d, '88', ANT, 180, 190), 'mm'); cola('n%d' % k, im, 20+k)
    _t = np.asarray(T); return _t
L.placas = atlas_modos                              # glb() de loja.py grava este atlas
def tela(p, k, w, h, x=0, y=0, z=0, yaw=0, verso=False, cai=0., onda=0., n=1, tomba=0.):   # pano ou papel com a figura k; cai: barriga, onda: vento, tomba: giro no plano
    u0, v0, u1, v1 = (c/2048 for c in UV[k]); a, b = np.meshgrid(np.linspace(0, 1, n+1), np.linspace(0, 1, 2 if n > 1 else 2)); i = np.arange(n); G = np.stack([(a-.5)*w, onda*np.sin(a*9+b), b*h-cai*4*a*(1-a)-h/2], -1).reshape(-1, 3)@rot('y', tomba).T+(0, 0, h/2)
    for q in (0, 1) if verso else (0,):
        F = np.r_[np.stack([i, i+1, i+n+2], 1), np.stack([i, i+n+2, i+n+1], 1)]; R = rot('z', yaw); V = (G+(0, .004 if q else -.004, 0))@R.T+(x, y, z); p.add(V, F[:, ::-1] if q else F, m='placa', uv=np.float32(np.stack([u0+(u1-u0)*((1-a) if q else a), v1+(v0-v1)*b], -1).reshape(-1, 2)))
    return p
def corda(p, a, b, cai, r=.005, c='preto', n=14):
    t = np.linspace(0, 1, n)[:, None]; P = np.float32(a)*(1-t)+np.float32(b)*t-np.float32([0, 0, 1])*(4*cai*t*(1-t)); [p.rolo(P[i], P[i+1], r, c, n=5) for i in range(n-1)]; return P
# ---------------------------------------------------------------- 0 estagiario
def faixa_bemvindo(): p = Peca(); tela(p, 'bemvindo', 3.6, .52, cai=.16, onda=.03, n=24, verso=True); corda(p, (-2.05, 0, .72), (-1.8, 0, .5), 0); corda(p, (2.05, 0, .62), (1.8, 0, .5), 0); return p
def baloes():                                       # tres: um ainda sobe, um cansou, um desistiu
    p = Peca()
    for x, y, z, k, c, m in ((-.10, .03, 1.62, 1., 'c02a24', .0), (.16, -.02, 1.12, .8, 'd9a51c', .35), (.34, .10, .10, .62, '2f6fb0', .9)):
        V, F, _ = torno([(0, -.19), (.02, -.185), (.07, -.13), (.125, -.03), (.135, .05), (.10, .135), (.04, .17), (0, .176)], 22); n = noise(np.float32(V)*1., 14)[:, None]*.018*m; V = (V*(1+n))*k*np.float32([1, 1, 1-.35*m])@rot('y', 70*m).T+(x, y, z); p.add(V, F, rgb(c)*(1-.12*m), N=normals(V, F))
        if m < .8: corda(p, (x, y, z-.19*k), (.04, 0, .03), -.03 if m else .0, .0025, 'branco', 8)
    return p.cx(.04, 0, 0, .10, .10, .05, 'escuro')
def cone(): p = Peca(); tr_(p, [(.0, 0), (.17, 0), (.17, .025), (.13, .03), (.03, .5), (.022, .505), (0, .505)], (0, 0, 0), rgb('d9581c'), 24); tr_(p, [(.095, .175), (.073, .285)], (0, 0, 0), rgb('d8d2c2'), 24); tr_(p, [(.097, .174), (.076, .285)], (0, 0, 0), rgb('d8d2c2'), 24); return p
def quadro_acidentes(): return tela(Peca().cx(0, .02, -.02, 1.44, .03, .40, 'escuro'), 'acidentes', 1.4, .36)
def crachas():                                      # caixa de crachas de estagiarios anteriores
    p, g = Peca(), np.random.default_rng(3); p.cx(0, 0, 0, .44, .30, .04, 'papelao'); [p.cx(x, y, .04, w, d, .15, 'papelao2') for x, y, w, d in ((0, -.145, .44, .01), (0, .145, .44, .01), (-.215, 0, .01, .3), (.215, 0, .01, .3))]
    for k in range(16): R = rot('z', g.uniform(-60, 60))@rot('y', g.uniform(-25, 25)); a = np.float32([(-.05, -.034, 0), (.05, -.034, 0), (.05, .034, 0), (-.05, .034, 0)]); o = np.float32([g.uniform(-.13, .13), g.uniform(-.07, .07), .07+k*.0065]); p.add(a@R.T+o, [(0, 1, 2), (0, 2, 3)], C_['branco']*g.uniform(.5, .9)); a = a*(.8, .34, 1)+(0, .012, .002); p.add(a@R.T+o, [(0, 1, 2), (0, 2, 3)], C_['verm'])
    return p
# ---------------------------------------------------------------- 1 hora extra
def relogio_ponto():
    p = Peca(); p.cx(0, .08, 0, .36, .20, .46, 'escuro').cx(0, .075, .46, .38, .22, .03, 'aco').cx(0, -.03, .05, .13, .05, .06, 'preto').cx(0, -.05, .09, .1, .02, .012, 'inox').cx(.13, -.025, .06, .03, .02, .03, alerta, 'luz')
    t = np.linspace(0, 2*np.pi, 33)[:-1]; V = np.concatenate([[(0, -.026, .31)], np.stack([.115*np.cos(t), 0*t-.026, .31+.115*np.sin(t)], 1)]); i = np.arange(32); p.add(V, np.stack([0*i, i+1, (i+1) % 32+1], 1), np.float32([.8, .74, .56])*.8, 'luz')
    for k in range(12): a = k*np.pi/6; p.rolo((np.sin(a)*.09, -.028, .31+np.cos(a)*.09), (np.sin(a)*.106, -.028, .31+np.cos(a)*.106), .004, 'preto', n=4)
    a = -np.pi/6; p.rolo((0, -.031, .31), (np.sin(a)*.055, -.031, .31+np.cos(a)*.055), .006, 'preto', n=5).rolo((0, -.033, .31), (0, -.033, .395), .0045, 'verm', n=5); p.cx(.42, .12, .0, .34, .03, .5, 'aco')
    for l in range(4):
        for c in range(3): x, z = .31+c*.11, .02+l*.115; p.cx(x, .09, z, .1, .04, .03, 'escuro'); (l, c) != (2, 1) and tela(p, 'ponto', .075, .15, x, .095, z+.005)      # um cartao falta
    return p
def canecas():                                      # ele nao dorme
    p, g = Peca(), np.random.default_rng(5)
    for k in range(7):
        z = k*.088; o = (g.normal()*.006*k, g.normal()*.006*k, z) if k < 6 else (.17, .03, .042); c = ('c9cdcb', '8c1b1d', 'b9ab8c', '1d3352')[k % 4]; R = None if k < 6 else rot('x', 90); tr_(p, [(0, .004), (.036, .004), (.041, .0), (.043, .092), (.039, .094), (.036, .02), (0, .018)], o, rgb(c), 20, R=R)
        if k < 6: b = g.uniform(0, 6.28); u = np.float32([np.cos(b), np.sin(b), 0]); Q = [np.float32(o)+u*r+np.float32([0, 0, h]) for r, h in ((.042, .075), (.066, .068), (.068, .035), (.042, .022))]; [p.rolo(Q[i], Q[i+1], .006, rgb(c), n=6) for i in range(3)]
    return p.rolo((0, 0, .001), (0, 0, .003), .075, srgb('2a1608'), n=22)
def placa_extra(): return tela(Peca().cx(0, .02, -.03, 1.68, .03, .46, 'escuro'), 'extra', 1.6, .40)
def pilha_ponto():                                  # turnos e turnos de cartoes no chao
    p, g = Peca(), np.random.default_rng(8)
    for k in range(26): R = rot('z', g.uniform(0, 360)); u0, v0, u1, v1 = (c/2048 for c in UV['ponto']); V = np.float32([(-.05, -.1, 0), (.05, -.1, 0), (.05, .1, 0), (-.05, .1, 0)])@R.T+(g.normal()*.26, g.normal()*.18, .004+k*.0012); p.add(V, [(0, 1, 2), (0, 2, 3)], m='placa', uv=np.float32([(u0, v1), (u1, v1), (u1, v0), (u0, v0)]))
    return p
# ---------------------------------------------------------------- 2 balanco
def prancheta(): p = Peca().cx(0, .012, 0, .27, .012, .37, 'madeira').cx(0, -.004, .345, .12, .02, .03, 'inox').rolo((0, .01, .37), (0, .01, .47), .003, 'aco', n=5); tela(p, 'folha', .235, .32, 0, .003, .015); corda(p, (.11, -.004, .33), (.09, -.02, -.05), 0, .002, 'branco', 4); return p.rolo((.09, -.02, -.16), (.09, -.02, -.05), .005, 'verm', n=6)
def fita():                                         # quadrado de fita no chao com um X: aqui faltou alguma coisa
    p = Peca(); g = np.random.default_rng(2)
    for a, b in (((-.8, -.6), (.8, -.6)), ((.8, -.6), (.8, .6)), ((.8, .6), (-.8, .6)), ((-.8, .6), (-.8, -.6)), ((-.35, -.35), (.35, .35)), ((-.35, .35), (.35, -.35))):
        a, b = (np.float32([*q, .004])+g.normal(size=3)*(.012, .012, .0008) for q in (a, b)); d = un((b-a)[None])[0]; s = np.float32([-d[1], d[0], 0])*.028; p.add(np.float32([a-s-d*.03, b-s+d*.03, b+s+d*.03, a+s-d*.03]), [(0, 1, 2), (0, 2, 3)], C_['verm'], N=np.tile(np.float32([0, 0, 1]), (4, 1)))
    return p
def etiquetas():                                    # tudo tem numero, ate o que nao esta a venda
    p, g = Peca(), np.random.default_rng(4)
    for k, x in enumerate(np.linspace(-.82, .82, 7)): z = g.choice([.49, .96, 1.43]); tela(p, 'n%d' % k, .13, .13, x, 0, z, tomba=g.normal()*9)
    return p
def placa_inventario():
    p = tela(Peca().cx(0, 0, .02, 1.28, .008, .36, 'escuro'), 'inventario', 1.24, .32, 0, 0, .04, verso=False); tela(p, 'inventario', 1.24, .32, 0, .004, .04, 180); return p.rolo((-.5, 0, .38), (-.5, 0, 1.45), .005, 'aco', n=5).rolo((.5, 0, .38), (.5, 0, 1.45), .005, 'aco', n=5)
# ---------------------------------------------------------------- 3 black friday
def bandeirinhas(l=4.):
    p = Peca(); P = corda(p, (-l/2, 0, 0), (l/2, 0, 0), .32, .004, 'escuro', 24); g = np.random.default_rng(7)
    for i in range(1, 23):
        if i in (9, 16): continue                    # arrancadas
        a = P[i]; y = g.normal()*.05; V = np.float32([a+(-.075, 0, 0), a+(.075, 0, 0), a+(0, y, -.2)]); c = rgb('ecb818') if i % 2 else C_['preto']; p.add(V, [(0, 2, 1)], c).add(V+(0, .003, 0), [(0, 1, 2)], c)
    return p
def etiqueta50():
    p = Peca(); p.rolo((0, 0, .5), (0, 0, 1.55), .003, 'escuro', n=5); t = np.linspace(0, 2*np.pi, 37)[:-1]+.06; r = np.where(np.arange(36) % 2, 1, .84)*.98; u0, v0, u1, v1 = (c/2048 for c in UV['menos50']); i = np.arange(36)
    for s in (1, -1): V = np.r_[[(0, -.005*s, .25)], np.stack([np.cos(t)*r*.27*s, 0*t-.005*s, .25+np.sin(t)*r*.27], 1)]; p.add(V, np.stack([0*i, i+1, (i+1) % 36+1], 1), m='placa', uv=np.float32(np.r_[[((u0+u1)/2, (v0+v1)/2)], np.stack([(u0+u1)/2+np.cos(t)*r*(u1-u0)/2, (v0+v1)/2-np.sin(t)*r*(v1-v0)/2], 1)]))
    return p
def faixa_metade(): p = Peca(); tela(p, 'metade', 4., .5, cai=.10, onda=.05, n=24, verso=True); corda(p, (-2.3, 0, .9), (-2, 0, .48), 0); corda(p, (2.3, 0, .9), (2, 0, .48), 0); return p
def placa_fila(): p = tela(Peca().cx(0, .02, .98, 1.02, .02, .28, 'escuro'), 'fila', 1., .25, 0, 0, 1.); return p.rolo((0, .03, 0), (0, .03, 1.), .02, 'inox').rolo((0, .03, 0), (0, .03, .02), .16, 'preto', n=20)
def sapatos():                                      # sobraram da correria
    p, g = Peca(), np.random.default_rng(9)
    for k, c in enumerate(('16100e', '7a1a1c', 'b9ab8c', '2b3f63', '16100e')):
        s = np.linspace(0, 1, 9); w = np.interp(s, [0, .1, .35, .7, .95, 1], [.02, .034, .030, .044, .030, .008]); h = np.interp(s, [0, .3, .45, .8, 1], [.085, .09, .058, .045, .03]); a = np.linspace(0, np.pi, 9); V = np.stack([np.outer(w, np.cos(a)), np.repeat(s[:, None]*.27-.13, 9, 1), .016+np.outer(h, np.sin(a)**.8)], -1).reshape(-1, 3); F = np.concatenate([[(i*9+j, i*9+j+1, i*9+j+10), (i*9+j, i*9+j+10, i*9+j+9)] for i in range(8) for j in range(8)])
        N = normals(V, F); F = F if (N[:, 2].mean() > 0) else F[:, ::-1]; R = rot('z', g.uniform(0, 360))@rot('y', (0, 0, 78, 0, 176)[k]); o = np.float32([g.uniform(-.55, .55), g.uniform(-.35, .35), (0, 0, .045, 0, .1)[k]]); p.add(V@R.T+o, F, rgb(c)); p.add((V*(1.08, 1.03, 0)+(0, 0, .004))@R.T+o, F, rgb('0c0b0b')).add((V*(1.08, 1.03, 0)+(0, 0, .003))@R.T+o, F[:, ::-1], rgb('0c0b0b'))
        V2 = np.stack([.021*np.cos(np.linspace(0, 6.28, 13)[:-1]), -.075+.036*np.sin(np.linspace(0, 6.28, 13)[:-1]), np.full(12, .106)], 1); i = np.arange(1, 11); p.add(V2@R.T+o, np.stack([0*i, i, i+1], 1), rgb('050404'))
    return p
def caixas_pisadas():
    p, g = Peca(), np.random.default_rng(10)
    for k in range(6):
        w, d, h = g.uniform(.3, .46), g.uniform(.26, .4), (.06, .11, .2, .05, .3, .08)[k]; c = C_['papelao' if k % 2 else 'papelao2']; V = np.float32([(x, y, z) for z in (0, 1) for x, y in ((-w/2, -d/2), (w/2, -d/2), (w/2, d/2), (-w/2, d/2))]); V[4:, 2] = h*g.uniform(.45, 1.15, 4); V[4:, :2] *= g.uniform(.85, 1.2, (4, 1)); R = rot('z', g.uniform(0, 360)); o = np.float32([(k % 3-1)*.42+g.normal()*.05, (k//3-.5)*.44, 0])
        for f in ((0, 1, 5, 4), (1, 2, 6, 5), (2, 3, 7, 6), (3, 0, 4, 7), (4, 5, 6, 7)): p.add(V[list(f)]@R.T+o, [(0, 1, 2), (0, 2, 3)], c*g.uniform(.7, 1.05))
    return p
def pecas(): return dict(MoBemVindo=faixa_bemvindo(), MoBaloes=baloes(), MoCone=cone(), MoAcidentes=quadro_acidentes(), MoCrachas=crachas(), MoRelogio=relogio_ponto(), MoCanecas=canecas(), MoExtra=placa_extra(), MoPilha=pilha_ponto(), MoPrancheta=prancheta(), MoFita=fita(), MoEtiquetas=etiquetas(), MoInventario=placa_inventario(), MoBandeirinhas=bandeirinhas(), MoMenos50=etiqueta50(), MoMetade=faixa_metade(), MoFila=placa_fila(), MoSapatos=sapatos(), MoCaixas=caixas_pisadas())
# ---------------------------------------------------------------- cartoes do menu
def cartoes(pasta):
    W, H = 1024, 1280
    def objeto(im, w, giro=0., seed=1, r=30):       # recorte arredondado, gasto, girado e com sombra
        m = Image.new('L', im.size); ImageDraw.Draw(m).rounded_rectangle((0, 0, im.width-1, im.height-1), r, fill=255); im = gasta(im.convert('RGB'), seed).convert('RGBA'); im.putalpha(m); im = im.resize((w, w*im.height//im.width), Image.LANCZOS); return im.rotate(giro, Image.BICUBIC, True)
    def poe(b, im, x, y):
        s = Image.new('RGBA', b.size); q = Image.new('RGBA', im.size, (0, 0, 0, 255)); q.putalpha(im.getchannel('A').point(lambda v: int(v*.7))); s.paste(q, (int(x-im.width/2+14), int(y-im.height/2+22)), q); a = np.array(s); a[..., 3] = cv2.GaussianBlur(a[..., 3], (0, 0), 14); b.alpha_composite(Image.fromarray(a)); b.alpha_composite(im, (int(x-im.width/2), int(y-im.height/2))); return b
    novo = lambda: Image.new('RGBA', (W, H)); o = []
    # 0: cracha torto
    s = Image.new('RGB', (760, 980), (218, 208, 184)); d = ImageDraw.Draw(s); d.rectangle((0, 0, 760, 200), fill=VM); d.rounded_rectangle((300, 40, 460, 74), 17, fill=(20, 16, 14)); pata(d, 380, 128, 56, (236, 224, 196)); d.rectangle((110, 236, 650, 760), fill=(150, 160, 158))
    f = cv2.cvtColor(cv2.imread(str(Path(__file__).parent/'previa/retrato_fiscal.png')), cv2.COLOR_BGR2RGB); m = (np.abs(f.astype(int)-f[4, 4]).max(-1) > 22).astype(np.uint8)*255; m = cv2.morphologyEx(cv2.medianBlur(m, 5), cv2.MORPH_CLOSE, np.ones((9, 9), np.uint8)); c, _ = cv2.findContours(m, cv2.RETR_EXTERNAL, cv2.CHAIN_APPROX_NONE); m = cv2.drawContours(0*m, [max(c, key=cv2.contourArea)], -1, 255, -1)
    sil = np.full((*m.shape, 4), 0, np.uint8); sil[..., :3] = (18, 15, 15); sil[..., 3] = m; sil = Image.fromarray(sil[60:584]).resize((540, 505), Image.LANCZOS); s.paste(sil, (110, 255), sil); [d.ellipse((x-9, y-12, x+9, y+12), fill=(246, 226, 170)) for x, y in ((110+249*540/560, 255+190*505/524), (110+347*540/560, 255+221*505/524))]
    d.rectangle((110, 236, 650, 760), outline=(40, 32, 28), width=8); d.text((380, 850), 'EM TREINAMENTO', VM, cabe(d, 'EM TREINAMENTO', ANT, 110, 660), 'mm'); [d.rectangle((x, 920, x+w, 956), fill=PT) for x, w in ((120+i*17, (4, 9, 6, 12)[i*7 % 4]) for i in range(31))]
    b = novo(); q = ImageDraw.Draw(b); q.line([(330, 0), (470, 250)], (120, 18, 18, 255), 44); q.line([(760, 0), (500, 250)], (150, 24, 22, 255), 44); poe(b, objeto(s, 700, -9, 1, 46), 512, 740); q.rounded_rectangle((452, 214, 536, 372), 20, fill=(120, 124, 126, 255), outline=(40, 42, 44, 255), width=8); o.append(b)
    # 1: cartao de ponto
    b = novo(); s = cartao_ponto((760, 1140)); d = ImageDraw.Draw(s); [d.ellipse((x-19, y-19, x+19, y+19), fill=(12, 10, 10)) for x, y in ((60, 1080), (700, 1080))]; e = objeto(s, 760, 5, 2, 20); a = np.array(e); o.append(poe(b, Image.fromarray(a), 512, 640))
    # 2: prancheta
    b = novo(); pr = Image.new('RGB', (780, 1100), (92, 58, 32)); pr.paste(folha((680, 980)), (50, 90)); b = poe(b, objeto(pr, 780, -4, 3, 34), 512, 670); q = Image.new('RGBA', (420, 170)); d = ImageDraw.Draw(q); d.rounded_rectangle((20, 60, 400, 160), 20, fill=(150, 154, 156, 255), outline=(50, 52, 54, 255), width=8); d.ellipse((150, 0, 270, 110), fill=(150, 154, 156, 255), outline=(50, 52, 54, 255), width=8); d.ellipse((185, 30, 235, 80), fill=(30, 26, 24, 255)); o.append(poe(b, q.rotate(-4, Image.BICUBIC, True), 548, 130))
    # 3: etiqueta rasgada
    b = novo(); ImageDraw.Draw(b).line([(512, 0), (520, 210)], (206, 196, 170, 255), 12); e = gasta(estouro(980), 4, .8).rotate(-6, Image.BICUBIC); o.append(poe(b, e, 512, 700))
    for k, b in enumerate(o): b.resize((512, 640), Image.LANCZOS).save('%s/MenuModo%d.png' % (pasta, k))
def previa(saida, w, h, spp):
    d = Cena(); T = atlas_modos(); Cena.tex = np.ascontiguousarray(np.concatenate([cv2.resize(atlas(), (2048, 2048), interpolation=cv2.INTER_AREA), T], 1)); ps = pecas(); p = Peca().cx(0, 0, -.05, 14, 14, .05, C_['concreto']*.6).cx(0, 1.3, 0, 14, .05, 4, C_['concreto']*.5); em_cena(d, p)
    for n, x, y, z, g in (('MoBemVindo', -2.7, .6, 2.75, 0), ('MoMetade', 1.9, .6, 2.75, 0), ('MoBaloes', -4.2, 0, 0, 0), ('MoCone', -3.5, -.5, 0, 0), ('MoAcidentes', -3.4, 1.2, 1.9, 0), ('MoCrachas', -2.9, -.5, 0, 20), ('MoRelogio', -2.0, 1.1, 1.25, 0), ('MoCanecas', -2.2, -.4, 0, 0), ('MoExtra', -1.4, 1.2, 1.95, 0), ('MoPilha', -1.5, -.7, 0, 0), ('MoPrancheta', -.55, 1., 1.3, 0), ('MoFita', .1, -.6, 0, 0), ('MoEtiquetas', .55, 1.2, .0, 0), ('MoInventario', .75, 1.0, 1.75, 0), ('MoBandeirinhas', 2., .3, 2.75, 0), ('MoMenos50', 1.8, .5, 1.3, 0), ('MoFila', 3.9, .4, 0, 0), ('MoSapatos', 1.8, -.7, 0, 0), ('MoCaixas', 3.1, -.6, 0, 0)): em_cena(d, ps[n], (x, y, z), g)
    d.h = []; img = render(d, w, h, spp, (0, -7.2, 2.1), (0, .3, 1.35), 40, [(-3, -3, 3.8, .3, 30, 28, 24), (3, -3, 3.8, .3, 30, 28, 24)], sky=(.1, .1, .11, .1, .1, .1)); m = cv2.medianBlur(img, 3); img = np.where((img.max(-1) > 1.8*m.max(-1)+.04)[..., None], m, img); cv2.imwrite(saida, tone(img, 1.2)[..., ::-1])
if __name__ == '__main__':
    a = sys.argv
    if a[1] == 'cartoes': cartoes(a[2])
    elif a[1] == 'previa': previa(a[2], *map(int, a[3:6]))
    else: glb(pecas(), a[1])
