"""Pecas do HappyMart em metros, frente em -Y (vira +Y na Unreal).  python3 loja.py Loja.glb
Cada peca e uma malha com ate quatro materiais: cor (vertice), rotulo (atlas de produtos), placa (atlas de placas), luz (vertice, emissivo)."""
import produtos as P, sys, json, struct, math, cv2
from produtos import *
P.MALHA = (14, 18); P.torno.__defaults__ = (16,)
C_ = {k: srgb(v) for k, v in dict(aco='4a525c', escuro='15171b', preto='08090b', verm='8c1b1d', viga='b5461c', papelao='8a6238', papelao2='6f4c2a', branco='c9cdcb', creme='b9ab8c', madeira='6b4526', verde='23423c', azul='1d3352', carne='7d1a1c', gordura='c99a8c', osso='c9bca0', pao='a8682c', filme='8fa3ad', amarelo='d19a1c', concreto='43464b', inox='8b9299', sangue='2b0305').items()}
frio, quente, alerta, tela = np.float32([.55, .85, 1.]), np.float32([1, .72, .38]), np.float32([1, .04, .02]), np.float32([.3, 1., .6])
PL = ['HAPPYMART', 'AÇOUGUE', 'PADARIA', 'FRIOS', 'DOCA 07', 'ACHADOS E PERDIDOS', 'SEGURANÇA', '1  BISCOITO E CULPA', '2  ENLATADO SUSPEITO', '3  LIMPEZA DE PROVAS', '4  BEBIDA E CORAGEM', 'CAIXA RÁPIDO (MENTIRA)', 'SORRIA: ELE ESTÁ VENDO', 'SÓ FUNCIONÁRIOS', 'PISO MOLHADO. SERÁ?', 'CAM 03  SEM SINAL']
def placas():
    T = Image.new('RGB', (2048, 2048)); d = ImageDraw.Draw(T)
    fundo = ['a3141a', '6d1014', '7a4a14', '12415e', '18181a', '3a2450', '14181c']+['1c3a34']*4+['b5201c', 'd8b545', '7a1013', 'e0a81c', '04140c']
    for i, (t, f) in enumerate(zip(PL, fundo)):
        x, y = i % 2*1024, i//2*256; esc = f in ('d8b545', 'e0a81c'); d.rectangle((x, y, x+1023, y+255), fill=cor(f)); d.rectangle((x+14, y+14, x+1009, y+241), outline=(20, 14, 12) if esc else (240, 224, 190), width=5)
        d.text((x+512, y+128), t, fill=(18, 13, 11) if esc else (110, 255, 160) if i == 15 else (255, 240, 205), font=cabe(d, t, 'Anton-Regular.ttf', 190, 940), anchor='mm')
    a = np.asarray(T).astype(np.float32); g = gaussian_filter(np.random.default_rng(1).normal(size=(2048, 2048)), 9); g /= g.std(); return np.clip(a*(1-.4*np.clip(g-.9, 0, 1)[..., None]), 0, 255).astype(np.uint8)
class Peca:
    def __init__(s): s.b = {}
    def add(s, V, F, c=(1, 1, 1), m='cor', uv=None, N=None): V = np.asarray(V, np.float32); F = np.asarray(F); s.b.setdefault(m, []).append((V, F, normals(V, F) if N is None else N, np.broadcast_to(np.float32(c), V.shape), uv)); return s
    def cx(s, x, y, z, w, p, h, c, m='cor'):      # centro x,y; base z; faces separadas para aresta viva
        a, b, e = w/2, p/2, h; Q = [((-a, -b, 0), (a, -b, 0), (a, -b, e), (-a, -b, e)), ((a, b, 0), (-a, b, 0), (-a, b, e), (a, b, e)), ((a, -b, 0), (a, b, 0), (a, b, e), (a, -b, e)), ((-a, b, 0), (-a, -b, 0), (-a, -b, e), (-a, b, e)), ((-a, -b, e), (a, -b, e), (a, b, e), (-a, b, e)), ((-a, b, 0), (a, b, 0), (a, -b, 0), (-a, -b, 0))]
        V = np.float32(Q).reshape(-1, 3)+np.float32([x, y, z]); F = np.concatenate([np.array([(0, 1, 2), (0, 2, 3)])+4*i for i in range(6)]); return s.add(V, F, C_[c] if isinstance(c, str) else c, m)
    def rolo(s, a, b, r, c, m='cor', n=8, r2=None):
        a, b = np.float32(a), np.float32(b); d = un((b-a)[None])[0]; u = un(np.cross(d, (0, 0, 1) if abs(d[2]) < .9 else (1, 0, 0))[None])[0]; w = np.cross(d, u); t = np.linspace(0, 2*np.pi, n, endpoint=False); q = np.cos(t)[:, None]*u+np.sin(t)[:, None]*w; V = np.concatenate([a+q*r, b+q*(r if r2 is None else r2), a[None], b[None]]); i = np.arange(n); j = (i+1) % n
        return s.add(V, np.concatenate([np.stack([i, j, j+n], 1), np.stack([i, j+n, i+n], 1), np.stack([j, i, 0*i+2*n], 1), np.stack([i+n, j+n, 0*i+2*n+1], 1)]), C_[c] if isinstance(c, str) else c, m)
    def placa(s, i, x, y, z, w, h, yaw=0, verso=False):
        for k in (0, 180) if verso else (0,):
            R = rot('z', yaw+k).astype(np.float32); V = np.float32([(-w/2, -.012, 0), (w/2, -.012, 0), (w/2, -.012, h), (-w/2, -.012, h)])@R.T+np.float32([x, y, z]); r, c = divmod(i, 2); u0, v0 = c/2, r/8; s.add(V, [(0, 1, 2), (0, 2, 3)], m='placa', uv=np.float32([(u0+.002, v0+.124), (u0+.498, v0+.124), (u0+.498, v0+.001), (u0+.002, v0+.001)]))
        return s
    def prod(s, i, x, y, z, yaw=0):
        R = rot('z', yaw).astype(np.float32)
        for V, F, uv, c, m, N in MOD[i]: s.add(V@R.T+np.float32([x, y, z]), F, c, 'rotulo' if uv is not None else 'cor', uv, None if N is None else N@R.T)
        return s
MOD = [modelo(i) for i in range(len(P_))]
def fila(p, rng, x0, x1, z, y, vao, lado=1, quais=None, falha=.12):  # enche uma prateleira; lado 1 olha para -Y
    x = x0+.03; ult = -1
    while x < x1-.12:
        ok = [i for i in (quais or range(len(P_))) if altura(i) < vao-.02 and largura(i) < x1-x and i != ult]
        if not ok: break
        i = ult = int(rng.choice(ok)); w = largura(i); n = int(rng.integers(2, 5)); vazio = rng.random() < falha
        for _ in range(n):
            if x+w > x1-.02: break
            if not vazio: [p.prod(i, x+w/2, y+lado*(fundo(i)/2), z+e*altura(i), (0 if lado > 0 else 180)+rng.normal()*4) for e in range(2 if altura(i)*2 < vao-.02 else 1)]
            x += w+.006
        x += .02
def rack(seed, duplo):
    p, g = Peca(), np.random.default_rng(seed); y = .95
    for a in (-.97, .97): [p.cx(a, b, 0, .06, .08, 3.5, 'azul') for b in (-y+.04, y-.04)]
    lados = (1, -1) if duplo else (1,)
    for l in lados:
        p.cx(0, -l*(y-.56), .06, 1.9, .03, 1.95, 'escuro')
        for z in (.08, .55, 1.02, 1.49): p.cx(0, -l*(y-.28), z, 1.94, .54, .03, 'aco'); p.cx(0, -l*(y-.005), z-.03, 1.94, .02, .07, 'verm'); [p.cx(x, -l*(y+.007), z-.015, .07, .004, .04, 'amarelo') for x in np.arange(-.85, .9, .28)]; fila(p, g, -.95, .95, z+.03, -l*(y-.04), .43, l)
    if not duplo: p.cx(0, y-.03, 0, 1.94, .03, 2, 'escuro')
    [p.cx(0, b, z, 1.94, .06, .1, 'viga') for z in (2.02, 2.85) for b in (-y+.05, y-.05)]; p.cx(0, 0, 2.12, 1.94, 1.8, .025, 'madeira'); p.cx(0, 0, 2.95, 1.94, 1.8, .025, 'madeira')
    for z, hm in ((2.145, .68), (2.975, .55)):
        for x in (-.63, 0, .63):
            for b in (-.45, .45):
                if g.random() < .2: continue
                h = hm*g.uniform(.55, 1); w = g.uniform(.46, .58); p.cx(x+g.normal()*.015, b+g.normal()*.02, z, w, .74, h, 'papelao' if g.random() < .6 else 'filme' if g.random() < .3 else 'papelao2'); p.cx(x, b, z+h, .06, .74, .003, 'creme')
    return p
def geladeira():
    p, g = Peca(), np.random.default_rng(5); p.cx(0, .38, 0, 2, .04, 2.3, 'branco').cx(0, 0, 0, 2, .8, .18, 'escuro').cx(0, 0, 2.12, 2, .8, .3, 'escuro')
    for x in (-.985, .985): p.cx(x, 0, .18, .03, .8, 1.94, 'inox')
    p.cx(0, .34, .2, 1.92, .01, 1.9, frio*.5, 'luz'); [p.cx(x, -.33, .22, .025, .025, 1.86, frio, 'luz') for x in (-.95, .95)]; [p.cx(x, -.39, .18, .05, .03, 1.94, 'aco') for x in (-.96, 0, .96)]; [p.cx(x, -.43, .8, .025, .03, .6, 'inox') for x in (-.08, .08)]
    for z in (.22, .68, 1.14, 1.6): p.cx(0, .02, z, 1.9, .6, .015, 'inox'); fila(p, g, -.93, .93, z+.015, -.26, .44, 1, (4, 8, 15, 12, 5), .3)
    return p.placa(3, 0, -.4, 2.17, 1.0, .2)
def balcao(carne):
    p, g = Peca(), np.random.default_rng(7); p.cx(0, 0, 0, 2, .9, .75, 'inox' if carne else 'madeira').cx(0, -.46, .1, 1.96, .02, .5, 'verm' if carne else 'creme').cx(0, 0, .75, 2, .9, .03, 'branco').cx(0, .4, .78, 2, .08, .45, 'inox').cx(0, .1, 1.23, 2, .68, .03, 'inox').cx(0, .0, 1.2, 1.9, .05, .025, quente if not carne else np.float32([1, .35, .3]), 'luz')
    for k in range(5):
        x = -.8+k*.4; p.cx(x, -.08, .78, .36, .6, .03, 'escuro')
        for j in range(3):
            c = C_['carne']*g.uniform(.6, 1.2) if carne else C_['pao']*g.uniform(.6, 1.1); a = np.float32([x-.13, -.28+j*.2, .85]); p.rolo(a, a+np.float32([.13, g.normal()*.03, .01]), .05, c, n=10, r2=.07).rolo(a+np.float32([.13, 0, .01]), a+np.float32([.27, 0, 0]), .07, c, n=10, r2=.04)
            if carne: p.rolo(a+np.float32([.255, 0, 0]), a+np.float32([.3, 0, 0]), .018, 'osso')
    if carne:
        p.rolo((-1, .5, 2.6), (1, .5, 2.6), .025, 'inox')
        for x in (-.7, -.1, .55): z = 2.5; p.rolo((x, .5, 2.6), (x, .5, 2.3), .008, 'inox').rolo((x, .5, 2.32), (x, .5, 2.05), .06, 'gordura', n=12, r2=.17).rolo((x, .5, 2.05), (x, .5, 1.55), .17, 'carne', n=12, r2=.2).rolo((x, .5, 1.55), (x+.03, .5, 1.3), .2, 'carne', n=12, r2=.07); [p.rolo((x-.16, .33-.006*k, 1.62+k*.09), (x+.16, .33-.006*k, 1.62+k*.09), .012, 'osso') for k in range(5)]
    else:
        for z in (1.6, 2.0): p.cx(0, .5, z, 2, .35, .03, 'madeira'); [p.rolo((x, .36, z+.09), (x, .6, z+.09), .06, C_['pao']*g.uniform(.5, 1), n=10) for x in np.arange(-.85, .9, .17)]
    return p
def caixa():
    p = Peca(); p.cx(0, 0, 0, .9, 2.4, .82, 'verde').cx(0, 0, .82, .94, 2.44, .05, 'aco').cx(-.08, -.5, .87, .5, 1.3, .012, 'preto').cx(-.46, 0, .87, .03, 2.4, .12, 'inox').cx(.1, .55, .87, .45, .4, .1, 'escuro').rolo((.1, .55, .95), (.1, .62, 1.25), .025, 'aco').cx(.1, .64, 1.22, .42, .05, .3, 'preto').cx(.1, .612, 1.25, .37, .005, .24, tela*.5, 'luz').rolo((.36, 1.05, .87), (.36, 1.05, 2.3), .025, 'aco').cx(.36, 1.05, 2.3, .3, .3, .3, alerta, 'luz').cx(.8, .5, 0, .4, .4, .55, 'escuro').cx(.8, .7, .55, .4, .06, .5, 'escuro'); p.cx(0, -1.215, .15, .8, .01, .5, 'verm'); [p.cx(-.3, 1.0+k*.02, .87, .3, .01, .3-.02*k, 'filme') for k in range(5)]; return p
def esconderijo(): p = Peca(); p.cx(0, 0, .92, 1.8, .9, .06, 'madeira').cx(-.87, 0, 0, .06, .9, .92, 'verde').cx(.87, 0, 0, .06, .9, .92, 'verde').cx(.45, .1, .98, .4, .35, .12, 'escuro').cx(.45, .18, 1.1, .36, .04, .28, 'preto').cx(-.4, .05, .98, .35, .25, .02, 'branco'); return p.prod(1, -.15, -.2, .98).prod(0, .1, -.25, .98, 25)
def papelao(): return Peca().cx(0, 0, 0, .46, .46, .42, 'papelao').cx(0, 0, .42, .06, .46, .003, 'creme').placa(9, 0, -.232, .1, .3, .14)
def mesa_promo():                                   # toalha ate quase o chao: esconderijo macio
    p = Peca(); p.cx(0, 0, .86, 1.84, 1.1, .04, 'creme')
    for s in (-1, 1): [p.cx(-.86+k*.1912, s*.55, .16, .19, .012, .71, 'verm' if k % 2 else 'creme') for k in range(10)]; [p.cx(s*.92, -.45+k*.18, .16, .012, .18, .71, 'creme' if k % 2 else 'verm') for k in range(6)]
    for k in range(3): [p.prod(1+k, x, y, .90+k*.17, 0) for x in np.arange(-.45+k*.15, .5-k*.15, .15) for y in np.arange(-.3+k*.1, .35-k*.1, .15)]
    return p.rolo((-.8, 0, .9), (-.8, 0, 1.75), .012, 'inox').placa(9, -.45, 0, 1.5, .8, .3, verso=True)
def palete():
    p, g = Peca(), np.random.default_rng(9); [p.cx(0, y, .1, 1.2, .14, .025, 'madeira') for y in np.arange(-.45, .5, .18)]; [p.cx(x, 0, 0, .1, 1, .1, 'madeira') for x in (-.5, 0, .5)]
    for k in range(3): [p.cx(x+g.normal()*.02, y+g.normal()*.02, .125+k*.36, .54, .46, .35, 'papelao' if g.random() < .6 else 'papelao2') for x in (-.29, .29) for y in (-.25, .25) if k < 2 or g.random() < .6]
    return p
def gerador():
    p = Peca(); p.cx(0, .1, .08, 1.6, .75, .95, 'amarelo').cx(0, .1, 0, 1.7, .85, .08, 'preto').cx(-.35, -.285, .25, .7, .02, .6, 'escuro'); [p.cx(-.35, -.3, .3+k*.08, .66, .02, .03, 'aco') for k in range(7)]; p.cx(.45, -.29, .45, .5, .03, .45, 'aco').cx(.32, -.31, .75, .05, .02, .05, alerta, 'luz').cx(.45, -.31, .75, .05, .02, .05, tela, 'luz').rolo((.6, .3, 1), (.6, .3, 2.2), .07, 'escuro').rolo((-.5, .1, 1.03), (-.5, .1, 1.12), .09, 'preto'); p.cx(.45, -.33, .5, .06, .06, .2, 'verm')
    return p.cx(-.2, .55, 1.3, .7, .12, .9, 'aco').cx(-.2, .485, 1.33, .64, .01, .84, 'escuro').cx(-.2, .47, 1.5, .08, .06, .22, 'verm')
def seguranca():
    p = Peca(); p.cx(0, 0, .74, 2, .8, .05, 'madeira').cx(-.95, 0, 0, .06, .75, .74, 'aco').cx(.95, 0, 0, .06, .75, .74, 'aco').cx(0, .36, .1, 1.85, .03, .64, 'escuro')
    for k, (x, z) in enumerate(((-.6, .79), (0, .79), (.6, .79), (-.3, 1.26), (.3, 1.26))): p.cx(x, .12, z, .52, .45, .44, 'escuro').cx(x, -.108, z+.05, .44, .005, .34, tela*(.12 if k in (1, 3) else .4), 'luz')
    return p.placa(15, .3, -.105, 1.4, .4, .1).cx(0, -.25, .79, .5, .16, .025, 'preto').placa(6, 0, .3, 1.8, 1.3, .32)
def achados():
    p = Peca(); g = np.random.default_rng(3); p.cx(0, -.2, 0, 1.9, .5, 1.05, 'azul').cx(0, -.2, 1.05, 2, .6, .05, 'madeira').cx(0, .55, 0, 1.9, .35, 2.1, 'escuro')
    for z in (.4, .95, 1.5): p.cx(0, .36, z, 1.85, .04, .03, 'aco'); [p.cx(x, .33, z+.03, .28, .1, g.uniform(.12, .35), ('papelao', 'verm', 'verde', 'creme')[int(g.integers(4))]) for x in (-.7, -.35, 0, .35, .7)]
    return p.rolo((.6, -.25, 1.1), (.6, -.25, 1.16), .06, 'amarelo', n=14).placa(5, 0, .36, 2.12, 1.9, .42)
def armario():                                      # armario de funcionario, sem a porta; frente em -Y
    p = Peca(); p.cx(0, .245, .08, .66, .02, 1.82, 'aco').cx(-.325, 0, .08, .02, .5, 1.82, 'aco').cx(.325, 0, .08, .02, .5, 1.82, 'aco').cx(0, 0, 1.9, .7, .54, .03, 'aco').cx(0, 0, .06, .66, .5, .03, 'escuro').cx(0, 0, 0, .6, .44, .06, 'preto').cx(0, .16, 1.55, .6, .16, .02, 'escuro')
    [p.rolo((x, .2, 1.5), (x, .17, 1.44), .006, 'inox', n=6) for x in (-.18, 0, .18)]; p.cx(.16, .2, .75, .2, .05, .72, 'verm').cx(-.18, .12, 1.57, .16, .14, .12, 'papelao'); return p.placa(13, 0, -.262, 1.935, .6, .14).cx(0, -.255, 1.925, .62, .01, .16, 'escuro')
def armario_porta():                                # dobradica em x=0, abre para -Y; a fresta fica na altura do olho do guaxinim
    p = Peca(); L = .62; c = 'azul'; p.cx(L/2, 0, 0, L, .016, .5, c).cx(L/2, 0, .92, L, .016, .86, c)
    for x in (.05, L-.05): p.cx(x, 0, .5, .1, .016, .42, c)
    for k in range(5): p.cx(L/2, 0, .515+k*.085, L-.2, .02, .032, c)
    for k in range(4): p.cx(L/2, -.01, 1.5+k*.05, .3, .008, .018, 'preto')
    return p.cx(L-.06, -.02, .98, .03, .03, .14, 'inox').cx(L/2, -.012, 1.32, .2, .006, .07, 'creme').cx(.3, -.011, .2, .5, .004, .012, 'escuro')
def jaula_porta():                                  # frente da jaula; o jogo abre quando ela esta vazia
    p = Peca(); [p.rolo((t, 0, 0), (t, 0, 2.4), .018, 'aco', n=6) for t in np.arange(0, 1.91, .19)]; [p.cx(.95, 0, z, 1.95, .05, .05, 'verm') for z in (.03, 1.2, 2.37)]; return p.cx(1.75, -.04, 1.0, .16, .06, .2, 'amarelo')
def grade_loja():                                   # porta de enrolar vazada: a loja esta fechada
    p = Peca(); [p.cx(0, 0, z, 2, .025, .03, 'aco') for z in np.arange(.06, 2.6, .16)]; [p.cx(x, 0, .05, .02, .03, 2.55, 'aco') for x in np.arange(-.9, .95, .3)]; [p.cx(x, 0, 0, .05, .07, 2.7, 'escuro') for x in (-.975, .975)]; return p.cx(0, 0, 0, 2, .06, .06, 'escuro').cx(0, 0, 2.6, 2, .3, .32, 'verm')
def jaula():
    p = Peca(); [p.rolo((x, y, 0), (x, y, 2.4), .018, 'aco', n=6) for t in np.arange(-.95, .96, .19) for x, y in ((t, .95), (-.95, t), (.95, t))]
    for z in (.03, 1.2, 2.37): p.cx(0, .95, z, 1.95, .05, .05, 'verm').cx(-.95, 0, z, .05, 1.95, .05, 'verm').cx(.95, 0, z, .05, 1.95, .05, 'verm')
    [p.cx(t, 0, 2.38, .03, 1.9, .03, 'aco') for t in np.arange(-.76, .8, .38)]; p.rolo((0, 0, 2.38), (0, 0, 1.7), .012, 'inox'); return p.cx(-.4, .3, .0, .7, .5, .06, 'filme')
def mesa_fiscal():                                  # mesa de aco com o que ele junta sobre a gente
    p, g = Peca(), np.random.default_rng(12); p.cx(0, 0, .72, 1.5, .7, .04, 'aco').cx(-.52, 0, 0, .42, .64, .72, 'escuro').cx(.7, 0, 0, .05, .64, .72, 'escuro').cx(0, .3, .2, 1.4, .02, .5, 'escuro')
    for k in range(3): p.cx(-.52, -.33, .05+k*.22, .38, .02, .2, 'aco').cx(-.52, -.345, .14+k*.22, .12, .015, .02, 'inox')
    for k in range(14): R = rot('z', g.uniform(-40, 40)).astype(np.float32); w, h = .105, .148; p.add(np.float32([(-w, -h, 0), (w, -h, 0), (w, h, 0), (-w, h, 0)])@R.T+np.float32([g.uniform(-.55, .3), g.uniform(-.18, .15), .762+k*.0007]), [(0, 1, 2), (0, 2, 3)], C_['creme']*g.uniform(.55, .95))
    p.cx(.05, -.12, .775, .34, .25, .035, 'verm').cx(.05, -.12, .81, .32, .23, .004, 'creme').rolo((.32, -.2, .775), (.32, -.2, .83), .035, 'madeira', n=12).rolo((.32, -.2, .83), (.32, -.2, .9), .014, 'madeira', n=8).cx(.5, .12, .76, .26, .2, .08, 'preto').rolo((.4, .12, .87), (.6, .12, .87), .028, 'preto')
    p.rolo((-.6, .2, .76), (-.6, .2, .78), .08, 'verde', n=14).rolo((-.6, .2, .78), (-.6, .14, 1.12), .012, 'inox', n=6).rolo((-.6, .16, 1.14), (-.6, .02, 1.06), .05, 'verde', n=14, r2=.1).rolo((-.6, .03, 1.066), (-.6, .02, 1.06), .08, quente, 'luz', n=14)
    return p.cx(.1, -.62, .42, .46, .44, .05, 'escuro').cx(.1, -.83, .47, .44, .04, .55, 'escuro').rolo((.1, -.62, .06), (.1, -.62, .42), .03, 'inox').cx(.1, -.62, .02, .5, .06, .04, 'aco').cx(.1, -.62, .02, .06, .5, .04, 'aco')
FOTOS = (-.76, .2), (-.38, .12), (0, .22), (.38, .1), (.76, .2)   # onde o mapa.py prega os crachas
def quadro_fiscal():
    p, g = Peca(), np.random.default_rng(13); p.cx(0, .02, 0, 2.1, .03, 1.05, 'madeira').cx(0, 0, .05, 2.0, .012, .95, C_['papelao']*.7); fim = np.float32([.1, -.03, .1])
    for x, z in FOTOS: a = np.float32([x, -.03, z+.42]); p.rolo(a, fim, .0035, 'verm', n=4).rolo(a+np.float32([0, .02, 0]), a, .014, 'verm', n=8)
    for _ in range(9): x, z = g.uniform(-.9, .75), g.choice([.07, .78]); p.cx(x, -.008, z, .13, .004, g.uniform(.09, .15), C_['creme']*g.uniform(.5, .9))
    return p.cx(.1, -.012, .055, .3, .004, .12, C_['creme']*.8)
def varal():                                        # o que sobrou de quem ja passou por aqui
    p = Peca(); p.rolo((-.9, 0, 2.3), (.9, 0, 2.3), .02, 'inox')
    for x in (-.65, 0, .65): p.rolo((x, 0, 2.3), (x, 0, 1.75), .008, 'aco', n=5).rolo((x, 0, 1.75), (x, -.06, 1.68), .01, 'inox', n=6).rolo((x, -.06, 1.68), (x, -.02, 1.66), .01, 'inox', n=6)
    for x, c in ((-.65, 'verm'), (.65, 'verde')): p.rolo((x, -.04, 1.7), (x, -.03, 1.52), .05, c, n=12, r2=.17).rolo((x, -.03, 1.52), (x, -.01, 1.02), .17, c, n=12, r2=.21).rolo((x-.14, -.03, 1.5), (x-.24, -.05, 1.05), .06, c, r2=.055).rolo((x+.14, -.03, 1.5), (x+.21, -.02, 1.2), .06, c, r2=.055)
    return p.cx(0, -.06, 1.28, .3, .17, .38, 'azul').cx(0, -.16, 1.31, .22, .05, .17, 'escuro').cx(0, -.05, 1.66, .05, .02, .04, 'escuro')
def apreendidos():
    p, g = Peca(), np.random.default_rng(14); [p.cx(x, 0, 0, .04, .42, 2.0, 'escuro') for x in (-.8, .8)]
    for z in (.1, .6, 1.1, 1.6): p.cx(0, 0, z, 1.6, .42, .03, 'aco'); fila(p, g, -.76, .76, z+.03, -.18, .45, 1, None, .35)
    return p.placa(5, 0, -.215, 2.0, 1.2, .2)
def doca_porta(): p = Peca(); [p.cx(0, 0, .02+k*.15, 3.2, .06 if k % 2 else .085, .145, 'aco') for k in range(20)]; return p.cx(0, -.05, .03, 3.2, .03, .1, 'amarelo')
def doca():
    p = Peca(); p.cx(0, .06, 0, 3.2, .02, 3.1, C_['preto']*.4).cx(-.7, .045, 1.5, .5, .01, .5, frio, 'luz').cx(.7, .045, 1.5, .5, .01, .5, frio, 'luz').cx(0, .045, .5, 2.6, .01, .5, 'branco'); [p.cx(x, -.02, 0, .2, .25, 3.2, 'escuro') for x in (-1.7, 1.7)]; p.cx(0, -.02, 3.1, 3.6, .4, .35, 'escuro')
    for x in (-1.7, 1.7): [p.cx(x, -.15, .1+k*.3, .2, .012, .15, 'amarelo') for k in range(8)]
    return p.placa(4, 0, -.23, 3.5, 2.4, .6).cx(1.98, -.05, 1.1, .18, .12, .3, 'amarelo').cx(1.98, -.12, 1.28, .07, .03, .07, tela, 'luz').cx(1.98, -.12, 1.15, .07, .03, .07, alerta, 'luz')
def portas():
    p = Peca(); p.cx(-.96, 0, 0, .08, .14, 2.5, 'escuro').cx(.96, 0, 0, .08, .14, 2.5, 'escuro').cx(0, 0, 2.42, 2, .14, .1, 'escuro')
    for s in (-1, 1): p.cx(s*.47, 0, .03, .88, .05, 1.15, 'inox').cx(s*.47, 0, 1.75, .88, .05, .63, 'inox').cx(s*.15, 0, 1.18, .24, .05, .57, 'inox').cx(s*.79, 0, 1.18, .24, .05, .57, 'inox').cx(s*.47, -.028, .3, .88, .006, .12, 'verm')
    return p.placa(13, 0, -.08, 2.55, 1.6, .4, verso=True)
def carrinho():
    p = Peca(); B = [(-.24, -.42), (.24, -.42), (.29, .42), (-.29, .42)]
    for z, k in ((.45, .85), (.7, .93), (.95, 1)): [p.rolo((*np.float32(B[i])*k, z), (*np.float32(B[(i+1) % 4])*k, z), .011, 'inox', n=6) for i in range(4)]
    for i in range(4): a, b = np.float32(B[i]), np.float32(B[(i+1) % 4]); [p.rolo((*(a+(b-a)*t)*.85, .45), (*(a+(b-a)*t), .95), .004, 'inox', n=4) for t in np.linspace(0, 1, 9)]
    [p.rolo((x, -.35, .45), (x, .35, .45), .004, 'inox', n=4) for x in np.linspace(-.2, .2, 7)]; [p.rolo((s*.22, .36, .12), (s*.24, .36, .45), .012, 'inox', n=6).rolo((s*.22, .36, .12), (s*.2, -.4, .14), .012, 'inox', n=6) for s in (-1, 1)]; [p.rolo((s*.21-.02, y, .06), (s*.21+.02, y, .06), .06, 'preto', n=12) for s in (-1, 1) for y in (-.38, .36)]; return p.rolo((-.3, .5, 1.02), (.3, .5, 1.02), .018, 'verm').rolo((-.29, .42, .95), (-.29, .5, 1.02), .011, 'inox').rolo((.29, .42, .95), (.29, .5, 1.02), .011, 'inox')
def cestos():
    p = Peca()
    for k in range(6): z = k*.07; p.cx(0, 0, z, .42, .28, .015, 'verm').cx(0, -.15, z, .46, .012, .22, 'verm').cx(0, .15, z, .46, .012, .22, 'verm').cx(-.23, 0, z, .012, .3, .22, 'verm').cx(.23, 0, z, .012, .3, .22, 'verm')
    return p
def lampada(on): p = Peca(); p.cx(0, 0, .04, 1.8, .22, .05, 'escuro').rolo((-.7, 0, .09), (-.7, 0, 1.2), .006, 'aco', n=5).rolo((.7, 0, .09), (.7, 0, 1.2), .006, 'aco', n=5); [p.rolo((-.86, y, .015), (.86, y, .015), .02, frio if on else C_['filme']*.5, 'luz' if on else 'cor') for y in (-.05, .05)]; return p
def camera(): return Peca().rolo((0, .3, 0), (0, .05, -.1), .02, 'aco').cx(0, -.05, -.18, .12, .32, .11, 'branco').rolo((0, -.21, -.125), (0, -.24, -.125), .045, 'preto', n=14).cx(.04, -.215, -.09, .012, .006, .012, alerta, 'luz')
def aereo(i): return Peca().cx(0, 0, 0, 1.84, .02, .5, 'escuro').placa(i, 0, 0, .02, 1.8, .46, verso=True).rolo((-.8, 0, .5), (-.8, 0, 1.6), .006, 'aco', n=5).rolo((.8, 0, .5), (.8, 0, 1.6), .006, 'aco', n=5)
def parede_sinal(i, w, h): return Peca().cx(0, .03, -.03, w+.08, .05, h+.06, 'escuro').placa(i, 0, .003, 0, w, h)
def pilar(): p = Peca(); p.cx(0, 0, 0, .42, .42, 5, 'concreto'); [p.cx(0, 0, .02+k*.24, .432, .432, .12, 'amarelo') for k in range(5)]; return p
def cavalete(): p = Peca(); [p.add(np.float32([(-.16, s*.16, 0), (.16, s*.16, 0), (.13, s*.02, .6), (-.13, s*.02, .6)]), [(0, 1, 2), (0, 2, 3)] if s < 0 else [(0, 2, 1), (0, 3, 2)], C_['amarelo']) for s in (-1, 1)]; return p.placa(14, 0, -.13, .22, .24, .07).placa(14, 0, .13, .22, .24, .07, 180)
def grade(): p = Peca(); p.cx(0, 0, .002, 1.96, 1.96, .004, 'preto'); [p.cx(x, 0, .006, .02, 1.96, .014, 'aco') for x in np.arange(-.95, .96, .1)]; [p.cx(0, y, .006, 1.96, .025, .014, 'aco') for y in (-.97, -.33, .33, .97)]; return p
def mancha(seed, l):
    p, g = Peca(), np.random.default_rng(seed); t = np.linspace(0, 2*np.pi, 40, endpoint=False); r = .32+.06*np.sin(t*3+1)+.05*np.sin(t*7)+g.normal(size=40)*.02
    V = np.concatenate([[(0, 0, .004)], np.stack([r*np.cos(t), r*np.sin(t), 0*t+.004], 1)]); i = np.arange(40); p.add(V, np.stack([0*i, i+1, (i+1) % 40+1], 1), C_['sangue'], N=np.tile(np.float32([0, 0, 1]), (41, 1)))
    if l:                                          # rastro: cinco dedos puxando
        for k in range(5): s = np.linspace(0, l*g.uniform(.7, 1), 30); x = -.2+k*.1+.05*np.sin(s*2+k)+.12*s*(k-2)/5; w = .035*(1-s/s[-1])**.4*(.6+.4*np.abs(np.sin(s*9+k))); V = np.concatenate([np.stack([x-w, -s, 0*s+.005], 1), np.stack([x+w, -s, 0*s+.005], 1)]); i = np.arange(29); p.add(V, np.concatenate([np.stack([i, i+31, i+30], 1)[:, ::1], np.stack([i, i+1, i+31], 1)]), C_['sangue'], N=np.tile(np.float32([0, 0, 1]), (60, 1)))
    return p
def piso(w, h):
    p, g = Peca(), np.random.default_rng(4); nx, ny = int(w), int(h); i, j = np.meshgrid(np.arange(nx), np.arange(ny)); x, y = (i-nx/2).ravel(), (j-ny/2).ravel(); e = .012; q = np.float32([(e, e), (1-e, e), (1-e, 1-e), (e, 1-e)]); V = np.stack([x[:, None]+q[:, 0], y[:, None]+q[:, 1], 0*x[:, None]+0*q[:, 0]], -1).reshape(-1, 3); c = np.where(((i+j) % 2).ravel()[:, None], .05, .13)*np.float32([1, .98, .93])*g.uniform(.65, 1.1, (len(x), 1)); a = np.arange(len(x))[:, None]*4
    return p.add(V, np.concatenate([a+(0, 1, 2), a+(0, 2, 3)]), np.repeat(c, 4, 0)).cx(0, 0, -.2, w, h, .197, 'preto')
def pecas():
    d = {'Rack%d' % k: rack(20+k, False) for k in range(3)}; d.update({'RackDuplo%d' % k: rack(40+k, True) for k in range(2)})
    d.update(Geladeira=geladeira(), Acougue=balcao(True), Padaria=balcao(False), Caixa=caixa(), Esconderijo=esconderijo(), Palete=palete(), Gerador=gerador(), Seguranca=seguranca(), Achados=achados(), Jaula=jaula(), JaulaPorta=jaula_porta(), Armario=armario(), ArmarioPorta=armario_porta(), GradeLoja=grade_loja(), CaixaPapelao=papelao(), MesaPromo=mesa_promo(), Doca=doca(), DocaPorta=doca_porta(), Portas=portas(), Carrinho=carrinho(), Cestos=cestos(), LampadaOn=lampada(True), LampadaOff=lampada(False), Camera=camera(), Pilar=pilar(), Cavalete=cavalete(), Grade=grade(), Poca=mancha(1, 0), Rastro=mancha(2, 3.2), Piso=piso(36, 28), Letreiro=parede_sinal(0, 8, 2), PlacaAcougue=parede_sinal(1, 4, 1), PlacaPadaria=parede_sinal(2, 4, 1), PlacaSorria=parede_sinal(12, 2.4, .6), MesaFiscal=mesa_fiscal(), QuadroFiscal=quadro_fiscal(), Varal=varal(), LanternaMao=Peca().rolo((0, .07, 0), (0, -.06, 0), .018, 'verm', n=20).rolo((0, -.06, 0), (0, -.1, 0), .02, 'escuro', n=20, r2=.034).rolo((0, -.1, 0), (0, -.125, 0), .034, 'aco', n=20).rolo((0, -.1255, 0), (0, -.127, 0), .029, quente, 'luz', n=20), Apreendidos=apreendidos())
    d.update({'Aereo%d' % k: aereo(7+k) for k in range(5)}); d.update({'Item%02d' % i: Peca().prod(i, 0, 0, 0) for i in range(len(P_))})
    d.update(Kit=Peca().cx(0, 0, 0, .34, .14, .24, 'branco').cx(0, -.073, .05, .05, .006, .14, 'verm').cx(0, -.073, .095, .14, .006, .05, 'verm').cx(0, 0, .25, .12, .03, .02, 'escuro'), Fusivel=Peca().rolo((0, 0, .02), (0, 0, .09), .05, 'inox', n=14).rolo((0, 0, .09), (0, 0, .27), .042, quente, 'luz', n=14).rolo((0, 0, .27), (0, 0, .34), .05, 'inox', n=14)); return d
def glb(d, saida):
    b = bytearray(); bv = []; ac = []; X = np.float32([(1, 0, 0), (0, 0, 1), (0, -1, 0)])
    def bruto(x, **k):
        while len(b) % 4: b.append(0)
        bv.append(dict(buffer=0, byteOffset=len(b), byteLength=len(x), **k)); b.extend(x); return len(bv)-1
    def put(a, tipo, ct, alvo=34962, **k): bv_ = bruto(a.tobytes(), target=alvo); ac.append(dict(bufferView=bv_, componentType=ct, count=a.size if tipo == 'SCALAR' else len(a), type=tipo, **k)); return len(ac)-1
    MT = ['cor', 'rotulo', 'placa', 'luz']; ms = []; nd = []; tot = 0
    for nome, p in d.items():
        pr = []
        for m, l in p.b.items():
            o = np.cumsum([0]+[len(x[0]) for x in l[:-1]]); V = np.concatenate([x[0] for x in l]); F = np.concatenate([x[1]+q for x, q in zip(l, o)]); N = un(np.concatenate([x[2] for x in l])+1e-9); C = np.clip(np.concatenate([x[3] for x in l]), 0, 1); assert np.isfinite(V).all() and F.max() < len(V); tot += len(F); Q = (V@X.T).astype('<f4')
            at = dict(POSITION=put(Q, 'VEC3', 5126, min=Q.min(0).tolist(), max=Q.max(0).tolist()), NORMAL=put((N@X.T).astype('<f4'), 'VEC3', 5126), COLOR_0=put((np.c_[C, np.ones(len(C))]*65535).astype('<u2'), 'VEC4', 5123, normalized=True))
            if m in ('rotulo', 'placa'): at['TEXCOORD_0'] = put(np.concatenate([x[4] for x in l]).astype('<f4'), 'VEC2', 5126)
            pr.append(dict(attributes=at, indices=put(F.astype('<u4').ravel(), 'SCALAR', 5125, 34963), material=MT.index(m)))
        nd.append(dict(name='SM_'+nome, mesh=len(ms))); ms.append(dict(name='SM_'+nome, primitives=pr))
    im = [dict(name=n, mimeType='image/png', bufferView=bruto(cv2.imencode('.png', t[..., ::-1])[1].tobytes())) for n, t in (('T_Rotulos', atlas()), ('T_Placas', placas()))]
    mat = lambda n, **k: dict(name='M_'+n, pbrMetallicRoughness=dict(metallicFactor=0, roughnessFactor=.6, **k))
    j = json.dumps(dict(asset=dict(version='2.0', generator='DEU BICHO! Gabriel Teodoro / GATEON Games'), scene=0, scenes=[dict(nodes=list(range(len(nd))))], nodes=nd, meshes=ms, materials=[mat('cor'), mat('rotulo', baseColorTexture=dict(index=0)), mat('placa', baseColorTexture=dict(index=1)), dict(mat('luz'), emissiveFactor=[1, 1, 1])], textures=[dict(source=0), dict(source=1)], images=im, accessors=ac, bufferViews=bv, buffers=[dict(byteLength=len(b)+(-len(b) % 4))])).encode(); j += b' '*(-len(j) % 4)
    while len(b) % 4: b.append(0)
    open(saida, 'wb').write(struct.pack('<III', 0x46546C67, 2, 28+len(j)+len(b))+struct.pack('<II', len(j), 0x4E4F534A)+j+struct.pack('<II', len(b), 0x004E4942)+bytes(b)); print(saida, len(ms), 'pecas', tot, 'tris', round((len(b))/1e6, 1), 'MB')
if __name__ == '__main__': glb(pecas(), sys.argv[1])
