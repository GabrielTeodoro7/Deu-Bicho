"""Produtos do HappyMart: 16 marcas inventadas, modeladas e com rotulo proprio em um atlas 2048.
python3 produtos.py mostruario.png w h spp      python3 produtos.py --glb Produtos.glb"""
from guaxinim import *
import escultura as E, sys, glob, math
from PIL import Image, ImageDraw, ImageFont
CEL, GR = 512, 4; MALHA = (34, 44)       # resolucao dos sacos
def fonte(n, t): return ImageFont.truetype([f for f in glob.glob('/usr/share/fonts/**/*', recursive=True) if f.endswith('/'+n)][0], t)
# nome, frase, forma, medidas (m), fundo, faixa, texto, fonte, desenho, rodape
P_ = [
 ('XEPA!', 'sabor resto de festa', 'saco', (.12, .17), 'e6a51c', 'b5201c', 'fff3cf', 'Anton-Regular.ttf', 'pata', '45 g (30 de ar)'),
 ('SANGUE BOM', 'extrato de tomate. juro.', 'lata', (.042, .115), 'a3141a', 'f0dfb8', 'fff1d6', 'Anton-Regular.ttf', 'tomate', '340 g  tipo O+'),
 ('PUM DE OURO', 'feijao com aviso previo', 'lata', (.045, .12), '3a2417', 'd9a02c', 'ffd766', 'ArchivoBlack-Regular.ttf', 'nuvem', '400 g  abra a janela'),
 ('NAO DORMI', 'cafe extra forte demais', 'tijolo', (.09, .15, .06), '17120f', 'c8372a', 'f4ead8', 'Anton-Regular.ttf', 'olho', '500 g  tremedeira gratis'),
 ('MUGIDAO', 'leite integralmente suspeito', 'longavida', (.075, .19, .075), 'e9edf0', '2f6fb0', '1f4f86', 'ArchivoBlack-Regular.ttf', 'vaca', '1 L  a vaca sabe'),
 ('APERTO', 'sardinha em lata lotada', 'latinha', (.055, .04), 'd8b545', '1f3f63', '14263c', 'Anton-Regular.ttf', 'peixe', '125 g  cabe mais uma'),
 ('SO MAIS UM', 'biscoito que mente', 'caixa', (.13, .2, .05), 'd9622b', '5b2413', 'fff0d0', 'ComicRelief-Bold.ttf', 'biscoito', '200 g  acabou'),
 ('ADEUS, AMIGO', 'papel higienico folha triste', 'fardo', (.2, .2, .1), 'd6e3ea', '4c86a8', '2a5570', 'ComicRelief-Bold.ttf', 'rolo', '4 rolos  12 m de despedida'),
 ('ARROTO', 'refri de guarana e coragem', 'garrafa', (.047, .3), '1c6b34', 'e8d23a', 'fff8c0', 'Anton-Regular.ttf', 'bolha', '2 L  buurp'),
 ('ACORDA, BICHO!', 'cereal com barulho', 'caixa', (.17, .26, .06), '5a2a86', 'f0b92c', 'ffe27a', 'ComicRelief-Bold.ttf', 'guaxinim', '300 g  faz CRAC. cuidado.'),
 ('SOLTINHO DA SILVA', 'arroz que fugiu de casa', 'pacote', (.13, .2, .06), 'f1ece0', 'b3261e', '8a1a16', 'ArchivoBlack-Regular.ttf', 'arroz', '1 kg  procura-se'),
 ('SOME MANCHA', 'tira ate prova do crime', 'caixa', (.15, .22, .07), '1f5fa8', 'ffffff', 'ffffff', 'Anton-Regular.ttf', 'mancha', '1 kg  nao vi nada'),
 ('LAMA FINA', 'achocolatado de brejo', 'pote', (.05, .15), '6b3a1c', 'f2d9a8', 'fff0cf', 'ComicRelief-Bold.ttf', 'sapo', '400 g  sabor quintal'),
 ('ARREPENDIDA', 'pimenta com pedido de desculpa', 'garrafa', (.03, .19), 'c01f14', '1a1210', 'ffe08a', 'Anton-Regular.ttf', 'fogo', '150 ml  foi mal'),
 ('NAO E PRA VOCE', 'racao. larga isso.', 'pacote', (.18, .27, .08), '2e6b58', 'f0c23c', 'fff3c9', 'ArchivoBlack-Regular.ttf', 'osso', '1 kg  serio, larga'),
 ('SUSTO', 'gelatina que treme sozinha', 'caixinha', (.09, .075, .035), 'c22a7a', '3a0f3a', 'ffd9f0', 'Anton-Regular.ttf', 'fantasma', '20 g  buu'),
]
def cor(h, k=1.): return tuple(min(255, int(int(h[i:i+2], 16)*k)) for i in (0, 2, 4))
AC = {'NAO DORMI': 'NÃO DORMI', 'MUGIDAO': 'MUGIDÃO', 'SO MAIS UM': 'SÓ MAIS UM', 'NAO E PRA VOCE': 'NÃO É PRA VOCÊ', 'feijao com aviso previo': 'feijão com aviso prévio', 'cafe extra forte demais': 'café extra forte demais', 'tremedeira gratis': 'tremedeira grátis', 'papel higienico folha triste': 'papel higiênico folha triste', 'refri de guarana e coragem': 'refri de guaraná e coragem', 'tira ate prova do crime': 'tira até prova do crime', 'racao. larga isso.': 'ração. larga isso.', 'nao vi nada': 'não vi nada', 'serio, larga': 'sério, larga'}
def acento(s):
    for a, b in AC.items(): s = s.replace(a, b)
    return s
def desenho(d, t, x, y, r, F, X, bg):
    e = lambda a, b, w, h, c, **k: d.ellipse((x+a*r-w*r, y+b*r-h*r, x+a*r+w*r, y+b*r+h*r), fill=c, **k); pl = lambda ps, c: d.polygon([(x+a*r, y+b*r) for a, b in ps], fill=c); K = (18, 13, 12); W = (250, 246, 236); ln_ = lambda ps, c, w: d.line([(x+a*r, y+b*r) for a, b in ps], fill=c, width=max(1, int(w*r)), joint='curve')
    if t == 'pata': e(0, .3, .5, .42, F); [e(a, b, .2, .26, F) for a, b in ((-.62, -.15), (-.23, -.55), (.23, -.55), (.62, -.15))]
    elif t == 'tomate': e(0, .1, .8, .72, (214, 40, 30)); pl([(0, -.4), (-.5, -.75), (-.15, -.62), (0, -1), (.15, -.62), (.5, -.75)], (50, 120, 50)); e(-.3, 0, .14, .18, W); e(.3, 0, .14, .18, W); e(-.27, .04, .06, .08, K); e(.33, .04, .06, .08, K); ln_([(-.35, .45), (0, .6), (.35, .45)], K, .09); pl([(-.2, .53), (-.12, .75), (-.05, .58)], W); pl([(.2, .53), (.12, .75), (.05, .58)], W)
    elif t == 'nuvem': [e(a, b, q, q, (178, 205, 90)) for a, b, q in ((-.45, .1, .42), (.4, .1, .45), (0, -.2, .5), (0, .3, .45))]; e(-.22, 0, .1, .15, K); e(.22, 0, .1, .15, K); e(0, .33, .16, .1, K)
    elif t == 'olho': e(0, 0, .95, .62, W); [ln_([(math.cos(a)*.5, math.sin(a)*.3), (math.cos(a+.1)*.9, math.sin(a+.1)*.56)], (200, 40, 40), .035) for a in np.arange(0, 6.28, .42)]; e(0, 0, .4, .42, (110, 60, 25)); e(0, 0, .2, .21, K); e(-.12, -.14, .08, .08, W)
    elif t == 'vaca': e(-.72, -.25, .3, .16, K); e(.72, -.25, .3, .16, W); e(0, 0, .58, .7, W, outline=K, width=3); e(-.3, -.3, .26, .3, K); e(0, .42, .5, .32, (232, 160, 160)); e(-.18, .42, .07, .1, K); e(.18, .42, .07, .1, K); e(-.25, -.15, .13, .16, W); e(.25, -.15, .13, .16, W, outline=K, width=2); e(-.2, -.13, .06, .08, K); e(.2, -.13, .06, .08, K)
    elif t == 'peixe': [(e(-.1, q, .7, .2, (150, 178, 200)), pl([(.5, q), (.95, q-.2), (.95, q+.2)], (120, 150, 175)), e(-.55, q-.03, .08, .08, W), e(-.55, q-.03, .04, .04, K)) for q in (-.55, -.1, .35, .8)]
    elif t == 'biscoito': e(0, 0, .85, .85, (201, 140, 70)); [e(a, b, .11, .11, (72, 36, 18)) for a, b in ((-.4, -.45), (.1, -.6), (-.6, .1), (.05, .15), (-.25, .55), (.35, .5))]; [e(a, b, .24, .24, bg) for a, b in ((.75, -.55), (.88, -.2), (.5, -.82))]
    elif t == 'rolo': e(0, -.45, .6, .28, W, outline=(90, 120, 140), width=3); d.rectangle((x-.6*r, y-.45*r, x+.6*r, y+.5*r), fill=W); e(0, .5, .6, .2, W); e(0, -.45, .2, .1, (150, 120, 90)); e(-.2, .08, .07, .1, K); e(.2, .08, .07, .1, K); ln_([(-.18, .42), (0, .32), (.18, .42)], K, .06); e(-.24, .3, .05, .09, (90, 170, 220))
    elif t == 'bolha': [e(a, b, q, q, (255, 240, 150), outline=(255, 255, 255), width=3) for a, b, q in ((0, .2, .5), (-.5, -.35, .25), (.45, -.45, .3), (.05, -.75, .15))]; e(0, .3, .24, .17, K)
    elif t == 'guaxinim': pl([(-.8, -.95), (-.3, -.7), (-.75, -.2)], (90, 82, 78)); pl([(.8, -.95), (.3, -.7), (.75, -.2)], (90, 82, 78)); e(0, 0, .9, .72, (150, 140, 130)); e(-.42, 0, .42, .3, K); e(.42, 0, .42, .3, K); e(0, .35, .4, .32, W); e(-.35, -.02, .19, .21, W); e(.35, -.02, .19, .21, W); e(-.3, 0, .08, .09, K); e(.3, 0, .08, .09, K); e(0, .18, .13, .1, K); e(0, .5, .2, .15, (120, 20, 25))
    elif t == 'arroz': [d.line((x+math.cos(a*2.4)*(.2+.1*a)*r, y+math.sin(a*2.4)*(.2+.1*a)*r, x+math.cos(a*2.4)*(.2+.1*a)*r+math.cos(a)*.22*r, y+math.sin(a*2.4)*(.2+.1*a)*r+math.sin(a)*.22*r), fill=(120, 100, 70), width=int(.13*r)) for a in range(9)]
    elif t == 'mancha': pl([(math.cos(a)*(.9 if i % 2 else .5), math.sin(a)*(.8 if i % 2 else .5)) for i, a in enumerate(np.linspace(0, 6.28, 17))], (140, 16, 20)); ln_([(-.8, .8), (.8, -.8)], W, .16)
    elif t == 'sapo': e(-.42, -.5, .3, .3, (110, 150, 60)); e(.42, -.5, .3, .3, (110, 150, 60)); e(0, .05, .85, .6, (110, 150, 60)); e(-.42, -.52, .18, .18, W); e(.42, -.52, .18, .18, W); e(-.38, -.5, .08, .08, K); e(.38, -.5, .08, .08, K); ln_([(-.6, .1), (0, .35), (.6, .1)], K, .08)
    elif t == 'fogo': pl([(0, -1), (.35, -.4), (.55, -.6), (.65, .3), (.3, .85), (-.3, .85), (-.65, .3), (-.45, -.35), (-.2, -.2)], (250, 150, 30)); pl([(0, -.35), (.3, .3), (.12, .8), (-.12, .8), (-.3, .3)], (255, 230, 110)); e(-.12, .35, .06, .08, K); e(.12, .35, .06, .08, K); ln_([(-.12, .62), (0, .55), (.12, .62)], K, .05)
    elif t == 'osso': ln_([(-.5, .3), (.5, -.3)], W, .32); [e(a, b, .24, .24, W) for a, b in ((-.7, .2), (-.5, .52), (.7, -.2), (.5, -.52))]
    elif t == 'fantasma': e(0, -.2, .6, .65, W); d.rectangle((x-.6*r, y-.2*r, x+.6*r, y+.6*r), fill=W); [e(a, .6, .2, .22, W) for a in (-.4, 0, .4)]; e(-.22, -.2, .1, .15, K); e(.22, -.2, .1, .15, K); e(0, .15, .13, .2, K)
def cabe(d, s, f, t, w):
    while t > 10 and d.textlength(s, fonte(f, t)) > w: t -= 2
    return fonte(f, t)
def rotulo(i):
    nome, frase, forma, _, bg, fx, tx, fo, ic, rod = P_[i]; nome, frase, rod = map(acento, (nome, frase, rod)); S = CEL*2; im = Image.new('RGB', (S, S), cor(bg)); d = ImageDraw.Draw(im); rg = np.random.default_rng(i)
    for a in np.arange(0, 6.28, .26): d.polygon([(S/2, S*.6), (S/2+2*S*math.cos(a), S*.6+2*S*math.sin(a)), (S/2+2*S*math.cos(a+.13), S*.6+2*S*math.sin(a+.13))], fill=cor(bg, 1.12 if sum(cor(bg)) < 600 else .955))
    d.rectangle((0, S*.86, S, S), fill=cor(fx)); d.rectangle((0, 0, S, S*.035), fill=cor(fx)); d.ellipse((S*.25, S*.385, S*.75, S*.84), fill=cor(fx)); desenho(d, ic, S*.5, S*.61, S*.17, cor(bg), cor(tx), cor(fx))
    pal = nome.split(); linhas = [nome] if len(nome) < 9 else [' '.join(pal[:len(pal)//2+(len(pal) % 2 and len(pal[0]) < 4)]), ' '.join(pal[len(pal)//2+(len(pal) % 2 and len(pal[0]) < 4):])] if len(pal) > 1 else [nome]
    y = S*(.185 if len(linhas) == 1 else .108)
    for l in linhas: f = cabe(d, l, fo, int(S*(.25 if len(linhas) == 1 else .135)), S*.88); d.text((S/2+5, y+6), l, fill=cor(bg, .45), font=f, anchor='mm', stroke_width=10, stroke_fill=cor(bg, .45)); d.text((S/2, y), l, fill=cor(tx), font=f, anchor='mm', stroke_width=6, stroke_fill=cor(bg, .45)); y += S*.138
    f = cabe(d, frase, 'FiraSans-Bold.ttf', int(S*.056), S*.9); d.text((S/2, S*.335), frase, fill=cor(tx), font=f, anchor='mm', stroke_width=3, stroke_fill=cor(bg, .45)); esc = sum(cor(fx)) > 330; d.text((S/2, S*.93), rod, fill=(25, 18, 16) if esc else (250, 242, 225), font=cabe(d, rod, 'FiraSans-Bold.ttf', int(S*.062), S*.9), anchor='mm')
    a = np.asarray(im.resize((CEL, CEL), Image.LANCZOS)).astype(np.float32); g = gaussian_filter(rg.normal(size=(CEL, CEL)), 14); g /= g.std(); sj = np.clip(g-1.1, 0, 1)[..., None]; a = a*(1-.35*sj)+np.array([60, 45, 30])*.35*sj; return np.clip(a, 0, 255).astype(np.uint8)
def atlas():
    T = np.zeros((CEL*GR, CEL*GR, 3), np.uint8)
    for i in range(len(P_)): r, c = divmod(i, GR); T[r*CEL:(r+1)*CEL, c*CEL:(c+1)*CEL] = rotulo(i)
    return T
def uvc(i, u, v): r, c = divmod(i, GR); m = 2/CEL; return np.stack([(c+np.clip(u, m, 1-m))/GR, (r+np.clip(v, m, 1-m))/GR], -1).astype(np.float32)
def torno(perfil, n=28):                            # perfil [(r,z)]; frente (-Y) no meio do rotulo
    th = np.linspace(-np.pi, np.pi, n+1); V = np.concatenate([np.stack([r*np.sin(th), -r*np.cos(th), 0*th+z], 1) for r, z in perfil]).astype(np.float32); F = []
    for a in range(len(perfil)-1): j = np.arange(n); F += [np.stack([a*(n+1)+j, a*(n+1)+j+1, (a+1)*(n+1)+j+1], 1), np.stack([a*(n+1)+j, (a+1)*(n+1)+j+1, (a+1)*(n+1)+j], 1)]
    return V, np.concatenate(F), th
def cilindro(i, perfil, z0, z1, mat, cz, volta=2.):  # parte com rotulo + partes lisas
    V, F, th = torno(perfil); z = V[:, 2]; t = np.arctan2(V[:, 0], -V[:, 1]); t[np.arange(len(V)) % 29 == 28] = np.pi; t[np.arange(len(V)) % 29 == 0] = -np.pi; u = (t/(2*np.pi)*volta+.5) % 1.00001; return V, F
def modelo(i):
    """devolve lista (V, F, uv ou None, cor, material, N ou None)"""
    nome, _, forma, md, bg, fx, tx, *_ = P_[i]; W1 = np.float32([1, 1, 1]); al = srgb('aab0b6'); out = []
    def faixa(r, z0, z1, mat, bomb=0., n=36):        # rotulo impresso duas vezes na volta
        for lado in (0, 1):
            th = np.linspace(-np.pi/2, np.pi/2, n//2+1)+lado*np.pi; zs = np.linspace(z0, z1, 6); V = np.concatenate([np.stack([(r+bomb*np.sin(np.pi*(z-z0)/(z1-z0)))*np.sin(th), -(r+bomb*np.sin(np.pi*(z-z0)/(z1-z0)))*np.cos(th), 0*th+z], 1) for z in zs]); uv = np.concatenate([uvc(i, np.linspace(0, 1, len(th)), 0*th+1-(z-z0)/(z1-z0)) for z in zs]); m = len(th); F = []
            for a in range(5): j = np.arange(m-1); F += [np.stack([a*m+j, a*m+j+1, (a+1)*m+j+1], 1), np.stack([a*m+j, (a+1)*m+j+1, (a+1)*m+j], 1)]
            N = V*A(1, 1, 0); out.append((V, np.concatenate(F), uv, W1, mat, un(N)))
    def liso(perfil, c, mat): V, F, _ = torno(perfil); out.append((V, F, None, c, mat, None))
    def cx(w, h, p, mat, chanfro=.0016, topo=None):   # caixa de papelao: frente e verso com rotulo, laterais com a cor
        b = chanfro
        for s in (1, -1): V = np.array([(-w/2+b, -p/2, b), (w/2-b, -p/2, b), (w/2-b, -p/2, h-b), (-w/2+b, -p/2, h-b)], np.float32)*A(s, s, 1); out.append((V, np.array([(0, 1, 2), (0, 2, 3)]), uvc(i, np.array([0, 1, 1, 0.]), np.array([1, 1, 0, 0.])), W1, mat, None))
        x, y = w/2, p/2; anel = lambda dx, dy, z: [(-x+dx, -y+dy, z), (x-dx, -y+dy, z), (x-dx, y-dy, z), (-x+dx, y-dy, z)]; Vs = []; 
        q = lambda a, c, d, e, k: out.append((np.array([a, c, d, e], np.float32), np.array([(0, 1, 2), (0, 2, 3)]), None, k, mat, None)); c1, c2 = srgb(bg)*.9, srgb(fx)
        for s in (1, -1): q((s*x, -s*(y-b), b), (s*x, s*(y-b), b), (s*x, s*(y-b), h*.14), (s*x, -s*(y-b), h*.14), c2); q((s*x, -s*(y-b), h*.14), (s*x, s*(y-b), h*.14), (s*x, s*(y-b), h-b), (s*x, -s*(y-b), h-b), c1)
        T_ = c1 if topo is None else topo; q((-x+b, -y+b, h), (x-b, -y+b, h), (x-b, y-b, h), (-x+b, y-b, h), T_); q((-x+b, y-b, 0), (x-b, y-b, 0), (x-b, -y+b, 0), (-x+b, -y+b, 0), c2)
        for s in (1, -1):                            # chanfros
            for sy in (1, -1): q((s*(x-b), sy*y, b), (s*x, sy*(y-b), b), (s*x, sy*(y-b), h-b), (s*(x-b), sy*y, h-b), c1*.8)
            q((-x+b, s*y, h-b), (x-b, s*y, h-b), (x-b, s*(y-b), h), (-x+b, s*(y-b), h), c1*.8); q((s*x, -y+b, h-b), (s*x, y-b, h-b), (s*(x-b), y-b, h), (s*(x-b), -y+b, h), c1*.8)
    def almofada(w, h, p, solda=.011, sy=1.8):           # saco e pacote: duas chapas infladas com vincos
        n, m = MALHA; g, t = np.meshgrid(np.linspace(-1, 1, n), np.linspace(-1, 1, m)); e = np.clip(1-np.abs(g)**sy, 0, 1)**.55*np.clip(1-np.abs(t/(1-2*solda/h))**(sy*1.5), 0, 1)**.55
        for s in (1, -1):
            B = np.stack([g*3+i, t*4, 0*g+s*2], -1).astype(np.float32); vin = 1+.09*noise(B.reshape(-1, 3), 9).reshape(g.shape)+.1*np.sin(g*26+t*3)*np.clip(np.abs(t)*2.2-1, 0, 1); x = g*w/2*(1-.05*e); y = -s*(e*p/2*vin+.0007); z = h/2+t*h/2+.0012*np.sin(g*60)*(np.abs(t) > .985); V = np.stack([x, y, z], -1).reshape(-1, 3); a = np.arange((m-1)*n).reshape(m-1, n)[:, :-1].ravel(); F = np.concatenate([np.stack([a, a+1, a+n+1], 1), np.stack([a, a+n+1, a+n], 1)]); F = F if s == 1 else F[:, ::-1]
            out.append((V.astype(np.float32), F, uvc(i, (.5+s*g/2).ravel(), (.5-t/2).ravel()), W1, 'lata', None))
    if forma == 'lata': r, h = md; faixa(r, .006, h-.006, 'papel'); liso([(0, .001), (r*.9, .001), (r+.0012, 0), (r+.0016, .003), (r, .006)], al, 'metal'); liso([(r, h-.006), (r+.0016, h-.003), (r+.0012, h), (r*.93, h-.0005), (r*.91, h-.0035), (r*.6, h-.0035), (r*.58, h-.0028), (0, h-.0028)], al, 'metal')
    elif forma == 'latinha': cx(md[0]*2, md[1], md[0]*1.3, 'lata', .004, al); V, F = box_mesh((0, -.008, md[1]+.0012), (.009, .013, .001)); out.append((V, F, None, al, 'metal', None))
    elif forma in ('caixa', 'caixinha'): cx(*md, 'papel')
    elif forma == 'tijolo': cx(*md, 'lata', .005); V, F = box_mesh((0, 0, md[1]+.006), (md[0]*.46, .004, .0065)); out.append((V, F, None, srgb(fx), 'lata', None))
    elif forma == 'longavida':
        w, h, p = md; cx(w, h*.86, p, 'papel', .002); V = np.array([(-w/2, -p/2, h*.86), (w/2, -p/2, h*.86), (w/2, p/2, h*.86), (-w/2, p/2, h*.86), (-w/2, 0, h), (w/2, 0, h)], np.float32); f = [(0, 1, 5), (0, 5, 4), (2, 3, 4), (2, 4, 5), (1, 2, 5), (3, 0, 4)]; out.append((V[np.array(f)].reshape(-1, 3), np.arange(18).reshape(6, 3), None, srgb(fx), 'papel', None)); V, F = box_mesh((0, 0, h+.007), (w/2, .0015, .009)); out.append((V, F, None, srgb(bg)*.85, 'papel', None)); V, F, _ = torno([(.011, 0), (.011, .009), (.009, .011), (0, .011)], 16); out.append((V@rot('x', 0)+A(0, -p/4, h*.93), F, None, srgb('c22a22'), 'plastico', None))
    elif forma == 'saco': almofada(*md, .055)
    elif forma == 'pacote': almofada(*md, .008, 3.2)
    elif forma == 'pote': r, h = md; faixa(r, .012, h*.8, 'plastico'); liso([(0, 0), (r*.92, 0), (r, .012)], srgb(bg), 'plastico'); liso([(r, h*.8), (r*.94, h*.84), (r*1.02, h*.845), (r*1.02, h*.985), (r*.97, h), (0, h)], srgb(fx), 'plastico')
    elif forma == 'garrafa':
        r, h = md; vid = srgb(bg)*.55; liso([(0, .004), (r*.8, 0), (r, .012), (r*.985, h*.2)], vid, 'molhado'); faixa(r*1.005, h*.2, h*.56, 'papel'); liso([(r*.985, h*.56), (r*1.0, h*.62), (r*.85, h*.74), (r*.36, h*.88), (r*.34, h*.93)], vid, 'molhado'); liso([(r*.42, h*.925), (r*.42, h*.99), (r*.36, h), (0, h)], srgb(fx), 'plastico')
    elif forma == 'fardo':
        w, h, p = md
        for a in (-1, 1):
            for b in (0, 1): V, F, _ = torno([(.012, 0), (.012, 0), (w/4-.004, 0), (w/4-.001, .003), (w/4-.001, h/2-.004), (w/4-.004, h/2-.001), (.014, h/2-.001), (.013, .01)], 24); out.append((V+A(a*w/4, .012, b*h/2), F, None, srgb('e8e4da'), 'papel', None))
        g, t = np.meshgrid(np.linspace(-1, 1, 25), np.linspace(-1, 1, 9)); x = g*w/2; y = -(np.sqrt(np.clip((w/4)**2-np.maximum(np.abs(x)-w/4, 0)**2, 0, None))+.0015)+.012; V = np.stack([x, y, h/2+t*h*.36], -1).reshape(-1, 3).astype(np.float32); a = np.arange(8*25).reshape(8, 25)[:, :-1].ravel(); out.append((V, np.concatenate([np.stack([a, a+1, a+26], 1), np.stack([a, a+26, a+25], 1)]), uvc(i, (.5+g/2).ravel(), (.5-t/2).ravel()), W1, 'plastico', None))
    return out
def largura(i): f, m = P_[i][2], P_[i][3]; return 2*m[0]+.004 if f in ('lata', 'pote', 'garrafa', 'latinha') else m[0]+.004
def altura(i): return P_[i][3][1]
def fundo(i): f, m = P_[i][2], P_[i][3]; return 2*m[0] if f in ('lata', 'pote', 'garrafa') else m[0]*1.3 if f == 'latinha' else m[2] if len(m) > 2 else .055
class Lote:                                        # junta instancias por material para o tracador
    def __init__(s): s.m = [modelo(i) for i in range(len(P_))]; s.b = {}
    def por(s, i, pos, yaw=0., k=1.):
        R = rot('z', yaw).astype(np.float32)
        for V, F, uv, c, mat, N in s.m[i]:
            N = normals(V, F) if N is None else N; b = s.b.setdefault((mat, uv is not None), []); b.append((V@R.T*k+A(*pos), F, N@R.T, np.broadcast_to(c, V.shape), uv))
    def fechar(s, c):
        for (mat, t), l in s.b.items():
            o = np.cumsum([0]+[len(x[0]) for x in l[:-1]]); c.add('Produtos_'+mat, np.concatenate([x[0] for x in l]), np.concatenate([x[1]+q for x, q in zip(l, o)]), np.concatenate([x[3] for x in l]), mat, np.concatenate([x[2] for x in l]), np.concatenate([x[4] for x in l]) if t else None)
        c.tex = atlas()
def gondola(c, lote, x, lado, rng, y0, y1):          # lado -1: esquerda (frente vira para +X)
    prof = .42; f = x-lado*prof/2; zs = (.08, .47, .86, 1.25, 1.64, 2.03); yaw = 90 if lado < 0 else -90
    est = [box_mesh((x, (y0+y1)/2, z), (prof/2, (y1-y0)/2, .012)) for z in zs]+[box_mesh((x+lado*prof/2, (y0+y1)/2, 1.05), (.012, (y1-y0)/2, 1.05))]+[box_mesh((x+lado*(prof/2-.03), y, 1.05), (.02, .02, 1.05)) for y in np.arange(y0, y1, .95)]; c.add('Estante', *join(est), srgb('3a4048'), 'plastico')
    c.add('Trilho', *join([box_mesh((f, (y0+y1)/2, z), (.006, (y1-y0)/2, .02)) for z in zs[:5]]), srgb('7c1a1c'), 'plastico'); c.add('Etiqueta', *join([box_mesh((f-lado*.007, y, z), (.002, .03, .014)) for z in zs[:5] for y in np.arange(y0+.1, y1, .27)]), srgb('d8b45a'), 'papel')
    for z in zs[:5]:
        y = y0+.04; ult = -1
        while y < y1-.2:
            i = int(rng.integers(len(P_))); 
            if i == ult: continue
            ult = i; w = largura(i); d = fundo(i); n = int(rng.integers(2, max(3, int(.5/w))+1)); pilha = max(1, min(int(.34/altura(i)), 3 if P_[i][2] in ('lata', 'latinha', 'caixinha') else 1))
            for a in range(n):
                y += w
                if rng.random() < .1: continue
                for e in range(rng.integers(1, pilha+1)):
                    for g in range(2 if y < 3 else 1): lote.por(i, (f+lado*(.02+d/2+g*(d+.01)+rng.uniform(0, .012)), y-w/2, z+.012+e*altura(i)), yaw+rng.normal()*4)
            y += .015
if __name__ == '__main__':
    import cv2
    if sys.argv[1] == '--glb':
        import exportar as X
        T = atlas(); ok, png = cv2.imencode('.png', T[..., ::-1])
        pc = []
        for i in range(len(P_)):                     # um arquivo so, atlas compartilhado; cada produto deslocado 0,3 m
            for k, (V, F, uv, c, mat, N) in enumerate(modelo(i)): pc.append(('%s_%d' % (''.join(ch for ch in P_[i][0].title() if ch.isalnum()), k), V+A(i*.3, 0, 0), F, normals(V, F) if N is None else N, np.broadcast_to(c, V.shape), mat, uv))
        X.glb(pc, sys.argv[2], png.tobytes())
        sys.exit()
    out, w, h, spp = sys.argv[1], *map(int, sys.argv[2:5]); c = Cena(); l = Lote(); rng = np.random.default_rng(3); xs = 0
    for linha, z in ((range(8, 16), .012), (range(0, 8), .39)):
        tot = sum(largura(i)+.028 for i in linha); x = -tot/2
        for i in linha: x += (largura(i)+.028)/2; l.por(i, (x, 0, z), float(rng.normal()*5)); x += (largura(i)+.028)/2
    l.fechar(c); c.add('Tabua', *join([box_mesh((0, .08, z), (.75, .17, .012)) for z in (0, .378)]), srgb('30343b'), 'plastico'); c.add('Costas', *box_mesh((0, .26, .4), (.9, .01, .6)), srgb('231a1e'), 'papel'); c.add('Tr', *join([box_mesh((0, -.095, z), (.75, .005, .018)) for z in (0, .378)]), srgb('7c1a1c'), 'plastico')
    img = render(c, w, h, spp, (0, -2.6, .42), (0, 0, .335), 17.2, [(-.7, -1.6, 1.4, .25, 4.6, 4.2, 3.7), (1., -1.2, .9, .2, 1.9, .5, .4), (-1.1, -.6, .5, .2, .3, .55, 1.1)], sky=(.03, .03, .035, 0, 0, 0)); cv2.imwrite(out, tone(img, 1.2)[..., ::-1])
