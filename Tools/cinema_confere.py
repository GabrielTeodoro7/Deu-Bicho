#!/usr/bin/env python3
"""Confere Art/cinema/v4.json.   python3 Tools/cinema_confere.py [--teste]
MODELOS e VOZES (variaveis de ambiente) apontam os GLB e WAV, que ficam fora do Git; sem elas o que depende dos arquivos e dito como NAO CONFERIDO."""
import copy, json, math, os, pathlib, re, struct, sys, wave
R = pathlib.Path(__file__).resolve().parent.parent; HEROI = ('Bandit', 'Chonky', 'Sneaky', 'Sparky')
MOD = pathlib.Path(os.environ.get('MODELOS', '/mnt/user-data/outputs/DeuBicho/Modelos')); VOZ = pathlib.Path(os.environ.get('VOZES', '/tmp/s1/wav')); le = lambda p: (R/p).read_text(encoding='utf-8')
def clipes(nome):
    b = (MOD/(nome+'.glb')).read_bytes(); return {a['name'] for a in json.loads(b[20:20+struct.unpack('<I', b[12:16])[0]]).get('animations', [])}
def segundos(f):
    with wave.open(str(f)) as w: return w.getnframes()/w.getframerate()
mapa = le('Content/Python/mapa.py'); NO_MAPA = set(re.findall(r"'([A-Z][A-Za-z0-9]+)'", ' '.join(re.findall(r"clipes\(gua, '', (\([^)]*\))|FILME = (\([^)]*\))|MENU_ = (\([^)]*\))", mapa)[k][j] for k in range(3) for j in range(3))))
FACES = re.search(r'enum class EFace[^{]*\{([^}]*)\}', le('Source/DeuBicho/Public/MartFace.h'))[1].replace(' ', '').split(',')[:-1]
FALAS = {s: (int(w), t.replace('\\"', '"'), float(d)) for w, t, s, d in re.findall(r'\{(\d),"((?:[^"\\]|\\.)*)","(\w+)",([\d.]+)f\}', le('Source/DeuBicho/Public/Rules/Voices.h'))}
TEM_G, TEM_V = (MOD/'Guaxinim.glb').exists(), VOZ.is_dir(); CLIPES = {'Guaxinim': clipes('Guaxinim'), 'Fiscal': clipes('Fiscal')} if TEM_G else None; DUR = {s: segundos(VOZ/(s+'.wav')) for s in FALAS if (VOZ/(s+'.wav')).exists()} if TEM_V else {}
def fim(e):
    p = e['pos'][:2]
    for q in e.get('anda', []): p = q['ate'][:2]
    return p
def nivel(ch, t):
    if not isinstance(ch, list): return ch
    if t <= ch[0][0]: return ch[0][1]
    return next((x+(y-x)*(t-a)/(b-a) for (a, x), (b, y) in zip(ch, ch[1:]) if a <= t < b), ch[-1][1])
def confere(d):
    E = []; e_ = lambda i, *m: E.append('%s: %s' % (i, ' '.join(map(str, m)))); T = 0.; falas, pisca, onde = [], [], {}; ant = None
    for p in d['planos']:
        i, D, L, el = p['id'], p['dura'], p['lugar'], p['elenco']; c = p['camera']
        if not .6 <= D <= 9: e_(i, 'duracao', D)
        if not 20 <= c['fov_h'] <= 70: e_(i, 'lente', c['fov_h'])
        if L == 'Kitchen' and max(c['pos'][1], c['pos_fim'][1]) > 1.95: e_(i, 'camera atras da parede da cozinha')
        if not p['continua']: onde = {}
        for n, x in el.items():
            for q in x['gestos']+x.get('anda', []):
                k = q['clipe'].removeprefix('F_')
                if CLIPES and k not in CLIPES['Fiscal' if n == 'Fiscal' else 'Guaxinim']: e_(i, n, 'clipe que nao existe no GLB:', q['clipe'])
                if n != 'Fiscal' and k not in NO_MAPA: e_(i, n, 'clipe fora da lista de mapa.py:', q['clipe'])
                if not 0 <= q['em'] < D: e_(i, n, q['clipe'], 'fora do plano')
            for q in x['expressoes']:
                if q['expressao'] not in FACES or not 0 <= q['intensidade'] <= 1: e_(i, n, 'expressao', q)
            for t, a in x.get('olhar', []):
                if a not in el and a not in p.get('fora_de_quadro', {}) and a not in d['alvos_m'][L]: e_(i, n, 'olha para o que nao existe:', a)
            if n in onde and math.dist(onde[n], x['pos'][:2]) > .15: e_(i, n, 'teleporta %.2f m' % math.dist(onde[n], x['pos'][:2]))
            onde[n] = fim(x); pisca += [(T+t, n, i) for t in x.get('piscadas', [])]
            if n == 'Fiscal':
                v = x.get('vulto')
                if not v or v[1]-v[0] > 1.2 or any(nivel(p.get('luz', {}).get('LojaDentro', 1), v[0]+(v[1]-v[0])*k/9) > .2 for k in range(1, 9)): e_(i, 'Fiscal aparece demais ou com a loja acesa')
            elif D > 1.3 and not x.get('olhar') and not any(q['expressao'] == 'Sono' for q in x['expressoes']) and not p.get('fantasia'): e_(i, n, 'sem olhar')
        for f in p['fala']:
            v = FALAS.get(f['som'])
            if not v: e_(i, 'fala fora de Voices.h:', f['som']); continue
            if (HEROI[v[0]], v[1]) != (f['quem'], f['texto']): e_(i, 'texto ou dono nao e o da gravacao:', f['som'])
            if TEM_V and f['som'] not in DUR: e_(i, 'WAV nao existe:', f['som'])
            if abs(DUR.get(f['som'], v[2])-f['dura']) > .02: e_(i, f['som'], 'dura', f['dura'], 'e o WAV', round(DUR[f['som']], 2))
            if f['em'] >= D: e_(i, f['som'], 'comeca depois do corte')
            falas.append((T+f['em'], T+f['em']+f['dura'], f['som'], i))
        if p['fala'] and len(el) > 1 and not p.get('fantasia'):       # quem ouve reage: muda de rosto ou de olhar, ou ja entra reagindo
            for n in set(el)-{f['quem'] for f in p['fala']}-{'Fiscal'}:
                x = el[n]
                if len(x['expressoes'])+len(x.get('olhar', [])) < 2 and x['expressoes'][0]['expressao'] == 'Neutro': e_(i, n, 'ouve sem reagir')
        if CLIPES:
            for q in p['som']:
                if q['som'] and not (MOD/(q['som']+'.wav')).exists(): e_(i, 'som nao existe:', q['som'])
        if 'eixo' in p and not p.get('neutro'):
            a, b = (el[q]['pos'][:2] if isinstance(q, str) else q for q in (p['eixo'])) if all(not isinstance(q, str) or q in el for q in p['eixo']) else (None, None); lado = {round(math.copysign(1, (b[0]-a[0])*(q[1]-a[1])-(b[1]-a[1])*(q[0]-a[0]))) for q in (c['pos'], c['pos_fim'])} if a else set()
            if len(lado) > 1: e_(i, 'a camera cruza o eixo no meio do plano')
            if ant and p['continua'] and ant[0] == p['eixo'] and lado and ant[1] and ant[1] != lado: e_(i, 'pula o eixo de 180 graus em relacao a', ant[2])
            ant = (p['eixo'], lado, i) if lado else ant
        else: ant = None
        T += D
    for a, b in zip(sorted(falas), sorted(falas)[1:]):
        if b[0] < a[1]-.005: e_(b[3], b[2], 'atropela', a[2], 'por %.2f s' % (a[1]-b[0]))
    if falas and max(f[1] for f in falas) > T: e_('fim', 'fala passa do fim')
    pisca.sort(); [e_(b[2], a[1], 'e', b[1], 'piscam juntos') for a, b in zip(pisca, pisca[1:]) if a[1] != b[1] and b[0]-a[0] < .10]
    if not 100 <= T <= 200: e_('total', '%.1f s' % T)
    for x in d.get('clipes_que_faltam', []):
        for q in x['hoje'].split(', '):
            if CLIPES and q not in CLIPES['Guaxinim']: e_('clipes_que_faltam', x['nome'], 'substituto nao existe:', q)
    return E, T, len(falas)
if __name__ == '__main__':
    d = json.loads(le('Art/cinema/v4.json')); E, T, n = confere(d); print('\n'.join(E)); print('%d planos, %d falas, %.1f s, %d erros' % (len(d['planos']), n, T, len(E)))
    if not TEM_G: print('NAO CONFERIDO: clipes e sons, falta', MOD)
    if not TEM_V: print('NAO CONFERIDO: WAV das falas, falta', VOZ)
    if '--teste' in sys.argv:                        # cada defeito plantado tem de ser achado
        P = lambda x, i: next(p for p in x['planos'] if p['id'] == i)
        def planta(nome, f, acha):
            x = copy.deepcopy(d); f(x); e = [l for l in confere(x)[0] if acha in l and l not in E]; print('teste', nome, 'ok' if e else 'NAO ACHOU'); return bool(e)
        def eixo(x): c = P(x, '2.1')['camera']; c['pos'][1] = c['pos_fim'][1] = -3
        ok = [planta('teleporte', lambda x: P(x, '1.4')['elenco']['Bandit'].update(pos=[1.5, 0]), 'teleporta'), planta('atropelo', lambda x: P(x, '2.11')['fala'][1].update(em=.3), 'atropela'), planta('eixo', eixo, 'eixo'), planta('clipe', lambda x: P(x, '1.3')['elenco']['Chonky']['gestos'][0].update(clipe='Voar'), 'clipe'),
              planta('texto', lambda x: P(x, '1.3')['fala'][0].update(texto='Sim'), 'gravacao'), planta('fiscal', lambda x: P(x, '9.4')['luz'].update(LojaDentro=1), 'Fiscal'), planta('piscada', lambda x: [e.update(piscadas=[1.]) for e in P(x, '1.4')['elenco'].values()], 'piscam')]
        E += [] if all(ok) else ['teste']
    sys.exit(bool(E))
