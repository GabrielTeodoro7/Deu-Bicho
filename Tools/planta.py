#!/usr/bin/env python3
"""Docs/Mapa/HappyMart.json (planta do Gabriel, metros) -> Source/DeuBicho/Public/Rules/Planta.h (grade de 2 m, tres andares empilhados).   python3 Tools/planta.py
#  movel ou lado de fora   H  vao baixo ou bancada: so guaxinim   L  comida ao alcance   M  grade de metal (faz barulho)   E  saida   .  livre"""
import json, pathlib, zlib
from collections import deque
R = pathlib.Path(__file__).resolve().parent.parent; J = json.loads((R/'Docs/Mapa/HappyMart.json').read_text(encoding='utf-8')); W, H = 60, 44; F = J['andares']
FORA = {'H': ('desk', 'bread', 'belt'), 'livre': ('cage',)}      # balcoes e esteiras: por baixo cabe um guaxinim
cel = lambda v: int(v/2+.5)      # parede em metro impar vai para a mesma linha da grade que a borda do setor
def andar(a, f):
    g = [['#']*W for _ in range(H)]; setor = [[-1]*W for _ in range(H)]
    for i, s in enumerate(a['setores']):
        for y in range(H):
            for x in range(W):
                if cel(s['x1']) <= x < cel(s['x2']) and cel(s['z1']) <= y < cel(s['z2']): g[y][x] = '.'; setor[y][x] = i
    def cobre(o, x, y): return max(0, min(o['x']+o['w']/2, 2*x+2)-max(o['x']-o['w']/2, 2*x))*max(0, min(o['z']+o['h']/2, 2*y+2)-max(o['z']-o['h']/2, 2*y))/4
    for o in a['objetos']:
        if o['type'] in FORA['livre']: continue
        for y in range(H):
            for x in range(W):
                if cobre(o, x, y) >= .45: g[y][x] = 'H' if o['type'] in FORA['H'] and f != 2 else '#'
    for x, z, w, h in a['passagensBaixas']: g[int(z//2)][int(x//2)] = 'H'
    # paredes entre celulas: bit 1 fecha para a direita, bit 2 fecha para baixo
    m = [[0]*W for _ in range(H)]
    for p in a['paredesXZ']:
        v = p['profundidade'] > p['largura']; c0 = (p['z'] if v else p['x'])-max(p['largura'], p['profundidade'])/2; c1 = c0+max(p['largura'], p['profundidade']); linha = cel(p['x'] if v else p['z'])
        for k in range(H if v else W):
            if c0 <= 2*k+1 <= c1:
                if v and 1 <= linha <= W-1: m[k][linha-1] |= 1
                if not v and 1 <= linha <= H-1: m[linha-1][k] |= 2
    return g, m, setor
G, M, S = zip(*(andar(a, f) for f, a in enumerate(F)))
id_ = lambda f, x, y: (f*H+y)*W+x
def ligacoes():
    r = []
    for c in F[0]['conexoes']:
        x, y = int(c['x']//2), int(c['z']//2)
        def ok(x, y): return G[0][y][x] in '.' and G[c['to']][y][x] in '.'
        if not ok(x, y): x, y = min(((X, Y) for Y in range(H) for X in range(W) if ok(X, Y)), key=lambda q: abs(q[0]-x)+abs(q[1]-y))
        r.append((id_(0, x, y), id_(c['to'], x, y), c['name']))
    return r
LIG = ligacoes()
def alvo(q): f, x, y = q['d'], int(q['x']//2), int(q['z']//2); return id_(f, *min(((X, Y) for Y in range(H) for X in range(W) if G[f][Y][X] == '.'), key=lambda p: abs(p[0]-x)+abs(p[1]-y)))
AL = [alvo(q) for q in J['alvos']]; reserva = {c for l in LIG for c in l[:2]} | set(AL)
# comida: junto de movel, espalhada por setor; grades de metal onde passa agua ou carga
MAX = {'Mercearia': 9, 'Bebidas': 7, 'Padaria': 5, 'Hortifrúti': 6, 'Cafeteria': 3, 'Câmara fria': 5, 'Açougue': 4, 'Estoque': 4, 'Docas': 2, 'Caixa 07': 3, 'Brinquedos': 2, 'Fliperama': 2, 'Triagem': 3, 'Esteiras': 3, 'Segurança': 1, 'Mirante': 1, 'Devoluções': 2}
GRADE = {'Corredor de serviço', 'Docas', 'Câmara fria', 'Ponte norte', 'Passarela oeste', 'Dutos', 'Drenagem', 'Bombas', 'Filtros', 'Galeria central'}
for f, a in enumerate(F):
    for i, s in enumerate(a['setores']):
        c = [(zlib.crc32(b'%d,%d,%d' % (f, x, y)), x, y) for y in range(H) for x in range(W) if S[f][y][x] == i and G[f][y][x] == '.' and id_(f, x, y) not in reserva]
        perto = [q for q in sorted(c) if any(0 <= q[1]+dx < W and 0 <= q[2]+dy < H and G[f][q[2]+dy][q[1]+dx] == '#' and S[f][q[2]+dy][q[1]+dx] == i and not (M[f][min(q[2], q[2]+dy)][min(q[1], q[1]+dx)] & (1 if dx else 2)) for dx, dy in ((1, 0), (-1, 0), (0, 1), (0, -1)))]; n = []
        for _, x, y in perto:
            if len(n) < MAX.get(s['nome'], 0) and all(abs(x-X)+abs(y-Y) > 3 for X, Y in n): n.append((x, y)); G[f][y][x] = 'L'
        if s['nome'] in GRADE: [G[f][y].__setitem__(x, 'M') for h, x, y in c if G[f][y][x] == '.' and h % 9 == 0]
fx, fy = AL[4] % W, AL[4]//W; G[0][fy][fx] = 'E'
abre = lambda c: G[c//W//H][c//W % H][c % W] != '#'
def rota(ini, fiscal=False):
    d = {ini: 0}; q = deque([ini]); lig = {}
    for a, b, _ in LIG: lig[a] = b; lig[b] = a
    while q:
        c = q.popleft(); x, y = c % W, c//W; f, l = divmod(y, H)
        for dx, dy in ((1, 0), (0, 1), (-1, 0), (0, -1)):
            X, Y = x+dx, l+dy
            if not (0 <= X < W and 0 <= Y < H) or M[f][min(l, Y)][min(x, X)] & (1 if dx else 2): continue
            n = id_(f, X, Y)
            if n not in d and abre(n) and not (fiscal and G[f][Y][X] == 'H'): d[n] = d[c]+1; q.append(n)
        n = lig.get(c)
        if n is not None and n not in d: d[n] = d[c]+4; q.append(n)      # 7 a 8,5 m de escada
    return d
if __name__ == '__main__':
    d = rota(AL[4]); livres = [id_(f, x, y) for f in range(3) for y in range(H) for x in range(W) if G[f][y][x] != '#']; fora = [c for c in livres if c not in d]; assert not fora, ('ilhas', fora[:9], len(fora))
    df = rota(AL[3], True); assert all(c in df for c in livres if G[c//W//H][c//W % H][c % W] != 'H'), 'o Fiscal fica preso'
    nome = {c: n for c, n in zip(AL, ('Card', 'Panel', 'Breaker', 'Cage', 'Van'))}
    sai = ['#pragma once', '// Written by Tools/planta.py out of Docs/Mapa/HappyMart.json. Do not edit.', 'namespace Dock { namespace Planta {', 'constexpr int Width=%d,Rows=%d,Floors=3;' % (W, H), 'constexpr float FloorCm[Floors]={0,850,-700}; // shop floor, mezzanine, basement', '// # furniture or outside, H low gap or counter: raccoons only, L food within reach, M metal grate, E way out', 'constexpr char Tiles[Rows*Floors][Width+1]={']
    sai += ['  "%s",%s' % (''.join(l), '  // '+F[f]['nome'] if y == 0 else '') for f in range(3) for y, l in enumerate(G[f])]+['};', '// Thin walls: 1 closes the way to the right, 2 the way down.', 'constexpr char Walls[Rows*Floors][Width+1]={']+['  "%s",' % ''.join(map(str, l)) for f in range(3) for l in M[f]]+['};']
    sai += ['// Ladders and pipes: the same spot on two floors.', 'struct FLink { int from,to; const char* name; };', 'constexpr FLink Links[]={%s};' % ','.join('{%d,%d,"%s"}' % l for l in LIG)]
    sai += ['constexpr int %s;' % ','.join('%s=%d' % (nome[c], c) for c in AL), 'struct FSector { const char* name; int floor,x1,y1,x2,y2; unsigned colour; }; // cells, the last one not included', 'constexpr FSector Sectors[]={'] + ['  {"%s",%d,%d,%d,%d,%d,0x%s},' % (s['nome'], f, cel(s['x1']), cel(s['z1']), cel(s['x2']), cel(s['z2']), s['cor']) for f, a in enumerate(F) for s in a['setores']]+['};', '} }', '']
    (R/'Source/DeuBicho/Public/Rules/Planta.h').write_text('\n'.join(sai), encoding='utf-8')
    t = ''.join(''.join(l) for g in G for l in g); print('livres', len(livres), '| comida', t.count('L'), '| vaos', t.count('H'), '| grades', t.count('M'), '| mapa antigo tinha 151 livres')
    for q, c in zip(J['alvos'], AL): print('%-22s da van %3d m' % (q['label'], 2*d[c]), '| da gaiola %3d m' % (2*rota(AL[3])[c]), '| Fiscal da sala dele %3d m' % (2*df[c]))
    print('\n'.join(''.join(l) for l in G[0]))
