#!/usr/bin/env python3
"""Art/guaxinim/prova_sneaky.json -> Source/DeuBicho/Public/Rules/Prova.h.   python3 Tools/prova_tabela.py [--confere]"""
import json, pathlib, sys
R = pathlib.Path(__file__).resolve().parent.parent
j = json.loads((R/'Art/guaxinim/prova_sneaky.json').read_text(encoding='utf-8'))
fps, cols, q = j['quadros_por_segundo'], j['colunas'], j['quadros']
assert len(q) == j['quadros_total'] == fps*j['segundos'] and all(len(l) == len(cols) for l in q)
PULA = ('quadro', 't', 'expressao', 'intensidade', 'alvo', 'visema')        # o rosto ja vem com o valor final
nomes = [c for c in cols if c not in PULA]; ix = [cols.index(c) for c in nomes]
BICO = {'o': .8, 'u': 1., 'x': .5, 'm': .15, 'p': .15}                       # o quanto os cantos se aproximam; o roteiro so da a altura deles
cru = [BICO.get(l[cols.index('visema')], 0.) for l in q]
bico = [(cru[max(0, i-1)]+2*cru[i]+cru[min(len(cru)-1, i+1)])/4 for i in range(len(cru))]
f = lambda x: ('%.3f' % x).rstrip('0').rstrip('.').replace('-0.', '-.').lstrip('0') if x else '0'
def n(x): s = f(float(x)); s = '0' if s in ('', '-', '-0') else s; return s+'f' if '.' in s else s
UMAVEZ = ('Congelar', 'AjustarMochila')                                      # seguram a ultima pose, como em MartFilm.cpp
gestos = [g for i, g in enumerate(j['gestos']) if not i or g['base'] != j['gestos'][i-1]['base']]
v = lambda p: '{%s}' % ','.join(n(x) for x in p)
o = ['#pragma once', '// Written by Tools/prova_tabela.py out of Art/guaxinim/prova_sneaky.json. Do not edit.', 'namespace deubicho { namespace Prova {',
     'inline constexpr int Fps=%d,Frames=%d;' % (fps, len(q)), 'enum EColumn : int { %s, bico, Columns };' % ', '.join(nomes),
     'struct FGesture { float at; const char* clip; bool once; };', 'struct FSound { float at; const char* name; float volume; };',
     'struct FShot { float at,until,from[3],to[3],look[3],look2[3],fov,stop,still; }; // the frame of the car park; still: does not move before that',
     'inline constexpr float X=%s,Y=%s,Facing=%s;' % (n(j['lugar']['posicao_cm'][0]), n(j['lugar']['posicao_cm'][1]), n(j['lugar']['face_graus'])),
     'inline constexpr const char* Line="%s";' % j['fala']['texto'],
     'inline constexpr FGesture Gestures[]={%s};' % ','.join('{%s,"%s",%s}' % (n(g['de']), g['base'], str(g['base'] in UMAVEZ).lower()) for g in gestos),
     'inline constexpr FSound Sounds[]={%s};' % ','.join('{%s,"%s",%s}' % (n(s['em']), s['som'], n(s['volume'])) for s in j['som']),
     'inline constexpr FShot Shots[]={\n  %s};' % ',\n  '.join('{%s,%s,%s,%s,%s,%s,%s,%s,%s}' % (n(c['de']), n(c['ate']), v(c['pos']), v(c['pos_fim']), v(c['mira']), v(c['mira_fim']), n(c['fov_h']), n(c['abertura_f']), n(c.get('parada_ate', c['de']))) for c in j['camera']),
     'inline constexpr float Table[Frames][Columns]={']
o += ['  {%s},' % ','.join([n(l[i]) for i in ix]+[n(b)]) for l, b in zip(q, bico)]
o += ['};', '// Between two frames, and never outside them.',
      'inline float At(float t,int column) {', '  const float f=t<=0 ? 0 : t*Fps>=Frames-1 ? float(Frames-1) : t*Fps; const int i=int(f),k=i+1<Frames ? i+1 : i;',
      '  return Table[i][column]+(Table[k][column]-Table[i][column])*(f-float(i));', '}', '}}', '']
alvo = R/'Source/DeuBicho/Public/Rules/Prova.h'; texto = '\n'.join(o)
if '--confere' in sys.argv: sys.exit(0 if alvo.exists() and alvo.read_text(encoding='utf-8') == texto else 'Prova.h nao bate com o JSON: rode python3 Tools/prova_tabela.py')
alvo.write_text(texto, encoding='utf-8'); print(alvo, len(texto))
