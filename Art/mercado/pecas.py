"""Pecas da loja grande (Content/Python/mercado.py monta): metros, frente em -Y, base em z 0, medida da pegada no comentario.
python3 pecas.py Mercado.glb        python3 pecas.py previa saida.jpg [Nome ...]"""
import sys
from pathlib import Path
sys.path.insert(0, str(Path(__file__).resolve().parents[1]/'guaxinim'))
import loja as L
from loja import *
from toca import bl, fio, tr_, rgb
from escultura import *
VERDE, AMARELO, VERM, ROXO, AZUL, TURQ = (srgb(k) for k in ('3fae2a', 'e0a81c', 'b3161c', '7a2fc0', '2f7fd0', '1f8a86')); TIJ, INOX, ESC, MAD, FERRO = srgb('7a4a34'), srgb('8b9299'), srgb('15171b'), srgb('6b4526'), srgb('3a4048')
luz = lambda r, g, b, k=1.: np.float32([r, g, b])*k
NOMES = ['DOCAS', 'ESTOQUE', 'CÂMARA FRIA', 'AÇOUGUE', 'SALA DO FISCAL', 'SERVIÇO', 'PADARIA', 'HORTIFRÚTI', 'MERCEARIA', 'PLANETA ERVILHA', 'BEBIDAS', 'FLIPERAMA', 'BRINQUEDOS', 'CAFETERIA', '07', 'DEVOLUÇÕES', 'SAÍDA', 'PASSARELA OESTE', 'SEGURANÇA', 'PONTE NORTE', 'CASA DE MÁQUINAS', 'DUTOS', 'PASSARELA SUL', 'MIRANTE', 'BOMBAS', 'FILTROS', 'GERADOR', 'DRENAGEM', 'CISTERNA', 'ESTEIRAS', 'TRIAGEM', 'GALERIA']
FUNDO = ['8a5520', '7a4a14', '12506e', '6d1014', '7a0c0c', '2c3a46', '8a4a10', '2f6a1c', '8a5a10', '2f7a1c', '125a7a', '52207a', '8a2a5a', '6a3f1c', 'b3141a', '2f3f8a', '1c5a34', '1c4a40', '0f5a3a', '1c4a5a', '4a2a6a', '34306a', '7a5510', '3f6a1c', '0f5a55', '1c4a66', '8a5a10', '0f6a60', '1c4a6a', '7a4a1c', '4a2f7a', 'a3141a']
AVISOS = ['LEVE 3, DEVOLVA 4', 'PÃO DE ONTEM, HOJE', 'PROIBIDO RIR NO CORREDOR 5', 'NADA COM 50% OFF', 'O CLIENTE TEM SEMPRE MEDO', 'ERVILHA EXTRA P', 'CARNE DE QUÊ? ADIVINHE', 'FRIO? RECLAME LÁ FORA', 'SE VIR O FISCAL, CORRA', 'LIMPEZA NO CORREDOR 7. SOCORRO', 'PREÇO: SUA ALMA (OU R$ 2)', 'SORRIA', 'FILA ÚNICA PARA O FIM', 'VOLTE SEMPRE. SÉRIO.', 'NÃO ALIMENTE O ESTAGIÁRIO', 'PROMOÇÃO DA MADRUGADA', 'R$ 1,99', 'R$ 4,44', 'R$ 0,07', 'R$ 6,66', 'PAGUE 2, LEVE 1', 'SÓ HOJE (DESDE 1998)', 'GELO SABOR GELO', 'MELANCIA COM DEFEITO', 'PROCURA-SE: CHONKY', 'FUNCIONÁRIO DO MÊS: ELE', 'DEVOLUÇÕES: NÃO', 'FICHA GRÁTIS (MENTIRA)', 'BRINQUEDO SEM DONO', 'ÁGUA IMPRÓPRIA PARA TUDO', 'NÃO PUXE A ALAVANCA', '0 DIAS SEM ACIDENTES']
CARTAZ = ['b5201c', 'd8b545', 'c8bfa4', '1c5a34']
def placas():                                      # atlas proprio: 4 x 16. Esquerda, setores; direita, avisos da casa
    T = Image.new('RGB', (4096, 4096)); d = ImageDraw.Draw(T)
    for i, t in enumerate(AVISOS): x, y = 2048+i % 2*1024, i//2*256; f = CARTAZ[i % 4]; esc = i % 4 in (1, 2); d.rectangle((x, y, x+1023, y+255), fill=cor(f)); d.rectangle((x+12, y+12, x+1011, y+243), outline=(20, 14, 12) if esc else (255, 236, 190), width=8); d.text((x+512, y+128), t, fill=(120, 14, 12) if i % 4 == 2 else (18, 13, 11) if esc else (255, 236, 170), font=cabe(d, t, 'Anton-Regular.ttf', 170, 930), anchor='mm')
    for i, (t, f) in enumerate(zip(NOMES, FUNDO)): x, y = i % 2*1024, i//2*256; d.rectangle((x, y, x+1023, y+255), fill=cor(f)); d.rectangle((x+14, y+14, x+1009, y+241), outline=(240, 224, 190), width=6); d.text((x+512, y+128), t, fill=(255, 244, 214), font=cabe(d, t, 'Anton-Regular.ttf', 200, 940), anchor='mm')
    return np.asarray(T)
L.placas = placas
def chapa(p, i, x, y, z, w, h, yaw=0, verso=False):      # i de 32 em diante: avisos
    for k in (0, 180) if verso else (0,):
        R = rot('z', yaw+k).astype(np.float32); r, c = divmod(i % 32, 2); u, v = c/4+.5*(i > 31), r/16; p.add(np.float32([(-w/2, -.045, 0), (w/2, -.045, 0), (w/2, -.045, h), (-w/2, -.045, h)])@R.T+np.float32([x, y, z]), [(0, 1, 2), (0, 2, 3)], m='placa', uv=np.float32([(u+.001, v+.0615), (u+.249, v+.0615), (u+.249, v+.001), (u+.001, v+.001)]))
    return p
def aerea(i): p = Peca(); bl(p, (0, 0, .5), (3.7, .07, 1.0), ESC); chapa(p, i, 0, 0, .04, 3.6, .92, verso=True); [p.rolo((s*1.5, 0, 1), (s*1.5, 0, 3.2), .012, 'aco', n=5) for s in (-1, 1)]; return p
def bola(p, c, r, cor_, n=10, m='cor', ach=1.): t = np.linspace(-np.pi/2, np.pi/2, max(5, n//2+2)); return tr_(p, [(max(r*np.cos(a), 0), r*ach*np.sin(a)) for a in t], c, cor_, n, m)
def corta(p, z0):                                   # so o que fica acima de z0
    q = Peca()
    for m, l in p.b.items():
        for V, F, N, C, u in l:
            k = V[F][:, :, 2].min(1) > z0
            if k.any(): q.add(V, F[k], C, m, u, N)
    return q
# ---------------------------------------------------------------- vaos baixos: 2 x 2 m, passa-se em Y; 92 cm livres
def fundo_vao(p, z=.92): p.cx(0, 0, z, 1.98, 1.92, .06, ESC); [p.cx(0, s*.955, z-.035, 1.7, .02, .03, luz(.25, 1, .35, .55), 'luz') for s in (-1, 1)]; [bl(p, (s*.95, 0, z/2), (.07, 1.86, z), ESC) for s in (-1, 1)]; [p.cx(s*.70, 0, .003, .035, 1.7, .003, luz(.2, .9, .3, .20), 'luz') for s in (-1, 1)]; return p
def gondola_vao(): return fundo_vao(corta(L.rack(41, True), .95))
def geladeira2():                                   # duas geladeiras de costas: 2 x 2 m
    p = Peca()
    for y, g in ((-.48, 0), (.48, 180)):
        R = rot('z', g).astype(np.float32); [p.add(V@R.T+np.float32([0, y, 0]), F, C, m, u, N@R.T) for m, l in L.geladeira().b.items() if m != 'placa' for V, F, N, C, u in l]      # a testeira usa o atlas da Loja
    return bl(p, (0, 0, 2.53), (2, 1.9, .22), AZUL*.5)
def bebida_vao(): return fundo_vao(corta(geladeira2(), .95))
def mesa_baixa(pao):                                # 2 x 2 m, tampo a 92 cm, quatro pes nos cantos
    p = Peca(); bl(p, (0, 0, .965), (1.94, 1.7, .09), MAD*1.2 if pao else srgb('3a2a22'), None, .02); [bl(p, (s*.90, t*.78, .46), (.09, .09, .92), MAD*.7) for s in (-1, 1) for t in (-1, 1)]; [p.cx(0, t*.86, .885, 1.6, .015, .03, luz(.25, 1, .35, .5), 'luz') for t in (-1, 1)]; g = np.random.default_rng(3)
    if pao:
        for x in (-.6, 0, .6):
            bl(p, (x, 0, 1.06), (.5, 1.1, .10), srgb('9a6a34'), None, .02)
            for y in np.arange(-.42, .5, .17): fio(p, [(x-.19, y, 1.15), (x, y, 1.18), (x+.19, y, 1.15)], [.03, .055, .03], srgb('c07a30')*g.uniform(.8, 1.15), 7)
    else: bl(p, (-.35, .1, 1.03), (.7, .5, .03), srgb('d8d0b8')); bl(p, (.5, .2, 1.2), (.5, .06, .34), ESC); p.cx(.5, .165, 1.05, .46, .005, .28, luz(.2, .9, .5, .35), 'luz'); p.rolo((-.75, .4, 1.01), (-.75, .4, 1.35), .02, 'aco'); bl(p, (-.68, .3, 1.38), (.3, .14, .08), VERM); p.cx(-.68, .3, 1.33, .22, .1, .01, luz(1, .4, .2, .6), 'luz')
    return p
# ---------------------------------------------------------------- padaria e hortifruti
def forno():                                        # 4 x 4 m
    p, g = Peca(), np.random.default_rng(2); bl(p, (0, .3, 1.6), (3.9, 3.3, 3.2), TIJ*.8, None, .05); bl(p, (0, .3, 3.3), (4., 3.5, .25), srgb('4b3a30'), None, .04); bl(p, (0, .5, 5.1), (1.2, 1.2, 3.6), TIJ*.7, None, .03)
    for z in np.arange(.12, 3.1, .26):
        for x in np.arange(-1.85, 1.9, .42): bl(p, (x+(.21 if int(z*10) % 2 else 0), -1.37, z), (.38, .07, .22), TIJ*g.uniform(.65, 1.25), None, .02) if abs(x) > 1.05 or z > 2.3 else 0
    t = np.linspace(0, np.pi, 13); [bl(p, (1.12*np.cos(a), -1.42, 1.05+1.12*np.sin(a)), (.26, .22, .34), srgb('9a8a74')*g.uniform(.8, 1.1), rot('y', 90-np.degrees(a)), .03) for a in t]; bl(p, (0, -1.35, .55), (2.6, .5, .9), srgb('6a5a4c')); p.cx(0, -1.30, 1.0, 2.0, .02, 1.0, luz(1, .30, .04, .55), 'luz')
    for k in range(9): x = g.uniform(-.8, .8); h = g.uniform(.4, .85); p.rolo((x, -1.36, 1.0), (x+g.normal()*.06, -1.36, 1.0+h), .13, luz(1, .55, .12, .9), 'luz', n=6, r2=.005)
    return p
def toldo(c):                                       # 4 m de largura, avanca 1,3 m para a frente
    p = Peca(); n = 10
    for i in range(n): x0, x1 = -2+4*i/n, -2+4*(i+1)/n; k = c if i % 2 else srgb('e8dfc8'); V = np.float32([(x0, 0, .7), (x1, 0, .7), (x1, -1.3, .1), (x0, -1.3, .1), (x1, -1.32, -.18), (x0, -1.32, -.18)]); p.add(np.r_[V, V], np.array([(3, 2, 1), (3, 1, 0), (5, 4, 2), (5, 2, 3), (6, 7, 8), (6, 8, 9), (9, 8, 10), (9, 10, 11)]), k)
    [p.rolo((s*1.95, 0, .7), (s*1.95, -1.3, .1), .025, 'aco', n=6) for s in (-1, 1)]; return p
def banca():                                        # 2 x 4 m, comprida em Y: caixotes inclinados dos dois lados
    p, g = Peca(), np.random.default_rng(5); bl(p, (0, 0, .4), (1.7, 3.8, .8), MAD*.8); K = [srgb(k) for k in ('d8741c', '6aa02a', '7a2a6a', 'c02a1c', 'e0b41c', '3f7a24')]
    for s in (-1, 1):
        for i, y in enumerate((-1.4, -.47, .47, 1.4)):
            k = K[int(g.integers(6))]; R = rot('y', -s*-18); bl(p, (s*.45, y, .93), (.85, .88, .22), srgb('8a6238'), R, .015)
            for a in np.linspace(-.3, .3, 4):
                for b in np.linspace(-.32, .32, 4): q = R@A(a+g.normal()*.02, 0, .15); bola(p, (s*.45+q[0], y+b+g.normal()*.02, .93+q[2]), g.uniform(.085, .12), k*g.uniform(.7, 1.2), 7)
    for y in (-1.85, 1.85): p.rolo((0, y, .8), (0, y, 2.5), .04, MAD, n=6)
    return p
def planta():                                       # 4 x 2 m
    p, g = Peca(), np.random.default_rng(7); bl(p, (0, 0, .35), (3.8, 1.7, .7), srgb('4a3222'), None, .05); bl(p, (0, 0, .72), (3.6, 1.5, .06), srgb('1c1610'))
    for _ in range(46):
        x, y = g.uniform(-1.6, 1.6), g.uniform(-.55, .55); a = g.uniform(0, 6.28); h = g.uniform(.7, 1.7); l = g.uniform(.3, .75); w = .10; c = srgb('2f6a24')*g.uniform(.5, 1.3); d = A(np.cos(a), np.sin(a), 0); e = A(-np.sin(a), np.cos(a), 0)*w; b = A(x, y, .72); m = b+d*l*.5+A(0, 0, h*.8); f = b+d*l+A(0, 0, h*.62); V = np.float32([b, m-e, m+e, f]); p.add(np.r_[V, V], [(0, 1, 2), (1, 3, 2), (4, 6, 5), (5, 6, 7)], c)
    return p
# ---------------------------------------------------------------- centro
def pedestal():                                     # 8 x 8 m sem as quinas
    p = Peca(); tr_(p, [(0, .55), (2.6, .55), (2.75, .5), (2.8, .2), (3.3, .2), (3.35, 0)], (0, 0, 0), [srgb('2a3a2a'), srgb('2a3a2a'), srgb('3a4a3a'), srgb('3a4a3a'), srgb('20261f'), srgb('20261f')], 28); tr_(p, [(2.82, .30), (2.84, .30), (2.84, .36), (2.82, .36)], (0, 0, 0), luz(.3, 1, .15, .5), 28, 'luz')
    for a in range(8):
        R = rot('z', 45*a+22.5); bl(p, R@A(0, -3.45, .42), (1.7, .5, .09), MAD*1.3, R, .02); [bl(p, R@A(s*.7, -3.45, .19), (.09, .4, .38), FERRO, R) for s in (-1, 1)]
    return p
def planeta():                                      # centro na origem: a ervilha de 6,4 m, com cara, folha e anel
    p = Peca(); r = 3.2; V, F = sculpt(lambda q: sph(q, (0, 0, 0), r)-.02*noise(q, .8), (-3.4,)*3, (3.4,)*3, .17); c = mix(luz(.10, .33, .022), luz(.035, .16, .008), sm(-1.8, 2.6, -V[:, 2]+.5*noise(V, .5)+1.4*(V[:, 1] > 0)*V[:, 1]/r)); p.add(V, F, c, 'luz', N=un(V))
    f = lambda a, b, d=1.: A(np.sin(np.radians(a))*np.cos(np.radians(b)), -np.cos(np.radians(a))*np.cos(np.radians(b)), np.sin(np.radians(b)))*r*d
    for s in (-1, 1): bola(p, f(s*19, 27, .90), .70, luz(1, 1, .95, .55), 20, 'luz'); bola(p, f(s*16, 28, 1.04), .40, srgb('10150c'), 16); bola(p, f(s*12, 33, 1.155), .12, luz(1, 1, 1, .5), 8, 'luz'); fio(p, [f(s*a, b, 1.03) for a, b in ((7, 52), (18, 55), (30, 47))], .08, srgb('2a5a10'), 7)
    m = [f(a, 4-24*(1-(a/24)**2)**.5, 1.02) for a in np.linspace(-24, 24, 15)]; fio(p, m, .07, srgb('5a1410'), 7); T = [f(a, 4, 1.02) for a in np.linspace(-24, 24, 15)]; W = np.float32(m+T); i = np.arange(14); p.add(W, np.r_[np.stack([i, i+1, i+16], 1), np.stack([i, i+16, i+15], 1)], luz(.75, .05, .04, .5), 'luz')
    fio(p, [(0, 0, 3.1), (.1, 0, 3.6), (.45, 0, 3.95)], [.16, .12, .06], srgb('3f7a1c'), 8); V, F = sculpt(lambda q: ell(q, (.95, 0, 3.75), (.75, .34, .10), rot('y', 25)), (0, -.5, 3.1), (1.9, .5, 4.4), .09); p.add(V, F, luz(.10, .42, .03, .8), 'luz')
    for l in p.b.values(): l[:] = [(V@rot('x', 15).T.astype(np.float32), F, N@rot('x', 15).T, C, u) for V, F, N, C, u in l]      # olha para baixo, para quem entra
    return p
def anel():
    p = Peca(); R = rot('x', 16)@rot('y', 10)
    for r0, r1, c in ((4.05, 4.75, luz(1, .72, .10, .42)), (4.85, 5.0, luz(1, .85, .3, .6))): t = np.linspace(0, 2*np.pi, 65)[:-1]; j = (np.arange(64)+1) % 64; i = np.arange(64); q = lambda rr, z: np.stack([rr*np.cos(t), rr*np.sin(t), 0*t+z], 1)@R.T; [p.add(np.float32(np.r_[q(r0, z), q(r1, z)]), (np.r_[np.stack([i, i+64, j+64], 1), np.stack([i, j+64, j], 1)])[:, ::(1 if z > 0 else -1)], c, 'luz') for z in (.05, -.05)]
    return p
# ---------------------------------------------------------------- fliperama, brinquedos, caixas, cafe
def arcade():                                       # 2 x 2 m, dois gabinetes de costas
    p = Peca()
    for g in (0, 180):
        R = rot('z', g).astype(np.float32); q = Peca()
        for x, c in ((-.48, ROXO), (.48, srgb('c02a8a') if g else srgb('2a5ac0'))):
            bl(q, (x, -.42, .55), (.82, .78, 1.1), ESC); bl(q, (x, -.30, 1.45), (.82, .55, .75), c*.5); q.add(np.float32([(x-.32, -.60, 1.15), (x+.32, -.60, 1.15), (x+.32, -.585, 1.70), (x-.32, -.585, 1.70)]), [(0, 1, 2), (0, 2, 3)], mix(c, luz(1, 1, 1), np.float32([.25])[:, None])[0]*.5, 'luz'); bl(q, (x, -.42, 1.95), (.86, .65, .28), c); q.cx(x, -.755, 1.85, .74, .01, .2, c*1.1, 'luz'); bl(q, (x, -.80, 1.05), (.78, .26, .08), c*.8, rot('x', 12)); q.rolo((x-.2, -.82, 1.08), (x-.2, -.84, 1.2), .012, 'aco').rolo((x+.1, -.84, 1.08), (x+.1, -.845, 1.11), .03, VERM); bola(q, (x-.2, -.84, 1.22), .035, VERM, 8); [q.cx(x+s*.415, -.42, .1, .012, .012, 1.9, c, 'luz') for s in (-1, 1)]
        [p.add(V@R.T, F, C, m, u, N@R.T) for m, l in q.b.items() for V, F, N, C, u in l]
    return p
def urso(p, c, k, cor_): f = lambda x, y, z, r, cc=None: bola(p, A(*c)+A(x, y, z)*k, r*k, cor_ if cc is None else cc, 14); f(0, 0, .42, .40); f(0, -.04, 1.0, .32); [f(s*.24, 0, 1.24, .11) for s in (-1, 1)]; [f(s*.38, -.12, .55, .16) for s in (-1, 1)]; [f(s*.24, -.36, .16, .18) for s in (-1, 1)]; f(0, -.30, .94, .13, srgb('e0c8a0')); f(0, -.42, .98, .04, ESC); [f(s*.11, -.32, 1.08, .035, ESC) for s in (-1, 1)]; return p
def brinquedo():                                    # 2 x 4 m, ilha redonda com urso, foguete e caixas
    p, g = Peca(), np.random.default_rng(8); tr_(p, [(.95, 0), (.95, .75), (.9, .8), (0, .8)], (0, -.95, 0), [ROXO*.6, ROXO, srgb('d8c8e8'), srgb('d8c8e8')], 20); tr_(p, [(.955, .60), (.965, .60), (.965, .66), (.955, .66)], (0, -.95, 0), luz(.9, .3, 1, .6), 20, 'luz'); urso(p, (0, -.95, .8), 1.0, srgb('9a6434'))
    bl(p, (0, 1., .4), (1.8, 1.8, .8), srgb('c03a7a'), None, .05); tr_(p, [(0, .8), (.30, .8), (.34, 1.2), (.30, 1.75), (.16, 2.15), (0, 2.4)], (.35, 1.1, 0), [VERM, VERM, srgb('e8e4d8'), srgb('e8e4d8'), VERM, VERM], 16); [bl(p, (.35+.38*np.cos(a), 1.1+.38*np.sin(a), .98), (.26, .05, .36), VERM, rot('z', np.degrees(a))) for a in (0, 2.1, 4.2)]
    for _ in range(9): bl(p, (g.uniform(-.75, -.2), g.uniform(.3, 1.7), .8+g.uniform(.12, .5)), g.uniform(.2, .38, 3), [AZUL, AMARELO, VERM, VERDE, ROXO][int(g.integers(5))], rot('z', g.uniform(0, 90)), .02)
    return p
def registradora():                                 # 2 x 4 m, comprida em Y
    p = Peca(); bl(p, (.15, .3, .5), (.95, 3.1, 1.0), VERM*.8, None, .03); bl(p, (.15, -.35, 1.02), (.75, 1.7, .05), ESC); [p.rolo((-.2, y, 1.03), (.5, y, 1.03), .02, 'aco', n=6) for y in np.arange(-1.1, .45, .22)]; bl(p, (.15, .95, 1.10), (.6, .5, .22), ESC); bl(p, (.15, .9, 1.42), (.46, .07, .34), ESC, rot('x', -14)); p.cx(.15, .855, 1.28, .40, .01, .26, luz(.3, .8, 1, .4), 'luz'); bl(p, (.15, 1.55, .98), (.9, .7, .08), INOX*.8)
    p.rolo((.55, 1.75, 0), (.55, 1.75, 2.6), .035, 'aco'); bl(p, (.55, 1.75, 2.72), (.22, .22, .26), VERM); p.cx(.55, 1.635, 2.62, .16, .01, .2, luz(1, .12, .06, 1), 'luz'); p.cx(.55, 1.865, 2.62, .16, .01, .2, luz(1, .12, .06, 1), 'luz'); [p.rolo((-.78, y, 0), (-.78, y, 1.0), .028, VERM) for y in (-1.7, 0, 1.7)]; [p.rolo((-.78, -1.7, z), (-.78, 1.7, z), .02, VERM) for z in (.55, .98)]; bl(p, (.75, -.3, .7), (.22, 1.4, 1.3), srgb('30343a')); return p
def letreiro07():                                   # 3 m, o farol dos caixas
    p = Peca(); bl(p, (0, 0, .8), (3.1, .35, 1.6), VERM*.7, None, .04)
    for s in (-1, 1): chapa(p, 14, 0, -.14*1 if s < 0 else .14, .06, 2.9, 1.48, 0 if s < 0 else 180)
    [p.cx(0, y, z, 3.1, .03, .05, luz(1, .08, .05, .9), 'luz') for y in (-.19, .19) for z in (.02, 1.53)]; [p.rolo((s*1.2, 0, 1.6), (s*1.2, 0, 3.6), .025, 'aco', n=6) for s in (-1, 1)]; return p
def cafe():                                         # 2 x 4 m: duas mesas e bancos
    p = Peca()
    for y in (-1, 1): tr_(p, [(0, .74), (.52, .74), (.55, .77), (.52, .80), (0, .80)], (0, y, 0), srgb('b9ab8c')*.8, 18); p.rolo((0, y, 0), (0, y, .75), .05, 'aco'); p.rolo((0, y, 0), (0, y, .03), .3, 'aco', n=14); [(tr_(p, [(0, .42), (.21, .42), (.22, .47), (0, .49)], (s*.75, y, 0), VERM, 12), p.rolo((s*.75, y, 0), (s*.75, y, .42), .035, 'aco')) for s in (-1, 1)]; p.rolo((.15, y+.1, .80), (.15, y+.1, .90), .04, 'branco', n=10); p.rolo((0, y, 1.9), (0, y, 7.2), .01, ESC, n=5); tr_(p, [(.05, 2.05), (.26, 1.80), (.24, 1.80), (.04, 2.0)], (0, y, 0), srgb('3a2a22'), 14); bola(p, (0, y, 1.84), .07, luz(1, .6, .25, 1), 8, 'luz')
    return p
def vitrine_gelo():                                 # 2 x 4 m: ilha de congelados tomada pelo gelo
    p, g = Peca(), np.random.default_rng(12); bl(p, (0, 0, .45), (1.8, 3.8, .9), srgb('6a8a9a')); bl(p, (0, 0, .93), (1.9, 3.9, .1), srgb('b8d0dc')); p.cx(0, 0, .985, 1.6, 3.6, .01, luz(.25, .7, 1, .22), 'luz'); [p.cx(s*.955, 0, .82, .01, 3.7, .05, luz(.3, .75, 1, .6), 'luz') for s in (-1, 1)]
    for _ in range(26): x, y, h = g.uniform(-.8, .8), g.uniform(-1.75, 1.75), g.uniform(.2, 1.15)*(1 if g.random() < .4 else .45); q = Peca().rolo((x, y, .9), (x+g.normal()*.12, y+g.normal()*.12, .98+h), g.uniform(.10, .26), srgb('a8d4e8')*g.uniform(.6, 1.1), n=5, r2=.02); [p.add(V, F, C, m, u, N) for m, l in q.b.items() for V, F, N, C, u in l]
    for s in (-1, 1):
        for y in np.arange(-1.8, 1.85, .16): h = g.uniform(.08, .4); p.rolo((s*.94, y, .9), (s*.94, y, .9-h), .03, srgb('b8dcec'), n=4, r2=.003)
    return p
# ---------------------------------------------------------------- carga
def pilha(seed):                                    # 2 x 2 m de caixas no palete, uns 2,2 m
    p, g = Peca(), np.random.default_rng(seed); [p.cx(0, y, .09, 1.8, .2, .03, 'madeira') for y in np.arange(-.8, .85, .32)]; [p.cx(x, 0, 0, .12, 1.7, .09, 'madeira') for x in (-.8, 0, .8)]
    for z, falta in ((.12, 0), (.80, .1), (1.48, .45)):
        for x in (-.44, .44):
            for y in (-.44, .44):
                if g.random() < falta: continue
                h = g.uniform(.58, .67); k = C_['papelao' if g.random() < .7 else 'papelao2']*g.uniform(.8, 1.15); bl(p, (x+g.normal()*.02, y+g.normal()*.02, z+h/2), (.84, .84, h), k, rot('z', g.normal()*3), .012); p.cx(x, y, z+h, .08, .8, .003, 'creme')
    return p
def caminhao():                                     # 8 x 4 m, bau para +X, frente em -X
    p = Peca(); c = srgb('b8bcc0'); [bl(p, (.9, s*1.38, 2.25), (5.9, .08, 2.6), c) for s in (-1, 1)]; bl(p, (.9, 0, 3.55), (5.9, 2.84, .08), c); bl(p, (.9, 0, .92), (5.9, 2.84, .16), FERRO); bl(p, (-2.0, 0, 2.25), (.08, 2.8, 2.6), c*.8); bl(p, (-3.05, 0, 1.55), (1.75, 2.6, 2.1), srgb('c8a01c'), None, .12); bl(p, (-3.92, 0, 1.95), (.06, 2.2, .85), ESC); [p.cx(-3.95, s*.95, .95, .03, .34, .2, luz(1, .8, .5, .5), 'luz') for s in (-1, 1)]
    for x in (-2.9, .3, 1.6, 2.9): [p.rolo((x, s*1.42, .48), (x, s*1.05, .48), .48, ESC, n=18).rolo((x, s*1.44, .48), (x, s*1.40, .48), .22, INOX, n=12) for s in (-1, 1)]
    [bl(p, (x, y, 1.4), (.85, .85, .8), C_['papelao'], None, .02) for x, y in ((-.9, -.7), (-.9, .5), (.2, .6))]; return p
def carro(c):                                       # 4 x 6 m de vaga; o carro tem 1,9 x 4,5
    p = Peca(); bl(p, (0, 0, .62), (1.86, 4.5, .62), c, None, .14); bl(p, (0, .15, 1.15), (1.62, 2.4, .56), c*.9, None, .16); bl(p, (0, .15, 1.17), (1.66, 1.9, .36), ESC, None, .04); bl(p, (0, .15, 1.17), (1.3, 2.44, .36), ESC, None, .04)
    for y in (-1.45, 1.45): [p.rolo((s*.94, y, .34), (s*.7, y, .34), .34, ESC, n=16).rolo((s*.955, y, .34), (s*.93, y, .34), .17, INOX, n=10) for s in (-1, 1)]
    [bl(p, (s*.65, -2.24, .68), (.34, .04, .16), srgb('c8d0d0')) for s in (-1, 1)]; [bl(p, (s*.68, 2.24, .72), (.30, .04, .14), VERM) for s in (-1, 1)]; return p
def devolucao():                                    # 8 x 4 m: esteira de malas com gaiolas de volumes
    p, g = Peca(), np.random.default_rng(14); bl(p, (0, -.9, .45), (7.8, 1.6, .9), srgb('3a4a6a')); bl(p, (0, -.9, .93), (7.6, 1.3, .05), ESC)
    for x in np.arange(-3.4, 3.5, .85): bl(p, (x+g.normal()*.1, -.9+g.normal()*.1, 1.2), g.uniform(.4, .65, 3), [C_['papelao'], AZUL, VERM*.8, srgb('7a6a5a')][int(g.integers(4))], rot('z', g.uniform(-20, 20)), .03)
    for x in (-2.9, -1, 1, 2.9): bl(p, (x, 1.05, 1.1), (1.7, 1.6, 2.2), srgb('4a5a7a')*.7); [bl(p, (x, .24, z), (1.6, .03, .05), INOX) for z in (.4, .9, 1.4, 1.9)]
    return p
# ---------------------------------------------------------------- mezanino e subsolo
def monitores():                                    # 8 x 4 m, telas para a frente
    p = Peca(); bl(p, (0, .9, 1.5), (7.8, .5, 3.0), srgb('1c2420')); g = np.random.default_rng(4)
    for i, x in enumerate(np.linspace(-3.3, 3.3, 6)):
        for z in (1.0, 1.75, 2.45): bl(p, (x, .62, z), (1.02, .1, .62), ESC); k = g.uniform(.18, .5); p.cx(x, .562, z-.27, .92, .005, .54, luz(.12, 1, .42, k), 'luz'); [p.cx(x+g.uniform(-.3, .3), .555, z-.2+g.uniform(0, .3), g.uniform(.05, .3), .004, .05, luz(.02, .3, .12, .5), 'luz') for _ in range(3)]
    bl(p, (0, -.3, .78), (7.8, 1.5, .1), srgb('2a332f')); bl(p, (0, .2, .38), (7.6, .5, .76), srgb('1c2420')); [bl(p, (x, -.3, .85), (.7, .3, .04), srgb('30383a')) for x in (-2.6, 0, 2.6)]; [bl(p, (x, -1.35, .5), (.55, .5, .1), ESC) for x in (-2.4, .2, 2.5)]; [bl(p, (x, -1.6, .9), (.55, .08, .7), ESC) for x in (-2.4, .2, 2.5)]; [p.rolo((x, -1.35, 0), (x, -1.35, .5), .05, 'aco') for x in (-2.4, .2, 2.5)]; return p
def ventilador():                                   # 6 x 4 m, h 3
    p = Peca(); bl(p, (0, .3, 1.5), (5.7, 2.8, 2.9), srgb('4a525c'), None, .05)
    for x in (-1.45, 1.45):
        tr_(p, [(1.05, 0), (1.25, 0), (1.25, .35), (1.05, .35)], (x, -1.1, 1.5), INOX, 24, R=rot('x', 90)); p.rolo((x, -1.05, 1.5), (x, -1.09, 1.5), 1.06, ESC, n=24); p.rolo((x, -1.1, 1.5), (x, -1.35, 1.5), .18, INOX, n=12)
        for a in range(5): R = rot('y', 72*a+10*x); V = np.float32([(-.12, 0, .15), (.14, -.12, .15), (.34, -.12, .98), (-.1, 0, 1.0)])@R.T+np.float32([x, -1.2, 1.5]); p.add(np.r_[V, V], [(0, 1, 2), (0, 2, 3), (4, 6, 5), (4, 7, 6)], srgb('6a727c'))
        [p.rolo((x-1.05, -1.42, 1.5+z), (x+1.05, -1.42, 1.5+z), .015, 'aco', n=4) for z in (-.6, -.2, .2, .6)]
    return p
def cano_(p, pts, r, c, n=12): fio(p, pts, r, c, n); [p.rolo(A(*pts[k])-un((A(*pts[k+1])-A(*pts[k]))[None])[0]*.06, A(*pts[k])+un((A(*pts[k+1])-A(*pts[k]))[None])[0]*.06, r*1.25, c*.7, n=n) for k in range(len(pts)-1)]; return p
def canos():                                        # 2 x 6 m, h 3
    p = Peca()
    for x, r in ((-.5, .30), (.35, .42)): cano_(p, [(x, -2.7, 0), (x, -2.7, 1.9), (x, -2.4, 2.2), (x, 2.4, 2.2), (x, 2.7, 1.9), (x, 2.7, 0)], r, TURQ, 14)
    cano_(p, [(-.1, -2.9, .5), (-.1, 2.9, .5)], .34, TURQ*.7, 14)
    for y in (-1.2, 1.4): p.rolo((.35, y, 2.5), (.35, y, 2.95), .04, 'aco'); t = np.linspace(0, 2*np.pi, 15); fio(p, [(.35+.26*np.cos(a), y+.26*np.sin(a), 2.95) for a in t], .03, VERM, 6); bl(p, (.35, y, 2.95), (.5, .04, .03), VERM)
    return p
def tanque():                                       # 4 x 4 m, h 3,6
    p = Peca(); tr_(p, [(0, .35), (1.4, .35), (1.8, .75), (1.86, .8), (1.86, 2.7), (1.8, 2.75), (1.3, 3.25), (0, 3.4)], (0, 0, 0), [TURQ*.6]*3+[TURQ]*2+[TURQ*1.1]*3, 28); [tr_(p, [(1.86, z), (1.93, z), (1.93, z+.1), (1.86, z+.1)], (0, 0, 0), FERRO, 28) for z in (.95, 1.7, 2.5)]; [p.rolo((1.4*np.cos(a), 1.4*np.sin(a), 0), (1.4*np.cos(a), 1.4*np.sin(a), .6), .1, FERRO) for a in (.8, 2.4, 3.9, 5.5)]; p.rolo((0, -1.84, 1.6), (0, -1.96, 1.6), .22, INOX, n=16).rolo((0, -1.96, 1.6), (0, -1.965, 1.6), .18, luz(.2, .9, .8, .35), 'luz', n=16); cano_(p, [(0, 0, 3.3), (0, 0, 4.4)], .25, TURQ); return p
def quadro():                                       # 2 x 2 m: armario eletrico
    p, g = Peca(), np.random.default_rng(9); bl(p, (0, .2, 1.15), (1.94, 1.4, 2.3), srgb('8a5a1c')); [bl(p, (x, -.52, 1.2), (.9, .05, 2.0), srgb('b0761c'), None, .02) for x in (-.48, .48)]
    for x in (-.7, -.48, -.26, .26, .48, .7): [p.cx(x, -.555, z, .1, .01, .08, [luz(1, .5, .08, .8), luz(.2, 1, .3, .7), luz(1, .1, .05, .8)][int(g.integers(3))], 'luz') for z in (1.3, 1.55, 1.8)]
    V = np.float32([(-.16, -.56, .55), (.16, -.56, .55), (0, -.56, .85)]); p.add(V+np.float32([-.48, 0, 0]), [(0, 1, 2)], AMARELO); [cano_(p, [(x, .5, 2.3), (x, .5, 4.4)], .07, FERRO, 8) for x in (-.5, 0, .5)]; return p
def esteira(k):                                     # 2 x 2 m, corre em X
    p, g = Peca(), np.random.default_rng(30+k); bl(p, (0, 0, .88), (2, 1.3, .12), FERRO, None, .01); [p.rolo((x, -.6, .97), (x, .6, .97), .05, INOX, n=8) for x in np.arange(-.9, 1, .2)]; [bl(p, (0, s*.68, 1.0), (2, .08, .26), AMARELO*.8, None, .01) for s in (-1, 1)]; [bl(p, (x, s*.6, .42), (.1, .1, .84), FERRO) for x in (-.7, .7) for s in (-1, 1)]; bl(p, (0, 0, .3), (1.9, 1.1, .5), srgb('1c1e22'))
    [bl(p, (x, g.normal()*.1, 1.02+h/2), (.6, .7, h), C_['papelao']*g.uniform(.8, 1.1), rot('z', g.uniform(-12, 12)), .015) for x, h in ((-.5, g.uniform(.3, .6)), (.45, g.uniform(.3, .7))) if g.random() < .75]; return p
# ---------------------------------------------------------------- predio
def guarda():                                       # 2 m em X, no eixo da parede
    p = Peca(); [p.rolo((-1, 0, z), (1, 0, z), r, AMARELO, n=8) for z, r in ((1.12, .035), (.62, .022))]; [p.rolo((x, 0, 0), (x, 0, 1.12), .03, AMARELO*.9, n=8) for x in (-.97, 0)]; p.cx(0, 0, 0, 2, .05, .14, AMARELO*.7); return p
def escada(alt, c):                                 # sobe pelo norte (+Y do modelo) do buraco; a base fica no piso de baixo
    p = Peca(); [p.rolo((s*.24, .44, 0), (s*.24, .44, alt+1.0), .032, c, n=8) for s in (-1, 1)]; [p.rolo((-.24, .44, z), (.24, .44, z), .02, c*.8, n=6) for z in np.arange(.3, alt+.9, .3)]
    for z in np.arange(2.6, alt-.3, 1.1): t = np.linspace(0, np.pi, 9); fio(p, [(.46*np.cos(a), .44-.86*np.sin(a), z) for a in t], .014, c*.7, 5)
    return p
def escotilha(c):                                   # moldura do buraco de 1,2 m no piso de cima, com a tampa aberta
    p = Peca(); [bl(p, (s*.655, 0, .03), (.11, 1.42, .07), c) for s in (-1, 1)]; [bl(p, (0, s*.655, .03), (1.42, .11, .07), c) for s in (-1, 1)]; bl(p, (0, .82, .58), (1.24, .05, 1.1), FERRO, rot('x', -9), .01); [p.cx(s*.59, 0, .066, .015, 1.1, .006, c/c.max()*.5, 'luz') for s in (-1, 1)]; return p
def duto(): p = Peca(); p.rolo((0, -2, 0), (0, 2, 0), .55, INOX*.7, n=16); [tr_(p, [(.55, -.05), (.62, -.05), (.62, .05), (.55, .05)], (0, y, 0), INOX*.5, 16, R=rot('x', 90)) for y in (-1.95, 0, 1.95)]; [p.rolo((0, y, .5), (0, y, 1.4), .015, 'aco', n=5) for y in (-1, 1)]; return p
def luminaria(): return tr_(tr_(Peca(), [(.04, .55), (.10, .5), (.42, .08), (.40, .06), (.08, .46)], (0, 0, 0), srgb('2a3a34'), 16), [(0, .10), (.18, .10), (0, .02)], (0, 0, 0), luz(1, .85, .6, .9), 12, 'luz').rolo((0, 0, .5), (0, 0, 3), .012, 'aco', n=5)
def fachada():                                      # 28 m de testeira vermelha com o nome; olha para o estacionamento
    import titulo as TI; p = Peca(); bl(p, (0, .1, 5.2), (28, .5, 2.8), VERM*.6, None, .05); bl(p, (0, -.8, 3.7), (28, 1.8, .2), VERM*.8, None, .05); TI.letra3d(p, 'H\u2009a\u2009p\u2009p\u2009y\u2009M\u2009a\u2009r\u2009t', 15, 5.2, -.24, .10, luz(1, .06, .04, 1), f='Poppins-Bold.ttf'); return p
def cortina():                                      # 2 m em X, 3 m de altura: tiras de lona suja, abertas no meio para a pata achar
    p, g = Peca(), np.random.default_rng(17); p.rolo((-1, 0, 3.02), (1, 0, 3.02), .03, 'aco')
    for i, x in enumerate(np.linspace(-.88, .88, 9)):
        a, y = g.normal()*4+(9 if i in (3, 5) else 0)*np.sign(x), .03*(-1)**i; w = .125; V = np.float32([(x-w, y, 3), (x+w, y, 3), (x+w+a*.012, y+.05, 1.5), (x-w+a*.012, y+.05, 1.5), (x+w+a*.03, y-.03, .10+g.uniform(0, .25)), (x-w+a*.03, y-.03, .10+g.uniform(0, .25))]); F = np.array([(3, 2, 1), (3, 1, 0), (5, 4, 2), (5, 2, 3)]); p.add(np.r_[V, V], np.r_[F, F[:, ::-1]+6], srgb('3a3a30')*g.uniform(.5, 1.1))
    return p
def ninho():                                        # 1,6 x 1,2 m: onde alguem ja morou
    p, g = Peca(), np.random.default_rng(18); bl(p, (0, .1, .05), (1.4, .8, .1), srgb('5a4636'), None, .04); bl(p, (-.5, .1, .16), (.34, .6, .14), srgb('8a7a62'), rot('z', 6), .05); bl(p, (.25, .1, .13), (.8, .84, .05), srgb('6a2f2a'), rot('z', -4), .02); [p.prod(int(k), x, y, 0, g.uniform(0, 360)) for k, x, y in ((1, .82, -.3), (2, .95, -.1), (8, -.85, -.42))]
    for x in (.62, .74): p.rolo((x, -.45, 0), (x, -.45, .12+.1*(x > .7)), .03, srgb('d8cfae'), n=8).rolo((x, -.45, .12+.1*(x > .7)), (x, -.45, .19+.1*(x > .7)), .012, luz(1, .6, .2, 1), 'luz', n=5, r2=.002)
    for _ in range(6): x, y = g.uniform(-.7, .9), g.uniform(-.6, -.3); a = g.uniform(0, 180); bl(p, (x, y, .006), (.21, .15, .004), srgb('cfc8b0')*g.uniform(.6, 1), rot('z', a), .001)
    return p
def posto_painel():                                 # .5 x .3 m: console da trava da gaiola
    p = Peca(); bl(p, (0, 0, .5), (.34, .24, 1.0), srgb('2a332f')); bl(p, (0, -.02, 1.08), (.52, .34, .10), srgb('1c2420'), rot('x', 24), .015); R = rot('x', 24); V = np.float32([(-.20, -.10, .056), (.06, -.10, .056), (.06, .10, .056), (-.20, .10, .056)])@R.T+np.float32([0, -.02, 1.08]); p.add(V, [(0, 1, 2), (0, 2, 3)], luz(.12, 1, .42, .6), 'luz'); q = R@A(.16, 0, .05)+A(0, -.02, 1.08); p.rolo(q, q+R@A(0, 0, .10), .055, VERM, n=14).rolo(q+R@A(0, 0, .10), q+R@A(0, 0, .105), .045, luz(1, .1, .06, .9), 'luz', n=14); return p
def posto_chave():                                  # .6 x .35 m: a chave-faca do gerador, amarela, na altura da pata
    p = Peca(); p.rolo((0, .05, 0), (0, .05, 1.7), .05, FERRO); bl(p, (0, 0, 1.15), (.56, .2, .8), AMARELO, None, .02); bl(p, (0, -.11, 1.15), (.46, .03, .70), ESC); [p.rolo((x, -.13, .95), (x, -.24, 1.32), .02, srgb('b8743a'), n=8) for x in (-.1, .1)]; p.rolo((-.16, -.25, 1.34), (.16, -.25, 1.34), .035, VERM, n=10); p.cx(0, -.105, 1.50, .16, .01, .05, luz(1, .55, .08, 1), 'luz'); bl(p, (0, .05, 1.78), (.12, .12, .14), VERM); p.cx(0, -.015, 1.72, .10, .01, .10, luz(1, .2, .06, 1), 'luz'); return p
# ---------------------------------------------------------------- enchimento: encosta na parede (ate 28 cm de fundo, origem na parede, sai para -Y) ou pende do teto
def sacos():                                        # 1,5 m
    p, g = Peca(), np.random.default_rng(21)
    for x, z, a in ((-.55, .2, 8), (-.1, .22, -5), (.38, .19, 4), (-.32, .52, 90), (.16, .5, 84)): V, F = sculpt(lambda q: ell(q@rot('y', a), (0, 0, 0), (.21, .125, .25))-.012*noise(q+x*9, 9), (-.32, -.17, -.32), (.32, .17, .32), .035); p.add(V+A(x, -.14, z+.04), F, srgb('b8a684')*g.uniform(.6, 1)*(1-.3*sm(.1, -.2, V[:, 2:])))
    return p
def cesto(fruta=False):                             # 1 m: dois cestos de vime
    p, g = Peca(), np.random.default_rng(22)
    for x in (-.26, .26):
        tr_(p, [(0, 0), (.105, 0), (.135, .34), (.12, .34), (.10, .04)], (x, -.14, 0), srgb('8a5a2a')*g.uniform(.8, 1.1), 12)
        if fruta: [bola(p, (x+g.uniform(-.07, .07), -.14+g.uniform(-.06, .06), .33+g.uniform(0, .10)), .055, [srgb('d8741c'), srgb('b3261c'), srgb('6aa02a')][int(g.integers(3))], 7) for _ in range(9)]
        else: [fio(p, [(x+g.uniform(-.06, .06), -.14+g.uniform(-.05, .05), .1), (x+g.uniform(-.11, .11), -.14+g.uniform(-.08, .06), .62+g.uniform(0, .16))], .034, srgb('c98a45')*g.uniform(.75, 1.15), 7) for _ in range(6)]
    return p
def caixotes():                                     # 1,6 m
    p, g = Peca(), np.random.default_rng(23); q = [(-.55, 0, .34), (-.1, 0, .30), (.42, 0, .40), (-.40, .34, .26), (.05, .30, .30), (.40, .40, .24)]
    for x, z, h in q: c = [srgb('7a5a34'), C_['papelao'], srgb('2f5a7a')][int(g.integers(3))]*g.uniform(.7, 1.1); bl(p, (x, -.145, z+h/2), (.42, .26, h), c, rot('z', g.normal()*2), .012); [p.cx(x, -.278, z+h*k, .36, .004, .015, c*.6) for k in (.3, .65)]
    return p
def guirlanda():                                    # 4 m em X, pende do teto a 2,9 m do chao: lampadinhas e bandeirinhas
    p = Peca(); t = np.linspace(-2, 2, 17); z = lambda x: 3.0+.16*(x*x-1); fio(p, [(x, 0, z(x)) for x in t], .008, ESC, 5)
    for i, x in enumerate(t[1:-1]):
        if i % 2: bola(p, (x, 0, z(x)-.05), .035, [luz(1, .55, .15), luz(1, .15, .1), luz(.3, 1, .3), luz(.3, .6, 1)][i//2 % 4]*.8, 7, 'luz')
        else: V = np.float32([(x-.10, 0, z(x)), (x+.10, 0, z(x)), (x, 0, z(x)-.24)]); p.add(np.r_[V, V], [(0, 2, 1), (3, 4, 5)], [VERM, AMARELO, VERDE, AZUL][i//2 % 4])
    return p
def presuntos():                                    # 2 m, pendem de um trilho
    p, g = Peca(), np.random.default_rng(24); p.rolo((-1, 0, 3.9), (1, 0, 3.9), .025, 'aco')
    for x in np.linspace(-.8, .8, 5): h = g.uniform(.55, .85); p.rolo((x, 0, 3.9), (x, 0, 3.0+h), .008, 'aco', n=4); tr_(p, [(0, 0), (.09, .04), (.15, .22), (.13, .42), (.05, h-.06), (.03, h)], (x, 0, 2.95), [srgb('6a2420'), srgb('7a2a24'), srgb('8a3a30'), srgb('a8604a'), srgb('c9a088'), srgb('d8c8b0')], 10)
    return p
def gelo_parede():                                  # 2 m, sobe 1,6 m
    p, g = Peca(), np.random.default_rng(25)
    for _ in range(22): x = g.uniform(-.95, .95); h = g.uniform(.2, 1.5)*(1-abs(x)*.5); r = g.uniform(.05, .13); p.rolo((x, -.10, 0), (x+g.normal()*.05, -.06, h), r, srgb('a8d4e8')*g.uniform(.6, 1.15), n=6, r2=.012)
    return p.cx(0, -.02, 0, 1.9, .02, 1.1, srgb('c8e4f0')*.8)
def estalactites():                                 # 2 m x 2 m de teto, pontas a 3 m do chao ou mais. Origem no teto (z 0)
    p, g = Peca(), np.random.default_rng(26)
    for _ in range(16): x, y, h = g.uniform(-.95, .95), g.uniform(-.95, .95), g.uniform(.5, 2.4); p.rolo((x, y, 0), (x, y, -h), g.uniform(.07, .16), srgb('b8dcec')*g.uniform(.6, 1.1), n=6, r2=.006)
    return p
def cano_parede():                                  # 2 m, corre pela parede
    p = Peca()
    for z, r, c in ((.32, .085, TURQ), (1.95, .11, TURQ*.7), (2.25, .05, srgb('8a3a1c'))): p.rolo((-1, -.14, z), (1, -.14, z), r, c, n=10); [p.rolo((x-.03, -.14, z), (x+.03, -.14, z), r*1.3, c*.6, n=10) for x in (-.92, 0)]
    bl(p, (.4, -.10, 1.2), (.24, .14, .34), FERRO); p.cx(.4, -.175, 1.25, .05, .01, .05, luz(1, .25, .08, .8), 'luz'); return p
def rolo_cabo():                                    # 1,4 m: cabo enrolado, vassoura e balde
    p = Peca(); t = np.linspace(0, 6*np.pi, 60); fio(p, [((.17+.01*a/3)*np.cos(a)-.35, -.06-.022*a/3, .62+(.17+.01*a/3)*np.sin(a)) for a in t], .016, srgb('c8741c'), 6); p.rolo((.18, -.06, .1), (.24, -.04, 1.35), .014, MAD, n=6); bl(p, (.18, -.09, .07), (.30, .07, .12), srgb('8a7a34')); tr_(p, [(0, .02), (.10, 0), (.13, .26), (.115, .26), (.09, .04)], (.52, -.14, 0), srgb('2f5a8a'), 12); return p
def presentes():                                    # 1,4 m
    p, g = Peca(), np.random.default_rng(27)
    for i, (x, z, w) in enumerate(((-.45, 0, .40), (0, 0, .34), (.42, 0, .42), (-.25, .40, .28), (.36, .42, .26))): c = [ROXO, VERM, AMARELO, AZUL, VERDE][i]; bl(p, (x, -.145, z+w/2), (w, .26, w), c*.8, None, .012); p.cx(x, -.278, z, .05, .006, w, srgb('e8dfc8')); p.cx(x, -.145, z+w, .05, .26, .006, srgb('e8dfc8'))
    return p
def cabos():                                        # 4 m em X, no teto (z 0): feixe que cede no meio
    p, g = Peca(), np.random.default_rng(28)
    for k in range(4): y = -.18+.12*k; s = g.uniform(.25, .9); fio(p, [(x, y+.05*np.sin(x*2+k), -.05-s*(1-(x/2)**2)) for x in np.linspace(-2, 2, 13)], .018, [ESC, srgb('3a1a14'), ESC, srgb('5a5a20')][k], 5)
    return p
def luz_prateleira():                               # 2 m em X: filete aceso nos dois lados da gondola dupla
    p = Peca(); [p.cx(0, s*.985, z, 1.9, .012, .022, luz(1, .62, .26, .22), 'luz') for s in (-1, 1) for z in (1.99, .51)]; return p
def placar():                                       # 1 m, em cima dos moveis: placa de preco num pau
    p = Peca(); p.rolo((0, 0, 0), (0, 0, .75), .015, MAD, n=6); bl(p, (0, 0, .92), (1.02, .03, .29), ESC); return chapa(p, 32+18, 0, .028, .785, 1.0, .27)
def aviso(i): p = Peca(); bl(p, (0, -.02, .20), (1.56, .03, .42), ESC); return chapa(p, 32+i, 0, .008, .01, 1.52, .38)      # na parede, origem embaixo
def pendura(i): p = Peca(); bl(p, (0, 0, .31), (2.42, .05, .64), ESC); chapa(p, 32+i, 0, .018, .01, 2.36, .6, verso=True); [p.rolo((s*1.05, 0, .62), (s*1.05, 0, 4.2), .008, 'aco', n=4) for s in (-1, 1)]; return p
def pecas():
    d = dict(PlanetaAnel=anel, Sacos=sacos, Cesto=cesto, CestoFruta=lambda: cesto(True), Caixotes=caixotes, Guirlanda=guirlanda, Presuntos=presuntos, GeloParede=gelo_parede, Estalactites=estalactites, CanoParede=cano_parede, Rolo=rolo_cabo, Presentes=presentes, Cabos=cabos, LuzPrateleira=luz_prateleira, Placar=placar, Cortina=cortina, Ninho=ninho, PostoPainel=posto_painel, PostoChave=posto_chave, GondolaVao=gondola_vao, Geladeira2=geladeira2, BebidaVao=bebida_vao, MesaPao=lambda: mesa_baixa(True), MesaBaixa=lambda: mesa_baixa(False), Forno=forno, ToldoVerm=lambda: toldo(VERM), ToldoVerde=lambda: toldo(VERDE*.8), Banca=banca, PlantaGrande=planta, Pedestal=pedestal, Planeta=planeta, Arcade=arcade, Brinquedo=brinquedo, Registradora=registradora, Letreiro07=letreiro07, CafeMesas=cafe, IlhaGelo=vitrine_gelo, Caminhao=caminhao, Devolucao=devolucao, Monitores=monitores, Ventilador=ventilador, Canos=canos, Tanque=tanque, QuadroForca=quadro, Guarda=guarda, EscadaAlta=lambda: escada(8.5, AMARELO), EscadaBaixa=lambda: escada(7., TURQ*1.6), EscotilhaA=lambda: escotilha(AMARELO), EscotilhaB=lambda: escotilha(TURQ*1.6), Duto4=duto, Luminaria=luminaria, Fachada=fachada)
    d = {n: f() for n, f in d.items()}; d.update({'Pilha%d' % k: pilha(60+k) for k in range(3)}); d.update({'Esteira%d' % k: esteira(k) for k in range(2)}); d.update({'Carro%d' % k: carro(srgb(c)) for k, c in enumerate(('3a4a5a', '6a2a24', '8a8a84'))}); d.update({'Setor%02d' % i: aerea(i) for i in range(32)}); d.update({'Aviso%02d' % i: aviso(i) for i in range(32)}); d.update({'Pendura%02d' % i: pendura(i) for i in range(32)}); return d
def previa(saida, so):
    d = pecas(); so = so or [n for n in d if not n.startswith('Setor') or n in ('Setor06', 'Setor14')]; im = []; Cena.tex = np.ascontiguousarray(np.concatenate([cv2.resize(atlas(), (2048, 4096)), cv2.resize(placas(), (2048, 4096))], 1))
    for n in so:
        c = Cena(); V = np.concatenate([x[0] for l in d[n].b.values() for x in l]); a, b = V.min(0), V.max(0); m = (a+b)/2; r = ln(b-a)/2; c.add('Chao', np.float32([(-60, -60, a[2]-.01), (60, -60, a[2]-.01), (60, 60, a[2]-.01), (-60, 60, a[2]-.01)]), np.array([(0, 1, 2), (0, 2, 3)]), srgb('3a3c40'), 'plastico')
        for k, l in d[n].b.items():
            for V, F, N, C, u in l: c.add(k, V, F, np.asarray(C)*(6 if k == 'luz' else 1), 'luz' if k == 'luz' else 'papel' if u is not None else 'plastico', N, None if u is None else u*np.float32([.5, 1])+np.float32([.5*(k == 'placa'), 0]))
        i = render(c, 300, 240, 6, m+A(-1.5, -2.6, 1.3)*r, m, 40, [(*(m+A(-2, -3, 3.5)*r), r*.4, *(np.float32([1, .95, .9])*r*r*13)), (*(m+A(3, -1, 2)*r), r*.3, *(np.float32([.6, .8, 1])*r*r*5))], sky=(.05, .06, .08, 0, 0, 0), depth=3); i = np.ascontiguousarray(tone(i, 1.2)); cv2.putText(i, '%s %dk' % (n, sum(len(x[1]) for l in d[n].b.values() for x in l)/1000), (5, 14), 0, .45, (255, 230, 90), 1); im.append(i)
    im += [im[0]*0]*(-len(im) % 6); cv2.imwrite(saida, np.vstack([np.hstack(im[k:k+6]) for k in range(0, len(im), 6)])[..., ::-1])
if __name__ == '__main__': previa(sys.argv[2], sys.argv[3:]) if sys.argv[1] == 'previa' else glb(pecas(), sys.argv[1])
