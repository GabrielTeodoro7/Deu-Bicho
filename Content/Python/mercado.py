"""HappyMart grande: tres andares montados da mesma grade que as regras usam (Rules/Planta.h) e dos moveis da planta do autor (Docs/Mapa/HappyMart.json).
No editor: py mercado.py  (mapa.py chama montar_mercado())      Fora dela: python3 mercado.py   confere cada celula contra as caixas de colisao.
Metros na conta: x leste, y sul, z altura do mundo. No mundo: X = 20000 + 100x, Y = 100y, Z = 100z."""
import json, math, os, re
W, H, C = 60, 44, 2.
ALT = (0., 8.5, -7.); TETO = (8., 4.7, 4.6)              # piso e pe direito de cada andar
VAO = .92; RAIO = .34; CORPO = .86                     # altura livre dos vaos; o Chonky que tem de caber
LAJE, PAREDE, BURACO = .5, .15, .6                      # espessura da laje, meia espessura da parede, meio lado do buraco das escadas
def ler(raiz):
    t = open(os.path.join(raiz, 'Source/DeuBicho/Public/Rules/Planta.h'), encoding='utf-8').read(); G = re.findall(r'"([.#HLME]{60})"', t); M = re.findall(r'"([0-3]{60})"', t); assert len(G) == len(M) == 3*H
    j = os.path.join(raiz, 'Docs/Mapa/HappyMart.json'); j = j if os.path.exists(j) else os.path.join(raiz, 'Content/Python/HappyMart.json')
    return dict(G=G, M=M, J=json.load(open(j, encoding='utf-8')), S=[(n, *map(int, r), int(c, 16)) for n, *r, c in re.findall(r'\{"([^"]+)",(\d),(\d+),(\d+),(\d+),(\d+),0x(\w+)\}', t)], L=[(int(a), int(b), n) for a, b, n in re.findall(r'\{(\d+),(\d+),"([^"]+)"\}', t)], A={k: int(v) for k, v in re.findall(r'(Card|Panel|Breaker|Cage|Van)=(\d+)', t)})
# passagens que nao estao no mapa da parede. So cobrem celulas que a grade ja deixa livres: cortina nao barra ninguem, e o Fiscal cabe por baixo dos 3 m
# nome, andar, celulas, bordas com cortina (celula, 'N' 'S' 'L' 'O'), onde fica o ninho e o giro dele, o que esta escrito na parede
# ================================================================ TOM: tudo o que clareia ou escurece a loja esta aqui. Mudou um numero, rode py mapa.py: os materiais trocam de nome sozinhos
# A exposicao, a vinheta e a lanterna sao do jogo (C++). Escureca de um lado so.
TOM = dict(gasto=6, subsolo=2.4, 
    breu=.40,                                          # sem energia, quanto sobra do luar proprio dos materiais: silhueta a um passo, nada no fundo do corredor
    luar=.60,                                           # quanto da propria cor as PECAS mostram no escuro total (era 1.6; branco da camera perto de 10)
    luar_predio=.80,                                  # o mesmo para piso, parede e teto: um pouco mais claro que as pecas, para porta, escada e monstro recortarem (era 2.1)
    luar_patio=1.5, placas=1.1,                        # asfalto; brilho das placas
    poca=(9000, 1300, 38), quente=(1., .70, .40),      # lampada comum: forca, alcance em cm, meio angulo do cone; cor
    falha=(4200, 1050, 46),                            # a que falha, uma por setor: continua acesa sem energia
    cinza=.78,                                         # 0 = luz do setor na cor pura, 1 = branca. Era 0: o piso ficava verde-neon
    nevoa=(.70, (.006, .009, .013)),                   # densidade de cada bolha de 22 m e a cor que ela mesma emite: o fundo fica mais claro que o vulto
    poste=(11000, 1900, 58), lua=32000, marquise=1500, fachada=900, recorte=900)
# marco = o que se reconhece de longe e nao apaga com a energia: forca, alcance em cm, altura
MARCOS = {'Planeta Ervilha': (1100, 800, 1.8), 'Padaria': (3600, 1150, 2.4), 'Hortifrúti': (1500, 900, 3.4), 'Câmara fria': (3400, 1350, 4.6), 'Fliperama': (3000, 1200, 3.6), 'Sala do Fiscal': (2800, 1300, 4.0), 'Segurança': (1300, 850, 2.2), 'Gerador': (2400, 1100, 2.8), 'Caixa 07': (4200, 1500, 4.4), 'Bebidas': (3400, 1350, 2.2), 'Mirante': (1100, 900, 2.6)}
# ================================================================
FACHADA, RUA = 74., 76.6                               # face da loja para o estacionamento; daqui para fora chove
DOCA = (8.3, 11.7, .85, 3.9)                           # vao no muro norte onde o caminhao encosta de re: x, x, z, z
FORA = dict(Asfalto=(.014, .015, .018), Testa=(.16, .018, .018), Montante=(.05, .055, .06), Tinta=(.42, .41, .36), Meiofio=(.40, .28, .03), Mureta=(.12, .12, .115))
MIUDEZA = ('Sacos', 'Cesto', 'CestoFruta', 'Caixotes', 'Guirlanda', 'Presuntos', 'GeloParede', 'Estalactites', 'CanoParede', 'Rolo', 'Armarios', 'Ferramentas', 'Disjuntores', 'Paletes', 'Bombonas', 'Extintor', 'Pilastra', 'Pranchetas', 'Presentes', 'Cabos', 'LuzPrateleira', 'Placar', 'Lateral', 'LateralFria', 'Selos0', 'Selos1', 'Folhetos', 'Lixo', 'Farinha', 'Seta', 'Grade', 'Luminaria', 'Guarda', 'Ninho', 'Cortina', 'Rodape', 'CafeMesas', 'PostoPainel', 'PostoChave')      # some de longe
SEGREDOS = [
    ('Forno', 0, [(1, 15), (1, 16)], [((1, 15), 'N'), ((1, 16), 'S')], (1, 15), 90, 'AQUI É QUENTE.\nELE NÃO SENTE CALOR.'),
    ('Fliperama', 0, [(58, 18), (58, 19)], [((58, 18), 'N'), ((58, 19), 'S')], (58, 19), 90, 'FICHA 1: EU\nFICHA 2: MEU IRMÃO'),
    ('Esteira', 2, [(21, 28), (22, 28)], [((21, 28), 'N'), ((22, 28), 'N')], (22, 28), 0, 'AS CAIXAS SOBEM.\nA GENTE NÃO.'),
    ('Forro', 1, [(15, 5), (16, 5), (17, 5), (18, 5)], [((15, 5), 'S'), ((16, 5), 'S'), ((17, 5), 'S'), ((18, 5), 'S')], (17, 5), 0, 'DAQUI EU VEJO ELE.\nELE ME VIU PRIMEIRO.')]
onde = lambda p: (p//W//H, p % W, p//W % H)
class Plano:
    """tudo o que vai para o nivel, sem Unreal: pecas = (nome, x, y, z, giro, sx, sy, sz); cubos = (cor, x, y, z, hx, hy, hz); colisao igual, com etiqueta; luzes = (nome, x, y, z, cor, forca, alcance, sombra, rede)"""
    def __init__(s, raiz):
        s.d = ler(raiz); s.G, s.M = s.d['G'], s.d['M']; s.pecas, s.cubos, s.colisao, s.luzes, s.tampas = [], [], [], [], []
        s.setor = {(f, x, y): i for i, (_, f, x1, y1, x2, y2, _) in enumerate(s.d['S']) for y in range(y1, y2) for x in range(x1, x2)}
        s.furos = {(max(onde(a), onde(b), key=lambda q: ALT[q[0]])) for a, b, _ in s.d['L']}; s.predio(); s.frente(); s.moveis(); s.ligacoes(); s.enfeites(); s.iluminar()
    def t(s, f, x, y): return s.G[f*H+y][x] if 0 <= x < W and 0 <= y < H else '#'
    def dentro(s, f, x, y): return (f, x, y) in s.setor
    def vazado(s, x, y): return 13 <= y < 27 and (15 <= x < 27 or 33 <= x < 47)      # de onde o mezanino olha para a loja
    def fecha(s, f, a, b): (x, y), (X, Y) = min(a, b), max(a, b); return bool(int(s.M[f*H+y][x]) & (1 if X > x else 2))
    def cubo(s, cor, a, b, etiqueta=None, ver=True):
        q = tuple((a[i]+b[i])/2 for i in range(3))+tuple((b[i]-a[i])/2 for i in range(3)); assert min(q[3:]) > 0, (cor, a, b)
        if ver: s.cubos.append((cor, *q))
        if etiqueta: s.colisao.append((etiqueta, *q))
    def retangulos(s, celulas):
        c = set(celulas); r = []
        while c:
            x, y = min(c, key=lambda q: (q[1], q[0])); X = x
            while (X+1, y) in c: X += 1
            Y = y
            while all((k, Y+1) in c for k in range(x, X+1)): Y += 1
            c -= {(i, j) for i in range(x, X+1) for j in range(y, Y+1)}; r.append((x, y, X+1, Y+1))
        return r
    def laje(s, cor, celulas, f, z0, z1, etiqueta=None):   # os furos das escadas ficam abertos de verdade
        furo = {q[1:] for q in s.furos if q[0] == f}
        for x, y, X, Y in s.retangulos(q for q in celulas if q not in furo): s.cubo(cor, (x*C, y*C, z0), (X*C, Y*C, z1), etiqueta)
        for x, y in furo & set(celulas):
            a, b, c = x*C, y*C, C/2
            for u, v, U, V_ in ((0, 0, C, c-BURACO), (0, c+BURACO, C, C), (0, c-BURACO, c-BURACO, c+BURACO), (c+BURACO, c-BURACO, C, c+BURACO)): s.cubo(cor, (a+u, b+v, z0), (a+U, b+V_, z1), etiqueta)
    def predio(s):
        for i, (n, f, x1, y1, x2, y2, _) in enumerate(s.d['S']):
            cel = [(x, y) for y in range(y1, y2) for x in range(x1, x2)]; s.laje('Piso%02d' % i, cel, f, ALT[f]-(LAJE if f == 1 else .4), ALT[f], 'Piso')
            if f == 0 and n != 'Estacionamento': s.laje('Teto', [q for q in cel if not s.dentro(1, *q) and not s.vazado(*q)], 9, TETO[0], ALT[1])
            if f == 2: s.laje('Teto', cel, 0, ALT[2]+TETO[2], ALT[2]+TETO[2]+.2)
        s.cubo('Teto', (6*C, 5*C, ALT[1]+TETO[1]), (56*C, 34*C, ALT[1]+TETO[1]+.3))
        # paredes finas: trechos seguidos do mesmo tipo viram uma so. Verga = o que sobra em cima de uma passagem
        for f in range(3):
            for vert in (True, False):
                for k in range(1, W if vert else H):
                    trecho = None
                    for m in range((H if vert else W)+1):
                        a, b = ((k-1, m), (k, m)) if vert else ((m, k-1), (m, k)); tipo = s.tipo(f, a, b) if m < (H if vert else W) else None
                        if trecho and trecho[0] != tipo: s.parede(f, vert, k, trecho[1], m, trecho[0]); trecho = None
                        if tipo and not trecho: trecho = (tipo, m)
    def tipo(s, f, a, b):
        da, db = s.dentro(f, *a), s.dentro(f, *b)
        if not da and not db: return None
        fora = b if not db else a if not da else None
        if f == 0 and (a[1], b[1]) == (36, 37): return 'fachada' if s.fecha(f, a, b) else None
        if s.fecha(f, a, b):
            if f == 1 and fora and s.vazado(*fora): return 'guarda'
            if f == 0 and fora and 'Estacionamento' == s.d['S'][s.setor[(f, *(a if da else b))]][0]: return 'muro'
            return 'parede'
        i, j = s.setor.get((f, *a)), s.setor.get((f, *b))
        if i is None or j is None or i == j: return None
        l = [((x, y), (x+(a[0] != b[0]), y+(a[0] == b[0]))) for y in range(H) for x in range(W)] if (i, j) not in s.pares else None
        if l: s.pares[(i, j)] = any(s.setor.get((f, *p)) == i and s.setor.get((f, *q)) == j and s.fecha(f, p, q) for p, q in l if q[0] < W and q[1] < H)
        return 'verga' if s.pares[(i, j)] else None
    pares = {}
    def parede(s, f, vert, k, m0, m1, tipo):
        z = ALT[f]; topo = {'parede': (ALT[1]-LAJE if f == 0 else z+TETO[f]), 'fachada': ALT[1]-LAJE, 'verga': (ALT[1]-LAJE if f == 0 else z+TETO[f]), 'muro': 2.6, 'guarda': z+1.7}[tipo]; base = z+3.3 if tipo == 'verga' else z; cor = 'Muro' if tipo == 'muro' else 'Parede%d' % f
        doca = f == 0 and not vert and k == 1 and tipo == 'parede' and m0*C < DOCA[0] and DOCA[1] < m1*C; q = lambda a, b, z: (a, b, z) if vert else (b, a, z); e = .05 if tipo == 'guarda' else PAREDE; s.cubo(cor, q(k*C-e, m0*C-(PAREDE if tipo in ('parede', 'fachada') else 0), base), q(k*C+e, m1*C+(PAREDE if tipo in ('parede', 'fachada') else 0), topo), None if tipo == 'verga' else 'Parede', tipo in ('parede', 'verga') and not doca)
        if doca:                                           # a colisao continua inteira; so o que se ve e recortado
            a, b, c, d = DOCA; y0, y1 = k*C-e, k*C+e; [s.cubo(cor, (u, y0, v), (U, y1, V_)) for u, v, U, V_ in ((m0*C-PAREDE, z, a, topo), (b, z, m1*C+PAREDE, topo), (a, z, b, z+c), (a, z+d, b, topo))]
        if tipo == 'parede': [s.cubo('Rodape', q(k*C+l*PAREDE-.012, m0*C, z), q(k*C+l*PAREDE+.012, m1*C, z+.22)) for l in (-1, 1)]
        if tipo == 'guarda': [s.pecas.append(('Guarda', *q(k*C, m*C+1, z), 90 if vert else 0, 1, 1, 1)) for m in range(m0, m1)]
    def frente(s):
        """a cara do mercado e tudo o que fica do lado de fora: vidro, portas, letreiro, patio, chuva, ceu e rua"""
        y, e, cb, p = FACHADA, PAREDE, s.cubo, s.peca; aberto = [x for x in range(W) if s.t(0, x, 36) != '#' and s.t(0, x, 37) != '#' and not s.fecha(0, (x, 36), (x, 37))]; s.portas = []; s.portas_ = []; s.folhas = []
        for x in aberto: s.portas[-1].append(x) if s.portas and s.portas[-1][-1] == x-1 else s.portas.append([x])
        cb('Testa', (2, y-e, 4.0), (118, y+e, 9.6)); cb('Montante', (2, y-.2, 3.86), (118, y+.2, 4.05)); [cb('Mureta', (a, y-e, 0), (b, y+e, 4.0)) for a, b in ((2, 14), (106, 118))]
        for x in range(7, 53):
            if x in aberto: continue
            cb('Mureta', (x*C, y-e, 0), (x*C+C, y+e, .28)); cb('Vidro', (x*C, y-.015, .28), (x*C+C, y+.015, 3.86)); cb('Montante', (x*C-.04, y-.09, .28), (x*C+.04, y+.09, 3.86))
        for l in s.portas:
            a, b = l[0]*C, l[-1]*C+C; cb('Montante', (a, y-.12, 2.95), (b, y+.12, 3.15)); cb('Vidro', (a, y-.015, 3.15), (b, y+.015, 3.86)); [cb('Montante', (x-.07, y-.12, 0), (x+.07, y+.12, 3.86)) for x in (a-.07, b+.07)]
            m = (b-a)/2; s.folhas += [(len(s.portas_), a-m/2, m, m), (len(s.portas_), b+m/2, m, -m)]; s.portas_.append((a, b))      # porta, centro aberta, largura, quanto anda em X para fechar
        p('Testeira', 60, y+e, 0); x0, x1, y1 = 14, 106, 88.
        # patio: mureta baixa e alambrado em cima da colisao da grade, portao fechado no meio
        for a, b in (((x0-.1, y1-.1), (54.4, y1+.1)), ((65.6, y1-.1), (x1+.1, y1+.1)), ((x0-.1, y+e), (x0+.1, y1)), ((x1-.1, y+e), (x1+.1, y1))): cb('Mureta', (*a, 0), (*b, .5))
        for a, b in ((14, 54.4), (65.6, 106)): n = round((b-a)/3); [s.pecas.append(('Alambrado', a+(b-a)*(k+.5)/n, y1, .45, 0, (b-a)/n/3, 1, 1)) for k in range(n)]
        for x in (x0, x1): [s.pecas.append(('Alambrado', x, y+13.8*(k+.5)/5+.2, .45, 90, 13.8/15, 1, 1)) for k in range(5)]
        p('PatioEntrada', 60, y1, 0); [p('PatioPoste', x-.46, y1-.18, 0, 180) for x in (20, 37, 83, 100)]
        cb('Meiofio', (x0+.1, RUA-.12, 0), (x1-.1, RUA, .010)); [cb('Tinta', (x, RUA+.2, 0), (x+.55, 79.2, .008)) for x in range(56, 65)]      # faixa de pedestre
        for x in range(17, 105, 3):
            if not 53 < x < 70: cb('Tinta', (x-.05, 78.4, 0), (x+.05, 84, .008))
        s.encontro = (60, 80.4); p('PontoEncontro', *s.encontro, .010); assert all(s.t(0, int((s.encontro[0]+i)//C), int((s.encontro[1]+j)//C)) == '.' for i in (-1.5, 1.5) for j in (-1.5, 1.5)), 'ponto de encontro em cima de alguma coisa'
        # mundo em volta
        for a, b in (((-40, 74, -.4), (14, 88, -.03)), ((106, 74, -.4), (160, 88, -.03)), ((-40, 88, -.4), (160, 170, -.03)), ((-40, -30, -.4), (2, 74, -.03)), ((118, -30, -.4), (160, 74, -.03)), ((2, -30, -.4), (118, 2, -.03))): cb('Asfalto', a, b)
        [p('PatioRua', x, 91, 0) for x in (-4, 60, 124)]; [s.pecas.append(('PatioPredio'+'ABC'[k % 3], -30+k*13, 116+3*(k % 2), 0, 180, 1.55, 1.3, 1.5+.35*(k % 3))) for k in range(15)]; [p('Arvore'+'AB'[k % 2], x, yy, 0, k*70) for k, (x, yy) in enumerate(((10, 92), (24, 105.5), (47, 106), (75, 105), (97, 106), (111, 91), (8, 80), (111, 80)))]
        p('PatioCeu', 60, 70-15.5, 0, 180, k=1); n, *q = s.pecas.pop(); s.pecas.append((n, *q[:4], 1.55, 1.55, 1.55)); s.chuva = [(14+11.5*(k+.5), yy) for k in range(8) for yy in (RUA+11, RUA+22)]+[(x, 1.) for x in (.3, 19.7)]; [p('ChuvaBloco', x, yy, 0) for x, yy in s.chuva]
        # doca: o caminhao esta la fora, de re; aqui dentro so a boca do bau e a carga
        x = (DOCA[0]+DOCA[1])/2; p('PortaoDoca', x, 2+e, 0); p('Caminhao', x, 2-e-3.92, 0, 90)
    def peca(s, nome, x, y, z, g=0, w=None, d=None, base=(1, 1), k=1.):     # w, d: pegada no mundo; base: a da peca
        t = (d, w) if w and g % 180 else (w, d); s.pecas.append((nome, x, y, z, g, *((t[0]/base[0], t[1]/base[1]) if w else (1, 1)), k))
    def moveis(s):
        baixo = {'truck': 1.6, 'cafe': 1.6, 'crate': 2.6, 'ice': 1.6, 'fruit': 1.6, 'plant': 1.6, 'planet': 1.6, 'toys': 1.7, 'till': 1.6, 'car': 1.6, 'returns': 2.2, 'belt': 1.6, 'monitor': 3., 'power': 2.4, 'pipe': 2.6, 'arcade': 2.1, 'meat': 1.7}; s.objetos = []; s.deles = {}; o_ = {}
        for f, a in enumerate(s.d['J']['andares']):
            for n, o in enumerate(a['objetos']):
                cobre = lambda x, y: max(0, min(o['x']+o['w']/2, 2*x+2)-max(o['x']-o['w']/2, 2*x))*max(0, min(o['z']+o['h']/2, 2*y+2)-max(o['z']-o['h']/2, 2*y))/4
                cel = [(x, y) for y in range(H) for x in range(W) if cobre(x, y) >= .45 and s.t(f, x, y) in '#H']
                if cel: o_[len(s.objetos)] = (o['x'], o['z']); s.objetos.append((o['type'], f, cel)); s.deles.update({(f, *q): o['type'] for q in cel})
        for y in range(H):                                 # a planta marca o vao entre dois trechos de prateleira
            for x in range(W):
                if s.t(0, x, y) == 'H' and (0, x, y) not in s.deles: t = s.deles[(0, x, y-1)]; s.objetos.append((t, 0, [(x, y)])); s.deles[(0, x, y)] = t
        for i, (tp, f, cel) in enumerate(s.objetos):
            z = ALT[f]; x0, y0 = min(q[0] for q in cel), min(q[1] for q in cel); x1, y1 = max(q[0] for q in cel)+1, max(q[1] for q in cel)+1; cx, cy, w, d = (x0+x1)*C/2, (y0+y1)*C/2, (x1-x0)*C, (y1-y0)*C; col = sorted({q[0] for q in cel}); lin = sorted({q[1] for q in cel}); m = lambda q: (q[0]*C+1, q[1]*C+1, z)
            for q in cel:
                k = (q[0]*7+q[1]*13) % 6; vao = s.t(f, *q) == 'H'
                if tp == 'shelf': s.peca('GondolaVao' if vao else 'RackDuplo%d' % (k % 2), *m(q), 90); vao or s.peca('Selos%d' % (k % 2), *m(q), 90)
                if tp in ('shelf', 'soda') and not vao:          # tampa nas pontas da fileira
                    for dy, g in ((-1, 180), (1, 0)): s.t(f, q[0], q[1]+dy) in '.LM' and (s.peca('Lateral' if tp == 'shelf' else 'LateralFria', q[0]*C+1, q[1]*C+1+dy, z, g), s.peca('Aviso%02d' % (0, 2, 3, 4, 5, 10, 15, 16, 17, 19, 20, 21)[(q[0]*5+q[1]*3) % 12], q[0]*C+1, q[1]*C+1+dy*1.03, z+1.46, g))
                if tp == 'soda': s.peca('BebidaVao' if vao else 'Geladeira2', *m(q), 90)
                if tp in ('desk', 'bread'): s.peca('MesaBaixa' if tp == 'desk' else 'MesaPao', *m(q))
                if tp in ('crate', 'truck'): s.peca('Pilha%d' % (k % 3), *m(q), 90*(k % 4), k=.72 if tp == 'truck' else 1.15+.12*(k % 3))      # carga baixa diante da doca: por cima se ve a boca do bau
                if tp == 'arcade': s.peca('Arcade', *m(q), 0 if k % 2 else 90)
                if tp == 'belt': s.peca('Esteira%d' % (k % 2), *m(q))
                if tp == 'power': s.peca('QuadroForca', *m(q), 0 if q[1] == lin[-1] else 180)
                if tp == 'meat': s.peca('Acougue', q[0]*C+1, q[1]*C+1, z, 0 if q[1] == lin[-1] else 180, 2, 2, (2, 1.25))
                if vao: s.cubo('', (q[0]*C, q[1]*C, z+VAO), ((q[0]+1)*C, (q[1]+1)*C, z+(3.5 if tp in ('shelf', 'soda') else 1.12)), 'Vao', False)
            if tp in ('fruit', 'toys', 'cafe'): [s.peca({'fruit': 'Banca', 'toys': 'Brinquedo', 'cafe': 'CafeMesas'}[tp], c*C+1, cy, z, 180*((c+i) % 2), 2, d, (2, 4)) for c in col]
            if tp == 'till': [s.peca('Registradora', c*C+1, l*C+2, z, 0, 2, 4, (2, 4)) for c in col for l in lin[::2]]
            if tp == 'pipe': [s.peca('Canos', c*C+1, cy, z, 0, 2, d, (2, 6)) for c in col]
            if tp == 'ice': s.peca('IlhaGelo', cx, cy, z, 90 if w > d else 0, w, d, (2, 4))
            for t, n, b, g in (('oven', 'Forno', (4, 4), -90), ('plant', 'PlantaGrande', (4, 2), 0), ('planet', 'Pedestal', (8, 8), 0), ('returns', 'Devolucao', (8, 4), 0), ('monitor', 'Monitores', (8, 4), 0), ('fan', 'Ventilador', (6, 4), 0 if i % 2 else 180), ('tank', 'Tanque', (4, 4), 0)):
                if tp == t: s.peca(n, cx, cy, z, g, w, d, b)
            if tp == 'car': s.peca('Carro%d' % (i % 3), o_[i][0], cy, z, 180*(i % 2)); w > 3 and s.peca('CarrinhoGasto', x0*C+.45 if o_[i][0] > cx else x1*C-.45, cy+(1.4 if i % 2 else -1.2), z, 15*(i % 3)-15)
            if tp == 'van': s.van = (cx, cy)
            if s.t(f, *cel[0]) != 'H' or tp in ('shelf', 'soda'):
                for x, y, X, Y in s.retangulos(q for q in cel if s.t(f, *q) == '#'): s.cubo('', (x*C, y*C, z), (X*C, Y*C, z+baixo.get(tp, 3.4)), 'Movel', False)
        for f in range(3):                                 # grade de metal faz barulho: tem de ser vista
            [s.peca('Grade', x*C+1, y*C+1, ALT[f]) for y in range(H) for x in range(W) if s.t(f, x, y) == 'M']
    def ligacoes(s):
        for i, (a, b, n) in enumerate(s.d['L']):
            lo, hi = sorted((onde(a), onde(b)), key=lambda q: ALT[q[0]]); x, y = lo[1]*C+1, lo[2]*C+1; sobe = lo[0] == 0; s.peca('EscadaAlta' if sobe else 'EscadaBaixa', x, y, ALT[lo[0]]); s.peca('EscotilhaA' if sobe else 'EscotilhaB', x, y, ALT[hi[0]]); s.tampas.append((n, x, y, ALT[hi[0]]))
            if not sobe:                                   # poco entre o forro do subsolo e o piso da loja
                for dx, dy in ((-1, 0), (1, 0), (0, -1), (0, 1)): e = .06; c = (x+dx*(BURACO+e), y+dy*(BURACO+e)); h = (e if dx else BURACO+2*e, e if dy else BURACO+2*e); s.cubo('Muro', (c[0]-h[0], c[1]-h[1], ALT[2]+TETO[2]), (c[0]+h[0], c[1]+h[1], -.4))
    def enfeites(s):
        p = s.peca
        for i, (n, f, x1, y1, x2, y2, _) in enumerate(s.d['S']):
            if n not in ('Caixa 07', 'Planeta Ervilha', 'Estacionamento', 'Mirante'): p('Setor%02d' % i, (x1+x2)*C/2, (y1+y2)*C/2, ALT[f]+(4.6 if f == 0 else 3.), 0, k=1 if f == 0 else .5)
        for y in (32, 39): p('ToldoVerm', 8.1, y, 2.9, -90)
        for x, y in ((8, 48), (16, 48), (22, 48), (8, 56), (22, 56)): p('ToldoVerde', x, y, 2.5)
        p('Letreiro07', 60, 66.5, 4.4)
        for y in range(4, 74, 8): s.cubo('Viga', (2, y-.18, 7.45), (12, y+.18, 8)); s.cubo('Viga', (112, y-.18, 7.45), (118, y+.18, 8))
        for x in range(4, 118, 6): s.cubo('Viga', (x-.14, 2, 7.55), (x+.14, 10, 8))
        for x in range(16, 112, 8): s.cubo('Viga', (x-.2, 10, 12.7), (x+.2, 68, 13.2))
        for y in range(12, 68, 4): p('Duto4', 38, y+2, 12.2); p('Duto4', 82, y+2, 12.2)
        for x in range(4, 116, 4): p('Duto4', x+2, 23, 6.9, 90)
        x, y = onde(s.d['A']['Cage'])[1:]; s.gaiola = (x*C+1, y*C+1); p('Jaula', *s.gaiola, 0); p('Seguranca', 94, 3.0, 0)
        for (n, f), h in ((('Cisterna', 2), .06), (('Drenagem', 2), .05), (('Bombas', 2), .04)): _, _, x1, y1, x2, y2, _ = next(q for q in s.d['S'] if q[0] == n); s.cubo('Agua', (x1*C+.2, y1*C+.2, ALT[2]), (x2*C-.2, y2*C-.2, ALT[2]+h))
        s.escritos = []
        for i, (n, f, cel, bordas, q, g, frase) in enumerate(SEGREDOS):
            assert all(s.t(f, *c) in '.LM' for c in cel), 'segredo em celula fechada: '+n; z = ALT[f]
            for (x, y), l in bordas: d = dict(N=(0, -1, 0), S=(0, 1, 0), L=(1, 0, 90), O=(-1, 0, 90))[l]; assert not s.fecha(f, (x, y), (x+d[0], y+d[1])) and s.t(f, x+d[0], y+d[1]) != '#', ('cortina na parede', n); p('Cortina', x*C+1+d[0]*.98, y*C+1+d[1]*.98, z, d[2])
            x, y = q; lado = next(((dx, dy, yaw) for dx, dy, yaw in ((-1, 0, 0), (1, 0, 180), (0, -1, 90), (0, 1, -90)) if s.t(f, x+dx, y+dy) == '#' or s.fecha(f, (x, y), (x+dx, y+dy))), None); assert lado, n
            p('Ninho', x*C+1+lado[0]*.35, y*C+1+lado[1]*.35, z, g); s.escritos.append((frase, x*C+1+lado[0]*.80, y*C+1+lado[1]*.80, z+1.25, lado[2])); s.luzes.append(('Segredo%d' % i, x*C+1, y*C+1, z+.55, (1., .52, .20), 130, 340, False, False))
        for k, n, nome in (('Panel', 'PostoPainel', 'painel'), ('Breaker', 'PostoChave', 'chave')): f, x, y = onde(s.d['A'][k]); s.pecas.append((n, x*C+1+.72, y*C+1-.72, ALT[f], 0, 1, 1, 1))
        s.encher()
    # o que encosta na parede e o que pende do teto, por setor; avisos: indices de AVISOS em Art/mercado/pecas.py
    TEMA = {'Padaria': (('Estante', 'Sacos', 'Estante', 'Cesto', 'Caixotes'), 'Guirlanda', (1, 10, 16)), 'Hortifrúti': (('CestoFruta', 'Caixotes', 'Sacos', 'CestoFruta'), 'Guirlanda', (23, 5, 18)), 'Câmara fria': (('GeloParede', 'GeloParede', 'Caixotes'), 'Estalactites', (22, 7)), 'Açougue': (('Caixotes', 'Rolo'), 'Presuntos', (6, 17)), 'Sala do Fiscal': (('Caixotes', 'Rolo'), 'Cabos', (25, 31, 24)), 'Caixa 07': (('Presentes', 'Caixotes', 'Estante', 'Cesto'), 'Pendura', (12, 13, 0, 11)), 'Mercearia': (('Caixotes', 'Estante', 'Sacos'), 'Pendura', (15, 20, 2, 9)), 'Planeta Ervilha': (('Estante', 'Caixotes', 'Presentes'), 'Guirlanda', (5, 13)), 'Bebidas': (('Caixotes', 'Presentes'), 'Pendura', (16, 3, 19, 21)), 'Fliperama': (('Presentes', 'Rolo'), 'Cabos', (27, 11)), 'Brinquedos': (('Presentes', 'Presentes', 'Caixotes'), 'Guirlanda', (28, 0)), 'Cafeteria': (('Estante', 'Sacos', 'Cesto', 'Caixotes'), 'Guirlanda', (14, 1)), 'Devoluções': (('Caixotes', 'Rolo'), 'Cabos', (26,)), 'Corredor de serviço': (('Rolo', 'Caixotes', 'Sacos'), 'Cabos', (8, 9, 14, 31)), 'Docas': (('Caixotes', 'Sacos', 'Rolo'), 'Cabos', (31, 14)), 'Estoque': (('Caixotes', 'Caixotes', 'Rolo'), 'Cabos', (30, 4))}
    # cada sala diz para que serve pelo que esta encostado na parede. A primeira peca volta mais; '' e parede nua, que tambem conta
    TEMA.update({'Corredor de serviço': (('Pilastra', 'Paletes', 'Extintor', 'Bombonas', '', 'Pilastra', 'Disjuntores'), 'Cabos', (8, 9, 14, 31)), 'Docas': (('Paletes', 'Caixotes', 'Pilastra', 'Extintor', 'Sacos'), 'Cabos', (31, 14)), 'Estoque': (('Caixotes', 'Paletes', 'Pilastra', 'Pranchetas'), 'Cabos', (30, 4)),
        'Devoluções': (('Caixotes', 'Pranchetas', 'Paletes'), 'Cabos', (26,)), 'Sala do Fiscal': (('Armarios', 'Pranchetas', '', 'Caixotes', 'Pilastra'), 'Cabos', (25, 31, 24)), 'Açougue': (('Caixotes', 'Bombonas', 'Pilastra', ''), 'Presuntos', (6, 17)), 'Fliperama': (('Presentes', '', 'Extintor'), 'Cabos', (27, 11)),
        'Segurança': (('Armarios', 'Pranchetas', '', 'Extintor'), 'Cabos', (25, 8)), 'Casa de máquinas': (('Disjuntores', 'CanoParede', 'Ferramentas', 'Extintor'), 'Cabos', (30, 31)), 'Dutos': (('CanoParede', 'Pilastra', 'CanoParede', ''), 'Cabos', (8, 30)), 'Passarela oeste': (('Pilastra', '', 'Extintor', 'Rolo'), 'Cabos', (30, 11)), 'Passarela sul': (('Pilastra', 'Caixotes', '', 'Disjuntores'), 'Cabos', (25, 8)), 'Ponte norte': (('Pilastra', '', 'Bombonas', 'Extintor'), 'Cabos', (11, 31)),
        'Bombas': (('CanoParede', 'Ferramentas', 'CanoParede', 'Extintor'), 'Cabos', (29, 30)), 'Filtros': (('CanoParede', 'Bombonas', 'CanoParede', 'Pilastra'), 'Cabos', (29, 8)), 'Gerador': (('Disjuntores', 'Pilastra', 'Disjuntores', 'Extintor'), 'Cabos', (30, 31)), 'Drenagem': (('CanoParede', 'Pilastra', '', 'Rolo'), 'Cabos', (29,)), 'Cisterna': (('Pilastra', 'CanoParede', '', 'Pilastra', ''), 'Cabos', (29, 4)), 'Esteiras': (('Paletes', 'Ferramentas', 'Pilastra', 'Caixotes', 'Pranchetas'), 'Cabos', (8, 31)), 'Triagem': (('Caixotes', 'Paletes', 'Armarios', 'Pranchetas'), 'Cabos', (26, 4)), 'Galeria central': (('Pilastra', '', 'CanoParede', 'Extintor'), 'Cabos', (8, 30))})
    MEZ, SUB = (('Pilastra', 'Caixotes'), 'Cabos', (30, 8, 11, 25)), (('CanoParede', 'Pilastra'), 'Cabos', (29, 8, 30, 4))
    def encher(s):
        """nada disto barra: ou encosta (28 cm), ou esta em cima de um movel, ou pende acima dos 2,9 m, onde nem o Fiscal alcanca"""
        s.encostados = 0; reserva = {onde(c) for l in s.d['L'] for c in l[:2]} | {onde(c) for c in s.d['A'].values()} | {(f, *c) for _, f, cel, *_ in SEGREDOS for c in cel} | {(0, 4, 1), (0, 5, 1)}      # a boca da doca
        for i, (n, f, x1, y1, x2, y2, _) in enumerate(s.d['S']):
            if n == 'Estacionamento': continue
            chao, teto, avisos = s.TEMA.get(n) or (s.MEZ if f == 1 else s.SUB); z = ALT[f]; k = i*3; sujo = i*7
            for y in range(y1, y2):
                for x in range(x1, x2):
                    X, Y = x*C+1, y*C+1; livre = s.t(f, x, y) != '#'
                    if livre and (f, x, y) not in reserva:
                        for dx, dy, g in ((0, -1, 0), (0, 1, 180), (-1, 0, -90), (1, 0, 90)):       # a frente da peca olha para dentro da sala
                            q = (f, x+dx, y+dy)
                            if not (0 <= x+dx < W and 0 <= y+dy < H) or not s.fecha(f, (x, y), (x+dx, y+dy)) or s.tipo(f, min((x, y), q[1:]), max((x, y), q[1:])) != 'parede': continue
                            k += 1; px, py = X+dx*(1-PAREDE-.015), Y+dy*(1-PAREDE-.015)
                            nome = chao[(k+(k*k*7+i) % 13//5) % len(chao)] if k % 4 else ''
                            if nome: s.peca(nome, px, py, z, g); s.encostados += 1
                            if k % 7 == 3 and nome != 'Pilastra': s.peca('Aviso%02d' % avisos[k//7 % len(avisos)], px, py, z+(3.05 if nome == 'Estante' else 2.55 if nome in ('Armarios', 'Ferramentas', 'Pranchetas', 'Extintor', 'Disjuntores') else 1.62 if nome else .75), g)
                            if f == 0 and k % 11 == 2: s.peca('Aviso%02d' % avisos[k//5 % len(avisos)], px, py, z+4.2, g, k=2.4)      # painel enorme la no alto
                    if livre:                              # no chao so o que tem menos de 9 cm: da para pisar
                        h = (x*73+y*151+i*31) % 97; q = 'Tralha%d' % (h % 4) if n == 'Caixa 07' and 15 <= h < 32 else next((q for q, l in (('Farinha' if n == 'Padaria' else 'Seta' if n in ('Caixa 07', 'Mercearia', 'Bebidas') else '', 6), ('Folhetos', 3), ('Lixo', 11)) if q and h < l), None)
                        if q: s.peca(q, X, Y, z+.001*(h % 3), 0 if q == 'Seta' else 90*(h % 4))
                    if (x+2*y+i) % dict(Cabos=13, Pendura=5, Guirlanda=5).get(teto, 4) == 0 and x1 < x < x2-1 and y1 < y < y2-1:
                        if teto == 'Pendura': (y-y1) % 3 == 1 and s.peca('Pendura%02d' % avisos[(x+y) % len(avisos)], X, Y, z+3.7)
                        elif teto in ('Cabos', 'Estalactites'): s.peca(teto, X, Y, (ALT[1]-LAJE if f == 0 else z+TETO[f]), 90*(y % 2), k=1 if f == 0 else .45)
                        else: s.peca(teto, X, Y, z+(.35 if teto == 'Guirlanda' else 0), 90*(y % 2))
        s.peca('Marca', 60, 40, .002); [s.cubo('Viga', (54, y-.15, 7.62), (66, y+.15, 8)) for y in range(28, 64, 4)]
        for tp, f, cel in s.objetos:                       # placa de preco em cima do movel, e luz nas gondolas
            x, y = cel[len(cel)//2]; h = dict(fruit=1.05, toys=.8, crate=0, meat=1.25, ice=1.0, plant=.75, returns=.95).get(tp)
            if h: s.peca('Placar', x*C+1, y*C+1+(1.1 if tp == 'toys' else 0), ALT[f]+h, 0)
            if tp == 'shelf': [s.peca('LuzPrateleira', q[0]*C+1, q[1]*C+1, ALT[f]+(0 if s.t(f, *q) == '#' else .95), 90) for q in cel if s.t(f, *q) == '#']
            if tp == 'till': [s.peca('Pendura%02d' % (32-32+(12, 0, 13, 20)[q[0] % 4]), q[0]*C+1, q[1]*C+1, ALT[f]+3.1) for q in cel[:1]]
    def iluminar(s):
        """pocas isoladas: cada setor tem o seu marco ou uma lampada que falha (ficam sem energia) e, longe dela, lampadas comuns que jogam luz so para baixo"""
        T = TOM; s.cones = {}; F = lambda *q: s.luzes.append((*q, False, False)); pura = {'Caixa 07': (1., .34, .16), 'Bebidas': (.74, .90, 1.), 'Padaria': (1., .52, .20)}
        for n, f, x1, y1, x2, y2, c in s.d['S']:
            if n == 'Estacionamento': continue
            cor = [((c >> k & 255)/255)**2.2 for k in (16, 8, 0)]; cor = pura.get(n) or tuple(round(T['cinza']+(1-T['cinza'])*v/max(cor), 3) for v in cor); w, d = (x2-x1)*C, (y2-y1)*C; z = ALT[f]; no = lambda k: (x1*C+w*k, (y1+y2)*C/2) if w >= d else ((x1+x2)*C/2, y1*C+d*k); nome = n.replace(' ', '')
            if n in MARCOS: m = MARCOS[n]; x, y = no(.5); s.luzes.append((nome+'0', x, y+(3.6 if n == 'Planeta Ervilha' else 0), z+m[2], cor, m[0]*.5, m[1]*.85, n in ('Planeta Ervilha', 'Padaria', 'Sala do Fiscal', 'Câmara fria'), False)); pontos = {'Caixa 07': (.14, .86), 'Planeta Ervilha': (), 'Mirante': ()}.get(n, (.86,) if w*d > 430 else ())
            else: pontos = {'Corredor de serviço': (.12, .5, .88)}.get(n, (.2, .8) if w*d > 480 else (.5,))
            for k, q in enumerate(pontos):
                ruim = k == len(pontos)-1 and n != 'Planeta Ervilha'; m = T['falha' if ruim else 'poca']; x, y = no(q); h = 5.2 if f == 0 else 3.5; s.cones[nome+str(k+1)] = (m[2]+(0 if f == 0 else 14), ruim); s.luzes.append((nome+str(k+1), x, y, z+h, T['quente'] if ruim or f == 0 else (.80, .92, .86), m[0]*(1 if f == 0 else 1.35), m[1], False, not ruim)); s.peca('Luminaria', x, y, z+h+.1)
        for k, x in enumerate((20, 37, 83, 100)): s.cones['Poste%d' % k] = (T['poste'][2], k == 3); F('Poste%d' % k, x, 86.4, 5.15, (1., .56, .22), T['poste'][0], T['poste'][1])
        F('Fachada', 60, 79., 6.6, (1., .10, .07), T['fachada'], 2200); [F('Marquise%d' % k, x, 76.4, 3.5, (1., .74, .50), T['marquise'], 1100) for k, x in enumerate((40, 80))]
        [F('Lua%d' % k, x, 99, 27, (.50, .68, 1.), T['lua'], 5200) for k, x in enumerate((36, 84))]             # canal proprio: so o patio e os predios a recebem, nunca o lado de dentro
        [F('Recorte%d' % k, x, 56, 3.4, (.50, .70, 1.), T['recorte'], 1100) for k, x in enumerate((50.5, 69.5))]  # frio nos cantos da ervilha
        assert len(s.luzes) <= 70, len(s.luzes); assert len({q[0] for q in s.luzes}) == len(s.luzes), 'luz com nome repetido'
        for n, f, x1, y1, x2, y2, _ in s.d['S']: assert any(x1*C <= q[1] <= x2*C and y1*C <= q[2] <= y2*C and abs(q[3]-ALT[f]) < 7 and not q[8] for q in s.luzes), 'setor todo preto sem energia: '+n
    def confere(s):
        """a colisao gerada contra a grade: o que as regras abrem esta livre para o Chonky, o que elas fecham barra"""
        por = {}
        for b in s.colisao:
            for i in range(int((b[1]-b[4]-RAIO)//C), int((b[1]+b[4]+RAIO)//C)+1):
                for j in range(int((b[2]-b[5]-RAIO)//C), int((b[2]+b[5]+RAIO)//C)+1): por.setdefault((i, j), []).append(b)
        def bate(x, y, z0, z1, r=RAIO): return [b for b in por.get((int(x//C), int(y//C)), ()) if b[3]-b[6] < z1 and b[3]+b[6] > z0 and max(abs(x-b[1])-b[4], 0)**2+max(abs(y-b[2])-b[5], 0)**2 < r*r]
        n = dict(livres=0, passagens=0, fechadas=0, vaos=0, cheias=0)
        for f in range(3):
            z = ALT[f]; livre = lambda x, y: s.t(f, x, y) != '#'
            for y in range(H):
                for x in range(W):
                    X, Y = x*C+1, y*C+1
                    if livre(x, y):
                        q = bate(X, Y, z+.02, z+CORPO); assert not q, ('celula tapada', f, x, y, q); n['livres'] += 1; assert (f, x, y) in s.furos or bate(X, Y, z-.1, z-.02, .01), ('sem piso', f, x, y)
                        if s.t(f, x, y) == 'H': q = bate(X, Y, z+.02, z+2.4, .01); assert q and all(b[3]-b[6] >= z+.9 for b in q), ('vao nao barra o Fiscal', f, x, y); n['vaos'] += 1
                    elif s.dentro(f, x, y): assert bate(X, Y, z+.1, z+1.5, .01), ('movel sem colisao', f, x, y); n['cheias'] += 1
                    for dx, dy in ((1, 0), (0, 1)):
                        a, b = (x, y), (x+dx, y+dy)
                        if b[0] >= W or b[1] >= H or not (livre(*a) or livre(*b)): continue
                        caminho = [bate(X+dx*k*.1, Y+dy*k*.1, z+.02, z+CORPO) for k in range(21)]
                        if livre(*a) and livre(*b) and not s.fecha(f, a, b): assert not any(caminho), ('passagem tapada', f, a, b, next(c for c in caminho if c)); n['passagens'] += 1
                        else: assert any(caminho) and any(bate(X+dx*k*.1, Y+dy*k*.1, z+1.3, z+1.5, .02) for k in range(21)), ('atravessa', f, a, b); n['fechadas'] += 1
        for _, x, y, z in s.tampas: assert not bate(x, y, z-LAJE, z-.02, BURACO-.02), 'buraco tapado'
        for _, x, y, z in s.tampas: assert all(bate(x+i, y+j, z-.1, z-.02, .01) for i, j in ((-.8, 0), (.8, 0), (0, -.8), (0, .8))), 'falta piso em volta do buraco'
        for cor, x, y, z, a, b, c in s.cubos: assert not (z+c > 4.3 and y+b > FACHADA+.3), ('teto ou laje em cima do patio', cor, x, y, z)
        for x, y in s.chuva: assert y-11 >= RUA-.01 or y <= 2-PAREDE, ('chuva dentro da loja', x, y)
        for q in s.pecas: assert q[0][:5] != 'Carro' or q[2] > FACHADA+2, ('carro dentro da loja', q); assert q[0] != 'Caminhao' or q[2]+3.9 < 2, 'caminhao dentro da loja'
        for i, (a, b) in enumerate(s.portas_): v = sorted((x+d-w/2, x+d+w/2) for k, x, w, d in s.folhas if k == i); assert abs(v[0][0]-a) < 1e-6 and abs(v[0][1]-v[1][0]) < 1e-6 and abs(v[1][1]-b) < 1e-6, ('porta nao fecha o vao', i, v)
        assert s.van[1] > FACHADA+2 and s.portas == [[15, 16], [28, 29, 30, 31], [43, 44]], s.portas
        assert all(z >= ALT[f_]+2.9 for n_, x, y, z, *_ in s.pecas for f_ in [0 if 0 <= z < 8.4 else 1 if z > 8 else 2] if n_[:7] == 'Pendura'); return n
def montar_mercado(importar, material):
    """monta a loja no nivel aberto; devolve cameras (nome, ator). importar e material sao os de mapa.py"""
    import unreal, random
    E = unreal.EditorAssetLibrary; T = unreal.AssetToolsHelpers.get_asset_tools(); ML = unreal.MaterialEditingLibrary; P = unreal.MaterialProperty; V = unreal.Vector; A = unreal.get_editor_subsystem(unreal.EditorActorSubsystem); RAIZ = unreal.SystemLibrary.get_project_directory(); mundo = lambda x, y, z: V(20000+x*100, y*100, z*100); giro = lambda g, p=0: unreal.Rotator(roll=0, pitch=p, yaw=g)
    pl = Plano(RAIZ); unreal.log('MERCADO grade confere %s' % pl.confere()); A.destroy_actors([a for a in A.get_all_level_actors() if str(a.get_folder_path()).split('/')[0] == 'Mercado'])
    import zlib; versao = '_%08x' % zlib.crc32((repr(sorted(TOM.items())) + 'energia4').encode()); [E.delete_asset(q) for q in E.list_assets('/Game/Materiais', False) if re.search(r'/M_ME_(Cor|Luz|Rotulo2?|Placa\w*|PlacaLoja|Predio\d?|Asfalto)(_\w+)*\.', q) and versao not in q]      # tons antigos: o disco agradece
    M_ = lambda n: E.load_asset('/Game/Materiais/' + n); velhas = '/Game/Modelos/Mercado/Mercado/Textures'; glb = os.path.join(RAIZ, 'Modelos', 'Mercado.glb'); disco = os.path.join(RAIZ, 'Content', 'Modelos', 'Mercado', 'Mercado', 'StaticMeshes'); feito = max([os.path.getmtime(os.path.join(disco, f)) for f in os.listdir(disco)], default=0) if os.path.isdir(disco) else 0
    if feito < os.path.getmtime(glb) and E.does_directory_exist(velhas): unreal.log('MERCADO texturas velhas apagadas: %s' % E.delete_directory(velhas))      # a importacao troca as malhas e reaproveita a textura que achar
    me = importar('Mercado'); png = max((f for f in os.listdir(os.path.join(RAIZ, 'Modelos')) if f.startswith('MercadoPlacas_') and f.endswith('.png')), key=lambda f: os.path.getmtime(os.path.join(RAIZ, 'Modelos', f)))[:-4]; pm = importar(png, 'png'); loja = importar('Loja'); placa, rot = (next(a for a in l if isinstance(a, unreal.Texture2D) and k in a.get_name()) for l, k in ((pm, png), (loja, 'otulo'))); AMB = 'float3(.55, .74, 1.)*(.75 + .45*saturate(N.z))'
    gasto = next(a for a in importar('MercadoDesgaste', 'png') if isinstance(a, unreal.Texture2D))      # Art/mercado/desgaste.py: medida, nao cor
    if gasto.get_editor_property('srgb'): gasto.set_editor_property('srgb', False); gasto.set_editor_property('compression_settings', unreal.TextureCompressionSettings.TC_MASKS); E.save_loaded_asset(gasto)
    # Tudo que e da loja passa pela mesma vida: sujeira em mancha, risco que mostra o de baixo, po em cima, umidade perto do chao. Pelo mundo, para duas caixas lado a lado nao sairem iguais.
    GASTO = '''float3 a = abs(N); float2 u = a.z > .6 ? W.xy : a.x > a.y ? W.yz : W.xz; float4 g = Texture2DSample(T, TSampler, u/410.), f = Texture2DSample(T, TSampler, u/97. + .37); float zc = W.z < -60 ? W.z + 700 : W.z > 790 ? W.z - 850 : W.z; float pe = 1 - smoothstep(0., 34., zc)*1.;
'''
    SUJA = '''float cartao = saturate((c.r - c.b*1.9)*9.)*step(c.g, c.r*.86); c *= lerp(1.18, .58, smoothstep(.38, .86, g.r)); c *= lerp(.84, 1.12, f.b); c = lerp(c, c*float3(.60, .50, .40), smoothstep(.62, .92, f.r)*.55);
c = lerp(c, c*1.7 + .022, saturate(f.g*1.2)*(1 - cartao*.4)*.75); c *= 1 - cartao*.10*(.5 + .5*sin(u.x*4.2)); c *= 1 - .42*pe*(1 - saturate(N.z)*.6); c = lerp(c, dot(c, float3(.35, .5, .15)).xxx*1.15 + .008, saturate(N.z)*.38*smoothstep(.3, .7, g.b));
float mx = max(c.r, max(c.g, c.b)), viva = (mx - min(c.r, min(c.g, c.b)))/(mx + 1e-4); c = lerp(c, lerp(dot(c, float3(.35, .5, .15)).xxx, c, .52), smoothstep(.45, .92, viva)); c = c/(1 + .55*mx);       // tinta velha: nada na loja e mais vivo que as placas
'''
    RELEVO = '''float e = 1.1; float2 v = u/97. + .37; float h0 = Texture2DSample(T, TSampler, v).b - Texture2DSample(T, TSampler, v).g*.8, hx = Texture2DSample(T, TSampler, v + float2(e/97., 0)).b - Texture2DSample(T, TSampler, v + float2(e/97., 0)).g*.8, hy = Texture2DSample(T, TSampler, v + float2(0, e/97.)).b - Texture2DSample(T, TSampler, v + float2(0, e/97.)).g*.8;
float3 U = a.z > .6 ? float3(1, 0, 0) : a.x > a.y ? float3(0, 1, 0) : float3(1, 0, 0), VV = a.z > .6 ? float3(0, 1, 0) : float3(0, 0, 1); return normalize(N - (U*(hx - h0) + VV*(hy - h0))*%s);'''
    def textura(no, y): t = no(unreal.MaterialExpressionTextureObject, y); t.set_editor_property('texture', gasto); t.set_editor_property('sampler_type', unreal.MaterialSamplerType.SAMPLERTYPE_MASKS); return t
    def custom(m, no, cod, tipo, prop, y, **e):
        x = no(unreal.MaterialExpressionCustom, y, -400); l = []
        for q in e: i = unreal.CustomInput(); i.set_editor_property('input_name', q); l.append(i)
        x.set_editor_property('inputs', l); x.set_editor_property('output_type', getattr(unreal.CustomMaterialOutputType, tipo)); x.set_editor_property('code', cod)
        for q, (a, s) in e.items():
            if not ML.connect_material_expressions(a, s, x, q): unreal.log_warning('MERCADO %s: %s nao ligou' % (m.get_name(), q))
        if not ML.connect_material_property(x, '', prop): unreal.log_warning('MERCADO %s: %s nao ligou' % (m.get_name(), prop))
    def energia(m, no, y):                             # 1 com a loja ligada, 0 quando a forca cai: quem muda e o MartStage
        q = no(unreal.MaterialExpressionCollectionParameter, y); q.set_editor_property('collection', E.load_asset('/Game/Materiais/MPC_Loja')); q.set_editor_property('parameter_name', 'Energia'); return q
    LIGA = 'lerp(%.3f, 1., Liga)' % TOM['breu']
    def fecha_(m): [m.set_editor_property(k, True) for k in ('used_with_nanite', 'used_with_instanced_static_meshes')]; ML.recompile_material(m); E.save_loaded_asset(m); return m
    def ambiente(nome, tex, rugo, acesa=0.):           # so do mercado: a propria cor acende um fio de luar. Sem energia e sem lanterna ainda se ve a silhueta, e nao custa lampada
        nome += versao; p = '/Game/Materiais/' + nome
        if E.does_asset_exist(p): return E.load_asset(p)
        m = T.create_asset(nome, '/Game/Materiais', unreal.Material, unreal.MaterialFactoryNew()); no = lambda c, y, x=-900: ML.create_material_expression(m, c, x, y); b, s = no(unreal.MaterialExpressionTextureSample if tex else unreal.MaterialExpressionVertexColor, 0), 'RGB' if tex else ''
        if tex: b.set_editor_property('texture', tex)
        m.set_editor_property('tangent_space_normal', False); l = dict(W=(no(unreal.MaterialExpressionWorldPosition, 700), ''), N=(no(unreal.MaterialExpressionVertexNormalWS, 350), ''), T=(textura(no, 900), ''))
        custom(m, no, GASTO + 'float3 c = B.rgb; ' + SUJA + 'return c;', 'CMOT_FLOAT3', P.MP_BASE_COLOR, 0, B=(b, s), **l); custom(m, no, GASTO + 'return saturate(%.2f + .30*(g.r - .5) + .22*(f.b - .5) - .18*f.g - .16*pe);' % (rugo+.08), 'CMOT_FLOAT1', P.MP_ROUGHNESS, 500, **l); custom(m, no, GASTO + RELEVO % '.55', 'CMOT_FLOAT3', P.MP_NORMAL, 800, **l)
        custom(m, no, 'float vm = max(B.r, max(B.g, B.b)); return lerp(B, vm*.55, .45*smoothstep(.45, .92, (vm - min(B.r, min(B.g, B.b)))/(vm + 1e-4)))*(%s*%.2f*(W.z < -60 ? %.2f : 1.)*%s + %.2f*lerp(.03, 1., Liga));' % (AMB, TOM['luar'], TOM['subsolo'], LIGA, acesa), 'CMOT_FLOAT3', P.MP_EMISSIVE_COLOR, 250, B=(b, s), N=l['N'], W=l['W'], Liga=(energia(m, no, 1100), '')); return fecha_(m)
    def aceso():                                       # geladeira, varal, letreiro de preco, tela: tudo que liga na tomada apaga com a loja
        p = '/Game/Materiais/M_ME_Luz' + versao
        if E.does_asset_exist(p): return E.load_asset(p)
        m = T.create_asset('M_ME_Luz' + versao, '/Game/Materiais', unreal.Material, unreal.MaterialFactoryNew()); no = lambda c, y, x=-900: ML.create_material_expression(m, c, x, y); b = no(unreal.MaterialExpressionVertexColor, 0)
        custom(m, no, 'return B.rgb*.35;', 'CMOT_FLOAT3', P.MP_BASE_COLOR, 0, B=(b, '')); custom(m, no, 'float k = dot(B.rgb, float3(.3, .6, .1)); return lerp(k.xxx, B.rgb, .72)*lerp(.05, 3.2, Liga);', 'CMOT_FLOAT3', P.MP_EMISSIVE_COLOR, 300, B=(b, ''), Liga=(energia(m, no, 500), '')); return fecha_(m)
    mats = {'cor': ambiente('M_ME_Cor', None, .5), 'rotulo': ambiente('M_ME_Rotulo2', rot, .4, .25), 'placa': ambiente('M_ME_Placa_' + png[-8:], placa, .5, TOM['placas']), 'luz': aceso()}; [(m.set_editor_property('used_with_instanced_static_meshes', True), ML.recompile_material(m), E.save_loaded_asset(m)) for m in mats.values() if not m.get_editor_property('used_with_instanced_static_meshes')]; S = {a.get_name().replace('SM_', ''): a for a in loja if isinstance(a, unreal.StaticMesh)}; troca = {'M_HM_Luz': mats['luz'], 'M_HM_Cor': mats['cor'], 'M_HM_Rotulo': mats['rotulo'], 'M_HM_Placa': ambiente('M_ME_PlacaLoja', next(a for a in loja if isinstance(a, unreal.Texture2D) and 'laca' in a.get_name()), .5, TOM['placas']*.7)}
    for a in me:
        if not isinstance(a, unreal.StaticMesh): continue
        for i, sm in enumerate(a.get_editor_property('static_materials')): s = str(sm.get_editor_property('material_slot_name')).lower() + (sm.material_interface.get_name().lower() if sm.material_interface else ''); a.set_material(i, next((m for k, m in mats.items() if k in s), mats['cor']))
        E.save_loaded_asset(a); S[a.get_name().replace('SM_', '')] = a
    next(a for a in A.get_all_level_actors() if a.get_actor_label() == 'MartStage').set_editor_properties(dict(cart_wheel=S['RodaCarro'], cart=S['CarrinhoGasto']))
    S.update({a.get_name().replace('SM_', ''): a for a in importar('Patio') if isinstance(a, unreal.StaticMesh)})      # cerca, postes, portao, rua, predios e ceu do quintal, ja com material
    z = S['ChuvaBloco'].get_editor_property('nanite_settings'); z.set_editor_property('enabled', False); S['ChuvaBloco'].set_editor_property('nanite_settings', z); E.save_loaded_asset(S['ChuvaBloco'])      # transparente nao vive em Nanite
    def asfalto():                                     # brita que recebe a luz do poste, poca que devolve o letreiro, aneis de gota
        p = '/Game/Materiais/M_ME_Asfalto' + versao
        if E.does_asset_exist(p): return E.load_asset(p)
        m = T.create_asset('M_ME_Asfalto' + versao, '/Game/Materiais', unreal.Material, unreal.MaterialFactoryNew()); no = lambda c, y, x=-900: ML.create_material_expression(m, c, x, y); m.set_editor_property('tangent_space_normal', False); w, t, r = no(unreal.MaterialExpressionWorldPosition, 0), no(unreal.MaterialExpressionTime, 200), no(unreal.MaterialExpressionNoise, 400)
        for k, v in (('scale', .0045), ('levels', 4), ('output_min', .0), ('output_max', 1.), ('turbulence', False)): r.set_editor_property(k, v)
        BRITA = 'float h = 0; for (int k = 0; k < 3; k++) { float2 u = mul(float2x2(.8, .6, -.6, .8), W.xy/(k == 0 ? 1.3 : k == 1 ? 4.1 : 19.)) + k*7.3, q = floor(u), f = frac(u); f = f*f*(3 - 2*f); float4 e = frac(sin(float4(dot(q, float2(12.99, 78.23)), dot(q + float2(1, 0), float2(12.99, 78.23)), dot(q + float2(0, 1), float2(12.99, 78.23)), dot(q + 1, float2(12.99, 78.23))))*43758.55); h += lerp(lerp(e.x, e.y, f.x), lerp(e.z, e.w, f.x), f.y)*(k == 0 ? .30 : k == 1 ? .38 : .32); } float p = smoothstep(.50, .60, R); float3 c = float3(.062, .066, .074)*lerp(.65, 1.45, h)*lerp(1., .28, p);'
        custom(m, no, BRITA + 'return c;', 'CMOT_FLOAT3', P.MP_BASE_COLOR, 0, W=(w, ''), R=(r, '')); custom(m, no, 'return lerp(.46, .06, smoothstep(.50, .60, R));', 'CMOT_FLOAT1', P.MP_ROUGHNESS, 300, R=(r, '')); custom(m, no, BRITA + 'return c*float3(.55, .74, 1.)*%.2f;' % TOM['luar_patio'], 'CMOT_FLOAT3', P.MP_EMISSIVE_COLOR, 600, W=(w, ''), R=(r, ''))
        custom(m, no, '''float2 g = 0; for (int i = 0; i < 2; i++) { float2 p = W.xy/(22. + i*15.) + i*float2(3.7, 9.1); float h = frac(sin(dot(floor(p), float2(127.1, 311.7)) + i*17.)*43758.5453); float a = frac(T*(1.05 - i*.17) + h); float2 d = frac(p) - .5; float l = length(d) + 1e-4, r = a*.33; g += d/l*sin((l - r)*85.)*exp(-abs(l - r)*24.)*(1 - a)*(1 - a)*smoothstep(.5, .36, l); }
return normalize(float3(g*.22*smoothstep(.45, .60, R), 1));''', 'CMOT_FLOAT3', P.MP_NORMAL, 900, W=(w, ''), T=(t, ''), R=(r, '')); return fecha_(m)
    def vidro():
        p = '/Game/Materiais/M_ME_Vidro3'
        if E.does_asset_exist(p): return E.load_asset(p)
        m = T.create_asset('M_ME_Vidro3', '/Game/Materiais', unreal.Material, unreal.MaterialFactoryNew()); no = lambda c, y, x=-900: ML.create_material_expression(m, c, x, y); m.set_editor_property('blend_mode', unreal.BlendMode.BLEND_TRANSLUCENT); m.set_editor_property('two_sided', True); m.set_editor_property('translucency_lighting_mode', unreal.TranslucencyLightingMode.TLM_SURFACE_PER_PIXEL_LIGHTING); c = no(unreal.MaterialExpressionConstant3Vector, 0); c.set_editor_property('constant', unreal.LinearColor(.02, .035, .04)); ML.connect_material_property(c, '', P.MP_BASE_COLOR)
        for v, pr, y in ((.35, P.MP_ROUGHNESS, 200), (0., P.MP_SPECULAR, 400), (.30, P.MP_OPACITY, 300)): k = no(unreal.MaterialExpressionConstant, y); k.set_editor_property('r', v); ML.connect_material_property(k, '', pr)
        m.set_editor_property('used_with_instanced_static_meshes', True); ML.recompile_material(m); E.save_loaded_asset(m); return m
    LADRILHO = '''float3 a = abs(N); float3 c = C.rgb; float z = W.z < -60 ? W.z + 700 : W.z > 790 ? W.z - 850 : W.z; float v;
if (a.z > .5) {
  float2 q = W.xy/100.; float2 t = floor(q), f = frac(q); float h = frac(sin(dot(t, float2(12.99, 78.23)))*43758.55), g = frac(sin(dot(t, float2(39.35, 11.14)))*24634.63); float j = smoothstep(.003, .012, min(min(f.x, f.y), min(1 - f.x, 1 - f.y)));
  float2 b = floor(W.xy/600.); float d = frac(sin(dot(b, float2(27.6, 57.5)))*13758.5) > .55 ? (fmod(abs(t.x + t.y), 2.) < .5 ? .78 : 1.14) : 1.; v = d*lerp(.86, 1.12, h)*(g > .95 ? .45 : g < .03 ? 1.35 : 1.)*lerp(.6, 1., j)*lerp(1.12, .70, smoothstep(.35, .85, R));
} else {
  float u = (a.x > .5 ? W.y : W.x)/240.; float l = z/120.; float h = frac(sin(floor(u)*12.99 + floor(l)*78.2)*43758.5); float j = smoothstep(.002, .008, min(min(frac(u), 1 - frac(u))*2., min(frac(l), 1 - frac(l))));
  v = lerp(.92, 1.06, h)*lerp(.62, 1., j)*lerp(.62, 1.05, saturate(z/260.))*lerp(1.1, .82, R); if (z > 0 && z < 138) c *= .55; if (z > 132 && z < 146) c = float3(.20, .022, .02);
}
return c*v;'''
    def predio():                                      # ladrilho de 1 m pelo mundo, junta escura, umidade em mancha; a cor vem de cada setor
        p = '/Game/Materiais/M_ME_Predio5' + versao
        if E.does_asset_exist(p): return E.load_asset(p)
        m = T.create_asset('M_ME_Predio5' + versao, '/Game/Materiais', unreal.Material, unreal.MaterialFactoryNew()); no = lambda c, y, x=-900: ML.create_material_expression(m, c, x, y); w = no(unreal.MaterialExpressionWorldPosition, 0); c = no(unreal.MaterialExpressionVectorParameter, 200); c.set_editor_property('parameter_name', 'Tinta'); c.set_editor_property('default_value', unreal.LinearColor(.05, .055, .06, 1)); n = no(unreal.MaterialExpressionVertexNormalWS, 400); r = no(unreal.MaterialExpressionNoise, 600)
        for k, v in (('scale', .004), ('levels', 3), ('output_min', .0), ('output_max', 1.), ('turbulence', False)): r.set_editor_property(k, v)
        def conta(cod, tipo, prop, y, **e):
            x = no(unreal.MaterialExpressionCustom, y, -400); l = []
            for q in e: i = unreal.CustomInput(); i.set_editor_property('input_name', q); l.append(i)
            x.set_editor_property('inputs', l); x.set_editor_property('output_type', getattr(unreal.CustomMaterialOutputType, tipo)); x.set_editor_property('code', cod); [ML.connect_material_expressions(a, '', x, q) for q, a in e.items()]
            if not ML.connect_material_property(x, '', prop): unreal.log_warning('MERCADO material %s' % prop)
        m.set_editor_property('tangent_space_normal', False); t4 = textura(no, 1000); meio = 'float4 g = Texture2DSample(T, TSampler, (a.z > .5 ? W.xy : a.x > .5 ? W.yz : W.xz)/520.), f = Texture2DSample(T, TSampler, (a.z > .5 ? W.xy : a.x > .5 ? W.yz : W.xz)/143. + .61); v *= lerp(1.16, .52, smoothstep(.40, .88, g.r))*lerp(.88, 1.10, f.b); v *= 1 - .45*smoothstep(.70, .95, f.r); v = lerp(v, v*1.8 + .1, f.g*.55); if (a.z < .5) v *= lerp(.50, 1., smoothstep(0., 42., z)); '
        conta(LADRILHO.replace('return c*v;', meio + 'return c*v;'), 'CMOT_FLOAT3', P.MP_BASE_COLOR, 0, W=w, N=n, C=c, R=r, T=t4); conta(GASTO + 'return saturate(N.z > .5 ? lerp(.74, .34, smoothstep(.58, .92, R)) + .22*(f.b - .5) + .24*(g.r - .5) : .80 + .25*(g.r - .5) - .2*pe);', 'CMOT_FLOAT1', P.MP_ROUGHNESS, 400, N=n, R=r, W=w, T=t4); conta(GASTO + RELEVO % '.38', 'CMOT_FLOAT3', P.MP_NORMAL, 1200, N=n, W=w, T=t4)
        custom(m, no, LADRILHO.replace('return c*v', 'return c*v*%s*%.2f*(W.z < -60 ? %.2f : 1.)*%s' % (AMB, TOM['luar_predio'], TOM['subsolo'], LIGA)), 'CMOT_FLOAT3', P.MP_EMISSIVE_COLOR, 800, W=(w, ''), N=(n, ''), C=(c, ''), R=(r, ''), Liga=(energia(m, no, 1500), '')); return fecha_(m)
    base = predio()
    def tinta(n, cor):
        p = '/Game/Materiais/MI_ME_' + n; mi = E.load_asset(p) if E.does_asset_exist(p) else T.create_asset('MI_ME_' + n, '/Game/Materiais', unreal.MaterialInstanceConstant, unreal.MaterialInstanceConstantFactoryNew()); ML.set_material_instance_parent(mi, base); ML.set_material_instance_vector_parameter_value(mi, 'Tinta', unreal.LinearColor(*cor, 1)); E.save_loaded_asset(mi); return mi
    cores = dict(Teto=(.030, .034, .040), Parede0=(.115, .125, .115), Parede1=(.095, .115, .120), Parede2=(.080, .110, .105), Rodape=(.10, .012, .012), Viga=(.035, .038, .042), Muro=(.05, .05, .052)); cores.update(FORA); cores.update({'Piso%02d' % i: tuple(.030+.055*((q[6] >> k & 255)/255)**2.2 for k in (16, 8, 0)) for i, q in enumerate(pl.d['S'])}); cm = {n: tinta(n, c) for n, c in cores.items()}; cm['Agua'] = M_('M_HM_Agua') if E.does_asset_exist('/Game/Materiais/M_HM_Agua') else M_('M_HM_PisoMolhado'); cm['Vidro'] = vidro(); patio = [q[0] for q in pl.d['S']].index('Estacionamento'); chove = asfalto(); cm.update({'Asfalto': chove, 'Piso%02d' % patio: chove}); proprio = {'ChuvaBloco': M_('M_TI_Chuva2')}
    sds = unreal.get_engine_subsystem(unreal.SubobjectDataSubsystem); FL = unreal.SubobjectDataBlueprintFunctionLibrary; cubo = E.load_asset('/Engine/BasicShapes/Cube'); falhas = []
    def guarda(a, nome, pasta, *tags): a.set_folder_path('Mercado/' + pasta); a.set_actor_label(nome); a.set_editor_property('tags', list(tags)); return a
    def muitos(nome, malha, l, pasta, mat=None, colide=False, *tags):    # l = [Transform]: uma peca, muitas copias, um ator
        a = guarda(A.spawn_actor_from_class(unreal.Actor, mundo(60, 40, 0)), 'ME_' + nome, pasta, *tags); c = None; a.root_component.set_mobility(unreal.ComponentMobility.STATIC)      # raiz movel nao segura copia fixa: no Play tudo se solta
        try: h = sds.k2_gather_subobject_data_for_instance(a)[0]; q, porque = sds.add_new_subobject(unreal.AddNewSubobjectParams(parent_handle=h, new_class=unreal.HierarchicalInstancedStaticMeshComponent)); c = FL.get_object(sds.k2_find_subobject_data_from_handle(q))
        except Exception as e: porque = e
        if not c: falhas.append('%s: %s' % (nome, porque)); A.destroy_actor(a); c = None
        if c:
            c.set_mobility(unreal.ComponentMobility.STATIC); c.set_static_mesh(malha); c.add_instances(l, False, True)
            if nome in MIUDEZA or nome.startswith('Aviso'): c.set_cull_distances(3500, 4500)
            if pasta == 'Patio': c.set_lighting_channels(True, True, False)
            return ajusta(c, mat, colide)
        for t in l: b = guarda(A.spawn_actor_from_object(malha, t.translation), 'ME_' + nome, pasta, *tags); b.set_actor_transform(t, False, False); ajusta(b.static_mesh_component, mat, colide)
    vistos = set()
    def serve(k):                                      # material vindo de outra cena: sem esta marca a copia instanciada sai cinza
        b = k.get_base_material() if k else None
        if not b or b.get_name() in vistos: return
        vistos.add(b.get_name())
        if not b.get_editor_property('used_with_instanced_static_meshes'): b.set_editor_property('used_with_instanced_static_meshes', True); ML.recompile_material(b); E.save_loaded_asset(b)
    def ajusta(c, mat, colide):
        if mat: c.set_material(0, mat)
        else:                                          # peca da loja antiga: a malha e dos filmes, entao a troca de material e so nesta copia
            for i in range(c.get_num_materials()): k = c.get_material(i); k and k.get_name() in troca and c.set_material(i, troca[k.get_name()])
        if not colide: [serve(c.get_material(i)) for i in range(c.get_num_materials())]
        if colide: c.set_collision_profile_name('BlockAll'); c.set_hidden_in_game(True); c.set_visibility(False); c.set_cast_shadow(False)
        else: c.set_collision_enabled(unreal.CollisionEnabled.NO_COLLISION)
        if mat and mat in (proprio['ChuvaBloco'], cm['Vidro']) or c.static_mesh and 'Ceu' in c.static_mesh.get_name(): c.set_cast_shadow(False)
    tr = lambda p, g=0, s=(1, 1, 1): unreal.Transform(location=mundo(*p), rotation=giro(g), scale=V(*s)); por = {}
    for n, x, y, z, g, sx, sy, sz in pl.pecas: por.setdefault((n, 'Patio' if y > FACHADA+.1 or y < 0 else 'Terreo' if 0 <= z < 8.4 else 'Mezanino' if z > 8 else 'Subsolo'), []).append(tr((x, y, z), g, (sx, sy, sz)))
    for (n, pasta), l in por.items(): S.get(n) and muitos(n, S[n], l, pasta, proprio.get(n)) or (n in S or unreal.log_warning('MERCADO falta a peca %s' % n))
    por = {}
    for n, x, y, z, a, b, c in pl.cubos: por.setdefault(n, []).append(tr((x, y, z), 0, (2*a, 2*b, 2*c)))
    for n, l in por.items(): muitos(n, cubo, l, 'Patio' if n in FORA or n == 'Piso%02d' % patio else 'Predio', cm[n])
    por = {}
    for n, x, y, z, a, b, c in pl.colisao: por.setdefault(n, []).append(tr((x, y, z), 0, (2*a, 2*b, 2*c)))
    for n, l in por.items(): muitos('Colisao' + n, cubo, l, 'Colisao', None, True, 'MercadoColisao', *(['Shelf'] if n == 'Movel' else []))
    def solto(malha, p, g, nome, *tags): a = guarda(A.spawn_actor_from_object(malha, mundo(*p)), nome, 'Marcos', *tags); a.set_actor_rotation(giro(g), False); c = a.static_mesh_component; c.set_mobility(unreal.ComponentMobility.MOVABLE); c.set_collision_enabled(unreal.CollisionEnabled.NO_COLLISION); return a, c
    for i, (n, x, y, z) in enumerate(pl.tampas):       # invisivel: segura quem so passa por cima do buraco. Quem sobe ou desce desliga a colisao desta
        a, c = solto(cubo, (x, y, z-.05), 0, 'Tampa_' + n, 'Tampa', 'Tampa%d' % i); a.set_actor_scale3d(V(2*BURACO, 2*BURACO, .1)); c.set_collision_enabled(unreal.CollisionEnabled.QUERY_AND_PHYSICS); c.set_collision_profile_name('BlockAll'); c.set_hidden_in_game(True); c.set_visibility(False)
    solto(S['Mascote'], (60, 50, 4.3), 0, 'Mascote', 'Planeta')      # uma placa, parada, de costas para o breu: o planeta aceso de 6,4 m roubava a cena de tudo
    for i, x, larg, anda in pl.folhas:                 # abertas. Para fechar: X do mundo + o numero da etiqueta Anda (cm). Sem colisao: quem fecha liga
        a, c = solto(S['Folha'], (x, FACHADA+.17, 0), 0, 'PortaFachada%d%s' % (i, 'E' if anda > 0 else 'D'), 'PortaFachada', 'Porta%d' % i, 'Anda%+d' % round(anda*100)); a.set_actor_scale3d(V(larg/2, 1, 1)); q, c = solto(cubo, (x, FACHADA+.17, 1.5), 0, 'VidroFachada%d' % i, 'VidroFachada'); q.set_actor_scale3d(V(larg-.1, .012, 2.7)); c.set_material(0, cm['Vidro']); c.set_cast_shadow(False); q.attach_to_actor(a, '', unreal.AttachmentRule.KEEP_WORLD, unreal.AttachmentRule.KEEP_WORLD, unreal.AttachmentRule.KEEP_WORLD, False)
    guarda(A.spawn_actor_from_class(unreal.TargetPoint, mundo(*pl.encontro, 0)), 'PontoEncontro', 'Marcos', 'PontoEncontro')      # a roda onde os quatro se juntam; raio 1,6 m
    vm = {q.get_name(): q for q in importar('Van') if isinstance(q, unreal.StaticMesh)}      # dobradicas e rodas em MEDIDAS.txt; de lado na vaga, nariz para oeste
    for n, x, y, z, g in (('VanCasco', 0, 0, 0, 0), ('VanVidros', 0, 0, 0, 0), ('VanPortaE', .834, -.92, .36, 0), ('VanPortaD', -.834, -.92, .36, 0), ('VanMala', 0, 1.8, 1.62, 0), ('VanVolante', .38, -.745, .815, 0), ('VanRoda', .7, -1.3, .29, 0), ('VanRoda', -.7, -1.3, .29, 180), ('VanRoda', .7, 1.12, .29, 0), ('VanRoda', -.7, 1.12, .29, 180)):
        if 'SM_'+n in vm: solto(vm['SM_'+n], (pl.van[0]+y, pl.van[1]+x, z), 90+g, n, 'VanMercado')
    for k, t in (('Card', 'AlvoCartao'), ('Panel', 'AlvoPainel'), ('Breaker', 'AlvoChave'), ('Cage', 'AlvoGaiola'), ('Van', 'AlvoVan')): f, x, y = onde(pl.d['A'][k]); guarda(A.spawn_actor_from_class(unreal.TargetPoint, mundo(x*C+1, y*C+1, ALT[f])), t, 'Marcos', t)
    for frase, x, y, z, g in pl.escritos:              # riscado na parede, da para ler com a lanterna
        a = guarda(A.spawn_actor_from_class(unreal.TextRenderActor, mundo(x, y, z)), 'Escrito', 'Marcos', 'Segredo'); a.set_actor_rotation(giro(g), False); q = a.text_render; q.set_text(frase); q.set_world_size(13); q.set_horizontal_alignment(unreal.HorizTextAligment.EHTA_CENTER); q.set_vertical_alignment(unreal.VerticalTextAligment.EVRTA_TEXT_CENTER); q.set_text_render_color(unreal.Color(r=150, g=130, b=92, a=255))
    for i, (n, f, cel, *_) in enumerate(SEGREDOS): guarda(A.spawn_actor_from_class(unreal.TargetPoint, mundo(sum(c[0] for c in cel)/len(cel)*C+1, sum(c[1] for c in cel)/len(cel)*C+1, ALT[f])), 'Segredo_' + n, 'Marcos', 'Segredo', 'Segredo%d' % i)
    try:                                               # bafo azul rente ao chao da camara fria e da cisterna
        for x, y, z, e, cor in ((58, 11, .2, (2.5, 1.9, .30), (.45, .75, 1.)), (19, 54, ALT[2]+.2, (2.2, 3.4, .22), (.45, .85, .80))):
            a = guarda(A.spawn_actor_from_class(unreal.LocalFogVolume, mundo(x, y, z)), 'Nevoa', 'Luzes'); a.set_actor_scale3d(V(*e)); c = a.get_component_by_class(unreal.LocalFogVolumeComponent)
            for k, v in (('radial_fog_extinction', .16), ('height_fog_extinction', .55), ('height_fog_falloff', 900.), ('fog_albedo', unreal.LinearColor(*cor, 1))): c.set_editor_property(k, v)
    except Exception as e: unreal.log_warning('MERCADO nevoa: %s' % e)
    f, x, y = onde(pl.d['A']['Card']); azul = material('M_ME_Cartao', (.05, .35, 1.), .3, 6); a, c = solto(cubo, (x*C+1, y*C+1, ALT[f]+1.0), 25, 'CartaoAzul', 'MercadoCartao'); a.set_actor_scale3d(V(.16, .02, .10)); c.set_material(0, azul)
    def falhando():                                    # funcao de luz: apaga aos trancos, cada lampada no seu tempo. Nao precisa de C++
        p = '/Game/Materiais/M_ME_Falha'
        if E.does_asset_exist(p): return E.load_asset(p)
        m = T.create_asset('M_ME_Falha', '/Game/Materiais', unreal.Material, unreal.MaterialFactoryNew()); m.set_editor_property('material_domain', unreal.MaterialDomain.MD_LIGHT_FUNCTION); no = lambda c, y, x=-900: ML.create_material_expression(m, c, x, y)
        custom(m, no, 'float t = T + frac(dot(floor(P.xy/400.), float2(.137, .371)))*37.; float a = floor(t*11.), h = frac(sin(a*12.9898)*43758.5453), g = frac(sin(floor(t*.45)*78.233)*24634.63); return g > .62 ? (h > .45 ? 1. : .06) : g < .10 ? .06 : .88 + .12*sin(t*47.);', 'CMOT_FLOAT1', P.MP_EMISSIVE_COLOR, 0, T=(no(unreal.MaterialExpressionTime, 0), ''), P=(no(unreal.MaterialExpressionObjectPositionWS, 150), '')); ML.recompile_material(m); E.save_loaded_asset(m); return m
    pisca = falhando()
    for nome, x, y, z, cor, F, r, sombra, rede in pl.luzes:
        cone, ruim = pl.cones.get(nome, (0, False)); a = guarda(A.spawn_actor_from_class(unreal.SpotLight if cone else unreal.PointLight, mundo(x, y, z)), 'Luz_' + nome, 'Luzes', *(['Rede'] if rede else ['Marco'] + ['Falha']*ruim + ['Luar']*(nome[:7] == 'Recorte'))); c = a.light_component; c.set_mobility(unreal.ComponentMobility.MOVABLE); c.set_light_color(unreal.LinearColor(*cor)); c.set_intensity(F); c.set_editor_property('attenuation_radius', r); c.set_editor_property('source_radius', 12.); c.set_cast_shadows(sombra); nome[:3] == 'Lua' and c.set_lighting_channels(False, True, False)
        if cone: a.set_actor_rotation(giro(0, -90), False); c.set_editor_property('outer_cone_angle', float(cone)); c.set_editor_property('inner_cone_angle', cone*.45); c.set_editor_property('volumetric_scattering_intensity', 1.6)
        if ruim: c.set_editor_property('light_function_material', pisca)
    # a bateria: a lampada de emergencia que fica em cima de cada extintor so acende quando a forca cai. Uma a cada 14 m no maximo, e a peca acesa diz de onde vem a luz
    p = '/Game/Materiais/M_ME_Bateria'
    if not E.does_asset_exist(p):
        m = T.create_asset('M_ME_Bateria', '/Game/Materiais', unreal.Material, unreal.MaterialFactoryNew()); no = lambda c, y, x=-900: ML.create_material_expression(m, c, x, y)
        custom(m, no, 'return float3(.12, .01, .008);', 'CMOT_FLOAT3', P.MP_BASE_COLOR, 0); custom(m, no, 'return float3(1., .05, .02)*lerp(26., .02, Liga);', 'CMOT_FLOAT3', P.MP_EMISSIVE_COLOR, 300, Liga=(energia(m, no, 500), '')); ML.recompile_material(m); E.save_loaded_asset(m)
    brasa, esfera, postas = E.load_asset(p), E.load_asset('/Engine/BasicShapes/Sphere'), []
    for n, x, y, z, g, *_ in [('Extintor', pl.gaiola[0], pl.gaiola[1]-1.6, .3, 180)]+list(pl.pecas):      # a primeira e a da jaula: preso no escuro, ainda se ve a grade e o cadeado
        if n != 'Extintor' or len(postas) >= 27 or any(abs(z-c) < 3 and math.hypot(x-a, y-b) < 14 for a, b, c in postas): continue
        postas.append((x, y, z)); r = math.radians(g); fx, fy = math.sin(r), -math.cos(r)      # a frente da peca e -y
        b = guarda(A.spawn_actor_from_class(unreal.StaticMeshActor, mundo(x+fx*.12, y+fy*.12, z+2.44)), 'Brasa', 'Luzes'); b.static_mesh_component.set_static_mesh(esfera); b.static_mesh_component.set_material(0, brasa); b.static_mesh_component.set_cast_shadow(False); b.static_mesh_component.set_collision_enabled(unreal.CollisionEnabled.NO_COLLISION); b.set_actor_scale3d(V(.11, .11, .07))
        c = guarda(A.spawn_actor_from_class(unreal.PointLight, mundo(x+fx*.45, y+fy*.45, z+2.4)), 'Luz_Bateria', 'Luzes', 'Bateria').light_component; c.set_mobility(unreal.ComponentMobility.MOVABLE); c.set_light_color(unreal.LinearColor(1., .09, .04)); c.set_intensity(1700.); c.set_editor_property('attenuation_radius', 1150.); c.set_editor_property('source_radius', 8.); c.set_cast_shadows(False); c.set_visibility(False)
    unreal.log('MERCADO lampadas de emergencia %d' % len(postas))
    for a in unreal.get_editor_subsystem(unreal.EditorActorSubsystem).get_all_level_actors():                    # o frio da vitrine nao tem lampada: sem halo
        if a.get_actor_label().startswith('Luz_Recorte'): a.light_component.set_editor_property('volumetric_scattering_intensity', 0.); a.light_component.set_editor_property('specular_scale', .1)
    try:                                               # some com a distancia: bolhas que se cruzam por dentro da loja e param antes do patio
        for andar, altura in ((0, 3.), (1, 10.), (2, -5.)):
            for x in (16, 38, 60, 82, 104):
                for y in (14, 33, 52): a = guarda(A.spawn_actor_from_class(unreal.LocalFogVolume, mundo(x, y, altura)), 'Bruma', 'Luzes', 'Bruma') if andar == 0 or (andar == 1 and y == 33 and x in (16, 104)) or (andar == 2 and y == 33) else None; a and a.set_actor_scale3d(V(4.4, 4.4, 4.4)); c = a and a.get_component_by_class(unreal.LocalFogVolumeComponent); [c.set_editor_property(k, v) for k, v in (('radial_fog_extinction', TOM['nevoa'][0]), ('height_fog_extinction', 0.), ('fog_albedo', unreal.LinearColor(.10, .12, .14, 1)), ('fog_emissive', unreal.LinearColor(*TOM['nevoa'][1], 1)))] if c else None
    except Exception as e: unreal.log_warning('MERCADO bruma: %s' % e)
    # prova das placas: o que cada tipo recebeu, e a cor que o material de fato desenha
    usa = {}
    for n, a in S.items():
        if n.startswith(('Aviso', 'Pendura', 'Setor', 'Letreiro07', 'Placar', 'Registradora')):
            for i, sm in enumerate(a.get_editor_property('static_materials')):
                if 'placa' in str(sm.get_editor_property('material_slot_name')).lower(): usa.setdefault((a.get_material(i).get_name() if a.get_material(i) else 'NADA'), []).append(n)
    for k, l in usa.items(): unreal.log('MERCADO placas: %s com a textura %s (%d x %d) em %d pecas: %s' % (k, placa.get_path_name(), placa.blueprint_get_size_x(), placa.blueprint_get_size_y(), len(l), ' '.join(sorted(l))))
    faltou = [n for n in S if n[:-2] in ('Aviso', 'Pendura', 'Setor') and n not in sum(usa.values(), [])]; faltou and unreal.log_warning('MERCADO placas sem slot: %s' % faltou)
    for l in pl.chuva:                                 # a chuva medida na malha importada, nao na conta
        b = S['ChuvaBloco'].get_bounding_box(); y0, y1 = l[1]+b.min.y/100, l[1]+b.max.y/100; (y0 > RUA-.3 or y1 < 2) or unreal.log_warning('MERCADO chuva dentro da loja: y %.1f a %.1f' % (y0, y1))
    prova = dict(t=0., n=0)
    def le_placas(dt):                                 # espera o material compilar; le o vermelho do 07 e o amarelo do segundo aviso
        prova['t'] += dt
        if prova['t'] < 20: return
        prova['t'] = 0.; prova['n'] += 1
        try:
            mu = unreal.get_editor_subsystem(unreal.UnrealEditorSubsystem).get_editor_world(); RL = unreal.RenderingLibrary; rt = RL.create_render_target2d(mu, 256, 256); RL.draw_material_to_render_target(mu, rt, mats['placa']); q = [RL.read_render_target_raw_pixel(mu, rt, x, y) for x, y in ((4, 114), (196, 2))]; v, a = [(round(c.r, 2), round(c.g, 2), round(c.b, 2)) for c in q]; certo = v[0] > 2*v[1] and v[0] > .3 and min(a[:2]) > 1.6*a[2]
        except Exception as e: unreal.log_warning('MERCADO prova das placas: %s' % e); certo, v, a = None, 0, 0
        if certo or certo is None or prova['n'] > 5: unreal.unregister_slate_post_tick_callback(prova['h']); (unreal.log if certo else unreal.log_warning)('MERCADO PLACAS %s: vermelho do 07 %s, amarelo do aviso %s, leitura %d' % ('LIDAS' if certo else 'ERRADAS', v, a, prova['n']))
    prova['h'] = unreal.register_slate_post_tick_callback(le_placas)
    if falhas: unreal.log_warning('MERCADO sem instancias (viraram atores soltos): %s' % falhas[:3])
    cams = []
    for n, p, r in (('Entrada', (60, 73, 1.0), (-90, 6)), ('Ervilha', (47, 57, 1.0), (-52, 9)), ('Gondolas', (28, 45, 1.0), (-12, 3)), ('Vao', (27.6, 35, .7), (0, 0)), ('Padaria', (23, 30, 1.2), (165, 4)), ('Fria', (58, 18, 1.2), (-90, 3)), ('Fliperama', (96, 42, 1.2), (-40, 5)), ('Fiscal', (112, 18, 1.2), (-120, 4)), ('Mirante', (60, 48, 9.7), (-30, -14)), ('Seguranca', (42, 21, 9.7), (-90, 3)), ('Subsolo', (28, 60, -5.8), (-150, 3)), ('Segredo', (3, 27, 1.0), (90, 3)), ('Fachada', (60, 87.2, 1.3), (-90, 15)), ('Patio', (71, 77.5, 1.3), (70, 5)), ('Doca', (15.5, 12, 1.1), (-119, 5)), ('Painel', (43, 20, 9.6), (-90, 2)), ('Alto', (60, 100, 70), (-90, -52))): a = guarda(A.spawn_actor_from_class(unreal.CameraActor, mundo(*p)), 'Cam_ME_' + n, 'Cameras'); a.set_actor_rotation(giro(*r), False); a.camera_component.set_field_of_view(90 if n != 'Alto' else 75); cams.append(('ME_' + n, a))
    unreal.log('MERCADO OK pecas %d em %d tipos, cubos %d, caixas de colisao %d, luzes %d' % (len(pl.pecas), len({q[0] for q in pl.pecas}), len(pl.cubos), len(pl.colisao), len(pl.luzes))); return cams
if __name__ == '__main__':
    try: import unreal
    except ImportError: unreal = None
    if unreal: raise RuntimeError('rode py mapa.py: ele monta o mercado com os materiais da loja')
    p = Plano(os.path.join(os.path.dirname(os.path.abspath(__file__)), '..', '..')); print(p.confere()); print('pecas %d (%d tipos), cubos %d, colisao %d, luzes %d (%d com sombra)' % (len(p.pecas), len({q[0] for q in p.pecas}), len(p.cubos), len(p.colisao), len(p.luzes), sum(q[7] for q in p.luzes)))
