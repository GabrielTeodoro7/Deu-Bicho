"""HappyMart grande: tres andares montados da mesma grade que as regras usam (Rules/Planta.h) e dos moveis da planta do autor (Docs/Mapa/HappyMart.json).
No editor: py mercado.py  (mapa.py chama montar_mercado())      Fora dela: python3 mercado.py   confere cada celula contra as caixas de colisao.
Metros na conta: x leste, y sul, z altura do mundo. No mundo: X = 20000 + 100x, Y = 100y, Z = 100z."""
import json, os, re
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
LUAR = 1.6                                             # quanto da propria cor aparece no escuro total (branco da camera fica perto de 10)
MIUDEZA = ('Sacos', 'Cesto', 'CestoFruta', 'Caixotes', 'Guirlanda', 'Presuntos', 'GeloParede', 'Estalactites', 'CanoParede', 'Rolo', 'Presentes', 'Cabos', 'LuzPrateleira', 'Placar', 'Grade', 'Luminaria', 'Guarda', 'Ninho', 'Cortina', 'Rodape', 'CafeMesas', 'PostoPainel', 'PostoChave')      # some de longe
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
        s.furos = {(max(onde(a), onde(b), key=lambda q: ALT[q[0]])) for a, b, _ in s.d['L']}; s.predio(); s.moveis(); s.ligacoes(); s.enfeites(); s.iluminar()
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
        z = ALT[f]; topo = {'parede': (ALT[1]-LAJE if f == 0 else z+TETO[f]), 'verga': (ALT[1]-LAJE if f == 0 else z+TETO[f]), 'muro': 2.6, 'guarda': z+1.7}[tipo]; base = z+3.3 if tipo == 'verga' else z; cor = 'Muro' if tipo == 'muro' else 'Parede%d' % f
        q = lambda a, b, z: (a, b, z) if vert else (b, a, z); e = .05 if tipo == 'guarda' else PAREDE; s.cubo(cor, q(k*C-e, m0*C-(PAREDE if tipo == 'parede' else 0), base), q(k*C+e, m1*C+(PAREDE if tipo == 'parede' else 0), topo), None if tipo == 'verga' else 'Parede', tipo != 'guarda')
        if tipo == 'parede': [s.cubo('Rodape', q(k*C+l*PAREDE-.012, m0*C, z), q(k*C+l*PAREDE+.012, m1*C, z+.22)) for l in (-1, 1)]
        if tipo == 'guarda': [s.pecas.append(('Guarda', *q(k*C, m*C+1, z), 90 if vert else 0, 1, 1, 1)) for m in range(m0, m1)]
    def peca(s, nome, x, y, z, g=0, w=None, d=None, base=(1, 1), k=1.):     # w, d: pegada no mundo; base: a da peca
        t = (d, w) if w and g % 180 else (w, d); s.pecas.append((nome, x, y, z, g, *((t[0]/base[0], t[1]/base[1]) if w else (1, 1)), k))
    def moveis(s):
        baixo = {'cafe': 1.6, 'crate': 2.6, 'ice': 1.6, 'fruit': 1.6, 'plant': 1.6, 'planet': 1.6, 'toys': 1.7, 'till': 1.6, 'car': 1.6, 'returns': 2.2, 'belt': 1.6, 'monitor': 3., 'power': 2.4, 'pipe': 2.6, 'arcade': 2.1, 'meat': 1.7}; s.objetos = []; s.deles = {}
        for f, a in enumerate(s.d['J']['andares']):
            for n, o in enumerate(a['objetos']):
                cobre = lambda x, y: max(0, min(o['x']+o['w']/2, 2*x+2)-max(o['x']-o['w']/2, 2*x))*max(0, min(o['z']+o['h']/2, 2*y+2)-max(o['z']-o['h']/2, 2*y))/4
                cel = [(x, y) for y in range(H) for x in range(W) if cobre(x, y) >= .45 and s.t(f, x, y) in '#H']
                if cel: s.objetos.append((o['type'], f, cel)); s.deles.update({(f, *q): o['type'] for q in cel})
        for y in range(H):                                 # a planta marca o vao entre dois trechos de prateleira
            for x in range(W):
                if s.t(0, x, y) == 'H' and (0, x, y) not in s.deles: t = s.deles[(0, x, y-1)]; s.objetos.append((t, 0, [(x, y)])); s.deles[(0, x, y)] = t
        for i, (tp, f, cel) in enumerate(s.objetos):
            z = ALT[f]; x0, y0 = min(q[0] for q in cel), min(q[1] for q in cel); x1, y1 = max(q[0] for q in cel)+1, max(q[1] for q in cel)+1; cx, cy, w, d = (x0+x1)*C/2, (y0+y1)*C/2, (x1-x0)*C, (y1-y0)*C; col = sorted({q[0] for q in cel}); lin = sorted({q[1] for q in cel}); m = lambda q: (q[0]*C+1, q[1]*C+1, z)
            for q in cel:
                k = (q[0]*7+q[1]*13) % 6; vao = s.t(f, *q) == 'H'
                if tp == 'shelf': s.peca('GondolaVao' if vao else 'RackDuplo%d' % (k % 2), *m(q), 90)
                if tp == 'soda': s.peca('BebidaVao' if vao else 'Geladeira2', *m(q), 90)
                if tp in ('desk', 'bread'): s.peca('MesaBaixa' if tp == 'desk' else 'MesaPao', *m(q))
                if tp == 'crate': s.peca('Pilha%d' % (k % 3), *m(q), 90*(k % 4), k=1.15+.12*(k % 3))
                if tp == 'arcade': s.peca('Arcade', *m(q), 0 if k % 2 else 90)
                if tp == 'belt': s.peca('Esteira%d' % (k % 2), *m(q))
                if tp == 'power': s.peca('QuadroForca', *m(q), 0 if q[1] == lin[-1] else 180)
                if tp == 'meat': s.peca('Acougue', q[0]*C+1, q[1]*C+1, z, 0 if q[1] == lin[-1] else 180, 2, 2, (2, 1.25))
                if vao: s.cubo('', (q[0]*C, q[1]*C, z+VAO), ((q[0]+1)*C, (q[1]+1)*C, z+(3.5 if tp in ('shelf', 'soda') else 1.12)), 'Vao', False)
            if tp in ('fruit', 'toys', 'cafe'): [s.peca({'fruit': 'Banca', 'toys': 'Brinquedo', 'cafe': 'CafeMesas'}[tp], c*C+1, cy, z, 180*((c+i) % 2), 2, d, (2, 4)) for c in col]
            if tp == 'till': [s.peca('Registradora', c*C+1, l*C+2, z, 0, 2, 4, (2, 4)) for c in col for l in lin[::2]]
            if tp == 'pipe': [s.peca('Canos', c*C+1, cy, z, 0, 2, d, (2, 6)) for c in col]
            if tp == 'ice': s.peca('IlhaGelo', cx, cy, z, 90 if w > d else 0, w, d, (2, 4))
            for t, n, b, g in (('truck', 'Caminhao', (8, 4), 0), ('oven', 'Forno', (4, 4), -90), ('plant', 'PlantaGrande', (4, 2), 0), ('planet', 'Pedestal', (8, 8), 0), ('returns', 'Devolucao', (8, 4), 0), ('monitor', 'Monitores', (8, 4), 0), ('fan', 'Ventilador', (6, 4), 0 if i % 2 else 180), ('tank', 'Tanque', (4, 4), 0)):
                if tp == t: s.peca(n, cx, cy, z, g, w, d, b)
            if tp == 'car': s.peca('Carro%d' % (i % 3), cx, cy, z, 180*(i % 2))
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
        p('Letreiro07', 60, 66.5, 4.4); p('Fachada', 60, 74.3, 0)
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
    TEMA = {'Padaria': (('Sacos', 'Cesto', 'Caixotes', 'Cesto'), 'Guirlanda', (1, 10, 16)), 'Hortifrúti': (('CestoFruta', 'Caixotes', 'Sacos', 'CestoFruta'), 'Guirlanda', (23, 5, 18)), 'Câmara fria': (('GeloParede', 'GeloParede', 'Caixotes'), 'Estalactites', (22, 7)), 'Açougue': (('Caixotes', 'Rolo'), 'Presuntos', (6, 17)), 'Sala do Fiscal': (('Caixotes', 'Rolo'), 'Cabos', (25, 31, 24)), 'Caixa 07': (('Presentes', 'Caixotes', 'Cesto'), 'Pendura', (12, 13, 0, 11)), 'Mercearia': (('Caixotes', 'Sacos'), 'Pendura', (15, 20, 2, 9)), 'Planeta Ervilha': (('Caixotes', 'Presentes'), 'Guirlanda', (5, 13)), 'Bebidas': (('Caixotes', 'Presentes'), 'Pendura', (16, 3, 19, 21)), 'Fliperama': (('Presentes', 'Rolo'), 'Cabos', (27, 11)), 'Brinquedos': (('Presentes', 'Presentes', 'Caixotes'), 'Guirlanda', (28, 0)), 'Cafeteria': (('Sacos', 'Cesto', 'Caixotes'), 'Guirlanda', (14, 1)), 'Devoluções': (('Caixotes', 'Rolo'), 'Cabos', (26,)), 'Corredor de serviço': (('Rolo', 'Caixotes', 'Sacos'), 'Cabos', (8, 9, 14, 31)), 'Docas': (('Caixotes', 'Sacos', 'Rolo'), 'Cabos', (31, 14)), 'Estoque': (('Caixotes', 'Caixotes', 'Rolo'), 'Cabos', (30, 4))}
    MEZ, SUB = (('Rolo', 'Caixotes'), 'Cabos', (30, 8, 11, 25)), (('CanoParede', 'CanoParede', 'Rolo'), 'Cabos', (29, 8, 30, 4))
    def encher(s):
        """nada disto barra: ou encosta (28 cm), ou esta em cima de um movel, ou pende acima dos 2,9 m, onde nem o Fiscal alcanca"""
        s.encostados = 0; reserva = {onde(c) for l in s.d['L'] for c in l[:2]} | {onde(c) for c in s.d['A'].values()} | {(f, *c) for _, f, cel, *_ in SEGREDOS for c in cel}
        for i, (n, f, x1, y1, x2, y2, _) in enumerate(s.d['S']):
            if n == 'Estacionamento': continue
            chao, teto, avisos = s.TEMA.get(n) or (s.MEZ if f == 1 else s.SUB); z = ALT[f]; k = i*3
            for y in range(y1, y2):
                for x in range(x1, x2):
                    X, Y = x*C+1, y*C+1; livre = s.t(f, x, y) != '#'
                    if livre and (f, x, y) not in reserva:
                        for dx, dy, g in ((0, -1, 0), (0, 1, 180), (-1, 0, -90), (1, 0, 90)):       # a frente da peca olha para dentro da sala
                            q = (f, x+dx, y+dy)
                            if not (0 <= x+dx < W and 0 <= y+dy < H) or not s.fecha(f, (x, y), (x+dx, y+dy)) or s.tipo(f, min((x, y), q[1:]), max((x, y), q[1:])) != 'parede': continue
                            k += 1; px, py = X+dx*(1-PAREDE-.015), Y+dy*(1-PAREDE-.015)
                            if k % 4: s.peca(chao[(k*5+x) % len(chao)], px, py, z, g); s.encostados += 1
                            if k % 3 == 0: s.peca('Aviso%02d' % avisos[k//3 % len(avisos)], px, py, z+(1.62 if k % 4 else .75), g)
                    if (x+2*y+i) % dict(Cabos=13, Pendura=5, Guirlanda=5).get(teto, 4) == 0 and x1 < x < x2-1 and y1 < y < y2-1:
                        if teto == 'Pendura': (y-y1) % 3 == 1 and s.peca('Pendura%02d' % avisos[(x+y) % len(avisos)], X, Y, z+3.7)
                        elif teto in ('Cabos', 'Estalactites'): s.peca(teto, X, Y, (ALT[1]-LAJE if f == 0 else z+TETO[f]), 90*(y % 2), k=1 if f == 0 else .45)
                        else: s.peca(teto, X, Y, z+(.35 if teto == 'Guirlanda' else 0), 90*(y % 2))
        for tp, f, cel in s.objetos:                       # placa de preco em cima do movel, e luz nas gondolas
            x, y = cel[len(cel)//2]; h = dict(fruit=1.05, toys=.8, crate=0, meat=1.25, ice=1.0, plant=.75, returns=.95).get(tp)
            if h: s.peca('Placar', x*C+1, y*C+1+(1.1 if tp == 'toys' else 0), ALT[f]+h, 0)
            if tp == 'shelf': [s.peca('LuzPrateleira', q[0]*C+1, q[1]*C+1, ALT[f]+(0 if s.t(f, *q) == '#' else .95), 90) for q in cel if s.t(f, *q) == '#']
            if tp == 'till': [s.peca('Pendura%02d' % (32-32+(12, 0, 13, 20)[q[0] % 4]), q[0]*C+1, q[1]*C+1, ALT[f]+3.1) for q in cel[:1]]
    def iluminar(s):
        marco = {'Planeta Ervilha': (9000, 2200, 1.8), 'Padaria': (6500, 1900, 2.8), 'Hortifrúti': (5200, 1800, 4.6), 'Câmara fria': (6000, 1900, 4.8), 'Fliperama': (5600, 1800, 4.4), 'Sala do Fiscal': (4600, 1700, 4.2), 'Segurança': (3600, 1400, 2.6), 'Gerador': (4600, 1500, 3), 'Caixa 07': (7600, 2300, 4.6), 'Corredor de serviço': (3200, 1700, 4.8), 'Mirante': (3000, 1500, 3)}
        for n, f, x1, y1, x2, y2, c in s.d['S']:
            cor = [((c >> k & 255)/255)**2.2 for k in (16, 8, 0)]; m = max(cor); cor = tuple(round(.25+.75*v/m if n not in marco else v/m, 3) for v in cor); w, d = x2-x1, y2-y1; g = 1 if w*d < 110 else 2; F, r, z = marco.get(n, (7000 if f == 0 else 4400, 2000 if f == 0 else 1500, 5.2 if f == 0 else 3.2))
            for k in range(g+(n == 'Corredor de serviço')*2): t = (k+.5)/(g+(n == 'Corredor de serviço')*2); x, y = (x1+w*t, (y1+y2)/2) if w >= d else ((x1+x2)/2, y1+d*t); s.luzes.append(('%s%d' % (n.replace(' ', ''), k), x*C, y*C+(3.6 if n == 'Planeta Ervilha' else 0), ALT[f]+z, cor, F, r, n in ('Planeta Ervilha', 'Padaria', 'Sala do Fiscal', 'Câmara fria') and k == 0, n not in marco))
            if n not in marco: [s.peca('Luminaria', q[1], q[2], q[3]+.1) for q in s.luzes[-(g+(n == 'Corredor de serviço')*2):]]
        assert len(s.luzes) <= 60, len(s.luzes)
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
        assert all(z >= ALT[f_]+2.9 for n_, x, y, z, *_ in s.pecas for f_ in [0 if 0 <= z < 8.4 else 1 if z > 8 else 2] if n_[:7] == 'Pendura'); return n
def montar_mercado(importar, material):
    """monta a loja no nivel aberto; devolve cameras (nome, ator). importar e material sao os de mapa.py"""
    import unreal, random
    E = unreal.EditorAssetLibrary; T = unreal.AssetToolsHelpers.get_asset_tools(); ML = unreal.MaterialEditingLibrary; P = unreal.MaterialProperty; V = unreal.Vector; A = unreal.get_editor_subsystem(unreal.EditorActorSubsystem); RAIZ = unreal.SystemLibrary.get_project_directory(); mundo = lambda x, y, z: V(20000+x*100, y*100, z*100); giro = lambda g, p=0: unreal.Rotator(roll=0, pitch=p, yaw=g)
    pl = Plano(RAIZ); unreal.log('MERCADO grade confere %s' % pl.confere()); A.destroy_actors([a for a in A.get_all_level_actors() if str(a.get_folder_path()).split('/')[0] == 'Mercado'])
    M_ = lambda n: E.load_asset('/Game/Materiais/' + n); me = importar('Mercado'); placa, rot = (next(a for a in me if isinstance(a, unreal.Texture2D) and k in a.get_name()) for k in ('laca', 'otulo')); AMB = 'float3(.55, .74, 1.)*(.75 + .45*saturate(N.z))'
    def custom(m, no, cod, tipo, prop, y, **e):
        x = no(unreal.MaterialExpressionCustom, y, -400); l = []
        for q in e: i = unreal.CustomInput(); i.set_editor_property('input_name', q); l.append(i)
        x.set_editor_property('inputs', l); x.set_editor_property('output_type', getattr(unreal.CustomMaterialOutputType, tipo)); x.set_editor_property('code', cod)
        for q, (a, s) in e.items():
            if not ML.connect_material_expressions(a, s, x, q): unreal.log_warning('MERCADO %s: %s nao ligou' % (m.get_name(), q))
        if not ML.connect_material_property(x, '', prop): unreal.log_warning('MERCADO %s: %s nao ligou' % (m.get_name(), prop))
    def fecha_(m): [m.set_editor_property(k, True) for k in ('used_with_nanite', 'used_with_instanced_static_meshes')]; ML.recompile_material(m); E.save_loaded_asset(m); return m
    def ambiente(nome, tex, rugo, acesa=0.):           # so do mercado: a propria cor acende um fio de luar. Sem energia e sem lanterna ainda se ve a silhueta, e nao custa lampada
        p = '/Game/Materiais/' + nome
        if E.does_asset_exist(p): return E.load_asset(p)
        m = T.create_asset(nome, '/Game/Materiais', unreal.Material, unreal.MaterialFactoryNew()); no = lambda c, y, x=-900: ML.create_material_expression(m, c, x, y); b, s = no(unreal.MaterialExpressionTextureSample if tex else unreal.MaterialExpressionVertexColor, 0), 'RGB' if tex else ''
        if tex: b.set_editor_property('texture', tex)
        ML.connect_material_property(b, s, P.MP_BASE_COLOR); r = no(unreal.MaterialExpressionConstant, 500); r.set_editor_property('r', rugo); ML.connect_material_property(r, '', P.MP_ROUGHNESS); custom(m, no, 'return B*(%s*%.2f + %.2f);' % (AMB, LUAR, acesa), 'CMOT_FLOAT3', P.MP_EMISSIVE_COLOR, 250, B=(b, s), N=(no(unreal.MaterialExpressionVertexNormalWS, 350), '')); return fecha_(m)
    mats = {'cor': ambiente('M_ME_Cor', None, .5), 'rotulo': ambiente('M_ME_Rotulo', rot, .4, .25), 'placa': ambiente('M_ME_Placa2', placa, .5, 4.5), 'luz': M_('M_HM_Luz')}; [(m.set_editor_property('used_with_instanced_static_meshes', True), ML.recompile_material(m), E.save_loaded_asset(m)) for m in mats.values() if not m.get_editor_property('used_with_instanced_static_meshes')]; loja = importar('Loja'); S = {a.get_name().replace('SM_', ''): a for a in loja if isinstance(a, unreal.StaticMesh)}; troca = {'M_HM_Cor': mats['cor'], 'M_HM_Rotulo': mats['rotulo'], 'M_HM_Placa': ambiente('M_ME_PlacaLoja', next(a for a in loja if isinstance(a, unreal.Texture2D) and 'laca' in a.get_name()), .5, 3.)}
    for a in me:
        if not isinstance(a, unreal.StaticMesh): continue
        for i, sm in enumerate(a.get_editor_property('static_materials')): s = str(sm.get_editor_property('material_slot_name')).lower() + (sm.material_interface.get_name().lower() if sm.material_interface else ''); a.set_material(i, next((m for k, m in mats.items() if k in s), mats['cor']))
        E.save_loaded_asset(a); S[a.get_name().replace('SM_', '')] = a
    LADRILHO = 'float3 a = abs(N); float2 q = (a.z > .5 ? W.xy : a.x > .5 ? W.yz : W.xz)/100.; float2 f = frac(q); float j = smoothstep(.004, .014, min(min(f.x, f.y), min(1 - f.x, 1 - f.y))); float x = fmod(abs(floor(q.x) + floor(q.y)), 2.); return C.rgb*(N.z > .5 ? lerp(.85, 1.12, x) : 1.)*lerp(.55, 1., j)*lerp(1.05, .82, smoothstep(.5, .95, R));'
    def predio():                                      # ladrilho de 1 m pelo mundo, junta escura, umidade em mancha; a cor vem de cada setor
        p = '/Game/Materiais/M_ME_Predio2'
        if E.does_asset_exist(p): return E.load_asset(p)
        m = T.create_asset('M_ME_Predio2', '/Game/Materiais', unreal.Material, unreal.MaterialFactoryNew()); no = lambda c, y, x=-900: ML.create_material_expression(m, c, x, y); w = no(unreal.MaterialExpressionWorldPosition, 0); c = no(unreal.MaterialExpressionVectorParameter, 200); c.set_editor_property('parameter_name', 'Tinta'); c.set_editor_property('default_value', unreal.LinearColor(.05, .055, .06, 1)); n = no(unreal.MaterialExpressionVertexNormalWS, 400); r = no(unreal.MaterialExpressionNoise, 600)
        for k, v in (('scale', .004), ('levels', 3), ('output_min', .0), ('output_max', 1.), ('turbulence', False)): r.set_editor_property(k, v)
        def conta(cod, tipo, prop, y, **e):
            x = no(unreal.MaterialExpressionCustom, y, -400); l = []
            for q in e: i = unreal.CustomInput(); i.set_editor_property('input_name', q); l.append(i)
            x.set_editor_property('inputs', l); x.set_editor_property('output_type', getattr(unreal.CustomMaterialOutputType, tipo)); x.set_editor_property('code', cod); [ML.connect_material_expressions(a, '', x, q) for q, a in e.items()]
            if not ML.connect_material_property(x, '', prop): unreal.log_warning('MERCADO material %s' % prop)
        conta(LADRILHO, 'CMOT_FLOAT3', P.MP_BASE_COLOR, 0, W=w, N=n, C=c, R=r); conta('return N.z > .5 ? lerp(.62, .20, smoothstep(.56, .92, R)) : .85;', 'CMOT_FLOAT1', P.MP_ROUGHNESS, 400, N=n, R=r)
        custom(m, no, LADRILHO.replace('return ', 'return %s*%.2f*' % (AMB, LUAR*1.3)), 'CMOT_FLOAT3', P.MP_EMISSIVE_COLOR, 800, W=(w, ''), N=(n, ''), C=(c, ''), R=(r, '')); return fecha_(m)
    base = predio()
    def tinta(n, cor):
        p = '/Game/Materiais/MI_ME_' + n; mi = E.load_asset(p) if E.does_asset_exist(p) else T.create_asset('MI_ME_' + n, '/Game/Materiais', unreal.MaterialInstanceConstant, unreal.MaterialInstanceConstantFactoryNew()); ML.set_material_instance_parent(mi, base); ML.set_material_instance_vector_parameter_value(mi, 'Tinta', unreal.LinearColor(*cor, 1)); E.save_loaded_asset(mi); return mi
    cores = dict(Teto=(.030, .034, .040), Parede0=(.115, .125, .115), Parede1=(.095, .115, .120), Parede2=(.080, .110, .105), Rodape=(.10, .012, .012), Viga=(.035, .038, .042), Muro=(.05, .05, .052)); cores.update({'Piso%02d' % i: tuple(.030+.055*((q[6] >> k & 255)/255)**2.2 for k in (16, 8, 0)) for i, q in enumerate(pl.d['S'])}); cm = {n: tinta(n, c) for n, c in cores.items()}; cm['Agua'] = M_('M_HM_Agua') if E.does_asset_exist('/Game/Materiais/M_HM_Agua') else M_('M_HM_PisoMolhado')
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
            return ajusta(c, mat, colide)
        for t in l: b = guarda(A.spawn_actor_from_object(malha, t.translation), 'ME_' + nome, pasta, *tags); b.set_actor_transform(t, False, False); ajusta(b.static_mesh_component, mat, colide)
    def ajusta(c, mat, colide):
        if mat: c.set_material(0, mat)
        else:                                          # peca da loja antiga: a malha e dos filmes, entao a troca de material e so nesta copia
            for i in range(c.get_num_materials()): k = c.get_material(i); k and k.get_name() in troca and c.set_material(i, troca[k.get_name()])
        if colide: c.set_collision_profile_name('BlockAll'); c.set_hidden_in_game(True); c.set_visibility(False); c.set_cast_shadow(False)
        else: c.set_collision_enabled(unreal.CollisionEnabled.NO_COLLISION)
    tr = lambda p, g=0, s=(1, 1, 1): unreal.Transform(location=mundo(*p), rotation=giro(g), scale=V(*s)); por = {}
    for n, x, y, z, g, sx, sy, sz in pl.pecas: por.setdefault((n, 'Terreo' if 0 <= z < 8.4 else 'Mezanino' if z > 8 else 'Subsolo'), []).append(tr((x, y, z), g, (sx, sy, sz)))
    for (n, pasta), l in por.items(): S.get(n) and muitos(n, S[n], l, pasta) or (n in S or unreal.log_warning('MERCADO falta a peca %s' % n))
    por = {}
    for n, x, y, z, a, b, c in pl.cubos: por.setdefault(n, []).append(tr((x, y, z), 0, (2*a, 2*b, 2*c)))
    for n, l in por.items(): muitos(n, cubo, l, 'Predio', cm[n])
    por = {}
    for n, x, y, z, a, b, c in pl.colisao: por.setdefault(n, []).append(tr((x, y, z), 0, (2*a, 2*b, 2*c)))
    for n, l in por.items(): muitos('Colisao' + n, cubo, l, 'Colisao', None, True, 'MercadoColisao', *(['Shelf'] if n == 'Movel' else []))
    def solto(malha, p, g, nome, *tags): a = guarda(A.spawn_actor_from_object(malha, mundo(*p)), nome, 'Marcos', *tags); a.set_actor_rotation(giro(g), False); c = a.static_mesh_component; c.set_mobility(unreal.ComponentMobility.MOVABLE); c.set_collision_enabled(unreal.CollisionEnabled.NO_COLLISION); return a, c
    for i, (n, x, y, z) in enumerate(pl.tampas):       # invisivel: segura quem so passa por cima do buraco. Quem sobe ou desce desliga a colisao desta
        a, c = solto(cubo, (x, y, z-.05), 0, 'Tampa_' + n, 'Tampa', 'Tampa%d' % i); a.set_actor_scale3d(V(2*BURACO, 2*BURACO, .1)); c.set_collision_enabled(unreal.CollisionEnabled.QUERY_AND_PHYSICS); c.set_collision_profile_name('BlockAll'); c.set_hidden_in_game(True); c.set_visibility(False)
    solto(S['Planeta'], (60, 40, 4.62), 0, 'PlanetaErvilha', 'Planeta'); a, c = solto(S['PlanetaAnel'], (60, 40, 4.62), 0, 'PlanetaAnel', 'Planeta')
    try:                                               # so o anel gira, uma volta em 45 s: o rosto fica virado para a entrada
        h = sds.k2_gather_subobject_data_for_instance(a)[0]; q, _ = sds.add_new_subobject(unreal.AddNewSubobjectParams(parent_handle=h, new_class=unreal.RotatingMovementComponent)); FL.get_object(sds.k2_find_subobject_data_from_handle(q)).set_editor_property('rotation_rate', unreal.Rotator(roll=0, pitch=0, yaw=8))
    except Exception as e: unreal.log_warning('MERCADO planeta parado: %s' % e)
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
    for nome, x, y, z, cor, F, r, sombra, rede in pl.luzes: a = guarda(A.spawn_actor_from_class(unreal.PointLight, mundo(x, y, z)), 'Luz_' + nome, 'Luzes', *(['Rede'] if rede else ['Marco'])); c = a.point_light_component; c.set_mobility(unreal.ComponentMobility.MOVABLE); c.set_light_color(unreal.LinearColor(*cor)); c.set_intensity(F); c.set_attenuation_radius(r); c.set_editor_property('source_radius', 20.); c.set_cast_shadows(sombra)
    if falhas: unreal.log_warning('MERCADO sem instancias (viraram atores soltos): %s' % falhas[:3])
    cams = []
    for n, p, r in (('Entrada', (60, 73, 1.0), (-90, 6)), ('Ervilha', (47, 57, 1.0), (-52, 9)), ('Gondolas', (28, 45, 1.0), (-12, 3)), ('Vao', (27.6, 35, .7), (0, 0)), ('Padaria', (23, 30, 1.2), (165, 4)), ('Fria', (58, 18, 1.2), (-90, 3)), ('Fliperama', (96, 42, 1.2), (-40, 5)), ('Fiscal', (112, 18, 1.2), (-120, 4)), ('Mirante', (60, 48, 9.7), (-30, -14)), ('Seguranca', (42, 21, 9.7), (-90, 3)), ('Subsolo', (28, 60, -5.8), (-150, 3)), ('Segredo', (3, 27, 1.0), (90, 3)), ('Painel', (43, 20, 9.6), (-90, 2)), ('Alto', (60, 100, 70), (-90, -52))): a = guarda(A.spawn_actor_from_class(unreal.CameraActor, mundo(*p)), 'Cam_ME_' + n, 'Cameras'); a.set_actor_rotation(giro(*r), False); a.camera_component.set_field_of_view(90 if n != 'Alto' else 75); cams.append(('ME_' + n, a))
    unreal.log('MERCADO OK pecas %d em %d tipos, cubos %d, caixas de colisao %d, luzes %d' % (len(pl.pecas), len({q[0] for q in pl.pecas}), len(pl.cubos), len(pl.colisao), len(pl.luzes))); return cams
if __name__ == '__main__':
    try: import unreal
    except ImportError: unreal = None
    if unreal: raise RuntimeError('rode py mapa.py: ele monta o mercado com os materiais da loja')
    p = Plano(os.path.join(os.path.dirname(os.path.abspath(__file__)), '..', '..')); print(p.confere()); print('pecas %d (%d tipos), cubos %d, colisao %d, luzes %d (%d com sombra)' % (len(p.pecas), len({q[0] for q in p.pecas}), len(p.cubos), len(p.colisao), len(p.luzes), sum(q[7] for q in p.luzes)))
