#!/usr/bin/env python3
"""Art/cinema/v4.json -> Source/DeuBicho/Public/Rules/V4.h.   python3 Tools/cinema_tabela.py [--confere]
Cortes, falas, sons e cartoes vao para a FFilm de Cinema.h; o que ela nao tem (corpo, rosto, olhar, objeto na mao, luz) vai em tabelas ao lado. Mexeu no JSON, rode de novo."""
import json, math, pathlib, sys
R = pathlib.Path(__file__).resolve().parent.parent
QUEM = ('Bandit', 'Chonky', 'Sneaky', 'Sparky', 'Fiscal'); LUGAR = ('Kitchen', 'Street', 'Yard', 'Store')
UMAVEZ = set('Joelhos Congelar OlharTras AbrirPorta MaoCentro Acenar AjustarMochila Alongar Apontar BaterLanterna Beliscar Comemorar EmpurrarMala Espiar LevantarMao Negar Sacolejo Cair Levantar Apanhar Pegar'.split())      # o mesmo de animatic.py
EMENDA = '9.3'                                            # a abertura para antes deste plano; ele e o resto tocam quando os quatro chegam a porta
PASSO = dict(Andar=150, Correr=420, Furtivo=80); FACES = 'Neutro Feliz Triste Medo Panico Vergonha Raiva Desconfiada Fome Surpresa Alivio Sono Choro Culpa Comemora'.split()
def n(x): s = ('%.3f' % x).rstrip('0').rstrip('.'); s = '0' if s in ('-0', '') else s; return s+'f' if '.' in s else s
t_ = lambda s: '"%s"' % s.replace('\\', '\\\\').replace('"', '\\"')
j = json.loads((R/'Art/cinema/v4.json').read_text(encoding='utf-8'))
cortes, falas, sons, cartoes, foco, anda, faz, rosto, olha, coisa, brilho, loja, ganho, porta = ([] for _ in range(14)); T = corta = 0.
for k, p in enumerate(j['planos']):
    corta = T if p['id'] == EMENDA else corta; porta += ['%s,%s' % (n(T+a), n(b)) for a, b in p.get('portas') or [[0, 0]]]
    L, D = p['lugar'], p['dura']; F = T+D; preto = L == 'Black'; X = 200. if L == 'Store' else 0.      # o mercado grande comeca em X 20000
    cm = lambda q, x=X: [(v+(x if i == 0 else 0))*100 for i, v in enumerate(list(q)+[0]*(3-len(q)))]; v3 = lambda q: '{%s}' % ','.join(map(n, q)); c = p['camera']
    cortes.append('%s,%s,EPlace::%s,%s,%s,%s,%s,%s,%s,0,%s,%s,%s' % (n(T), n(D), 'Kitchen' if preto else L, *(v3(cm(c[q])) for q in ('pos', 'pos_fim', 'mira', 'mira_fim')), n(c['fov_h']), n(c['fov_h']), n(c.get('treme', 0)), 'true' if preto else 'false', 'false' if c.get('suaviza') == 'reta' else 'true'))
    f = c.get('foco'); foco.append('%d,%s' % (sum(1 << QUEM.index(q) for q in f['quem']), ','.join(n(v) for v in (f['az'], f.get('az2', f['az']), f['d'][0]*100, f['d'][-1]*100, f['dz']*100, f['baixa']*100, f['lado']*100))) if f else '0,0,0,0,0,0,0,0')
    if preto and not p['fala'] and p.get('elenco'): raise SystemExit('plano preto com elenco: '+p['id'])
    for q in p['fala']: falas.append('%s,%d,%s' % (n(T+q['em']), QUEM.index(q['quem']), t_(q['texto'])))
    for q in p['som']: sons.append((T+q['em'], '%s,%s,%s,%s' % (n(T+q['em']), t_(q['som']), n(q['volume']), 'true' if q.get('musica') else 'false')))
    if p.get('cartao'): q = p['cartao']; cartoes.append('%s,%s,%s,%s' % (n(T+q['em']), n(q['dura']), t_(q['grande']), t_(q.get('pequeno', ''))))
    for nome, e in p.get('elenco', {}).items():
        w = QUEM.index(nome); a, b = (T+e['vulto'][0], T+e['vulto'][1]) if 'vulto' in e else (T, F); pos, face, ate = list(e['pos'])+[0]*(3-len(e['pos'])), e['face'], T; seg = []
        for q in e.get('anda', []):
            if T+q['em'] > ate+1e-4: anda.append((max(a, ate), '%s,%s,%d,%s,%s,%s,0,0,false' % (n(max(a, ate)), n(T+q['em']), w, v3(cm(pos)), v3(cm(pos)), n(face))))
            fim = list(q['ate'])+[pos[2]]*(3-len(q['ate'])); face = q.get('face', face); ini = T+q['em']; ate = min(F, ini+q['dura'])
            anda.append((ini, '%s,%s,%d,%s,%s,%s,%s,%s,%s' % (n(ini), n(ate), w, v3(cm(pos)), v3(cm(fim)), n(face), n(q['dura']), n(q.get('arco', 0)*100), 'true' if q.get('suaviza') == 'freia' else 'false')))
            seg.append((ini, ate, q['clipe'], math.dist(pos[:2], fim[:2])*100/q['dura'])); pos = fim
        if b > ate+1e-4: anda.append((max(a, ate), '%s,%s,%d,%s,%s,%s,0,0,false' % (n(max(a, ate)), n(b), w, v3(cm(pos)), v3(cm(pos)), n(face))))
        ge = [(T+q['em'], q['clipe'], q.get('desde', 0), q.get('ritmo', 1)) for q in e['gestos']]; ult = None
        for t in sorted({T}|{g[0] for g in ge}|{s[0] for s in seg}|{s[1] for s in seg if s[1] < F-1e-3}):
            s = next((s for s in seg if s[0]-1e-4 <= t < s[1]-1e-4), None); g = ([g for g in ge if g[0] <= t+1e-4] or ge[:1])[-1]
            clipe, desde, ritmo = (s[2], 0, min(1.6, max(.5, s[3]/PASSO[s[2]])) if s[2] in PASSO else 1) if s else (g[1], g[2] if abs(g[0]-t) < 1e-3 else 0, g[3])
            if clipe == ult: continue
            ult = clipe; faz.append((t, '%s,%d,%s,%s,%s,%s' % (n(t), w, t_(clipe), n(desde), n(ritmo), 'true' if clipe in UMAVEZ else 'false')))
        for q in e.get('expressoes', []): rosto.append((T+q['em'], '%s,%d,EFace::%s,%s' % (n(T+q['em']), w, FACES[FACES.index(q['expressao'])], n(q['intensidade']))))
        if not e.get('olhar'): olha.append((T, '%s,%d,-1,{0,0,0}' % (n(T), w)))
        for em, al in e.get('olhar', []):
            em = 0 if em == e['olhar'][0][0] else em
            if al is None: olha.append((T+em, '%s,%d,-1,{0,0,0}' % (n(T+em), w))); continue
            olha.append((T+em, '%s,%d,%d,%s' % ((n(T+em), w, QUEM.index(al), '{0,0,0}') if al in p['elenco'] else (n(T+em), w, -2, v3(cm(list(p['fora_de_quadro'][al])+[.8]) if al in p.get('fora_de_quadro', {}) else cm(j['alvos_m'][L][al]))))))
    if L == 'Street' and not any(q['peca'] == 'Van' for q in p['aderecos']): coisa.append((T, '%s,%s,"Van",-1,"",{0,0,0},{0,0,0},0,0,0,0,false,0,0,{0,0,0}' % (n(T), n(F))))
    for q in p.get('aderecos', []):
        i, o = T+q['em'], T+q.get('some', D); osso = 'osso' in q; de = [0, 0, 0] if osso else cm(q['de']); ate = de if osso else cm(q.get('ate', q['de']))
        if osso: de = ate = q.get('cm', [0, 0, 0])
        d = q.get('deita', [0, 0]); coisa.append((i, '%s,%s,%s,%d,%s,%s,%s,%s,%s,%s,%s,%s,%s,%s,%s' % (n(i), n(o), t_(q['peca']), QUEM.index(q['quem']) if osso else -1, t_(q.get('osso', '')), v3(de), v3(ate), n(q.get('giro', 0)), n(q.get('giro2', q.get('giro', 0))), n(q.get('dura', 0)), n(q.get('arco', 0)*100), 'true' if q.get('suaviza') == 'freia' else 'false', n(d[0]), n(d[1]), v3(q.get('vira', [0, 0, 0])))))
    z = p.get('luz', {}); [brilho.append('%s,%s,%s,%s,%s' % (n(T+q.get('de', 0)), n(min(F, T+q.get('ate', D))), v3(cm(q['pos'])), v3(q['cor']), n(q['alcance']*100))) for q in z.get('extra', [])]
    for l, nome, base in ((loja, 'LojaDentro', 1), (ganho, 'exposicao', 2.6)): v = z.get(nome, base); l += ['%s,%s' % (n(T+a), n(b/base)) for a, b in (v if isinstance(v, list) else [[0, v]]) if a < D]
    T = F
s_ = lambda l: [x[1] for x in sorted(l, key=lambda x: x[0])]; lista = lambda tipo, nome, l: 'inline constexpr %s %s[]={\n  %s};' % (tipo, nome, ',\n  '.join('{%s}' % x for x in l))
o = '\n'.join(['#pragma once', '// Written by Tools/cinema_tabela.py out of Art/cinema/v4.json. Do not edit.', '#include "MartFace.h"', '#include "Rules/Cinema.h"', 'namespace deubicho { namespace V4 {',
 '// Seconds from the beginning, centimetres in the frame of the place. The large store is in the frame of the level.',
 'struct FCut4 { float start,length; EPlace place; FSpot from,to,look,look2; float fov,fov2,roll,shake; bool dark,soft; };',
 'struct FFocus { int who; float az,az2,d,d2,up,low,side; }; // one for each cut. who: bits of the heroes the lens is on, 0 for a fixed one',
 'struct FStep { float at,until; int who; FSpot from,to; float face,over,arc; bool brakes; }; // where he is. Outside all of them he is not there',
 'struct FDeed { float at; int who; const char* clip; float from,rate; bool once; };', 'struct FLook { float at; int who; EFace face; float power; };',
 'struct FGaze { float at; int who,at_who; FSpot at_spot; }; // at_who: a hero, -1 nothing, -2 the spot',
 'struct FThing { float at,until; const char* prop; int who; const char* bone; FSpot from,to; float yaw,yaw2,over,arc; bool brakes; float lay,lay2; FSpot turn; }; // with a bone: in that hand, from is cm off it (side, up, front)',
 'struct FGlow { float at,until; FSpot spot,colour; float reach; };', 'struct FLevel { float at,value; };',
 lista('FCut4', 'Cuts', cortes), lista('FFocus', 'Focus', foco), lista('FStep', 'Steps', s_(anda)), lista('FDeed', 'Deeds', s_(faz)), lista('FLook', 'Looks', s_(rosto)), lista('FGaze', 'Gazes', s_(olha)), lista('FThing', 'Things', s_(coisa)), lista('FGlow', 'Glows', brilho), lista('FLevel', 'Shop', loja), lista('FLevel', 'Gain', ganho), lista('FLevel', 'Door', porta), 'inline constexpr float Split=%s; // the opening stops here, in the car park. The rest plays when the four are at the door' % n(corta),
 'struct FSay4 { float at; int who; const char* text; };', lista('FSay4', 'Says', falas), lista('FCue', 'Cues', s_(sons)), lista('FCard', 'Cards', cartoes),
 '// What the player of the other films already knows how to do.', 'inline FFilm Film() {', '  FFilm f;', '  for (const auto& c:Cuts) f.cuts.push_back({c.start,c.length,c.place,c.from,c.to,c.look,c.look2,c.fov,c.fov2,c.roll,c.shake,c.dark,false});',
 '  for (const auto& s:Says) f.says.push_back({s.at,s.who,s.text,EMood::Says});', '  for (const auto& c:Cues) f.cues.push_back(c);', '  for (const auto& c:Cards) f.cards.push_back(c);', '  return f;', '}',
 '// Between two marks in a straight line; marks closer than a tenth of a second are a cut or a flicker and stay as they are.', 'template <int N> inline float Level(const FLevel (&l)[N],float t) { int i=0; while (i+1<N && l[i+1].at<=t) ++i; if (i+1>=N || l[i+1].at-l[i].at<.1f || l[i+1].value==l[i].value) return l[i].value; int c=0; for (const auto& k:Cuts) if (k.start>l[i].at+.001f && k.start<=l[i+1].at+.001f) ++c; return c ? l[i].value : l[i].value+(l[i+1].value-l[i].value)*(t-l[i].at)/(l[i+1].at-l[i].at); }',
 '} }', ''])
assert corta, 'sem o plano da emenda: '+EMENDA
alvo = R/'Source/DeuBicho/Public/Rules/V4.h'
if '--confere' in sys.argv: sys.exit(0 if alvo.exists() and alvo.read_text(encoding='utf-8') == o else 'V4.h nao bate com o JSON: rode python3 Tools/cinema_tabela.py')
alvo.write_text(o, encoding='utf-8'); print(alvo, len(o), 'bytes', round(T, 2), 's', len(cortes), 'planos')
